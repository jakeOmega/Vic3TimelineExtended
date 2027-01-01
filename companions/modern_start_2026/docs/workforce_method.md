# How many people work, 2026: the method

**In short:** on this start's map one worker stands for about 1.6 people at work. So the world keeps about 25 workers to 100 people, which is what its jobs are
planned for, instead of drifting to 41. Not yet played.

## Why

Every country opens with 25 workers to 100 people (the game's `WORKING_ADULT_RATIO_BASE`), and `tools/build_economy.py` sizes the jobs for that (`WORKING`).
From 2027 the main mod's census steers each state toward the share really at work, by ages, laws and schools: 41 for the world. In the long
test game (January 2026 to February 2031) workers grew by 51%, jobs by 6%. By 2031, 22% of the world's workers had no work, and America's peasants had gone from 12% to
35% of its people. The 1946 start met the same thing, at 25 to 34, and opens at 30 instead.

## Is it automation?

No, not in the long test game (February 2026 to January 2031). Asked because machines taking over work could have been a good reason for the missing jobs.

| Million | World | United States | China | India | Nigeria |
|---|---|---|---|---|---|
| More workers | +1,052 | +58 | +188 | +220 | +28 |
| of them from a higher share of people counted as workers | +972 | +42 | +172 | +205 | +24 |
| Jobs outside subsistence farms | +57 | +8.9 | +2.1 | +16.8 | +0.5 |
| of them from methods that need more or fewer people | -5 | +0.9 | +1.8 | -0.6 | 0.0 |
| Without work in 2031 | 681 | 3 | 113 | 157 | 20 |

- **Methods cost about 5 million jobs**, most of them in medicines. Town centers and power plants took on more people per level.
- **Robotic and AI-run methods hardly spread.** They ran in 3.5% of the levels that can have them (weighted by GDP) in 2026 and 4.6% in 2031. America went from 4.6% to 7.3%, mostly new aircraft
  works. China stayed at 2.6%. India, Nigeria, Brazil and Indonesia don't have the technology, and a quarter to a third of India's, Brazil's and Indonesia's workers are idle.
- **It is the laborers.** 596 of the 681 million are laborers, more than half of all laborers; engineers, machinists and clerks are at 12 to 15%. New workers start there when farms are full. That alone
  wouldn't rule automation out; the methods and the countries do.
- **Jobs never created** are harder to pin down. If output per job had stayed as in 2026, the same output would have needed about 280 million more. That counts companies' bonuses, booms and
  larger sites as well as methods, so it is the most that productivity of any kind can explain, and under a third of the extra workers.

**This change doesn't hide automation.** It touches only how many people look for work. A method that needs fewer people still cuts jobs, and those workers
still go idle. The main mod's Displaced Workers also counts a switch by the unemployment around it, so with a fifth of the world idle from the start's own mismatch, every switch would look worse than it is.

## What it does

`common/script_values/zz_te_modern_start_workforce.txt` gives this start its own `te_demog_wf_target`: the main mod's, times 0.61. That is 25 over 41, the
people-weighted mean of the census's aims by `tools/build_ages.py report`. `test_modern_start_workforce.py` fails if the two drift apart.

**It flattens nothing.** Every country's aim is multiplied by the same number, so a law, a pension age, a school or an aging people still moves a country's workforce by the
same percentage as in the main mod. India still has 1.13 times China's share, Brazil 1.76 times Congo's. In points the gaps are six tenths as wide. Pensions, health costs and the panel's working ages use the real figures, as before.

Countries still drift from 25 by what they really differ. Jobs are planned at 25 everywhere, so Brazil and Mexico get a fifth more workers than planned for and
Congo and Nigeria fewer.

## Over the long run

The main mod's own census model (`scripts/analysis/demographics_model.py`), run for every country, without migration and with today's laws. Its "without" column gives
34.6 for 2031, and the long test game had 36.4.

| Workers to 100 people, January | 2026 | 2027 | 2028 | 2029 | 2031 | 2036 | 2046 |
|---|---|---|---|---|---|---|---|
| World, without | 25.0 | 26.4 | 28.7 | 30.8 | 34.6 | 40.5 | 41.4 |
| **World, with** | 25.0 | 26.4 | 25.8 | 25.5 | 25.3 | 25.4 | 25.2 |
| United States | 25.0 | 26.8 | 26.4 | 26.2 | 26.1 | 26.2 | 26.6 |
| China | 25.0 | 26.0 | 25.2 | 24.7 | 24.1 | 23.5 | 21.8 |
| India | 25.0 | 26.5 | 27.0 | 27.2 | 27.4 | 27.5 | 27.4 |
| Brazil | 25.0 | 26.8 | 28.7 | 29.8 | 30.6 | 31.1 | 31.3 |
| Nigeria | 25.0 | 26.5 | 24.3 | 23.5 | 23.3 | 24.7 | 26.0 |
| Congo | 25.0 | 26.1 | 22.6 | 20.3 | 19.0 | 19.8 | 21.1 |
| Germany | 25.0 | 27.0 | 26.6 | 26.3 | 25.9 | 25.3 | 25.5 |
| Japan | 25.0 | 27.0 | 26.5 | 26.0 | 25.6 | 25.5 | 24.5 |

So the world's share stays for good, and countries settle within about ten years. In 2031 every country stands between 15 and 33, and eight in ten between 19 and 30.

**The rise in 2026 stays.** In the first year the laws' plain bonuses still pull, as the census hasn't taken over yet. That adds about 1.5 points, and the census takes it back from 2027.

What should follow by 2031 (worked out, not seen):

- **Work.** About 2.2 billion workers, not 3.1. With the long game's jobs, and farms holding as many as in 2026, about one in twenty would have no work.
- **Dependents.** Three to each worker, as at the opening. Without the change there were 1.7.
- **Incomes.** Pay comes from jobs, and there are as many of them, so a country's pay hardly changes. It is shared among fewer grown-up workers and
  more dependents, who buy half as much as a worker. So people want about 8% less than they did in the long game, and each household on a wage has more mouths
  on it than there, but no more than on the first day. Fewer jobless to pay for, where laws do.
- **Prices.** That 8% less demand grew over four years and may have held prices up in the long game. So GDP could grow more slowly, perhaps by a point a year.
  This is the least certain part.
- **Births and deaths.** To move the workforce fast, the census replaces up to 2% of a state's people a year, with extra births and as many extra deaths. In
  the long game nearly every state did, every year. Here that fades by 2029.

## What a test game can show

**A year to January 2027 can't show the effect.** The census first acts on its target in 2027, state by state. In such a game read only:

- `TE_SELF_CHECK modern_start_workforce_scale` in February 2026: OK means this start's target is the one in force, in America's and India's capitals.
- `idle=` in the census lines. It multiplied the engine's figure by four, as one person in four worked. Now it uses each state's own count, so it stays right later.
- The `TE_MODERN_START workforce` lines: about 0.25 in February. They show each country's last count, so they trail the map by up to a year.

**To July 2027** about half the states have had their first census, and a save shows it: their `te_dg_mw` near 0, where the long game had 0.7. **To January 2028** the
world's workers in a save should be near 26 to 100 and falling (29 in the long game). `TE_SELF_CHECK modern_start_workforce` reports in January 2029.

## The later alternative: open at the real share

Open everyone at about 0.42 and plan jobs for it, as the 1946 start does at 0.3: the define, `te_demog_k_working_adult_base`, `te_unemp_k_wf_share_fallback` and `WORKING` together.

- **For:** the map's workers would be real people at work, and no text has to explain a scale.
- **Against:** about 70% more jobs at six tenths of the output each, so every building count, wage and price is planned again and every test game so far stops being a guide.
  One number for all still leaves Congo at 29 and Brazil at 50. This file goes when that comes.
