# Whose towns keep their clergy: the method

`data/religious_practice.csv` says how many people in a place are at worship at least once a week. `tools/build_town_faith.py`
checks it and writes the game file.

## Why

`build_economy.py` gives a whole country one religious method for its town centers, by its laws and technology. The United
States got Secular Society everywhere, Utah like Vermont, so no state's towns employed any clergy.

## The rule

- Where 25% or more worship every week, town centers run on Decentralized Religious Structures (40 clergy and 10 clerks a level).
  Below that they stay on what `build_economy.py` chose. 25% is about the American average.
- It is one rule for every place in the table and names no faith. Whether Utah stays devout is up to the game: owners can change the
  method, and nothing holds it.
- A country without the technology, or with a state religion, keeps its own method.
- The table has the fifty states and the District of Columbia (Pew, 2023-24) and 22 of the countries that run on Secular Society.
  Of those, Ireland, Poland and Slovenia are over the line. Japan is left out, because its published figure isn't weekly worship.
  Countries that already have a religious method aren't in the table.
- Survey answers overstate attendance, and the countries' figures come from different years and questions (Slovenia's is of 2009).

## How it reaches the game

History gives a country's towns one method, and `te_modern_start_power_on` puts that method back several times in January. So
`te_modern_start_town_faith` runs just before it each time and leaves a mark on the state that `te_modern_start_switch_on_here`
respects. The mark goes on February 1.

## How it reaches the vote

The main mod's rule since December 31, 2026: literate people back the Devout more where a state has more town clergy per worker than
its country, and less where it has fewer. Manor houses' clergy don't count. It scales with how many the country has, up to 0.2% of
its workers. The United States opens with Total Separation, so every faith but atheism can back them.

The opening census counts clergy before these towns have hired any, and the main mod counts again in the second half of 2026 at the
earliest. So `te_modern_start_town_clergy` counts them each month of 2026, by the same rule, in the countries the table changed.

## Limits

- The effect is small. In test game 25 town clergy at this rate would be about 3,100 workers in Utah and 1,900 in Mississippi,
  0.2 to 0.35% of all workers.
- Nearly all American clergy in that game (676,000 of 678,000) work in manor houses, so they follow farms and not faith.
- Not seen in a game yet. `TE_SELF_CHECK modern_start_town_faith` compares Utah and Vermont on February 1.
  Each month `TE_MODERN_START town clergy` gives both states' town clergy and what they add: Utah's should be above 0, Vermont's -0.5 at
  most times the country's scale.
