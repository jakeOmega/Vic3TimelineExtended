# The Frontier AI Race: risk, safety and superintelligence

Drafted 2026-12-24, for the owner's request "AI Existential risk, AI safety".
It is the system § 3.5 of `2026-10-31-era-13-technology-tree-design.md`
reserved. The owner was asleep and asked for the choices to be made and
recorded: they are § 9. "AI" here is artificial intelligence as a subject in
the game; "computer country" means a country the computer plays.

## 1. What the player decides

Every country with AI Agents (era 11) has two numbers from 0 to 100:

- **Capability**: how much its best system can do.
- **Control**: how well its people understand and can stop that system.

**The control gap** is capability less control, never below 0. The gap is the
risk. A wide gap brings incidents, and at high capability it can bring a loss of
control. Capability pays while it rises, and being behind a rival costs at
home. So the choice each year is how much of the country's effort goes to
speed and how much to control, while rivals make the same choice.

Nothing reads a date. Technology, industry, laws and postures are the inputs.

## 2. The month

One country pulse, for a country that has `ai_agents` while the switch is on and
that isn't a running revolution (a rebel's fresh zeros would beat the nation's
values if it won). The world's figures (most software levels, best capability,
best control, best capability among major powers and greater) come from a global
monthly pulse, since country pulses fall on different days.
All figures are first proposals and live in named script values.

**Compute factor** `K`: 0.3 + 0.7 × (our Software Industry levels ÷ the most any
country has). A country with none still takes part, slowly.

**Posture**, one of four, held until changed. It takes effect at the next pulse
and has no cost to switch, since both numbers keep what they have gained.

| Posture | Capability effort | Control effort |
|---|---|---|
| Race | 1.0 | 0.25 |
| Balanced (default) | 0.75 | 0.5 |
| Safety First | 0.55 | 1.0 |
| Pause | 0 | 1.0 |

**Law** (Frontier AI Control, unchanged except for a line of tooltip):

| Law | Capability | Control |
|---|---|---|
| Private Labs | 1.2 | 0.75 |
| National Licensing | 1.0 | 1.1 |
| State Monopoly | 1.1 | 0.9 |
| International Oversight | 0.85 | 1.4 |
| Open Weights | 1.05 | 1.2, incidents 50% more often |

**Capability** rises by 0.6 × K × effort × law × catch-up × accord.
- Catch-up is 1 + (the world's highest capability − ours) ÷ 100, so a follower
  gains and a leader never does. Open Weights in the leading country doubles
  the added part.
- Ceiling: 40 before Artificial General Intelligence, 100 after. A rise stops
  at the ceiling; nothing is lost.

**Control** rises by 0.6 × K × effort × law × catch-up × accord × learning.
- Learning is 0.5 + capability ÷ 100: a stronger system teaches more about its
  control. This is what makes racing a gamble that can pay, and not a waste.
- Catch-up is 1 + (the best control in the world − ours) ÷ 100: safety
  research is published.
- Control can't pass capability + 5. Nobody can learn to control a system that
  hasn't been built, so aligning first and racing afterwards isn't possible. The
  ceiling only stops a rise: it never takes away control already gained, and a
  grant from an event stops at it too.

Expected pace for the country with the most compute, under National Licensing, in
years from AI Agents, with Pause from 100 until activation is safe enough
(§ 5), and no incidents counted:

| Posture | Capability 100 | Gap then | Even chance | 90% chance | Chance of losing control on the way |
|---|---|---|---|---|---|
| Race | 13.9 | 72 | 17.5 | 18.8 | 35% |
| Balanced | 18.6 | 26 | 18.6 | 19.7 | 0 |
| Safety First | 25.3 | 0 | 25.3 | 25.3 | 0 |

So racing buys about a year at the finish and years of leading on the way, for a
one in three chance of disaster. The law moves this a good deal: Balanced ends
with a gap of 58 under Private Labs, 45 under State Monopoly, 23 under Open
Weights and 0 under International Oversight. `test_te_fai.py` holds a Python
twin of the month and checks these figures and their order.

## 3. What capability and the gap do at home

Four scaled modifiers, declared on the journal entry:

- **Frontier Systems**, at capability ÷ 100: production research speed +10%,
  military research speed +10%, prestige +5%.
- **Falling Behind**, at (the best capability among major powers and greater,
  other than us − ours − 10) ÷ 40, from 0 to 1, for major powers and greater:
  Armed Forces and Industrialists approval −3. This is the pressure to race.
- **Public Alarm**, at alarm ÷ 100: Trade Unions and Intelligentsia approval
  −3, radicals from political movements +10%. A gap over 10
  adds (gap − 10) ÷ 10 a month, and incidents add more. It fades 2 a month, and 4
  a month under Safety First, Pause or an accord. This is the pressure to
  slow down.
- **AI Research Paused**, under Pause: Industrialists approval −2.

**Bands of the gap**, shown by name with the figure:

| Band | Gap | Meaning |
|---|---|---|
| Controlled | under 10 | no incidents |
| Strained | 10 to 30 | incidents, rare |
| Slipping | 30 to 45 | incidents, common; activation is worse than even odds |
| Critical | 45 and over | above capability 70, loss of control can begin |

## 4. Warnings

No country loses control without having been told, by name, what to change.

1. **Incidents** (events). Monthly chance gap × capability ÷ 1,000 percent, from
   capability 20 and gap 10: about 10% a year at gap 15 and capability 60,
   and 49% a year at gap 60 and capability 90. Every incident offers three kinds of
   answer: stop and study (capability −6, control +2), repair it and go on
   (money and alarm +20), or say nothing (free, but a 40% chance it comes out
   with alarm +30 to +45). Studying also halts releases for two years (Industrialists −2). No answer is worth having an incident for.
2. **The Evaluators' Warning**, once each time the gap enters Slipping, and a
   stronger one on entering Critical. An option sets Safety First at once.
   Carrying on costs alarm: +10, then +20. After the Critical one, control
   can't be lost for six months.
3. The journal entry's status line names the band, and at Critical the monthly
   chance of a loss of control.

## 5. Superintelligence

**No technology.** Reaching capability 100 is the threshold. (§ 9, call 2.)

At 100 the system stays switched off until the government activates it. The
button and the event both show the chance that it stays under control:

> chance = 100 − 2.5 × (gap − 10), from 0 to 100

A gap under 10 is certain; 20 gives 75%; 30 gives 50%; 50 or more gives none.
The player can wait at 100 under Pause or Safety First until it is certain. The
cost of waiting is that a rival may arrive first.

**Under control.** The government picks what it is for. All three are lasting:

| Use | For us | For others |
|---|---|---|
| Shared with the World | technology research speed +15%, prestige +15%, diplomatic reputation +5 | every country with AI Agents gains 20 control and +10% research speed for ten years |
| A National Advantage | technology research speed +25%, military research speed +25%, prestige +25% | infamy +25; relations −30 with other great powers; Falling Behind at full for fifteen years, or until they activate |
| Public Service | technology research speed +15%, standard of living +1, bureaucracy +10% | nothing |

The first country to do it gets a further one-time prize: +10% prestige for
twenty years. Later ones get the use alone. The race is over for a
country that has activated: control goes to 100, so it has no gap and no incidents.

**Loss of control** begins in one of two ways: an activation that fails, or, at
capability 70 or more with a Critical gap, a monthly chance of (gap − 45) ÷ 30
percent. The second needs a country to race on past both warnings.

## 6. The crisis

A country in crisis has one number, **spread** (0 to 100), starting at 30 + half
the gap, at most 60. Each month it changes by:

- +2, and up to +3 more by the automated share (Automation Policy's own count),
- −control ÷ 50,
- the response, one at a time: **Contain Quietly** −2.5; **Call for Help** −3
  and a further −0.5 for each helper, up to 6 helpers (prestige −5%
  while it is in force); **Shut It Down** −7 (throughput −15%, bureaucracy −10%).
  The entry shows the month's expected change under the response in force.

While it runs, a scaled modifier at spread ÷ 100 takes up to 15% of tax
collection and adds radicals and an authority cost. The worst case for a country
that shuts down is spread 60, full automation and control 28: it ends in about
two years. A country on low automation ends one in under a year. Left
unanswered, the worst case reaches 100 in ten months.

- **At 0: contained.** Capability is halved, control gains 20, and a scar lasts
  five years. The country can go on.
- **At 100: Machine Administration.** The system runs the state's offices. The
  crisis modifier stays at full and the journal entry says what has happened.
  It costs prestige
  too, and nothing can be activated while it lasts, so living with it is worse
  than two years of shutting down. It isn't the end of the game: no land, people or player is lost, and Shut It
  Down still works, so the country can take itself back at any time.

**Abroad.** Every country with AI Agents hears of it, gains 10 control (everyone
studies the wreck) and 20 alarm. While any country's spread is 50 or more, the
others with automated industry lose up to 5% throughput by their own automated
share, scaled by the troubled country's compute factor, and not at all once their
own control is 60. Countries with control 40 or more are asked to help, at most
once a year while the response is Call for Help; helping costs money and gives
3 control and +15 relations. A computer country helps from neutral relations up.

## 7. Between countries

- **AI Safety Accord**, a mutual treaty article from AI Agents. Both sides'
  capability effort × 0.9 and control effort × 1.25, and the added part of their
  control catch-up doubles, once however many accords they hold. Alarm fades
  faster. A signatory can't choose Race: a racing country drops to Balanced
  on entry. It ends in war between the parties. Leaving it is open, but
  Race stays closed for six months afterwards, so it can't be dropped for a sprint
  at the end.
- **International Oversight**, the law, is the multilateral form and needs no
  new UN resolution.
- **Industrial Espionage**: a covert operation running against a country with
  higher capability adds to the thief's catch-up, never to its control. The
  thief's catch-up toward that country doubles while the operation is
  established and funded. The operation's own condition stands: it needs a
  production technology worth stealing.

## 8. The computer's countries

Set in the same pulse, at most once a year per country:

- a gap of 25 or more, or alarm of 50 or more: Safety First, kept until the gap
  is under 12;
- otherwise a major power 15 or more behind, or a State Monopoly or Private Labs
  country within 10 of the lead, with a gap under 15: Race;
- otherwise Balanced.

They activate at a certain chance, or at 70% while nobody has activated and
another country stands at 100. In a crisis they Shut It Down from spread 40 and
keep it shut until spread is 0; under 40 they Call for Help only while that is
enough to bring spread down. The response isn't held to the yearly limit. So a
loss of control is rare without a player's hand in it, and it does happen.

State Monopoly picks A National Advantage; International Oversight and Open
Weights pick Shared with the World; the rest pick Public Service.

The accord: they accept more readily with a gap over 10, alarm, or a partner
near their own capability, and refuse when 20 or more ahead or hostile.

## 9. Choices made for the owner

1. **One switch**, `te_fai_on` in `common/scripted_triggers/te_fai_triggers.txt`,
   `always = no` for now. The journal entry, pulse, events, treaty article and
   law lines all read it. Switching it on later should also add a game rule,
   since it can hurt a country badly: the rule goes into that one trigger.
2. **Superintelligence is a threshold, not a technology.** The owner didn't want
   the technology before its mechanics. A technology can't be hidden behind the
   switch, and "when is it switched on" is a better question than "who finished
   the research". The technology slot stays reserved.
3. **It opens at AI Agents,** not at Artificial General Intelligence, because the
   law group does and the race needs years of build-up.
4. **The worst ending is a state, not a game over**, and can always be reversed.
5. **Left out:** the merge through Neural Lace, a breakaway machine country, an
   ending for the timeline, interest groups losing their hold. Each can follow.
6. **No panel of its own yet.** Bars, a status text and buttons in the journal
   entry. A panel is better designed after someone has played it.

7. **What the two reviews changed** (2026-12-24): one read the play, one the
   engine. Balanced had beaten Race on every count, the accord had hurt whoever
   signed it, incidents had been worth having, and the computer's countries could
   stay in a crisis for ever. The figures above are the corrected ones.
8. **The research bonuses** (15% and 25%) use the general research speed line,
   which the mod keeps off laws. The largest elsewhere is 20%.

## 10. Build

1. Core: values, pulse, postures, modifiers, laws' lines, journal entry, tests.
2. Events: incidents, warnings, activation, the crisis and its responses.
3. Abroad: the accord, the help request, spillover, espionage if it is clean.

State lives in variables only (`te_fai_*`), with months left in place of timed
modifiers, so a revolution's winner keeps it and the next pulse rebuilds the
modifiers. When the switch goes off, the entry ends, and a teardown outside the
switch's own gate takes the modifiers away. The entry has no
`disable_evaluation` while the switch is a constant: that would delete the
inactive record from every save made before it is switched on.
