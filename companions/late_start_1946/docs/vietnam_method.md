# Vietnam after January 1946

The start has Hanoi's republic and French Indochina side by side, tense but not at war. From March 1946 the two talk. The
talks can end in a treaty, in independence, in French terms, in nothing at all, or in a war, and the war has its own ways
out. Everything is written by hand: `events/te_vietnam_events.txt` (19 events), `common/scripted_effects/te_vietnam_effects.txt`
(state, map changes, the monthly step) and the other `te_vietnam_*` files.

## The talks

France is asked on March 1, 1946 what it offers. After Vietnam's answer both countries get the journal entry The Talks on
Vietnam, with a bar from 0 to 100. The bar decides what comes next, not the date:

- Each month it moves by `te_vietnam_drift`, whose terms the entry lists. The high commissioner's free hand costs 2 a month
  and the armed militias 1. A French government with the left in it adds 1, one with generals in it takes 1, and relations
  add or take 1.
- France's buttons recall the high commissioner or send rice. Vietnam's restrain the militias or send its president to Paris.
- June 1946: a republic in Saigon, or the vote on the south (70% that it joins). September: the conference.
- From November, or sooner at 5 or less, 35 or less brings the customs clash, at most once in six months. France can still
  share the customs house or send a civilian, and Vietnam can still yield or write to Washington.
- From October, 70 or more brings a treaty offer.
- After 21 months with neither, the entry closes with a two-year truce and nobody's borders move.

On paper, with the AI's option weights and guessed odds for its buttons, 6,000 runs of the talks gave a war in 40% to 65% of games
while the left sits in the French government, and 70% to 85% without it, more with generals. The rest are mostly no settlement or
a treaty. The range is how often the AI looks at the buttons, which nobody has measured. It leaves the high commissioner and
the rice alone until the first clash, as Paris did.

The twenty-third to twenty-fifth test games all closed without a war. In the twenty-fourth Vietnam did choose to fight, and
then backed down while the play still ran, so French terms were enforced in October 1946 without a shot. In the twenty-fifth
it gave way to the ultimatum itself, which the AI does about once in thirteen times (once in eighteen since). In the
twenty-third the log only says that there was neither a war nor a treaty.

## The war

Vietnam opens the play `dp_te_vietnam_war`, built like the main mod's `dp_te_independence_war`. Its goal is the south;
France's is Vietnam as a protectorate. Occupation enforces neither. A
hidden event the next day turns the play into a war (`te_late_start.32`), as in China and Korea. Vietnam first chooses the hills
or the cities. It regains 10 war support a month while less than a quarter of its land is occupied, or 60% from the hills. France regains 15
in a month that starts at 40 or less, for four years, or six once America pays, while it holds the south and less than a quarter of it
is occupied. Without that, war support drained by itself: in six test games France was driven out after 20 to 29 months, though none of
Vietnam's land was ever occupied, and most of the table below never came. One other ended in a division, after 20 months. The figures are guesses taken from China's war. France's is unplayed.

| Months | Who | What |
|---|---|---|
| 12 on | either | The button Propose a Conference, once a year |
| 18 | France | Bao Dai's State of Vietnam, a conference, or neither |
| 24 | communist great and major powers, and a communist China | Arms, recognition or nothing, if Hanoi's government is communist |
| 26 to 36 | United States | Pay, press for a conference, or stay out |
| 48, or 12 at a war support of 25 or less | France | A conference, a new plan, or Saigon's own army. Again every 18 months |

At a conference France offers the 17th parallel, leaves altogether, or walks out, and Vietnam can refuse the line. An
armistice ends the war at once (`end_play`), and the map changes the month after. If the war should go on, both goals are
removed and both sides' war support goes to the bottom.
Two years after a division the south decides about elections.

## The map

- **The State of Vietnam** is French Indochina itself, changed to vanilla's unused tag `DAI`, so that its army and its part
  in the war carry over. Cambodia becomes a protectorate of its own (`CAM`) first.
- **The 17th parallel** cuts `STATE_ANNAM`: the eight provinces whose center in `data/province_centers.csv` lies south of 17°
  go south, and so does all of `STATE_MEKONG`.
- If the south joins Hanoi while France stays in Cambodia, what is left is called French Cambodia.
- Laos stays independent, as it starts, and has no part in this.

## Sanity checks

The monthly step tests that France and Vietnam exist and are nobody's subjects and that France still holds Indochina. If
not, or if the two are in another war with each other, the chain closes without a word (`te_vietnam_end` 6). Every event
tests the same again. `te_awaits_scripted_settlement` keeps the AI from freeing Indochina while the question is open.

## What was simplified, and sources

- The southern vote and the elections of 1956 never took place, so their outcomes are guesses: 70% for joining, and a win
  for Hanoi.
- The customs clash of November 20, the bombardment of November 23 and the war of December 19, 1946 are one choice each for
  France and Vietnam, a few weeks apart. The Élysée Accords (March 1949) and the State of Vietnam (July 1949) are one event.
- From memory: the 15,000 French troops for five years in the agreement of March 6, 1946, and the communist powers'
  recognition of Hanoi in January 1950.
- [Indochina 1946](https://www.vietnamgear.com/Indochina1946.aspx) for the agreements of February 28, March 6 and September
  14, the Republic of Cochinchina and Fontainebleau; Wikipedia's
  [Haiphong incident](https://en.wikipedia.org/wiki/Haiphong_incident),
  [State of Vietnam](https://en.wikipedia.org/wiki/State_of_Vietnam) and
  [Émile Bollaert](https://en.wikipedia.org/wiki/%C3%89mile_Bollaert) for the rest.
