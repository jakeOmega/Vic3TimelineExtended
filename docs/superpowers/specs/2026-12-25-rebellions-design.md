# Rebellions: design, second version (a rebellion is a stage of a political movement)

Status: design reviewed three times by reviewers that had not seen the reasoning (section 14); built and switched off. It replaced a first version with its own record, cause, grievance score, talks, foreign pacts and war. Jake, 2026-12-25: "I worry that this is parallel to the existing political movements and associated civil wars/successions, and private actors. Should we potentially tie it to a movement, with these being options for a high militancy movement that is not militant enough for a civil war, say?"

## 1. The idea

A movement that is angry enough to fight and not strong enough for a civil war **takes to the hills**. The movement stays what it is. What is added is one figure, the **Ground Held** (0 to 100), and what a government with an army can do about it. Nothing else is new.

| Question | Who answers it already | What this system does |
|---|---|---|
| Who are the rebels, what do they want, how angry, how many | the political movement: type, most desired law, activism, support | reads it, keeps none of its own |
| Who organizes and arms them | Private Actors' organization: stage, armed wing, money from abroad, Offer Terms, Ban, Prosecute, police Sweep | reads the stage and the armed wing; its terms end a rebellion |
| Bombs and assassinations in towns | Private Actors' verbs, Political Violence | nothing |
| When it becomes a war | vanilla's revolution and secession (activism 0.75 organizes, 1.0 starts) | pushes activism, hands over what the rebels held |
| A colony leaving | vanilla's secession, then the mod's Wars of Independence | nothing of its own |
| Ground held in part of a country for years, and an army's campaign against it | a little: Private Actors' Parallel Administration (two years of lost tax in one state), and vanilla's obstinance (lost tax where a people's movement is strong) | **this**. Parallel Administration is folded in: closed while its organization's movement has a rebellion, and one that stands ends when the rebellion begins, with the cleanup a Sweep uses (taken out of `te_pa_osa_sweep` into a helper). No tax penalty of its own |

## 2. When a movement takes to the hills

Read twice a year for each country. A movement qualifies when all hold:

- **Its kind fights.** The peoples' and faiths' movements (minority, majority, national, slave revolt, Cossack), the land reformers, the revolutionary left, radicals, and the radical and dynastic right. Never the peace, civil rights, women's, environmental, technocratic and like movements.
- **It is militant.** With Private Actors on and an organization on the movement: the organization is Armed, its armed wing has at least 5 strength (10 until a test game showed 11 of 16 Armed organizations below it), and activism is 0.5 or more. An organization that keeps its people in lawful politics keeps them out of the hills. Without one: activism 0.65 or more at two readings running.
- **No civil war of its own has begun,** and no rebellion of its kind ended here in the last five years (kept on the seat's state and on the country by kind, so a movement that disbands and forms again doesn't lose it).
- **It has somewhere to fight:** a seat outside the capital, unless the country has no other state (since the third test game). For a movement with a people, a homeland state where they are at least 20%, the most obstinate first; with a faith, a state where it is at least 20%, the same. For every other kind (the national causes carry no people script can read), the rural state with most turmoil.

The chance at each reading is 10% to 40% by activism and the seat's ground (mountain, jungle, marsh, from the terrain file). At most two in a country, one a movement; scripts may add more.

**A rising with no movement behind it does not exist here.** Turmoil, crime and radicals already say so.

## 3. Ground Held

Starts at 25 and moves each month toward its heading, up at most 2.5 and down at most 1.5:

heading = activism × 20 + the armed wing × 0.75 (without an organization, at most 25: for a movement with a people or a faith, their share of the seat × 30; for the others, support × 150) + the seat's ground (0 to 15) + from abroad (0 to 15) + arms left by a war (0 or 8) − the answer − 3 a year after its third year

The armed wing is the largest term, so the police's Sweep, a prosecution and the organization's money all move the rebellion through it. The last term is the rebels tiring: no rebellion lasts forever.

What it does:

- **In its states** (the seat, and from 40 up to three neighbors): construction, throughput of farms, plantations and mines and migration pull fall, by up to 40% at 100. No tax penalty.
- **On its movement:** activism up to +0.15 at 100. Success recruits, and this is the road to a civil war.
- **In a colony:** the Colonial Empire's stability loses up to 1 a month, in place of the smaller loss an Armed independence organization already causes, not on top of it.

## 4. The answers

One a rebellion, changed at any time. Each lowers the heading and moves the movement's activism target, so the bill for force is paid in vanilla's own figure.

| Answer | Off the heading | Activism | Costs a year |
|---|---|---|---|
| Hold the Towns (default) | 10 | 0 | nothing |
| Columns | 10 + 45 × Army's Reach, at once | +0.06 at once, +0.18 after two years | 2% of GDP × its states' share of our people |
| Guarded Villages | 10, and from the tenth month 60 × Reach more and half of what comes from abroad | +0.03 at once, +0.10 after two years | 4% × share; farms there −20% |
| Relief | 10 | −0.05 at once, −0.25 after two years; the organization's Grievance −1 a year | 3% × share, 50 authority |

The share is counted as 5% at least, so a rebellion in a small state is not almost free. **Columns** are for a rebellion one campaign can finish. **Villages** are for one that will last. **Relief** is for a movement that can still be calmed. **Hold the Towns** is for waiting it out.

A term already earned fades over two years after the answer changes. It never resets, so a burst of force is not free.

**Army's Reach** (0.3 to 1): half the army against 20 soldiers for every 1,000 people in all rebelling states together, half while at war elsewhere. A rebellion that spreads therefore lowers it. Hard ground counts only in the heading. No army is moved.

**One sum on the movement.** The answer's term and Ground Held's are added up into one modifier, and Private Actors' Mobilization, which steers an organization's movement into a band, leaves that sum out of what it reads (one subtraction in `te_pa_org_mob_base_value`, of the step actually placed). Otherwise it would refill what Relief takes away and hide what force adds.

**A hidden organization with a rebellion can be found.** Its armed wing counts as Located while the rebellion runs, so a Sweep or a prosecution is open to a country that has the means. Before Identification Documents there is no Sweep, and the army is all there is.

**What the figures give** (a monthly model of sections 3 to 5 and 8, kept as a test; the wing regrows 10 a year, a rebellion past 40 spreads and cuts Reach to 60%). Years to the end, at Army's Reach 0.6; "held" is Ground Held after 12 years:

| Activism, wing, ground, abroad | Hold | Relief | Columns | Villages | Columns, with Sweeps | Villages, with Sweeps |
|---|---|---|---|---|---|---|
| 0.60, 15, 5, 0 | 6 | calm in 2 | 1 | 2 | 1 | 1 |
| 0.60, 30, 10, 0 | 12 | calm in 2 | 4 | 2 | 1 | 2 |
| 0.60, 45, 15, 15 | 40 held | 35 held | 27 held | 9 | 5 | 3 |
| 0.75, 15, 5, 0 | 7 | 5 | 1 | 2 | 1 | 1 |
| 0.75, 30, 10, 0 | 11 held | 11 | 5 | 3 | 1 | 2 |
| 0.75, 45, 15, 15 | 43 held | 38 held | civil war in 2 | 10 | 5 | 3 |
| 0.85, 15, 5, 0 | 8 | 6 | 1 | 2 | 1 | 1 |
| 0.85, 30, 10, 0 | 13 held | 12 | civil war in 1 | 3 | 1 | 2 |
| 0.85, 45, 15, 15 | 45 held | 40 held | civil war within 1 | civil war in 2 | civil war within 1 | 3 |

So no answer is best everywhere. The 0.60 rows mean a movement with a weak organization or none: a strong Armed one keeps activism above that, and there Relief works through its Grievance and a step-down, which the model leaves out. At Reach 1 Columns finish most cases in a year, and Reach 0.3 rarely finishes a large one by force.

## 5. How one ends

| End | How |
|---|---|
| Beaten | Ground Held at 10 or less for three months, after at least a year. Its organization is defeated in its own right (`te_pa_org_rebellion_lost`): Underground, no armed wing and none for five years, half its network. No Grievance and no free Ban, unlike the defeat after a civil war |
| Politics | activism under 0.4 for six months, or an organization that was Armed in this rebellion steps down (its terms, an amnesty, its law) |
| Civil war | its movement's revolution or secession breaks out. The rebellion closes and Ground Held goes to the uprising as morale and defense, up to +30%, until the war ends. Done in the hook that starts the war, before the monthly step can take the seat for lost |
| A colony declares independence | the same, through the mod's own war of independence |
| The land goes | the seat changes owner: it moves to the largest of its other states here at 25, or closes |
| The movement is gone | disbanded, or lost with a revolution's loser: it closes |

The record is on the seat's state with the movement stored beside it, and the monthly step closes any whose movement no longer resolves. The movement is matched itself, never by type.

## 6. From abroad

No new diplomatic action. A backer is a country that already runs vanilla's Support Separatism on this people, or a covert operation that funds this organization (shown as "an unknown source" until found out). Both already raise activism or the wing, so here they add only shelter and arms: 5 a backer, 10 with a land border, at most 15 in all. While a payer is secret, the panel says only that there is help from abroad, with no figure for it, so it gives away nothing about who.

## 7. Patience at home

No meter. Columns and Villages add to Political Violence's Resentment, as Private Actors' Sweeps do. Force also puts **A Long Campaign** on the country, with or without Political Violence: legitimacy −3 from the start and −2 for each year of it, at most −12, half again if the seat is overseas, and the Peace movement draws up to 50% more people once the country has one. It fades over two years after the last campaign ends.

## 8. The AI

Decides once and keeps an answer at least three years, from the third month on. It judges by the movement's activism less what the rebellion itself adds or takes, so its own answer never talks it out of itself. In order: Columns if they would bring the heading to 5 or less; Relief if activism is 0.65 or less (0.72 with an organization, whose Mobilization holds activism up); Villages if it can pay and activism + 0.10 + 0.0015 × the heading under Villages stays below 0.97; else Hold the Towns. In the model it leaves Hold the Towns once and rarely changes again. A quarter of its reserves is the floor. Private Actors' AI goes on with its Sweeps, prosecutions and terms, which now also move the rebellion, but it runs no Sweep while its answer is Relief.

How many organizations are Armed around the world has never been counted. The first test game logs it, and the chance in section 2 is set from that before the switch goes on.

## 9. The panel

One journal entry, "Rebellions", present while there is one: a row each with the movement's name (opens the movement, or its organization's page), the seat, Ground Held with its heading and terms in the hover, activism against the civil war line, and the four answers. No talks here: terms are the organization's.

## 10. What does not fit, plainly

- Script cannot read a movement's support by state. A people's or faith's movement has its share of the people and vanilla's obstinance; for the others the seat is a proxy (turmoil and countryside), and a revolution may pick other states than those the rebels held. Jake, 2026-12-25: that is fine, since "rebellions sometimes act outside the regions that most support them", and the guesses can be refined if a game shows something odd.
- Script cannot start a civil war where none is organizing, or set activism; it pushes the target. So a rebellion at 100 that never reaches activism 1.0 stays a rebellion.
- A revolution's winner loses the country's movements. The record closes, and the movement may qualify again.

## 11. Off by default

`te_reb_on = { always = no }` until Jake turns it on. Works from 1836; conditions, never dates or a list of places.

## 12. What goes from the first version

The Grievance score, the three causes, Strength, Bitterness, Offer Talks, War Weariness, Seal the Border, Back the Rebels, Help the Government, the rebels' own war (a play, two war goals, a made-up country), the rebels taking the government, and most of the events. More than half the script.

## 13. The 1946 scripts

Left in place. Each could move over by calling `te_reb_start` on a movement: Greece the communists, Malaya and Kenya a people's movement in the British Empire, Algeria likewise. Kashmir is two states' war and stays its own.

## 14. What the reviews changed

| Raised | Done |
|---|---|
| Private Actors steers a movement's activism and would have cancelled what force and Relief do to it | it leaves the rebellion's sum out of what it reads |
| A rebellion could begin and end in the same month, and begin again at once | separate lines for both, and five years between two of a kind |
| Parallel Administration and obstinance already take taxes where rebels rule | no tax penalty here; Parallel Administration ends and stays closed |
| Most rebellions could not be beaten, force cost a strong army nothing, the AI flipped | figures reworked in a model, a cost that never resets, an AI that ignores its own effect |
| The organization's armed wing hardly counted | it is the largest term |
| War Weariness repeated Political Violence's Resentment | the meter is gone, one modifier stays |
| The defeat borrowed from civil wars let rebels re-arm in half a year | a defeat of its own |
| A small colonial people could never hold ground | their share of the seat counts, not their share of the country |

**Not taken.** Two reviewers' cuts: Relief stays, since without it the only way to calm a movement is a law. Patience at home stays as one modifier, since a far-off campaign wearing out its government was one of the finds this system came from. One rebellion a country for the AI and two for a player: both get two, since the rules should be the same.

## 15. The player guide's text

Kept here until the switch goes on. A subsection in the chapter on politics, after political movements, with a figure row in `17-reference.md` for the four answers:

> **Rebellions.** A political movement that is angry enough to fight, but not strong enough for a civil war, can start a rebellion in the countryside where its people live. It needs 65% Activism, or 50% and an organization that has reached the Armed stage. An organization that has not keeps its movement from rebelling. The *Rebellion* journal entry shows the Ground Held by each rebellion, from 0 to 100, and where it is heading.
>
> You choose one of four answers. **Hold the Towns** costs nothing and waits for the rebels to tire, which starts after the third year. **Columns** take back ground at once and suit a small rebellion or a large army. **Guarded Villages** take ten months to build, cost the most and beat a rebellion that Columns cannot. **Relief** lowers the movement's Activism and ends a rebellion whose movement can still be calmed. Columns and Guarded Villages raise Activism, and at 100% the movement starts a civil war with the ground its rebels hold.
>
> The fighters come from the movement's organization, so a Sweep, a prosecution or terms for the organization weaken the rebellion too. Force also costs Legitimacy for as long as it goes on, more so overseas.
