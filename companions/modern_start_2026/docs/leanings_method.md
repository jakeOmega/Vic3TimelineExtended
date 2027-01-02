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
- Each year it moves 7% of the way to 1, so half is gone in about ten years. A state that changes hands loses it, but not one held by rebels in a civil war.
- It goes with the groups, not the parties: should the unions leave the Democrats, their states follow the unions.

## The numbers

- **The aim** is each party's share of the two-party vote for president in 2024, the last election before the start. The
  Republicans had 50.7% of it.
- **The leanings** are fitted so that the average of two saves of the first jobs rule's own test game (e00e2b22, February 1 and July 1, 2026) meets the aim. That game
  had no leanings, and it did have the main mod's pulls of schooling, minorities and faith, skills by each state's graduates and [the first jobs rule](first_jobs.md). Fit
  again (`build_leanings.py fit`) when the parties, the professions, the economy's jobs or the pull of the groups change much.
- Worked out on those saves, the average state is off its aim by 1.2 points in both months, weighted by votes, and 49 of 51 have their real winner. The country as a whole
  stands at 49.5% Democratic in February and 48.9% in July, where 2024 had 49.3. **Not played yet with these leanings.**
- **They are a little smaller again.** A state's leaning is 1.54 times on average, up or down. It was 1.6 with the fit to test game 33 and 2.1 with the one to game 25.
- **Out of reach:** Vermont and the District of Columbia, at the limit of 6. Vermont comes out 12 to 13 points short of the aim and is still Democratic, the
  District 10 to 11 short.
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

How far the game was from 2024 by itself, weighted by votes, and how many of 51 had the right winner:

| Test game | February 1 | July 1 | September 2 |
|---|---|---|---|
| 25, before the main mod's new pulls | 7.5 points, 37 | 10.8, 32 | |
| 33, with them | 7.4 points, 32 | 6.4, 34 | 6.2, 33 |
| e00e2b22, with skills by graduates and the first jobs rule too | 6.1 points, 37 | 5.3, 36 | |

With the old leanings, test game 30 was 2.3 points off on February 1 (50 of 51) and 3.4 on July 1 (47).

`review --leanings` takes the table's leanings out of a game that had them. It is a rough look only: from game 30 it gives states that
differ from game 25's by 6 points on average in February and 4 in July, some of it because the two versions differ. In February it takes
out too much, most likely because people hadn't all moved yet.

## What the leanings still stand in for

What is left of the gap in game 33's July save goes along with a few things, by regression over the fifty states (share of the variance, each line with those
above it). That a thing goes along with the gap doesn't mean that modeling it closes the gap:

| | Goes along with | In the game | In reality |
|---|---|---|---|
| Schooling | 41% | its pull ranged from 0.29 to 0.37 | 24 to 48% of a state's adults have a bachelor's degree |
| Farming | 63% | too many farmers and peasants in the north: 27% in Vermont, 23% in Oregon | 1 to 3% |
| Faith | 68% | the Devout and the clergy hardly differ by state | weekly worship ranges widely |

**In the game of e00e2b22** (not by regression) the country opens at 52% Democratic without any leaning, and what is left is mostly the map. The South and the plains are too
Democratic (Wyoming by 20 points, Oklahoma 17, Florida 13, Alabama 11), Vermont and the District 31 points too Republican, Delaware, Rhode Island and Oregon 9 to 12. Jobs still
weigh in: 11 to 13% of supporters are peasants, and 9% of those in February and 1% in July back the Democrats' groups. African Americans are at 60% in both months.

Besides those, in game 33 African Americans backed the groups of the Democrats at 57%, where about 86% voted so (the District, Maryland, Delaware); Cuban Americans count
as Caribbean and back them at 66% (Florida); and residents without citizenship count like voters (Texas).

**Schooling has been tried.** With each state's skills by its graduates the pull ranges from 0.19 to 0.43 in the states and 0.53 in the District. Worked out on the
July save, that brings the average state only from 6.3 to 6.2 points off. Massachusetts and West Virginia move apart by 14 points
instead of 11; in 2024 it was 34. A stronger pull wouldn't do it: at two to five times the main mod's figures the states miss by more, not less. The pull acts
on five professions and on the workers of the lower strata, while in reality graduates and others differ in every line of work. The next to try
are the farmers and peasants of the north and how African Americans vote.

## The last election's date

The game counts a first vote in every country on the day it starts and dates it so. No effect sets the date of the last election,
only the next one's (November 7, 2028). So the panel says January 1, 2026, and the result is what the people of 2026 would
vote, now close to 2024's.

## The check

`TE_SELF_CHECK OK|BROKEN modern_start_leanings` on February 1, 2026: the unions are at least half again as strong in Vermont as in
Wyoming. With leanings they had 14.6% there and 6.4% in Wyoming (test game 30), without them 6.7 and 6.2% (test game 33) and 5.4 and 6.5% (e00e2b22).

## Source, December 31, 2026

[2024 United States presidential election, results by state](https://en.wikipedia.org/wiki/2024_United_States_presidential_election)
(Wikipedia).
