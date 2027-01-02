# Who gets the first jobs

As a new game starts, the buildings of each state are staffed at once from people who have no profession yet. Who is left over stays without work for months.
This says how the game picks them, what it does to minorities and elections, and how to see it in a save. It was found in the 2026 start, but the first
hiring is the game's own, so any start whose pop files give no professions can have it. How people are hired, quit and move once the game runs is another study.

**In short:** people who open with a profession (`pop_type = engineers` and so on) get that profession's jobs first, largest group first. People without one count as laborers, peasants come last, and
a building takes only about six groups for each profession. So where groups are mixed, a pop file that names no professions leaves the small ones without work, or with one kind of it.
`tools/first_jobs.py` therefore opens everyone who should have a job with a profession, in the state's own mix, and everyone else as a peasant. Who should have one follows from real
employment figures by one rule for the world.

Evidence: test game 33 (62e8582c; saves of February 1 and July 1, 2026), the test game `te_firstjobs` (same people, played December 31, 2026; saves of January 2 and
February 1), `te_firstjobs2` (January 1 to 9, played the same day; save of January 2), test game 35, and `te_firstjobs3` and `te_firstjobs4` (January 1 to 9, played
January 1, 2027; saves of January 2 and 8).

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

## What four more tries showed

| Kind of start | Played in | Who has a job | Which jobs |
|---|---|---|---|
| The smaller groups' workers as peasants, the rest without a profession | test game 35 | as meant, to within 0.7% of all people, and it lasts to December | **unfair:** 49% of African Americans with work are engineers and 4% laborers, 10 and 56% of Americans |
| Workers with a profession, the jobless without one | `te_firstjobs3` | **unfair:** American 95%, African American 78%; German 95, Turkish 51 | fair |
| Workers with a profession, the jobless as peasants | `te_firstjobs4` | nearly as meant, see below | fair |

- **The marked get the best jobs** in test game 35, because whoever has no profession yet is fitted in from the best paid down. It upsets the vote: African Americans backed the Democrats' groups at 28%
  in February, 66% without the marks. Always read the professions, not only who has work: `read_first_jobs.py SAVE USA --professions`.
- **People without a profession count as laborers,** so in `te_firstjobs3` the largest group's jobless took the laborers' jobs meant for the smaller groups.
- **Peasants come last,** unless everyone else left has no profession at all.

`te_firstjobs4` on January 8, in %:

| | With a job | Aimed at | Engineers / laborers among them |
|---|---|---|---|
| American / African American / Mexican | 91 / 80 / 85 | 86 / 81 / 84 | 18, 19, 19 / 40, 39, 40 |
| German / Turkish | 91 / 88 | 85 / 84 | 17, 17 / 42, 44 |
| British / Punjabi | 88 / 76 | 82 / 77 | 17, 18 / 42, 43 |
| French / Maghrebi | 83 / 74 | 79 / 74 | 17, 18 / 40, 43 |
| English Canadian / French Canadian / Punjabi | 67 / 61 / 71 | 63 / 61 / 53 | 23, 22, 19 / 39, 38, 56 |
| Russian / Tatar | 61 / 52 | 56 / 52 | 20, 20 / 38, 39 |
| Brazilian / Afro-Brazilian | 49 / 38 | 47 / 37 | 10, 10 / 55, 55 |

## About six groups to a building

- **Shown by `te_firstjobs4`, January 2.** In New York the six largest groups of laborers and the next one were hired whole, parts of one more, and eight had no work, while a fifth of the town center's posts stood empty. Of 226 states with
  more than six groups of laborers, 47 left over 3% of the laborers' jobs empty with laborers idle beside them. Hardly any building has more than seven groups in one profession. A week later the idle
  are peasants, and the largest group's people have part of their jobs: 100% of New York's Americans had work and 69% of everyone else.
- **Laborers do come before peasants otherwise.** In the 475 states with up to six groups of laborers, 0.5% of those who opened as laborers were without work on January 2. In the 226 with
  more it was 3.5%, 29.7 million people with their families, while others, above all the largest groups' peasants, took laborers' jobs for 16.6 million. Hence at most six groups of laborers, below.
- **It matters where one building has most of a profession's jobs.** That is the town center for laborers and clerks. Engineers, machinists and shopkeepers are spread over many buildings, and 11, 9 and 13 of about 220 states show it.
- It may be a limit on groups or on hiring steps. The defines name nothing of the kind.

## How the tool shares them out

1. `data/jobs.csv` has the part of each state's people who live off each profession, measured on February 1 of the long test game of 53eaf1041 (#3618's economy; `first_jobs.py --measure SAVE`). A save
   of January 2 or February 1 will do: in test game 37 the two differ by 0.4% of a state's people on average. **Measure it again when the buildings
   change much,** or the largest group gets what is missing. A state that the save no longer has keeps its old row: in that game South Yemen had lost its last piece of Yemen by February.
2. `targets()` works out how many of each group should have work, by the rule above.
3. Each group gets the state's mix. A profession with under 1% of the jobs goes to the largest group alone, which keeps the files short.
4. With more than six groups, laborers and clerks go to six: the largest faith of each of the largest cultures, on behalf of its whole culture. Then the numbers are evened out until every group has
   its jobs and every profession its people.

States with one culture, or without jobs in `jobs.csv`, name no professions, as before.

**Played** in a game of e00e2b22, January 1 to July 2, 2026. On January 2, 85% of Americans, 80% of African Americans and 84% of Mexicans had work, and the three hold the same kinds of
jobs: 35 to 37% are laborers and 15 to 16% engineers. It lasts, with a slow drift: in July 85, 77 and 82% have work.

**Played again** in test game 41 (5f958031, with jobs measured anew): on July 1, 2026, 88% of Americans, 79% of African Americans and 84% of Mexicans had work (89, 81 and 86% on January 2).

**What it gives,** as opened on #3618's economy: American 85% with work, African American 80, Mexican 83; German 84, Turkish 84; British 85, Anglo-Canadian 71, French Canadian 70. Engineers are within six points and laborers
within twelve between the groups of a country named here. **Judgment, and a weakness:** the smallest groups of mixed states have hardly any laborers. New York's Chinese are mostly clerks and engineers.

## Not known

- Why people opened as peasants are hired first when everyone else has no profession, and only up to about half of the jobs.
- What exactly stops a building at about six groups.
- Whether the first months' moves between states undo part of it.

## How to see it in a save

`tools/read_first_jobs.py SAVE USA` lists a country's cultures with their share in work, as peasants and with neither; add a state (`GEORGIA`) for its groups by faith. The
save must be plain text. By hand: a pop with a `workplace` has a job, unless its `type` is `peasants` (their workplace is the subsistence farm); people are `workforce` plus `dependents`; `location` is the state.
Take January 2 or later, and compare with the order in `common/history/pops`.
