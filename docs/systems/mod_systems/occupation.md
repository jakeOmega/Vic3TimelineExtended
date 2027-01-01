# Occupation of Defeated Countries

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

What follows a Regime Change. The winner of the war is asked whether its army stays. If it does, it holds, punishes or
rebuilds the beaten country for ten years at most, and what it leaves behind depends on how far the new government has
taken root. **Off**, behind `te_occ_on = { always = no }` (`te_occupation_triggers.txt`), and never yet run in the game.
A proposal of 2026-12-25 (candidate 7 of the 1946 start's list): the owner decides whether it stays.

## What it extends

| Question | Who answers it already | What this adds |
|---|---|---|
| How a loser's government is changed | vanilla's Regime Change war goal: the winner's laws, in a day, and then nothing | what follows it |
| Enemy land during a war | Resistance ([proxy_war.md](proxy_war.md)), which ends with the war | its last level is where the occupied people's mood starts |
| Rule over a weaker country | subjects | no new subject type: an occupied country is independent, or its occupier's subject |
| A government set up behind a cease-fire line | `te_cfl.2` makes a puppet of the taken half | its patron is asked whether to stay and build it up |
| Forbidding war, limiting an army, taking money, by treaty | Renunciation of War, Forced Disarmament, Reparations | nothing. An occupied country carries the marker that Renunciation of War reads |
| The world war's peace | Imposed Regime Change and Occupation Duties, ten years each | Imposed Regime Change gives way to an occupation. Occupation Duties stays |

No new war goal, diplomatic action, treaty article or window. The cases it has in mind are governments remade after a war (Japan
1945 to 1952, West Germany 1949 to 1955, Iraq from 2003), not a garrison held as a pledge for payment (France 1871, the
Rhineland 1918).

## How one begins

1. `REPLACE:regime_change` (`zz_te_regime_change.txt`) is vanilla's war goal with one line in `on_enforced`. It notes the
   winner on the loser (`te_occ_due`) and Resistance as it was that day (`te_occ_new_bitter`).
2. In the loser's first monthly pulse at peace with the winner, the winner gets `te_occ.1`: stay, or go home, which is what
   happens without the system. A new winner breaks off an older one's occupation,
   even where it can't take its place (the country is its older occupier's subject). A question left unanswered means going home.
3. `te_occ_open = { LAND = <country> POWER = <country> }` opens one from a script, between two countries at peace.
   `te_occ_name_the_day` on the occupied country then starts the last twelve months.

One country occupies. Its allies' rights are ordinary treaties. The record is on the occupied country and is listed at the top of
`te_occupation_effects.txt`. `te_occ_power`, the occupier, is the one link between the two, so nothing can fall out of step.

## Consent and Rooted

**Consent** (0 to 100) is how far the people accept the new order. It starts at 40 less 0.3 x Resistance and moves at most 2 up or 3
down a month toward the sum of these:

| Term | Points |
|---|---|
| Base | 20 |
| The government's legitimacy | (legitimacy - 50) x 0.4, from -20 to +20 |
| The course | Punish -25, Hold 0, Rebuild +20 (nothing while the occupier is in default) |
| The country's stance | Cooperate +10, Wait 0, Obstruct -15 |
| A day to leave is named | +10 |
| Bitterness from the war | -0.3 x Resistance, gone after five years |
| Years | -3 for each after the fifth, to -15 |

**Rooted** (0 to 100) is how far the government stands on its own. It gains Consent / 30 a month while the settlement holds, a quarter more under Cooperate, and
less by 1 for every 25 of ground its strongest rebellion holds. Under Punish it gains nothing and loses 1 a month instead
(2027-01-01: a country rebuilt to 75 and then taxed for five years still gave the reward). The settlement holds while the laws on
who governs and who votes are those of the first day, or the occupier's own. A law the country took from its occupier
stays part of the settlement when the occupier later changes its own. It loses 4 a month when they don't. So a
beaten country that votes its old constitution back gets the bad ending, unless its occupier takes the new laws as the
settlement (Accept the New Laws), at 15 Rooted. An AI occupier does that once Rooted is at 0. The button came from the first
occupation played (Haiti, in a test game on 2026-12-25): the country replaced a law in 1947, and its government stood at 0
for six years while the occupier paid for a garrison and could only leave.

At legitimacy 50, Hold needs more than eight years to reach 75 and Rebuild between four and five. Punish never gets there.
`test_occupation.py` steps this model.

## The occupier's choices

A course for each country, changed at most every 180 days. The entry shows one country at a time (`te_occ_focus`) and a button
turns to the next.

| Course | There | Money, a year |
|---|---|---|
| Hold | nothing | only the garrison |
| Punish | factory throughput -5%, Rooted -1 a month | the occupier takes 3% of the country's GDP, nothing while it is in default |
| Rebuild | construction +10%, devastation heals 50% faster | the occupier gives 2% of the country's GDP, at most 1% of its own |

The garrison costs 1.5% of the country's GDP at no Consent and 0.5% at 100, at most 1% of the occupier's own, and 100 authority x the
occupied people over the occupier's own (0.25 to 1), half as much again where they obstruct.

The occupied country starts no diplomatic plays, except for independence from an overlord, and has 10% less prestige. Below 50
Consent it has unrest: up to +0.2 radicalism in its movements, 30% worse turmoil and, for a subject, 0.2 liberty desire. It can ask for a day once a year.
A refusal costs 10 Consent and 10 relations.

## The occupied country's stance

One of three, changed at most every 180 days (`te_occ_stance`, 2026-12-28). It works by itself.

| Stance | For it | Against it |
|---|---|---|
| Wait | | |
| Cooperate | Consent's target +10, Rooted 25% faster, and a day named by itself once the government would stand | legitimacy -5 |
| Obstruct | the garrison's money and the authority x 1.5, half a month a month off the longest stay (about seven years instead of ten), legitimacy +5 | Consent's target -15, relations -2 a month; an authoritarian AI occupier punishes it in the first 18 months |

An AI obstructs an occupier that punishes it or that it resisted hard, cooperates with one that rebuilds it or at 40 Consent, and else waits. Like
its place in Consent, its bitterness is gone after five years.

## Rebellions

With `te_reb_on` too ([rebellions.md](rebellions.md)):

- **Unrest feeds them.** At no Consent a rebellion's chance is x 1.5 and a movement needs 15% less activism.
- **The occupier fights them.** A quarter of its army, shared over the countries it occupies, counts in the Army's Reach.
- **It is half a garrison** ([garrisons.md](garrisons.md)): no state of an occupied country counts as worse than half held. That goes on the day it leaves.
  It can't build garrisons there, since the states aren't its own.

## How one ends

The occupier names a day (twelve months on, not to be taken back) or leaves at once. In month 108 a day is named by itself, so none lasts
longer than ten years.

| Rooted at the end | For the country | For the occupier |
|---|---|---|
| 75 or more, and the settlement holds | relations +50, it owes an obligation, legitimacy +10 for ten years | prestige +5% for ten years |
| 40 or more, or over within six months without ever having punished | relations +10 | nothing |
| less | it failed: see below | prestige -5% for five years |

**A failed one** asks the country (`te_occ.4`, 2026-12-28). Bring back the old constitution: the two laws from before the war return and
relations fall by 50. Or the government stays: legitimacy -10 and radicalism +0.1 for ten years, relations -10, and with Rebellions on the
angriest movement that could rise does, at 40 Ground Held (`te_occ_opponents_rise`). The old laws are those of the last month of war
(`te_occ_remember_laws`): nobody has read whether the game changes laws before or after `on_enforced`. A script that opens an occupation
gives none, and the first choice isn't offered. Both entries say each month which end it would be today.

The occupier's prestige, either way, isn't added up over several countries: the newest takes the older one's place.

An occupier that is also the overlord is asked whether to free the country (relations +20) or keep it (+20 liberty desire); unanswered, it keeps it.

It breaks off with nothing settled, and a notice to both, when the two go to war, another country becomes the overlord, another winner
changes the government, a revolution wins in the occupied country (`te_occ_repair_after_civil_war`), or the switch goes
off. That revolution costs the occupier what a failed occupation does, prestige -5% for five years. A revolution in the occupier's country passes the occupation on.

## The AI

It stays if it is solvent, at peace and has 100 authority. An authoritarian one punishes for the first 18 months if it has Total War
or was resisted hard (`te_ins_bitter_from`). Otherwise it rebuilds while its budget is in surplus, and else holds. It names the day at 60
Rooted, after 84 months or in default. An occupied AI asks for a day from month 36.

## The 1946 start

Nothing there uses it. West Germany from 1949 is the case that fits: independent, with guarantees and troop rights by treaty, and an
Occupation Statute that is a modifier until an event of 1955. It could become `te_occ_open` with America as the occupier, and
`te_occ_name_the_day` in 1954 in place of the event. The months already served since 1945 would need `te_occ_months` and
`te_occ_rooted` set after the call. Japan is the other shape: a subject whose occupier is asked at the end.

## What the adversarial reviews changed (2026-12-25)

Two reviewers read the design and a third the script. What held up:

- **Consent did nothing until the last day**, so the best play was to punish for years and rebuild at the end. Now each month's Consent
  goes into Rooted.
- **Nothing stopped the loser voting it all back**, the very gap this is for. Hence the settlement's laws.
- **Three things copied what exists or could not work**: a cut in conscription (Forced Disarmament), a penalty to every enactment, which
  hit the laws of the occupier's own settlement too, and a subject's obstruction button with no cost.
- **Partners in an occupation and a protectorate taken in war are out.** The first was a second bookkeeping of alliances, and the
  second is a subject like any other.
- **`REPLACE`, not `INJECT`**: nobody has read what `INJECT` does with an `on_enforced` that is already there. The game's own
  `on_wargoal_enforced` would spare us the copy, but nothing in vanilla's files reads which goal it was.
- **In the script**: a bitterness that outlived its war, an AI that never punished because an enforced Regime Change lifts relations, an end
  that skipped the year's notice, a good ending without its laws, and an occupier in default that still got credit for aid.

What was rejected: *`has_law = var:X` is unproven.* Vanilla uses it (`peoples_springtime.txt`), and so does `te_judiciary_effects.txt`.

## What a game has shown

Two long 1946 games (2026-12-25) each opened one occupation by script, Haiti by the Dominican Republic. Both ran their course: the
entry, the AI's courses, a day named, the bad ending, and the modifiers it leaves for five and ten years. The first ended after 96
months at 0 Rooted, before laws could be accepted. The second, with that button, ended after 48 months at 27.

A Regime Change was enforced once (Britain on Siam, May 1946), and **our `on_enforced` ran**. No occupation followed, and the log
didn't say whether Britain was asked or chose to go home. It says so now (`TE_OCC` lines).

## Before switching it on

1. Play through `docs/testing/occupation-playtest.md`.
2. Run `scripts/run_audits.py` with the switch at `always = yes`: the text audits skip what sits behind `always = no`.
3. Reword the refusals that Renunciation of War gives ("Not bound by a Renunciation of War"), which an occupied country will see
   too. They are translated, so change them in every language at once.
4. Write the player guide's part: the war chapter gets "After a Regime Change".
5. Translate what has changed since #3122 (`i18n/README.md`).
6. Give the two journal entries an icon of their own; they borrow vanilla's `event_military.dds`.
7. After a game patch, compare `zz_te_regime_change.txt` with vanilla's `20_regime_change.txt` (`test_occupation.py` does it where the
   game's files are at hand).
