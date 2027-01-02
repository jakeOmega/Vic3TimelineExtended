# Old companies that open prosperous, 2026: the method

A company gives its whole country a bonus once its prosperity reaches 100: Google's is 20% more software and 10% more digital access. The game
opens every company at 0 and raises it by 1 a week at most. So in the long test game none of this start's companies had its bonus until late
November 2027, when 36 got theirs in the same week. America's output rose 17% in a month.

Firms such as Google and Toyota were at their height on January 1, 2026. So the large ones have their bonus from the first day, and
`build_economy.py` counts it: with the same bonuses, fewer factories make what the country really makes.

## Why not the game's own setting

No effect can set a company's prosperity. How fast it rises is in the game's defines, which are read once as it loads, so a fast rise
couldn't be turned off after the first weeks. Companies founded later would prosper in months too, and the jump would only move to early 2026.

## Which companies

`data/old_firms.csv` has every company that opens with 10 levels or more: 67 of the 83. There was a gap below them: the smallest had 13 (BAE Systems came in at 10 with the plan for oil), and
the next 9. A line at 17 or 18 would change with each new plan, because several companies stand close to it.

**62 get their bonus.** The other five don't, because they hardly earn anything in this start, whatever the real firm is like:

| Company | What the long test game showed |
|---|---|
| Biocon | Earned 1 to 5 a year for each worker, where most of the others earned 50 to 1,000. Its prosperity turned down after a year |
| CATL | Earned 5 to 18. Its prosperity stopped at 27. The real firm thrives, but the start has no battery works, so CATL owns chemical plants. China's kept 740 a week for each level after paying for their goods, on January 1, 2028. Germany's kept 4,400, and those of America, Japan and South Korea 7,000 to 8,700: China's run on the oldest way of handling their batches, by hand |
| OCP (Morocco) | Earned nothing for most of the time, and closed 21 of its 31 levels |
| PDVSA | Its prosperity stopped at 27. The real firm is a wreck too |
| SOCAR | Earned 2 to 26. Its prosperity stopped at 15 |

Prosperity climbs toward a target: a point for each fully staffed level, up to 75, and up to 100 for what its workers earn next to the
world's average. Twenty-two of the 62 had not got their real bonus by January 2028:

- **Short of 100 for good, by what they earn:** the National Iranian Oil Company (85), Rosatom and Petrobras (84), the Turkish Petroleum Company, which stands
  for Iraq's oil (83), El Águila, which stands for Pemex (76), and Pirelli (74). They have many wells or plants, and little income from each.
- **Further short:** the Nederlandse Petroleum company, which stands for Pertamina (68), Airbus (67, still rising), Infosys (62), Ericsson (61), BAE Systems (46),
  Philips (55), San Miguel (50) and Norinco (42).
- **Only slower:** Rolls-Royce and Bayer (74), Klabin (90), Reliance and ASML (92), SAP (96), Eni (97) and LKAB (99).

They keep their bonus as long as they don't fail by the rule below.

## How long it lasts

`te_modern_start_old_firms.txt` checks each once a month. The bonus ends when

- **the real one takes over.** At a prosperity of 98 and rising, because the next point or two come before the next check. So a country is without
  either for about two weeks, or has both for as long;
- **the company is gone** from that country;
- **it fails:** its prosperity is below 75, and has been no higher for half a year. 75 is where the game takes the bonus from a prosperous
  company. So one that settles between 75 and 100 keeps it, as it would if it had prospered before.

There is no time limit: a company rises to 98, settles above 75, or fails.

The bonus is a modifier equal to the company's own `prosperity_modifier`, written by `tools/build_old_firms.py`, and a test compares the two. It goes to
whichever country has the company.

**What stays as it was:** the company's window shows its real prosperity, which still climbs from 0. What asks the game whether a company is prosperous, such
as prestige goods and the space race, waits for the real one. A flagship that doesn't stand yet can be built from the first day,
because the room for it is part of the bonus.

## What the log says

| Line | Meaning |
|---|---|
| `TE_SELF_CHECK OK modern_start_old_firms` | Each has its country as the campaign opens |
| `TE_MODERN_START old firm handover X … real=soon` | The stand-in ended, at the prosperity shown |
| `TE_MODERN_START old firm real bonus X months_without=0` | The real one came, and how many checks passed in between |
| `… handover X … real=yes` | The real one was there first: both counted for up to a month |
| `… old firm gone X`, `… old firm failing X` | The other two ends |

Not seen in a game yet.

## What it changes in the plan

By `estimate_economy.py`, not a game, with and without the bonuses: output stays within 2% in America, China and Japan, and fewer people make it. 85% of
America's workers have a job (88% without), 56% of Japan's (60%) and 42% of China's (43%). America opens with 289 levels of chip works instead of
about 420, and 136 of software instead of about 220. The rest are subsistence farmers. In Japan that is far more than the real
country has: how many jobs a rich country's output should give is the next question for the economy.
