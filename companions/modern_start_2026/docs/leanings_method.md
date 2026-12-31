# How the American states lean: the method

`data/us_leanings.csv` gives the fifty states and the District of Columbia the votes of November 5, 2024, for the two large
parties, and a leaning. `tools/build_leanings.py` checks it and writes the game files.

## Why

The game knows a person's job, wealth and schooling, not where they live. So states differed almost only by how rural they are:
in the February save of test game 25 the Republicans had 67% in Vermont, 65% in Colorado and 60% in Illinois, and 63% in West
Virginia. The whole country was 55 to 45 for them, and 59 to 41 by December.

## What a leaning does

- It multiplies the pull of the Trade Unions on the state's people and divides that of the Petty Bourgeoisie: the largest group
  of each party (`data/parties.csv`). At 1 nothing changes. It is kept between 1/6 and 6.
- It acts on whom people support, so a pop's job, its wealth, leaders and events still count, and so do votes, clout and law.
- `common/interest_groups/zz_te_ig_attraction.txt` replaces the main mod's file of that name, with one term more in each group.
  Run the tool again when the main mod's changes; the test says when. No other country's people have a leaning.
- Each year it moves 7% of the way to 1, so half is gone in about ten years. A state that changes hands loses it.
- It goes with the groups, not the parties: should the unions leave the Democrats, their states follow the unions.

## The numbers

- **The aim** is each party's share of the two-party vote for president in 2024, the last election before the start. The
  Republicans had 50.7% of it.
- **The leanings** are fitted (`build_leanings.py fit`) so that the average of three saves of test game 25 (February, July and
  December 1, 2026) meets the aim. A save lists how many of each pop back each group. Fit again when the parties, the
  professions or the pull of the groups change much; the saves must come from a game without leanings.
- Worked out on those saves: a state is off its aim by 3 points on average in February and by 2 in
  December. The country as a whole opens at 48% Republican and stands at 52% in December.
- **Out of reach:** Iowa, Nebraska, Vermont and the District of Columbia, where many people can't back the unions at all, as
  farmers can't. Iowa comes out 5 points short of the aim, Nebraska 10, Vermont 10 in February and 16 in December, when it is a
  tie, and the District 13 to 23. The others keep their real winner, or are close.
- Close states can fall to either party, as they should.
- Territories have no leaning: they don't vote for president.

## Fitting again, or doing without

When the main mod changes what draws people to the groups, leanings fitted before it count the same thing twice.

1. Play a game with the new pulls and no leanings, and save on February 1, July 1 and December 1. A test mod loaded last does it: one
   file, `common/scripted_effects/te_modern_start_leanings_table.txt`, whose `te_modern_start_us_leanings` sets nothing. The self-check
   below will then most likely read BROKEN.
2. `build_leanings.py review SAVE...` prints how far each state is from 2024 by itself, how much of that is the map and how much the
   whole country, and the leaning left to fit. It changes nothing.
3. If the states are close enough, drop the leanings. If not, `build_leanings.py fit SAVE...`, then `build_leanings.py`.

To compare with, test game 25, before the new pulls: on February 1 the average state was 7.5 points off, weighted by votes, and 37 of 51
had the right winner; on July 1, 10.8 points and 32. With the leanings, test game 30 was 2.3 points off on February 1 (50 of 51) and
3.4 on July 1 (47).

`review --leanings` takes the table's leanings out of a game that had them. It is a rough look only: from game 30 it gives states that
differ from game 25's by 6 points on average in February and 4 in July, some of it because the two versions differ. In February it takes
out too much, most likely because people hadn't all moved yet.

## The last election's date

The game counts a first vote in every country on the day it starts and dates it so. No effect sets the date of the last election,
only the next one's (November 7, 2028). So the panel says January 1, 2026, and the result is what the people of 2026 would
vote, now close to 2024's.

## The check

`TE_SELF_CHECK OK|BROKEN modern_start_leanings` on February 1, 2026: the unions are stronger in Vermont than in Wyoming, which is
the other way round without leanings.

## Source, December 31, 2026

[2024 United States presidential election, results by state](https://en.wikipedia.org/wiki/2024_United_States_presidential_election)
(Wikipedia).
