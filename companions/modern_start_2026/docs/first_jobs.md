# Who gets the first jobs

As a new game starts, the buildings of each state are staffed at once from people who have no profession yet. Who is left over stays without work for months.
This says how the game picks them, what it does to minorities and elections, and how to see it in a save. It was found in the 2026 start, but the first
hiring is the game's own, so any start whose pop files give no professions can have it. How people are hired, quit and move once the game runs is another study.

**In short:** the largest groups are hired first, one group (a culture and a faith) after another, until the jobs run out. The last ones get nothing. People who open as peasants are
hired before them, for up to half of a state's jobs, so `tools/first_jobs.py` opens a share of the smaller groups as peasants. That share follows from real employment figures by one rule for the world.

Evidence: test game 33 (62e8582c; saves of February 1 and July 1, 2026) the test game `te_firstjobs` (same people, played December 31, 2026; saves of January 2 and
February 1), and `te_firstjobs2` (January 1 to 9, played the same day; save of January 2).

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

## The second test: marks work, slices don't

`te_firstjobs2` tried two ways at once. People with a job on January 2, in %, against game 33:

| | Game 33 | Test |
|---|---|---|
| **Marked:** United States: American / African American / Mexican | 95 / 73 / 77 | 86 / 90 / 92 |
| Germany: German / Turkish / Polish | 92 / 41 / 65 | 86 / 88 / 89 |
| Canada: English / French Canadian / Punjabi | 85 / 48 / 0 | 65 / 47 / 72 |
| Italy: Italian / Romanian | 82 / 39 | 81 / 86 |
| Russia: Russian / Tatar | 63 / 8 | 60 / 32 |
| **Sliced:** Britain, France, Brazil, China, India | | no better |

- **Marked:** outside a state's largest culture, those who should have a job opened as peasants. The marked lines were hired almost exactly as marked.
- **It went too far,** because every group got the same share within a state, and because the largest culture's own small faiths had no marks: in Georgia no American
  without a religion had a job, and only 35,000 American Catholics did.
- **Sliced:** each group cut into equal parts written in turns. In Wales the largest group even got the fewest jobs. Why isn't known.

A simple model of the hiring says who gets a job in all three games to within 0.8 to 1.4% of the people. Peasants are hired first, largest group first, for up to half of the state's jobs, or
more if nobody else is left. Then the rest, largest group first. It is `hired()` in `tools/first_jobs.py`.

## The rule

**Outside a state's largest culture, the odds of having no work are 1.5 times as high.** It is the same number for every country and state (`ODDS`). A state's own share without work decides the
rest: with 20% out of work and a fifth of the people in smaller cultures, it is 19% of the largest culture and 26% of the others.

| Real figures | Work rate, majority / minority | Odds |
|---|---|---|
| European Union, nationals / foreigners, 20 to 64, 2025 | 77.0 / 68.9 | 1.5 |
| Germany, the same | 83.8 / 69.2 | 2.3 |
| France, the same | 76.8 / 61.5 | 2.1 |
| Italy, the same | 67.6 / 66.8 | 1.0 |
| Spain, the same | 73.5 / 67.0 | 1.4 |
| Great Britain, white / all others, 16 to 64, 2022 | 77 / 69 | 1.5 |
| United States, white / Black, 16 and over, 2025 | 59.6 / 58.2 | 1.1 |
| United States, unemployment, white / Black, 2025 | 3.8 / 6.9% | 1.9 |

Sources: Eurostat `lfsa_ergan`; the British government's [Ethnicity facts and figures](https://www.ethnicity-facts-figures.service.gov.uk/work-pay-and-benefits/employment/employment/latest);
the American [Current Population Survey, table 5](https://www.bls.gov/cps/cpsaat05.htm). **Judgment:** 1.5, the figure of the European Union and of Britain. The figures differ by country, in part
because of who the migrants are, and no figure was found for most countries, so a number for each would be guesswork. Foreigners also aren't the same people as a smaller culture.

**How the marks are chosen.** For each state, `marks()` takes the share without work from `data/jobless.csv`, works out how many of each group should have a job, and tries a few ways to mark: leave
the largest culture's largest one, two or more faiths to the order of size and mark everyone else, or leave the largest groups of all. Marks stop at 45% of the state's jobs. The way that comes nearest by the model wins.

**What it gives,** by the model on test game 34's February jobs, in % with a job:

| | Game 34 | Aimed at | Expected |
|---|---|---|---|
| United States: American / African American / Mexican | 95 / 74 / 79 | 87 / 83 / 89 | 88 / 83 / 89 |
| Germany: German / Turkish | 92 / 45 | 86 / 84 | 86 / 83 |
| Britain: British / Punjabi | 94 / 23 | 85 / 82 | 85 / 82 |
| France: French / Maghrebi | 81 / 48 | 77 / 77 | 77 / 74 |
| Canada: English / French Canadian / Punjabi | 85 / 47 / 0 | 68 / 48 / 66 | the same |
| Brazil: Brazilian / Afro-Brazilian | 58 / 12 | 48 / 40 | 49 / 37 |
| Russia: Russian / Tatar | 63 / 8 | 59 / 44 | 59 / 42 |
| China: Han / Zhuang / Manchu | 45 / 0 / 1 | 42 / 31 / 51 | 42 / 29 / 49 |

The gaps that remain come from where people live: 54% of Quebec has no work in this start, 24% of Ontario. The next test game played it: see below.
If a state has four points more or fewer jobs than expected, the marked keep their share and the largest culture takes the difference.

**The American vote,** worked out on game 34's saves by moving people of each culture and state between work and none: Democrats 49.7% in February instead of 47.6%, and 53.1% instead of 51.3% in July.
African Americans' support goes from 66 to 73%, Mexican Americans' from 57 to 65%. The states' leanings were fitted without this, so with them the average state would be off by
2.6 points instead of 2.9 in February, but by 4.5 instead of 3.0 in July. In game 33, which had no leanings, the rule alone brings it from 7.1 to 6.7 and from 6.2 to 6.0. **The leanings need a new fit**
(`docs/leanings_method.md`) after a game with this in it.

**When to run it again.** `build_economy.py` writes its pop files through `share_out()`. When the economy moves, measure the share without work from a plain-text save of a new game's first weeks
(`first_jobs.py --measure SAVE`), then run `first_jobs.py`. The marks change a state's total in work very little, so a save with marks serves too.

## Played: fair in number, not in kind

Test game 35 (January 1 to December 2, 2026; cdc28445, which has this rule and a new plan of jobs) hired who was meant to be hired, to within 0.7% of all people, and it lasts: 88% of African
Americans had work on January 2 and 84% on December 1, 89 and 84% of Germany's Turks, 79 and 77% of Britain's Punjabis.

**But the marked get the best jobs.** The game fills the professions from the best paid down, and whoever is hired first gets those. Workers by profession, in %:

| | Engineers | Shopkeepers | Machinists | Clerks | Laborers |
|---|---|---|---|---|---|
| African Americans, game 34 (no marks) | 1 | 0 | 1 | 15 | 75 |
| African Americans, game 35 (marks) | 49 | 22 | 10 | 2 | 4 |
| Americans, game 34 | 25 | 12 | 13 | 20 | 23 |
| Americans, game 35 | 10 | 4 | 7 | 15 | 56 |
| Punjabis in Britain, game 34 / game 35 | 0 / 78 | 0 / 22 | 0 / 0 | 0 / 0 | 100 / 0 |

- **It isn't new, only turned round.** Without marks, each American state's largest group is 40% engineers and its third largest 2% (game 34). `te_firstjobs2` already had the marked as engineers; it was read for
  who has a job only. Always read the professions too: `read_first_jobs.py SAVE USA --professions`.
- **It upsets the vote.** African Americans back the Democrats' groups at 28% in February, where game 34 had 66%: engineers and shopkeepers back the industrialists. Don't fit the leanings on game 35.
- **So the marks alone aren't good enough.** To be tried next (`test-mods/te_firstjobs3`): open everyone who should work with a profession of their own (`pop_type = engineers` and so on), in the same mix for
  every group of a state. Whether the game gives such people the jobs of their profession isn't known.

## Not known

- Why people opened as peasants are hired first up to about half of the jobs and hardly beyond.
- Why slices were hired out of order.
- Whether the first months' moves between states undo part of it.

## How to see it in a save

`tools/read_first_jobs.py SAVE USA` lists a country's cultures with their share in work, as peasants and with neither; add a state (`GEORGIA`) for its groups by faith. The
save must be plain text. By hand: a pop with a `workplace` has a job, unless its `type` is `peasants` (their workplace is the subsistence farm); people are `workforce` plus `dependents`; `location` is the state.
Take January 2 or later, and compare with the order in `common/history/pops`.
