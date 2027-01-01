# Why China makes too little electricity

Measured on January 1, 2027, in the thirty-seventh test game. **Recommendation: leave the plan as it is.** No input was changed.

## What the game has

Percent of the world's electricity made. Real: 2025, [Ember by way of Our World in Data](https://ourworldindata.org/grapher/electricity-generation).

| | China | USA | India | EU | Russia | Japan |
|---|---|---|---|---|---|---|
| January 2, 2026 | 16 | 20 | 6 | 16 | 4 | 3 |
| April 1 | 16 | 20 | 6 | 16 | 4 | 3 |
| December 1 | 16 | 19 | 6 | 16 | 4 | 3 |
| Real | 33 | 14 | 7 | 9 | 4 | 3 |

So China has half its real part, and the United States and the European Union have too much. China's own plants burn coal for 61% of its power (really 54%),
so its mix isn't the trouble. Plants make what buildings ask for, with a little over.

Who uses it, percent of each country's own (April 1). Industry is factories, mines and building sites. Real figures: China
[2025](https://en.people.cn/n3/2026/0127/c90000-20419266.html), the United States
[2025](https://www.eia.gov/energyexplained/electricity/use-of-electricity.php), the European Union 2024 (Eurostat, `nrg_cb_e`).

| | China, game | real | USA, game | real | EU, game | real |
|---|---|---|---|---|---|---|
| Industry | 69 | 64 | 81 | 26 | 71 | 34 |
| Towns and services | 19 | 19 | 8 | 37 | 10 | 29 |
| Homes (in the game, what buildings leave) | 10 | 17 with farms | 7 | 37 | 16 | 29 |

China's split is right. The rich countries' isn't: their factories use three quarters of their power instead of a quarter to a third.
Really China's industry uses 6 times as much as America's; in the game it uses 0.7 times as much.

## Where the gap comes from

1. **Not China's size.** Its people earn 19.6% of the world's income in `data/economy/`, and its buildings add 17.7% of the world's output at base prices.
   Real China uses 1.7 times the world's average electricity for its income. In the game that is 0.8 times.
2. **The start's methods: 2 to 3.5 points of 17.** China has one recipe for each kind of factory, often an old or hand-worked one (`OLDER`, for incomes
   under 16,000). If each of its industries used as much electricity for its output as the rest of the world's, it would use 28% more and
   stand near 20%. Over half of that is steel, and there the difference is right: China's furnaces burn coal (`furnaces`). Without steel it is 18%. Tools are next:
   every workshop runs on rubber grips, without electricity, while America's run on electrochemical machining.
3. **The start's levels: a small part.** China makes 37% of the world's steel (really over half), 28% of its glass and 25% of its cars (really about a
   third each). Those goals compete for its income, and steel already sells far under its base price in the tool's estimate (-58%).
4. **The main mod's amounts: most of it.** A level of electronics, semiconductors or radios uses 50 to 100 units and a coal-fired steel furnace 30. In reality
   aluminum, cement, chemicals and metals take most of industry's power, and China makes [61%](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-aluminum.pdf) of the world's aluminum and 45% of its cement. The game has no aluminum good
   (bauxite mines make iron), cement is part of building, and power lines lose nothing. Homes use 8% of the world's power. None of this is particular to 2026.

## What newer methods in China would do

`OLDER` in `tools/build_economy.py` was changed in scratch copies, and each plan was built and run through `estimate_economy.py`. The estimate gives
the plan as it stands 16.2% of the world's electricity, as the game does. Its GDP moves by about 2% from run to run.

| | As it is, `((16000, (3, 1, 0)), (inf, (1, 0)))` | One step behind, `((11000, (3, 1, 0)), (inf, (1, 0)))` | Two steps, `((11000, (3, 1, 0)), (16000, (2, 1, 0)), (inf, (1, 0)))` |
|---|---|---|---|
| China's part of the world's electricity | 16.2% | 18.3% | 15.9% |
| China's GDP, part of the world's | 18.2% | 19.1% | 18.6% |
| China's GDP at base prices | 5,349M | 5,325M | 5,117M |
| Workers in jobs | 43% | 33% | 38% |
| Workers on subsistence farms | 57% | 67% | 62% |
| Clothes, against base price | +34% | +2% | +23% |
| Groceries | +72 to +100% | +95% | +90% |
| Electricity | -3% | -3% | -4% |

(The other countries between 11,000 and 16,000, Argentina and Chile among them, move too.)

- **It buys little.** The best case closes 2 of 17 points and takes some 35 million people out of work and back to the fields.
  Subsistence farmers are 54% of China's workers in the test games and already many.
- **Growth wouldn't clearly fall.** From April to December China's output grew 16.8% at base prices (construction sites left out): 9.0 points from more
  buildings and staff, 5.3 from throughput and 2.5 from newer methods. Opening on newer methods can save at most those 2.5, while 35 million more idle
  hands leave more room for new buildings. The estimate covers one day, so only a game can show growth.

## If it should be closer all the same

- **In the plan**, for 2 points: set `OLDER = ((11000, (3, 1, 0)), (math.inf, (1, 0)))`, then set China's row of `data/measured.csv` again from a test game, since its GDP
  rises by about 5% against the others'. Not recommended.
- **In the main mod**, for more: heavy industry's electricity. To bring China to 27%, about a third more electricity would have to be used in the world, three fifths of
  it in China. That shifts prices and power plants in every start, so it is a design of its own (an aluminum smelter as a large user would be the
  natural one), not a correction.
- **For emissions**, nothing: a factor for China alone is ruled out, and its 22% against 27% comes from this gap
  (`docs/systems/mod_systems/global_warming.md` in the main mod).
