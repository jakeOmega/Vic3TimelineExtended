# Who gets the first jobs

As a new game starts, the buildings of each state are staffed at once from people who have no profession yet. Who is left over stays without work for months.
This says how the game picks them, what it does to minorities and elections, and how to see it in a save. It was found in the 2026 start, but the first
hiring is the game's own, so any start whose pop files give no professions can have it. How people are hired, quit and move once the game runs is another study.

**In short:** the largest groups are hired first, one group (a culture and a faith) after another, until the jobs run out. The last ones get nothing.

Evidence: test game 33 (62e8582c; saves of February 1 and July 1, 2026) and the test game `te_firstjobs` (same people, played December 31, 2026; saves of January 2 and
February 1).

## Shown

- **It is over by January 2.** By then the shares of every culture with a job are what they are on February 1, within about two points, and mostly in July too.
- **People left over are peasants a week later.** On January 2 many are still laborers without a workplace. By January 8 they are peasants. This isn't a loss of
  jobs: nobody who had work lost it.
- **The order is by group, not by culture alone.** Georgia in game 33, in the order of the pop file, thousands of people:

  | Group | People | With a job |
  |---|---|---|
  | American, Protestant | 5,019 | all |
  | African American, Protestant | 2,978 | all |
  | African American, no religion | 913 | all |
  | American, no religion | 896 | 37% |
  | Mexican, Protestant | 741 | none |
  | American, Catholic | 659 | none |
  | Caribbean, Protestant | 265 | none |

  Worldwide, where two neighbors in the file differ by more than 30 points, the earlier and larger one is better off in 774 of 882 cases.
- **It isn't discrimination laws, schooling or skills.** Georgia's African Americans have work and its American Catholics don't. Ohio's African Americans don't. Literacy is the same.
- **Opening some people as peasants doesn't make them stay peasants** (`te_firstjobs`: nine in ten of the expected jobless, the same share of every group,
  with `pop_type = peasants`). The first hiring took them too. Where they were under 40% of a state's jobs, nearly all of them were hired, whatever their culture, and as everything from
  laborers to engineers. The people without a profession were then hired by the old order, so the gap came back.

## What it does

People with a job on February 1, in %:

| | Game 33 | `te_firstjobs` |
|---|---|---|
| United States: American / African American / Mexican | 95 / 73 / 77 | 94 / 72 / 80 |
| Germany: German / Turkish | 92 / 41 | 90 / 51 |
| Britain: British / Scottish / Punjabi | 93 / 61 / 27 | 93 / 63 / 32 |
| Canada: English / French Canadian | 85 / 48 | 84 / 50 |
| Brazil: Brazilian / Afro-Brazilian | 58 / 12 | 58 / 13 |
| Russia: Russian / Tatar | 63 / 8 | 62 / 16 |

- **Votes.** American peasants back the Democrats' groups at about 5%, African Americans at work at 82%. Worked out on game 33's July save, spreading the jobless evenly over cultures moves the
  Democrats from 47.3 to 49.4% of the two parties' votes (49.2% in 2024), and African Americans' support from 63 to 72%.
- **The rest** follows from having no job: low living standards, and a minority that seems to be kept out by law when it isn't.

## Not known

- Whether the order is by size or by place in the file. Every pop file of this start lists its groups largest first, so the two can't be told apart.
- Why people opened as peasants are hired first up to about half of the jobs and hardly beyond.
- Whether equal groups written on separate lines are joined before the first hiring.

## How to see it in a save

`tools/read_first_jobs.py SAVE USA` lists a country's cultures with their share in work, as peasants and with neither; add a state (`GEORGIA`) for its groups by faith. The
save must be plain text. By hand: a pop with a `workplace` has a job, unless its `type` is `peasants` (their workplace is the subsistence farm); people are `workforce` plus `dependents`; `location` is the state.
Take January 2 or later, and compare with the order in `common/history/pops`.

## Two ways still to try

Neither has been played. Both only change how the pop files are written, for every country alike.

1. **Slices.** Cut each group into equal slices of one size for the whole state, and write them in turns. A queue by size or by place then reaches every group.
   It fails if the game joins equal groups first.
2. **Mark those who should work.** Outside a state's largest culture, open the share that should have a job as peasants, up to 40% of the state's jobs. The test shows these are hired first.
