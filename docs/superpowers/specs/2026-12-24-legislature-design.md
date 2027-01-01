# The Legislature: a chamber between elections

Date: 2026-12-24. Owner request: "Legislature feature?" (one line in a list of overnight ideas), with the design calls
left to the builder. Two reviewers checked the first draft independently (gameplay, engine); § 10 lists what changed. Calls the owner may want to overrule are marked *(builder's call)* and gathered in § 9.

No earlier design exists. The nearest text is the tax code spec's unbuilt "parliamentary and presidential procedures"
(`2026-09-29-legislated-tax-code-design.md` § 12 step 5), which this does not build.

## 1. What is missing

In vanilla an election changes clout, and clout decides everything from then on, week by week. Three things a
parliament does have no place:

- **A mandate that lasts.** Seats are won on a day and held until the next election, whatever opinion does since.
- **A vote that can be worked.** A bill's chance is read off clout and ideology. Between proposing a law and the next
  checkpoint the player can only wait for an event.
- **Going to the country.** Nothing but an event can call an early election.

## 2. The chamber

**Who has one.** Every country that holds elections (`te_holds_elections`, the mod's one list). It is counted at once
where none sits (a new game, an old save, a country that has just adopted a voting law), and dissolved when elections
end. A revolutionary country gets none; the winner of a civil war inherits the nation's record or is counted afresh.

**How many seats.** The cube root of the population at the count, between 40 and 750: the rule real parliaments
follow. Britain in 1836 has about 290, the United States about 250. It needs no date or country table.

**Who holds them.** Interest groups, because laws, approval and government membership live there and a party is only a
grouping of them. Party totals are sums. At the count each group gets seats in proportion to its clout, with two
corrections that make a chamber differ from clout:

| Case | Weight |
|---|---|
| In no party | × 0.5 (independents win few seats) |
| In the largest party under First Past the Post | × 1.25 (the winner's bonus) |

The engine exposes no party vote share to script, so clout a few days after the election is the best reading: it already
holds the votes. Each bench is rounded and the chamber's size is their sum.

**When.** Ten days after a campaign ends. Seats then stand still until the next election. That is the point: a
government that has lost the country can still hold the chamber, and one that has won it since may not.

## 3. The division on a bill

While a law is being enacted, each group has a **lean** from −100 (all against) to +100 (all for):

| Term | Value |
|---|---|
| Its stance on the law against the one in force | ±50, ±80 if strong, 0 if neutral |
| In government / in opposition | +10 / −10 |
| Its approval of the government | its approval, −20 to +20 |
| Party line | 40% of the distance from its own stance to its party's mean, by seats |
| Whipped (government benches) | +40 |
| A deal struck with it | +60 |
| Question of Confidence (government benches) | +30 |

A bench's ayes are seats × (lean + 100) / 200, and the chamber's **margin** is the mean lean, by seats. The **country's
margin** is the same mean by today's clout, without the last three terms.

**The effect** on the law's enactment success chance is 0.4 points for each point the chamber's margin stands above the
country's, between −15 and +15 points. Vanilla already turns clout into success and stall, so a chamber that mirrors the
country and is left alone adds nothing. What counts is where it differs: seats won in another mood, a party line, a whip,
a deal. Leans stop at ±100, so whipping a government that already agrees gains little. The tools are for a divided one.

One country modifier carries it (`te_leg_division`). Like every success modifier it also moves the reading of laws not
under debate (`enactment_chance_for_law`, which Private Actors' campaigns read). Accepted.

## 4. What the player does

Every action sits on one panel and shows its gain in points before the click. None is a toggle, and none needs repeating
while a bill runs.

- **Whip the Vote** (once a bill). Government benches +40. Costs a tenth of produced authority, at least 50, while the
  bill runs. Each government group that dislikes the law loses 4 approval, fading over three years.
- **Strike a Deal** (once a bill for each bench leaning +10 or less). That bench +60. Costs money, 2% of yearly GDP times
  its share of the seats, doubled for each deal already struck on this bill, and gives the group +10% political strength
  for five years. A group still enjoying the last deal can't be bought again. *You buy a vote by making a rival stronger
  at the next election.*
- **Question of Confidence** (once a bill). Government benches +30. If the law passes, up to +10 legitimacy fading over
  five years: nothing where the bill's success chance has been 60% or more, all of it where it was never over 20%. If it fails or is
  withdrawn, −15 legitimacy, or the price of dissolving if that is higher, and an election in six months. A bill that
  another change of law made impossible costs nothing.
- **Dissolve the Chamber.** An election in six months. The younger the chamber, the more it costs: −20 legitimacy on
  the day after a count, falling evenly to −2 at three years, fading over three years. Worth it when opinion has moved
  your way since the count, which the button shows. Greyed during a campaign and once the next election is under six
  months off, so it can't push a vote back.

**Presidential Republic** *(builder's call)*: the executive doesn't stand or fall with the chamber, so dissolving costs
half as much again and Confidence moves government benches by 15. These are soft caps, not bans (owner's default of
2026-10-16).

## 5. What the chamber does on its own

Three events, each with a cost on every side:

- **Motion of No Confidence.** Yearly, when government benches hold under 40% of the seats and the count is at least six
  months old: a chance of twice the shortfall in points, a quarter of that under Presidential Republic, and none once an early election is called. Go to the
  country at −5 legitimacy; hand the government to the largest opposition party, if there is one; or stay on at −15 legitimacy (−5 for a
  president).
- **Crossing the Floor.** Yearly 20%, in a year no motion is due, for a government group at −5 approval or worse with 5% of the seats: a quarter of
  its bench goes to the largest opposition bench, or pay to keep them, or threaten them (−5 approval).
- **The Long Debate.** Once a bill at most, 5% a month when noes hold 40%: sit it out (slower), close the debate (−5
  legitimacy, +4 points), or amend it (+4 points, the law's strongest supporter in government loses 4 approval).

## 6. The AI

The same commands, a monthly step only while a bill runs (yearly for dissolving), and only for countries with a chamber.
On a bill it acts only where its success chance is between 10% and 50%, so neither on the hopeless nor on the safe:

- whips, 25% a month, when the whip gains 2 points and it has twice the authority to spare;
- strikes at most one deal a bill, 15% a month, with the largest bench open to one, when it is not in debt;
- stakes confidence, 3% a month, at legitimacy 50 or more;
- dissolves a chamber over two years old, 25% a year, when the government's groups have gained 10 points of clout since
  the count and legitimacy is 40 or more.

## 7. Where it shows

A **Legislature** card in the National Politics tab, above Judiciary: the seats, government against opposition, the bill
before the chamber with its ayes, noes and effect, then one row a bench with its votes and the reasons on hover. In the
player's own country the actions sit beside what they act on. Another country's card shows the
chamber's totals and the bill, without the benches or the actions. No journal entry, no game rule, no new window.

## 8. The switch and the build

`te_leg_on` in `common/scripted_triggers/te_legislature_triggers.txt`, `always = no`. Off, no country has a chamber, the
card is hidden and nothing is written; a chamber from a session with it on is cleared by the next monthly pulse.

1. The core: seats, division, commands, AI, modifiers, tests, the system doc, the play-test list and this spec.
2. The card, its help text and concepts.
3. The three events.

State kept: per country `te_leg_size`, `te_leg_count_month` and the bill's marks; per interest group `te_leg_seats`,
`te_leg_clout` and, while a bill runs, `te_leg_st`, `te_leg_base` and `te_leg_raw`. The bill's marks are cleared when a bill starts, when it ends and at a pulse
with no bill. Whether a civil war's winner inherits group variables is unread, so the monthly pulse recounts a chamber
whose seats sum to under half its size. The division has one refresh per entry point (the pulse, the bill's start, a
button), because two in one effect would stack.

Engine facts nobody has seen in play, each with a self-check: a `call_election` of six months starts a campaign; the
seats add up; the pass hook runs before the end hook (seen in the AI probe's log) and settles a staked confidence.

## 9. Calls for the owner

1. Seats belong to interest groups, with parties as sums.
2. The ±15 point cap.
3. No upper house. It is the natural next step (an amendment, its make-up following the law: peers, states or none).
4. The tax code's bills, the UN's and the courts' cases don't go through the chamber.
5. Countries without elections have no chamber, not even a rubber-stamp one.
6. No game rule: a switch in script until the owner has played it.

## 10. What the reviews changed

- The effect was the raw margin, which paid vanilla's stance and clout twice; it is now the gap between chamber and
  country, and the actions are strong enough to matter.
- Confidence was a legitimacy farm on safe bills; its reward now follows the risk, and withdrawing never costs less than
  dissolving.
- Early elections go through one guarded helper, or a dissolution in the last months would postpone the vote.
- Deals are dearer, rise with each one, never stack and are only for benches that need persuading.
- The First Past the Post bonus went to nearly every group, so it cancelled out; only the largest party has it.
- The AI looks at whether a bill needs help, and at the drift since the count rather than at a gap an election can't
  close.
- Motions are rarer for a president and never fall just after a count.
