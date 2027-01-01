# Superpower Rivalry and Non-Alignment

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Superpower Rivalry (`te_spr_on`)

Behind its switch, off: `te_spr_on = { always = no }` in `common/scripted_triggers/te_superpower_triggers.txt`. A proposal, not
yet seen in game; what to look at is in `docs/testing/superpower-rivalry-playtest.md`. The design was reviewed before the build;
what that changed is in the last section.

### The idea

When two bloc leaders stand above everyone else and against each other, their quarrel becomes a thing of its own: it lasts
for decades, heats and cools, and countries in neither camp are courted by both. The mod has pieces of that (events, crises, a
world war's tension) and no memory that ties them together. Two things are added: one figure on the pair, **Strain**, and one
stance for everyone else, **Non-Alignment**. What moves them is what countries already do in other systems.

### How it relates to what exists

| Exists | What this does with it |
|---|---|
| World War entry: each great power's own ideological tension, worked out afresh, leading to one world war | Untouched, but for one line: while the two are in a détente, The Brink of War can't be launched at the other. "The New Rivalry" (`world_war_events.105`), answered with preparation by a country that can be one of the two, opens the rivalry within months instead of after a year |
| Nuclear crises, non-use pledges, Arms Limitation | Read. A crisis raises Strain at once; pledges and limits lower where it settles. Danger and pressure are untouched, and there is no pact of our own beside theirs |
| Power blocs | They define the two camps. No second kind of membership |
| Organizations (PR 3069) | A stance has no members and no votes. A seat in a council for countries outside the blocs adds to what the stance gives |
| Send Arms, treaties, relations, covert operations | They are the courting and the provocation. No new diplomatic action |
| "The Non-Aligned Path" (`decolonization_events.21`), with a modifier for standing apart | Its option also takes the stance while a rivalry runs, so a new country isn't asked twice |
| "Between Two Suns" (`cultural_hegemony.18`), standing apart from two cultural leaders | Left as it is: those two needn't be the superpowers |
| "International Summit" (`international_relations_events.3`) | Left as it is. The relations it raises lower where Strain settles |
| 1946 start's tension bar | Stays. Its figure can seed Strain ("The 1946 start") |

### Who the superpowers are

Never a tag. **A** is the great power with the most prestige that leads a power bloc. **B** is the bloc leader of great-power rank with
the most prestige that is hostile to A: a rival either way, relations below −20, or opposed ideologies, and at least 33% of A's prestige (`te_spr_open_share`; it was 40%, which the Soviet Union just missed in a 1946 game).
Both have Multilateral Alliances. They aren't at war with each other, and no world war is on.

A monthly count goes up while there is such a pair (whichever two they are) and down while there isn't, and the rivalry opens at 12. It ends when one of the two is no
longer an independent great power leading a bloc, or B has under 25% of A's prestige, counted the same way; or when Strain has been at 10 or less for five years, which
settles it. A month in détente (30 or less) counts the same once the two are no longer hostile by the test above, so that a pair with no quarrel left doesn't keep a new one out (owner, 2027-01-01). Two that settled a rivalry don't open another with each other for ten years (while both have "The Quarrel Settled"). A
revolution's winner takes its country's place.

### Strain (0 to 100)

Moves 1 a month toward where it settles: 25, less a third of relations (17 either way at −50 and +50), +15 with opposed ideologies, −5 for
a non-use pledge between them, −10 for an Arms Limitation treaty.

| Pair | Settles at |
|---|---|
| Opposed, relations −50 | 57 |
| Opposed, relations −20 | 47 |
| Opposed, relations +20, Arms Limitation | 23 |
| Not opposed, relations +50 | 8, and over after five years |

What they do to each other comes on top at once: a nuclear crisis +15; arming an enemy of the other or of a friend of it (Send Arms), or rebels inside one (Arm the Rebels), +8; going to
war with a member of the other's bloc +10; a covert operation caught +5. Each counts once while it lasts, and Strain doesn't fall
by itself while a crisis, such arms or such a war goes on. While the two are at war with each other it rises by 2 a month, there is no
dividend, and nothing counts toward settling it.

**On the two**, by Strain: at 100, +20% leverage generation, +25% cost of military goods and −10% influence. A quarrel holds a camp
together and is expensive. Below 40 there is a **dividend** instead, full at 0: +20% infamy decay and +10 legitimacy.
At 30 or less they are in a **détente**, which is a name for that, not a treaty: The Brink of War is closed between them.

### A summit

Either can propose one from the entry, once in three years. It takes 10 off Strain and adds 10 to relations, and for two years Strain doesn't drift back up (`te_spr_thaw`; owner, 2027-01-01); what they do to each other still raises it. Refusing costs 5 relations.
An AI comes when this adds up to 20, and the button shows the sum: 10, half of relations, 1 for each year of the rivalry up to 20, the Strain above 50, 30 for
three years after a nuclear crisis between them ended without war. So fear and time bring them to the table, and the player
isn't rolling dice.

### Non-Alignment

A decision, open while a rivalry runs to any independent country outside the blocs that is neither of the two and has no alliance or
defensive pact with either. An organization for defense shared with one of them counts as a pact (`te_io_defends_with`), and a country one of them occupies after a
Regime Change (`te_spr_occupied`) counts as a subject. Giving it up by the entry's button, a bloc or a pact has one price: 5% prestige for five years and ten years before it can be
taken up again. Being made a subject or occupied by one of the two, and the rivalry's end, are free, and so is a bloc that a war goal put it in (owner, 2027-01-01): `te_spr_wargoal_on_action` notes for two months who enforced one against it, and `te_spr_forced_in` asks whether it is in that country's bloc.

**Standing** with each of the two, 0 to 100, is read: 20, half of relations, 25 with a treaty in force that carries aid, investment, trade or arms
(once, however many), 20 if it sends us arms.

**Weight** = the lower standing / 50, at most 1, × (0.5 + Strain / 200); half for a great power; × 1.25 with a seat in a council of countries outside the
blocs, at most 1. Example: relations +20 and +30, one such treaty with one of them, Strain 45: 0.6 × 0.72 = 0.43.

It gives +50% leverage resistance, and by Weight up to +10% prestige and +20% technology spread, since both send their engineers.
It is the weaker friendship that counts. And when the two make up, everyone else is worth less to them.

**What the two get**: up to +10% prestige by the people of the non-aligned countries that stand 10 or more closer to it / (all non-aligned people + 5% of the
world's).

**Courting.** With Strain at 45 or more, about every two years, the side that is behind in the largest neutral leaning to the other is asked: send help
(0.1% of our GDP goes to it, relations +25), lean on it, or leave it. A neutral at war with either of the two is passed over, and so is one whose
government the side that would be asked refuses. The one asked about last time sits the next turn out (`te_spr_last_asked`, three years; owner, 2027-01-01). Either event closes, and nothing is paid, once the neutral, the other superpower or the rivalry is gone. A neutral leaned on gives way (relations −20 with the
other, +15 with the one that asked) or stands firm (relations −25, and +5% prestige for three years).

### The AI

Below great-power rank and outside the blocs, it takes the stance with a monthly chance of the lower standing / 40 percent (rolled in two steps, 1 in 10 and then standing / 4, so no fraction reaches `random`). It never drops it by choice.

### Who is told

Players only. A country that could take the stance hears when a rivalry opens. A non-aligned one gets an event when a bloc or a pact ends the stance (`te_spr.6`, since the price
runs for years), and a notice when a superpower sends it money, when it is made a subject or occupied, and when the rivalry ends.

### After a revolution

The winner takes the old government's place among the two, or keeps its stance. It isn't bound by what the old government gave up: `te_spr_barred` is taken off it, because nothing
shows that an inherited timed variable still runs out. Modifiers aren't inherited, so "The Quarrel Settled" goes too, and with it the ten years in which the two can't open another rivalry.

### The entry

One, "Superpower Rivalry", for the two and for the non-aligned: Strain's bar, what makes up the figure it moves to, and either Propose a Summit and who leans to whom, or our two standings,
our Weight and Give Up Non-Alignment.

### The 1946 start

With the switch on, a pair that fits from the first day still waits a year. A start that has its two powers already can skip that: `c:USA ?= { te_spr_hasten = yes }` once at the start, after the blocs are made, opens the rivalry at the first monthly pulse in which the pair fits. It does nothing while the switch is off.

Its bar and events stay. When its entry ends, or at once, it can run `te_spr_begin` with the United States, the Soviet Union and its own tension.

### Size

6 events, 1 entry, 1 decision, 2 buttons, 5 modifiers on the entry and 4 timed ones. One pulse a month for the world; the entry carries the modifiers, so it takes them along when it ends. Switched off after having been on, everything is cleared at the next monthly pulse, the timed modifiers included (`te_spr_switched_off`). The end of a rivalry leaves those to run out.

### Left out

Aid programs (candidate 9), coups and recognition (6), a non-aligned organization (it exists), Strain feeding nuclear danger or world
tension (two meters pushing each other), three-cornered rivalries.

### Files

Everything is prefixed `te_spr_`: `common/{scripted_triggers,script_values,scripted_effects,on_actions,scripted_buttons,scripted_progress_bars,decisions,static_modifiers,messages}/te_superpower_*.txt`,
`common/journal_entries/je_te_superpowers.txt` and `events/te_superpower_events.txt`. The variables are listed at the head of the effects file. Static checks: `test_superpower_rivalry.py`.

To switch it on: set the trigger to `yes`, take `shown_in_encyclopedia = no` off its two concepts in `common/game_concepts/extra_concepts.txt` (`test_hidden_while_off.py` asks for it), and add it to the player guide.

### What the review changed

| Raised | Done |
|---|---|
| A third strong power would block the rivalry in nearly every game | that condition is gone; a count that goes up and down replaces twelve months in a row |
| Every kept détente ended the rivalry within four and a half years | détente is no longer a −30 agreement; ending takes good relations and, in practice, an end to the ideological quarrel |
| Strain hardly moved: a crisis lasts ten weeks and it moved 1 a month | crises, arms, wars and exposures are jumps |
| The détente pact bound only the AI and repeated the non-use pledge | cut, with its breach rules |
| Leaving Non-Alignment could be had for free | one exit, one price |
| Token treaties could farm standing | one treaty counts, of the kinds that carry something |
| The typical neutral got nearly nothing and few AIs would join | standing starts at 20, the AI's chance scales |
| Two AIs would agree on talks once in centuries | a sum the player can read, rising with fear and time |
| The mod already had two non-alignments, a summit and "The New Rivalry" | the first and the last are tied in, the others left alone for the reasons in the table above |
| High Strain was mostly a reward | it costs influence and military goods, and calm has a dividend |

Not taken: cutting the courting events, since neutral countries courted by both sides are what the proposal is for.

A second review read the build. It found, among other things, that the last event could outlive the variable it reads, that a war between
the two left Strain standing still and could count as calm, that a second "The Last Superpower" would have stacked, and that the hook in
`cultural_hegemony.18` was about other countries. All sixteen points are fixed or written down here.
