# Play-test feedback of 2026-12-07 (Byzantium)

> **Input for design, not a plan.** Each section below is meant to feed a design spec, a scope or a measurement,
> and from those a plan. Nothing here is decided beyond what the owner said, and any figure here is an
> illustration, not a value to build.

**Source.** The owner's notes after a play-through as Byzantium, and their answers to clarifying questions asked the
same day. Each note is quoted at the head of its section, with speech-to-text slips corrected ("Fevers" is Favor).

**What each section holds.** The note; what the owner clarified; what the script does now, where that bears on the
note; directions for the design to weigh; and the questions left open.

**The owner's design defaults that apply** (`CLAUDE.md`, 2026-10-16): soft caps rather than eligibility gates, and
no reward for switching a setting off and back on. F2's slots, F3's grace period and F4's staleness factor should
follow them.

## Contents

| # | Note | Kind | Next step |
|---|---|---|---|
| F1 | Event frequency and repeats | measurement, then tuning | Wave 2: measure in a harness play-test; tune on the data |
| F2 | Privileges for firms and organizations | new mechanic | Wave 2: design spec (written 2026-12-07) |
| F3 | Favor's fade feels bad | rules | Wave 1: resting level and grace period (decided); the passive bonus with F2 |
| F4 | A Friendly Law pressing for long-settled law groups | rules | Wave 2: a short scope (the clock is decided), then one package |
| F5 | Private actors on the map | display | Wave 1: strength shading; wave 2: the brainstorm |
| F6 | The laboratory's research bonus is unexplained | display and rules | Wave 1 (decided) |
| F7 | What draws people to extreme movements and their organizations | new mechanic | Wave 1: F7.2's term and a design spec for the rest; wave 2: the build (built 2026-12-07) |

**The order, as the owner set it on 2026-12-07** (`docs/superpowers/plans/2026-12-07-byzantium-wave-1.md`). Wave 1
builds the small parts: F3's resting level and grace period, F6's laboratory research (a rule change and its display),
F5's strength shading, F7.2's term for a loyal following, and the design spec for the rest of F7. Wave 2: F4, F1's
measurement, the rest of F7, F3's passive bonus (with F2), F5's brainstorm and F2. The owner calls F7 the most
important of the seven, and not the largest: the note went into most detail there, but the build need not be big.

## F1. Event frequency and repeats

> "I think we should turn event frequency down a little bit generally. Systems where we necessarily generate events,
> like the setback events of the space race, might need a little more diversity of events. I think the biggest source
> of event spam might be the banking cycle. I think the events are good to have, but the frequency might need
> adjusting. I suggest in the next playtest through the game harness that we track the frequency of events and the
> frequency of repeat events for both the mod and vanilla. I would like the mod to be the same or lower in frequency
> especially of repeats compared to vanilla."

**Clarified (owner, 2026-12-07).**

- **The target is per event.** An average mod event should fire no more often per country than an average vanilla
  event, and repeat no more often. The mod adds many systems, so its total popup count can still be higher than
  vanilla's.
- **Per-system totals are tracked too, as an indicator rather than a target.** In the owner's words: "if the event
  volume of the banking system vastly dwarfs a vanilla system like the election event system, that might be an
  indicator that the event volume is tuned wrong." High volume in one system is not, on that alone, a defect.
- **A repeat is a second or later firing of the same event for the same country, at any point in the game.** Repeats
  of a *situation* are tracked too: different events that tell the same story (any space race setback, any bank
  panic) count as repeats of each other. Repeats are not bad in themselves; vanilla has them.
- **The point of tracking is hard data** to base decisions on.
- The owner expects a small general cut, with the banking cycle the likeliest main source. Where a system has to
  produce events (the space race's setbacks), the fix is more variety rather than fewer events.

**What the script does now.**

- **Banking.** `banking_cycle_random_event_effect` draws flavor events behind a cooldown of 18 months (20, 24 or 30
  on five of the draws), and draws nothing in a crash month (`banking_cycle.md`). Crashes, contagion scares (a scare
  that causes no crash is shown at most once in two years, since 2026-10-22), sovereign debt events and policy events
  come by their own paths, outside that cooldown. `banking_cycle_events.txt` holds 83 events and
  `banking_debt_events.txt` 4. Which ones made up the volume in this game is not known; the measurement should say.
- **Space race.** Setback events are drawn through a themed dispatcher keyed to the milestone (`space_race.md`,
  "Failure"), so a long programme can see the same few setbacks many times.
- **Nothing in the repository counts event firings,** the mod's or vanilla's.

**The measurement** (for the next play-test through the game harness):

- **Per event ID:** firings per country-year, how many countries it fired for, and its repeats (firings after the
  first for a country). Visible popups are reported apart from hidden events and feed notices, since the complaint is
  about popups.
- **Per system:** mod events grouped by system (by file or namespace) and vanilla events by theirs (elections,
  movements, journal entries and so on), as popups per country-year.
- **Per situation:** hand-made groups of interchangeable events (setbacks, bank panics), with repeats counted across
  the group.
- **For the player's country and across all countries.** The AI countries give a larger sample, but the player is
  the one who sees the popups.
- **The comparison:** the distribution of per-event rates and repeat rates, mod against vanilla, and the per-system
  table against vanilla's systems.

**Open for the plan.**

- **How to count vanilla's events.** The mod's events can be counted by a generated hook in each `immediate`, but
  vanilla's can't without overriding them. Whether any game log names each event as it fires, or whether a save keeps
  a usable history, is unverified. The `event_scopes` log is an unlikely source: everything the repository has read
  from it is the engine's startup list of the scope each hook and event expects (`scripting_best_practices.md`, the
  treaty articles' hooks and `on_wargoal_added`), not a record of firings. Without one of those, only the mod's side
  can be measured directly.
- The run's shape: one long observer game or several, and from which start dates.
- How to classify an event that is hidden for some countries, or shown only to players.

## F2. Privileges for firms and organizations

> "One place I'm wondering if we can take inspiration from is the MEIOU mod for EU4 and EU5 itself. Specifically the
> idea of privileges that can be granted to, in those cases, corporate bodies or estates representing classes. In
> this mod, I'm wondering if we could do something similar for the private actors. Firms already have a notion of
> corporate charters. Even if we can't directly interface with the corporate charter system, I think we can use
> modifiers to add or remove corporate charters for privileges that we grant the firm in the private actor system.
> Movement based organizations could also have some notion of privileges or liabilities imposed by the government.
> Vanilla already has bolster and suppress for movements and we already have some options to favor or suppress them
> for the organization, but I'm thinking more along the lines of political patronage, amplifying their message, or
> other such actions the government could take."

**Clarified.**

- **Privileges are standing grants,** as in MEIOU's and EU4's estates, not one-off requests.
- **What a privilege may cost the government:** upkeep (money, authority or Favor); the actor growing stronger and
  harder to restrain (EU4's estate influence); opposition from interest groups or movements hostile to the actor; and
  a limited number of slots. Not every privilege carries every cost, and trade-offs can run either way: "one could
  imagine having an ongoing favor cost in exchange for weakening an actor. Or vice versa." So a liability imposed on
  an actor might cost the government Favor every year it stands.
- **For organizations:** privileges and liabilities beyond vanilla's bolster and suppress and the mod's present
  options, such as political patronage or amplifying their message.

**What the script does now.**

- **Vanilla's charters can't be scripted.** No effect grants or revokes an industry, investment, trade or
  colonization charter, and no trigger reads one; monopolies are the exception (`add_company_monopoly`,
  `company_has_monopoly`) (`docs/vanilla/vanilla_economy_reference.md`, the charters paragraph). So a privilege that
  acts like a charter would be our own modifier carrying the charter's effect, or a monopoly.
- **The mod already has standing grants, each its own mechanic** (`private_actors.md` § The State's Actions, § Favor,
  § Organizations): Grant a Charter (a monopoly charter that makes a cartel lawful under Guilds and Chartered
  Monopolies), the Favored and Restrained postures, a relief line, investment rights and protection abroad, and for
  organizations Recognize and Revoke, Ban and Lift the Ban. Favor's requests are one-off.

**Directions to weigh.**

- **One frame for standing grants:** a list of privileges and liabilities, each with an effect on the actor, an effect
  on the country, its costs and the price of revoking it. The existing grants above could move into the frame, or the
  frame could sit beside them.
- **Firms (examples only):** a tax exemption; a guaranteed state purchase of its output; an exclusive license in a
  sector or a state (a charter's effect through modifiers, or a monopoly); exemption from inquiries; a seat on a
  planning board; the right to keep a private security force. Liabilities: a price cap, a windfall levy, a local
  hiring quota, public reporting.
- **Organizations (examples only):** patronage (posts for its leaders: militancy down and its interest group's
  approval up, at a cost in legitimacy or other groups' approval); amplification (state media carry its message:
  its movement's support up); public funding; a voice in a ministry; legal standing for its armed wing as
  auxiliaries. Liabilities: registration, a funding cap, surveillance, a bar from elections.
- **Revoking should cost something** (Grievance, Favor, militancy), as revoking an estate privilege does in EU4.
  Otherwise privileges are free to grant and take back, which goes against the owner's default on micromanagement.
- **Slots as a soft cap:** past the limit, a steeply rising price rather than a ban.

**Open.**

- Does the frame take in the existing standing grants, or sit beside them?
- Does a privilege only change numbers, or also what the actor wants and does (a privileged firm presses less for a
  friendly law; a patronized organization's aims shift)?
- How AI governments grant and revoke privileges.
- Which privileges other countries can see, and whether any are secret.

**Spec written** (wave 2, 2026-12-07): `2026-12-07-pa-privileges-design.md`, from a proposal drafted in another session
and the owner's review of it the same day. It also carries F3's two deferred parts: a resting level that privileges
raise, and the passive bonus as a Boldness term from Favor.

- **The frame takes in the existing grants:** their storage, their place on the page and their revocation cost. Their
  mechanics stay as they are.
- **No slots:** flat upkeep, adjusted by law, with stacking priced by Entrenchment, which pushes Boldness and clout
  up, and by Favor gains that flatten.
- **Both numbers and behavior:** each grant names its hooks, and an overmighty actor's petitions and Demand stop
  moderating.
- **AI governments** hold at most one privilege per actor. **Covert grants** are hidden from other countries.
- **"Privilege" as a payment:** the concession payment is renamed a subsidy, so the frame can use the word.
- **What a posture is:** the government's attitude in the many small decisions it makes about the actor. Legal
  standing moves off it to a new grant, National Champion, which takes over the Dirigiste lawful cartel and the
  National Champion Exemption's immunity.
- **A review of the spec** the same day capped how much an old grant adds to Entrenchment, put the conversion of a
  negotiated liability to the player as an event, and based Golden Share and the Levy on the firm's rate, so a firm
  at its Funds cap still pays. An AI government may now act against a firm it Favors, at a higher line.
- Its § 15 holds twenty-nine decisions for the owner.

**Built** (2026-12-07, its § 15's calls taken as the owner's answers): package 0, the rename, and package 1, the
frame with the four existing grants and National Champion, F3's resting level and drift and the Boldness term from
Favor (`private_actors.md` § Privileges and Liabilities; play-test items 810 to 829). Packages 2 to 5, the six other
new grants and the overmighty line, are still to come.

## F3. Favor's fade

> "Favors decaying over time makes sense, but feels bad. I'm wondering if there is some way we can make the decay
> start only under certain circumstances or something like that. I'm not sure exactly how we would want this to work,
> but it can be frustrating to do things for companies over time in a widely spaced way and have decay make it so
> that you can't use the favors for what you wanted. Another option to make it feel better would be to have a favor
> balance provide some sort of passive bonus to the company or related to the company so that it doesn't feel like
> you wasted your favors if you didn't use them."

**Clarified.** Three of the four fixes offered appeal, and they combine:

- **Fade only above a resting level.** Favor up to the level never fades; only the excess does.
- **A grace period.** No fade for some years after the government last earned or spent Favor with the firm.
- **A passive bonus from the balance,** so unspent Favor is not wasted.

The fourth, fading only while the relationship is strained, was not picked.

**What the script does now.** A firm's Favor (`te_pa_fv`, 0 to 100) fades by `te_pa_favor_fade` (5%) of what it holds
each year at the firm's turn, unconditionally; a Favored firm gains 1 a year while below 20 (`private_actors.md`
§ Favor). In the 1900 run (131 firms), measured before the earn table was raised on 2026-12-01, the fade took 47 points
in a year against 54 earned unasked and 16 from petitions kept. Organizations hold Favor too.

**Directions to weigh.**

- **The resting level:** fixed, or set by the firm's attitude to the government (its stance on the laws in force,
  Grievance, a Favored posture). With the second, the fade becomes a pull toward the relationship's natural level.
  Whether Favor below that level should then drift up toward it is a design call.
- **The grace period:** a span after the last earn or spend, restarted by either. To answer the note's "widely spaced"
  use it has to bridge years, not months.
- **The passive bonus, scaled by the balance (examples):** the firm's Boldness lower (less defiance, fewer secret
  moves); more of its investment in our states; its executive's interest group's approval up; a discount on Favor's
  requests; readier support for the government's laws. Whatever is picked should show on the firm's page, so the
  player can see what the balance is doing.

**Decided (owner, 2026-12-07), for wave 1.**

- **A fixed resting level of 20,** the level the Favored posture builds to. Favor at or below it never fades.
- **Above it, 5% of the excess fades a year,** at the actor's turn as now.
- **A grace period of 10 years** after the government last earned or spent Favor with the actor: no fade while it
  runs. A loss (a refusal, a broken pledge, a hostile action) ends it at once. The Favored posture's yearly point does
  not restart it.
- **Organizations follow the same rule;** they share the code.
- **A save from before the change starts with no grace:** an actor with no record of its last earn or spend fades by
  the new rule at its next turn.
- The resting level set by the actor's attitude, and the passive bonus, wait for wave 2, beside F2's design, since both
  touch Favor.

## F4. A Friendly Law and long-settled law groups

> "I think we might want to make the A Friendly Law goal target law groups that have not changed in a long time less.
> Basically, from their perspective, it would seem less likely that they'd be able to succeed in changing that law. An
> exception might have to be made for laws that just unlocked. So if Freedom of Contract or whatever just became
> available through technology, the change of another law, et cetera then the fact that that law group has not
> changed in a long time should not be held against the newly available law."

**Clarified.** For organizations' Demand the owner is undecided between a weaker discount and none. Provisionally: a
weak discount for organizations at the low militancy stages and none at the higher ones, since a militant
organization is less deterred by entrenched law. To be settled in scoping.

**What the script does now.** A Friendly Law's pressure is the largest of: the worst law in force, ×25 a point; a law
being enacted against the firm, ×35; a law being enacted for it, ×20; the best law it could move to, ×15 (one drawn
among laws close in score at the turn); and its stance on tariffs (`private_actors.md` § Goals). The goal drives
petitions for a law and campaign money (§ Politics at Home). Nothing reads how long a law group has stood unchanged.
P3's stamp of the month each law group last earned Favor (`te_pa_fv_lg_<n>`) is a different thing: it tracks Favor,
not the law.

**What the firm already weighs, and what it misses.** Since pa5 a firm names the law it could move to by its side on
the law times the law's chance to advance if enacted now (vanilla's `enactment_chance_for_law`), and drops a law below
a 5% chance (§ Politics at Home, "Which law a firm names"). That chance answers whether the law would get through if
the government started it, and reads mostly the interest groups' support. It says nothing of whether the government
wants to start it. The owner's case (2026-12-07): a player who could have passed Freedom of Contract at any time for
two centuries and never did. The chance can sit at 30 to 60% all that while, and the firm keeps pressing. A staleness
factor reads what the chance can't: the government had the law within reach and declined it.

**Directions to weigh.**

- **Where the factor applies:** to the terms that seek a change (the worst law in force, the best law to move to), not
  to a law already being enacted, since the government has opened that question itself.
- **Its shape:** 1 for a group changed recently, falling over decades to a floor above 0 (a soft cap, not a ban).
- **The exemption:** a law that became available recently is aged from when it became available, not from the group's
  last change. That needs a record of when each law became available, or an approximation: the later of the group's
  last change and the unlock of the candidate law.
- **Pressure or choice:** lowering each stale candidate's score steers which law the firm presses for, and the goal's
  pressure then follows from the best candidate. That serves the note's reasoning, that the firm judges success
  unlikely.
- **Related, beyond the note:** feasibility could also read the government's stance (the interest groups in
  government opposing the law).

**Decided (owner, 2026-12-07), for wave 2.**

- **The clock is the years a law has been within reach and not enacted,** not the years since its group last changed.
  It starts the first time one of the country's firms names the law as the one to press for, and stops when any law of
  the group comes into force (`on_law_activated`, which fires for enactment and for `activate_law` alike). This
  replaces the exemption above: a law that has just become available starts at 0, so no record of when each law
  became available is needed. Years in which no firm named it, because it had no backing or wasn't available, don't
  count, since the government could not have passed it then. Only laws firms name are stamped.
- **Organizations' Demand:** the provisional rule above (a weak discount at the low militancy stages, none at the
  higher ones).

**Open.** Whether a law that falls out of every firm's pick for some years keeps its clock or starts again.

## F5. Private actors on the map

> "I think we need to work on visualization or map modes related to private actors. We have one showing holdings,
> but in practice I have not found it very useful. One simple improvement might be to have shading based on the
> strength of the holding. I think we need brainstorming here for how we can visualize on the map these entities."

**What exists.** One map, Concessions (map 92), in the Map Room only (Private Actors has no journal entry to draw it,
`journal_map_modes.md` row 92): the viewer's firms' concessions abroad in blue, foreign firms' in the viewer's states
in vermilion, other countries' in a muted violet, and the viewer's own states with a seat, laboratory, company town,
foundation or organization's local in sage (`journal_map_modes.md` § The Systems' Maps). Each state takes one flat
color, so the map shows where something is, but not how much of it or whose.

**Clarified.** The owner asks for a brainstorm; strength shading is one simple improvement.

**Ideas for the brainstorm** (none chosen):

1. **Strength shading** on the present map: each class's color graded by the strongest, or the summed, holding
   strength in the state.
2. **One firm's footprint:** pick a firm from its page and see its seat, holdings and concessions, and where its
   building types stand, graded by strength.
3. **Who leads each state:** the firm with the most holdings or property there, one color a firm (the top few firms
   and "other").
4. **Foreign reach:** foreign firms' share of a state's holdings or ownership, as a gradient.
5. **Concentration:** one firm's share of a state's industry, or where firms of high Market Power hold.
6. **Organizations:** the strongest organization's locals in each state by stage, in the ladder's colors (Moderate
   white to Armed red), or by militancy.
7. **Labor:** harsh company towns, strikes, the Union's locals.
8. **Friction:** concessions' Trouble and rivals' pressure.

**Constraints to check.** How many colors or gradients a journal entry map can show; what the Map Room's options
already offer (the area drawn, outliers left out); and secrecy per viewer (a secret holding is never shown).

**Open.** Which questions a player should be able to answer from the map; whether F7's organizations get a map of
their own.

**Decided (owner, 2026-12-07).** Idea 1 goes in wave 1 if it is easy: the three concession colors (ours, foreign,
other) graded by the strongest concession in the state, on a fixed 0 to 100 scale. The home color stays flat, since its
holdings' strengths are not kept on the state. The brainstorm waits for wave 2.

**Built** (wave 1, PR 3, 2026-12-07): the three concession colors fade from a pale end of their hue at strength 5 to
full at 100, by the strongest concession of the class in the state (`journal_map_modes.md`, row 92); play-test items
787 to 789.

**Built, idea 2** (the owner asked for it, 2026-12-07): Firm Holdings, map 93. The map button on a firm's page in the
Private Actors window opens the Map Room on that firm: its headquarters and seat, concessions, laboratories, company
towns, foundations and regional headquarters, a color a kind, the four with a strength faded by it, a second kind
striped (`journal_map_modes.md`, row 93 and "One firm's holdings"). Its building types are left out: script can't tell
which company owns a building. Play-test items 806 to 809 and the map play-test's check 39.

## F6. The laboratory's research bonus

> "I think we adequately explain most types of firm holdings. The one exception, I think, is the laboratory. With all
> the other holding types, such as foundations or concessions, you see their effect pretty directly. For example you
> see that a foundation is increasing education access or decreasing mortality. Or you see that a concession is
> generating revenue and construction efficiency (and the tooltip indicates that it attracts investment). With
> laboratories, the throughput bonus is relatively easy to understand. But the research bonus is not really. It's not
> obvious to new players that firms contribute to research at all. In vanilla they don't. So to a new player, it
> seems very strange to see a bonus to the firm's contribution to research when they don't see any indication of
> what that research that the firm is contributing to is. I feel like I might be forgetting or misunderstanding
> something here which just serves to emphasize the point that this would be particularly confusing to players of
> the mod who were not involved in the creation of this system."

**What the script does now.** The note's reading is right, and the bonus is more obscure than it appears:

- **A firm funds research only in a year its goal is A Technical Lead** (goal 7; the branch in `te_pa_act`,
  `te_pa_trust_effects.txt:92`). That year it grants 5% of the technology's era cost (`research_share`) to the
  technology its country is researching, if that is on the firm's list (always first for a Favored firm, or under
  State Intellectual Property), and otherwise to the earliest on its list. The progress goes to the country, and
  ledger line 80 names the technology (`private_actors.md` § Technology).
- **The laboratory multiplies that grant,** up to double at strength 100. Its card's hover says "The firm's research
  counts X% more" (`te_pa_chip_lab_tt`). In a year the firm pursues any other goal it funds no research, so the bonus
  multiplies nothing, and the hover doesn't say so.
- **The throughput modifier applies every quarter,** whatever the goal, which is why that half reads clearly.
- **A firm's research shows only as ledger line 80,** in the firm's recent lines and the tab's ledger. No concept
  explains that firms fund research. A Technical Lead's concept says that a firm "pays for its research" and that a
  laboratory "makes its research count for more", but not what that research is: progress on one of the country's
  technologies. In vanilla, companies research nothing, so a new player has no reason to guess it (the owner,
  2026-12-07). The player guide's § Technology (`03-economy.md`) explains it; nothing in game does.

**Directions to weigh.**

- **A concept for firm research,** or a paragraph in A Technical Lead's concept: firms fund the country's research in
  the years they pursue A Technical Lead, how much, and on which technology. Linked from the laboratory's card and the
  goal.
- **The laboratory card** states the condition ("while it seeks A Technical Lead") and what the firm last funded: the
  technology, the progress, the year.
- **A country total:** research funded by firms this year, where the player looks at research.
- **A rules question:** should a laboratory fund a smaller sum every year, whatever the goal, so its bonus is steady
  and visible? That changes balance and needs the design's view.

**Decided (owner, 2026-12-07), for wave 1.**

- **A laboratory always does some research.** "Is the laboratory just sitting around doing nothing when the company is
  not focused on research? The company still has to pay the upkeep on the laboratory." A firm with a laboratory funds
  a quarter of the full grant each year whatever its goal; under A Technical Lead it funds the full grant, as now. The
  laboratory's lift applies to both. Theft stays with A Technical Lead.
- **The quarter grant is paid from the laboratory's upkeep,** with the firm's Funds making up any shortfall.
- **A new concept, Firm Research,** linked from the laboratory's card and from A Technical Lead's concept.
- **What the firm last funded** (the technology, the progress, the year) on the laboratory's card and the firm's page.
- **A country total** on the Private Actors page: the research the country's firms funded this year, in research
  points. Not in vanilla's research panel.

**Built** (wave 1, PR 2, 2026-12-07): as decided. The total is over the last twelve months rather than the calendar
year (a firm funds one grant a turn, so it sums the firms' last grants, with no tally to reset). `private_actors.md`
§ Technology, "The laboratory's quarter grant"; play-test items 780 to 786.

## F7. What draws people to extreme movements and their organizations

> "Extreme movement attraction
>
> - Partly based on radicalism of members and country generally.
> - Org militancy should also have a term for radicals vs loyalists (should probably be strong really).
>   - My current East Roman Supremacist Movement is ~95% loyalists but the corresponding org is Armed. I don't think
>     this is inconsistent, but there needs to be a strong explanation for that divergence.
> - Nationalist, cultural majority, fascist org draw
>   - Big one should be rate of immigration relative to expectations/history and absolute rate of immigration per
>     capita. Currently, there is rarely a significant downside to immigration unless you have significant
>     unemployment. However, even then, unemployment usually self limits immigration. In real life, I think the
>     downside of immigration from a geopolitical standpoint is primarily in terms of internal stability and backlash
>     against immigration. I don't think the game captures that right now. It's easy to double your population with
>     very culturally distinct immigrants in a relatively short period of time and have little to no cultural
>     friction. That seems wrong. I think there are some events that try and model this in both vanilla and the mod,
>     but I think a more systemic approach using the private actor system would be better. I think a critical aspect
>     of this should be the distinctiveness of the immigrants. In the United States for example, immigrants from
>     England would probably cause relatively little cultural friction unless they arrived in vast numbers. Other
>     Europeans would cause more friction (think of the Irish or Italian immigration of the nineteenth century or
>     early twentieth century). Immigrants from East Asia or Africa would likely cause a lot of cultural friction. We
>     might want this to be dependent on technology, era, laws, or other factors. For example, I think nonwhite
>     immigrants would cause more nativist unrest in the 19th century than the 21st century.
>   - Another big one should be SoL of primary cultures relative to expectations. If things are way better than they
>     were a generation ago I think people will forgive a lot more potential cultural friction than if times are
>     hard. However even in good times the cultural friction aspect should still be relevant."

**Clarified.**

- **Two measures, both driven by all three draws** (radicalism, immigration, standard of living), with different
  weights. The owner: "The movement attraction measures the number of people that are sympathetic with the movement's
  goals. The organization, however, is composed of those people who are motivated enough to actively work and risk
  things for the cause."
  - **The movement's support** (vanilla's movement attraction): how many sympathize.
  - **The organization:** its militancy, stage and holdings.
- **Immigration reads both the flow and the stock.** The flow is the arrival rate against the country's own history
  and per capita. The stock is the newcomers not yet accepted, a term that fades as they integrate.
- **Distinctness is a cultural distance of our own,** from heritage, language, religion and traditions, scaled by era
  or technology. Backlash happens under multicultural laws too. Laws may influence it, but as a secondary effect in
  most circumstances; the owner doesn't want to rule that out.
- **The movement types named:** nationalist, cultural majority and fascist. "Nationalist" means the cultural-majority
  movements primarily (owner, 2026-12-07), not vanilla's national unification movements.
- **The most important of the seven notes, and not the largest** (owner, 2026-12-07). The support half has a ready
  lever: vanilla registers a state modifier per movement type for pops' attraction to it
  (`state_pop_support_movement_cultural_majority_add`, `_fascist_add` and their `_mult`s; the mod already registers
  and reads some of the family, `movement_modifier_types.txt`). Only F7.3's friction needs real design.

### F7.1 Radicalism

**The note.** Extreme movements' support and their organizations' militancy grow with radicalism, both among the
movement's own supporters and in the country at large.

**What the script does now.** An organization's militancy is the sum of eighteen terms (`ORG_MIL_TERMS` in
`private_actors_config.py`): the base, temper, the voice's ideology, Grievance, lockout, activism, a law being
enacted, repression, outrage, hardship, a share of government, no demand, recognition, a deal, Favor, posture, a
defeat and a conviction (`private_actors.md` § Organizations). The nearest to radicalism is activism
(`te_pa_org_activism_value`, vanilla's `political_movement_radicalism`), which vanilla raises with the radical share
of the movement's supporters and lowers with loyalists, among other sources such as laws
(`docs/vanilla/vanilla_economy_reference.md`, `vanilla_politics_reference.md`). Nothing reads the country's radicals
at large. These movements' support is vanilla's.

### F7.2 Militancy against a loyal following: the Byzantine case

**The note.** The East Roman Supremacist movement's supporters were about 95% loyalists while its organization was
Armed. The owner doesn't call that inconsistent, but it needs a strong explanation, and militancy should have a
strong term for radicals against loyalists.

**What the script does now.** This is most likely the cultural-majority movement. Since slice B2 it is hosted as a
Vanguard in the paramilitary flavor (`ORG_VANGUARD_B2`, `ORG_ARCHETYPE` in `private_actors_config.py`). Its base
militancy is 27, second only to the fascists' 30, before any other term counts, and its armed wing opens from
Militant. The row's hover lists the terms but doesn't say why they outweigh a loyal base.

**The organization's terms in this game** (the owner's screenshot of its militancy hover, 2026-12-07):

| Term | Points |
|---|---|
| Its kind | +27.0 |
| Its voice's temperament | +15.0 |
| Its voice's ideology | +3.0 |
| Grievance | +10.8 |
| Shut out of power, for 21 years | +11.6 |
| Activism | 0.0 |
| Repression | +15.0 |
| Its leaders convicted | −12.5 |
| Every other term | 0.0 |
| **Militancy** | **70** |

- **It sits exactly on Armed's line.** The paramilitary flavor's lines are 25 (Militant), 50 (Underground) and 70
  (Armed) (`ORG_LINES`). It steps down only after two quarterly readings below 60, once it has held the stage a year.
- **42 of the 70 come from who it is** (its kind and its voice), **37.4 from how the government has treated it**
  (Grievance, 21 years shut out, repression), less 12.5 for its convicted leaders.
- **The contented following has no term.** Activism counts vanilla's movement radicalism only above 25% (20 × (activism
  − 0.25), floored at 0, `te_pa_ml_activism_value`), and "Shut out of power" scales slightly with activism (25 ×
  activism × the size factor, + 5, × 1.5 when marginalized, `te_pa_org_values.txt`). A loyal following can at most
  bring those to their floors; nothing it does takes militancy below them.

**The owner's reading** (2026-12-07): "I think it makes sense that there is some militancy in the organization ... It
just seems rather extreme when their members or at least the population sympathetic to them is generally extremely
happy with the government. But I have been excluding them and restraining them for a while. So it does make sense
they're not happy." The government's treatment counts and should; what is missing is the counterweight of a content
following.

**Directions to weigh.**

- **A signed term on the supporters' radical share against their loyalist share,** strong (the owner's word): radicals
  add, loyalists subtract. A 95% loyal following should pull an organization like this one well below Armed, while
  exclusion and repression still keep it above Moderate.
- **Or, besides that, the following limits the organization's reach:** a small hard core can stay militant while its
  sympathizers are content, but finds few recruits. A loyal following could lower the ceilings of its cells and armed
  wing, so it may be Armed and weak.
- **An explanation:** the organization's page names the leading terms in a sentence, such as "Armed despite a loyal
  following: its leaders' temperament and years shut out of government drive it." This follows the 2026-12-03 notes'
  U3, which gave the holdings' ceilings a breakdown.

**What the engine shows.** Vanilla's Movement Activism hover lists the movement's radical and loyalist supporters,
with their number, their share and their pull on activism's target (the owner's screenshot of the Civil Rights
Movement, 2026-12-07: "+0.00% from 8.03K (0.0%) Radical supporters", "−20.23% from 150M (80.9%) Loyalist
supporters"). So the engine keeps those shares, and the loyalist pull there is exactly −25% × the loyalist share
(80.9% × 25% = 20.2%).

**Decided (owner, 2026-12-07), for wave 1.**

- **A signed term,** −35 × (loyalist share − radical share), on **every** organization's militancy, not only the three
  extreme kinds' ("an argument could be made for different scaling, but I think the logic makes sense for all"). The
  Byzantine organization, 70 with a following about 95% loyal, would read about 37: Militant, below Underground and
  Armed and still above Moderate.
- **The country's loyalist and radical shares stand in** for the following's own until script can read those.
- **The organization's page names its leading terms in a sentence,** as above.

**Open.** Whether script can read a movement's supporters' radical and loyalist shares: the hover shows them, but
no trigger or script value known to the repository reads them (`loyalist_fraction` and `radical_fraction` compare a
country's or a state's pops, filtered by culture or pop type, and a movement's scope reaches its supporting
characters, not its pops). Backing the shares out of `political_movement_radicalism`, which they feed, works only where
activism isn't held at 0; where it is, the owner notes that reasonable inferences can usually be made, since activism
would be 0 whatever the shares.

**Built** (wave 1, PR 4, 2026-12-07): the term, `te_pa_ml_loyalty_value`, read straight from the country's shares
(vanilla reads both as values in a country, so no ladder), and the page's sentence from Militant up, its kind left out
(`private_actors.md` § Organizations); play-test items 790 to 793.

### F7.3 Immigration and cultural friction

**The owner's model.**

- **What it draws:** support for the nationalist, cultural-majority and fascist movements, and their organizations.
- **The flow:** the arrival rate against what the country is used to (an adaptive baseline, as SoL Expectations keeps
  for the standard of living) and per capita.
- **The stock:** newcomers not yet accepted, fading as they integrate.
- **Distinctness:** cultural distance from the primary cultures. English immigrants to the United States cause little
  friction unless they come in vast numbers, other Europeans more (the Irish and Italians of the 19th and early 20th
  centuries), East Asian or African immigrants much more. The distance is scaled by era or technology, so that race
  weighs more in the 19th century than in the 21st; laws act as a secondary factor.
- **Why:** today immigration's only real downside is unemployment, which limits itself. The owner sees its
  geopolitical cost as internal stability and backlash, which the game doesn't model; a country can double its
  population with very distinct immigrants in a short time and feel little friction.

**What the script does now.**

- **One mod event,** `social_tensions_events.12` (a nativist movement grows), needs pops below half acceptance in an
  incorporated state and either an exclusionary law or Rural Folk with at least 10% clout. It has a long cooldown and
  three answers (appease, counter, a dialogue). Nothing in it reads how many people arrived, or how recently. Vanilla
  has events of its own. The owner wants a systemic model rather than more events, carried by the private actor system.
- **Related systems a distance measure could reuse:** Assimilation Cultures (heritage as a limit on assimilation, the
  hybrid cultures, the bridges between nine pairs of neighboring heritage groups), Culture Merges (related cultures
  grouped), and Migration Crowding (`pops_and_migration.md`).

**Directions to weigh.**

- **A yearly national friction value:** for each culture arriving or not yet accepted, (flow + stock) × distance × era
  factor × law factor, set against the country's adapted baseline. It feeds the three movement types' support and a
  new militancy term in their organizations, with separate weights.
- **The identity bar** (`private_actors.md` § Organizations, `pa_identity_audit.py`): organizations' script may not
  select by a named culture or religion. Computing friction in a country-level pass outside the organizations' roots,
  and handing them a number, keeps within the bar. The design should confirm that with the audit's rules. Friction
  models a backlash; it is not an action aimed at a kind of people.

**Open.**

- The components of distance and their weights. Whether religion counts; the Irish case suggests it does.
- How the era factor is set: technology, date or something else.
- How script reads arrivals by culture: from the Demographics census, if it books migrants by culture, or from a yearly
  comparison of each culture's population net of births and deaths.
- What the government can do about it: the nativist event's answers, the organizations' state actions, F2's
  privileges and liabilities, integration policies.
- How this sits beside vanilla's immigration content and the mod's nativist event.

### F7.4 The primary cultures' standard of living

**The note.** When the primary cultures live much better than a generation ago, they forgive much cultural friction;
when times are hard, friction weighs more. Even in good times it still counts.

**What the script does now.** SoL Expectations keeps one adaptive expectation for the whole country, with a ten-year
half-life (`sol_expectations.md`), and the Petty Bourgeoisie and Trade Unions already read it for their attraction. It
is national, not by culture.

**Directions to weigh.**

- **A multiplier on friction** with a floor above 0, so good times damp it but never cancel it, plus its own term on
  the extreme movements' support.
- **Read for the primary cultures,** which needs their standard of living apart from the country's. The country's gap
  would do as a first approximation.
- **"A generation ago"** suggests a longer horizon than the ten-year half-life, perhaps a separate baseline of about
  25 years.

### F7: open for the design

The design spec for F7.1, F7.3 and F7.4 is wave 1's last package; the build waits for wave 2.

- The weights between support and the organization for each of the three draws.
- Whether other movement types beyond the three named should read friction.
- The engine facts F7.2, F7.3 and F7.4 name: the supporters' radical share, arrivals by culture, standard of living
  by culture.

**Spec written** (wave 1, PR 5, 2026-12-07): `2026-12-07-pa-extremism-draws-design.md`.

- **Arrivals by culture:** the engine counts none. The spec reads each state's distance-weighted people year on year,
  less natural change, which needs neither the census's booking nor a variable per culture.
- **Standard of living:** the primary cultures' own figure (`average_sol_for_primary_cultures`) stands in for one by
  culture.
- **The rest:** the weights, distance, the era factor, the levers and the overlaps are in its § 10's seventeen decisions
  for the owner.

**Built** (wave 2, 2026-12-07, after the owner's review of #2447): all four of the spec's packages in one PR, as
Cultural Friction (`docs/systems/mod_systems/cultural_friction.md`), behind its own rule, on by default. The owner took
every call of the spec's § 10 but two: Cultural Plurality lowers the heritage part a further 0.25 at every tier,
through a new script-only modifier type so other content can reuse it; and the standard-of-living baseline keeps SoL
Expectations' ten-year half-life, not a generation's 25 years. Play-test items 794 to 805.

The build is wave 2.
