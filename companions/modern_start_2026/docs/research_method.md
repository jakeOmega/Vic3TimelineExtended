# Research under way

Twelve countries open the campaign with part of the research done on a technology, most of them on ones they lead in. `data/research.csv` has the rows and
`tools/build_research.py` turns them into points; `build_research.py report` prints both. Not yet seen in a game.

- **How:** `add_technology_progress` as the campaign opens. It takes points, written out, so the tool works them from the era's cost
  (450,000 in era 10, 800,000 in era 11). A country has to hold what the technology needs, or the game adds nothing: the tool checks that.
- **What the game shows can be less.** A technology costs a quarter more for each one of the era before that the country lacks in its category
  (`TECH_AHEAD_OF_TIME_PENALTY_FACTOR`), so China's and Russia's 40% of Advanced Fission shows as about 27% until they fill in era 10. The points are all there.
  `build_research.py report` lists both shares.
- **Which technologies:** ones that no country had finished on January 1, 2026 but some had in use or on trial. Generative AI is the
  one exception, as the United States and China open with it: they made 59 and 35 of 2025's notable models, against South Korea's 8.
- **Which countries:** the leaders, by a published count or a plain first (on sale, on the grid, approved).
- **The percentages are judgments**, not measurements: 35 to 40 where it is in daily use or running at full scale, 20 to 30 where there are products,
  a clear lead or notable models, 10 to 15 where there are prototypes, patents, money or a permit to sell. None is over 40, and the tool allows no more than 50.
- **ITER's members have what it has taught them.** Three fifths of it are paid, so two of the main mod's four steps of research on Fusion Power are behind them, by how much of
  its part each has paid for the size of its economy ([organizations_method.md](organizations_method.md)). That is 7.5% for France, Germany, Japan, South Korea and Russia, 2% for the United States
  and 1.5% for China, on top of their 10% for private money. India, Italy and the other members lack Directed Energy Defenses and have nothing from it yet.
  `tools/build_systems.py` works the steps out, and a test holds these rows to them.
- **China gets no head start on AI Agents**, though it could: the United States has led there (Jake, 2026-12-31).
- **Left out because a country lacks an earlier technology in this start:** Universal Digital
  Identity for India (no Cybersecurity), Humanoid Robotics for China and the United States (no AI Agents), and Autonomous Weapons for Ukraine (no JADC2).

## The pace

In the twenty-fifth test game, between February and December 2026, the United States put 3,155 points a week into what it was
researching, China 4,199, France 2,145, Russia 1,263 and Britain 767. At that pace:

- An era 11 technology takes the United States almost five years and China three and a half. With 40% done, AI Agents and Autonomous
  Vehicles would each take the United States about three more years, so the first can't be finished before late 2028, and only if it is researched
  from the first day.
- Advanced Fission and Quantum Communications for China are the nearest, at 2.2 years each. The tool refuses a row with less than a year of research left.
- All of the United States' rows together are about eight years of its research, and all of China's 5.6. That
  is spread over era 11's 23 technologies, about 110 years of research for the United States at that pace.

So growth in the first year should not change. Later the head starts bring what AI Agents and Autonomous Vehicles unlock some two years sooner.
Whether the AI prefers a technology it has begun isn't known: in that game it kept to the one it had chosen on the first day, whatever firms added elsewhere.
In the thirtieth, the first with head starts, none of the eleven countries was researching one of them in February, July or September.
For countries behind in era 10 the game's own AI also counts the penalty against a technology (`TECH_COST_PENALTY_FACTOR`).

## China's software

Generative AI unlocks a method that doubles what a software company makes, 600 digital assets a level instead of 300. China opens with 472 levels, still on
Cloud Computing, because the buildings were planned before it had the technology. If all of them changed over at once, the world would make 28% more. The AI won't:
it looks for new methods rarely (`PRODUCTION_METHOD_CHANCE_TO_CHANGE` in `common/defines/`), and in the twenty-fifth test game 3.4% of China's buildings changed any
method between February and December. A player can change over on the first day and will find the price falling.

The next run of `build_economy.py` will plan China on the new method from the first day: 241 levels for the same software in a trial run. It rewrites building files
of most regions, so it wasn't committed with this change.
The thirtieth test game had that plan: China opened with 240 levels, all on the new method, and had 265 in September.

**To watch in the next game:** `TE_SELF_CHECK modern_start_research` in February, which names any row that is missing. In the
thirtieth game it named twelve that were there, because it left out the penalty for technologies ahead of their time.
