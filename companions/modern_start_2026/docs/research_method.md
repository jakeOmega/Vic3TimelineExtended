# Research under way

Eleven countries open the campaign with part of the research done on technologies they lead in. `data/research.csv` has the rows and
`tools/build_research.py` turns them into points; `build_research.py report` prints both. Not yet seen in a game.

- **How:** `add_technology_progress` as the campaign opens. It takes points, written out, so the tool works them from the era's cost
  (450,000 in era 10, 800,000 in era 11). A country has to hold what the technology needs, or the game adds nothing: the tool checks that.
- **Which technologies:** ones that no country had finished on January 1, 2026 but some had in use or on trial. Generative AI is the
  one exception, as the United States opens with it.
- **Which countries:** the leaders, by a published count or a plain first (on sale, on the grid, approved).
- **The percentages are judgments**, not measurements: 35 to 40 where it is in daily use or running at full scale, 20 to 30 where there are products,
  a clear lead or notable models, 10 to 15 where there are prototypes, patents, money or a permit to sell. None is over 40, and the tool allows no more than 50.
- **Left out because a country lacks an earlier technology in this start:** AI Agents for China (no Generative AI), Universal Digital
  Identity for India (no Cybersecurity), Humanoid Robotics for China and the United States (no AI Agents), and Autonomous Weapons for Ukraine (no JADC2).

## The pace

In the twenty-fifth test game, between February and December 2026, the United States put 3,155 points a week into what it was
researching, China 4,199, France 2,145, Russia 1,263 and Britain 767. At that pace:

- An era 11 technology takes the United States almost five years and China three and a half. With 40% done, AI Agents and Autonomous
  Vehicles would each take the United States about three more years, so the first can't be finished before late 2028, and only if it is researched
  from the first day.
- China's Generative AI is the nearest: about 64 weeks if it is researched first. Chinese firms' own research gave it 78,750 points in that game, which
  could bring it to late 2026. The tool refuses a row with less than a year of research left.
- All of the United States' rows together are about eight years of its research, and all of China's six and a half. That
  is spread over era 11's 23 technologies, about 110 years of research for the United States at that pace.

So growth in the first year should not change. Later the head start brings Generative AI's better software method, and whatever AI Agents and
Autonomous Vehicles unlock, some two years sooner. Whether the AI prefers a technology it has begun isn't known: in that game it kept to the one it had
chosen on the first day, whatever firms added elsewhere.

**To watch in the next game:** `TE_SELF_CHECK modern_start_research` in February, which names any row that is missing, and what the
United States and China research in the first year.
