# How the 1946 money is made

`data/money.csv` has one row for each country with a paper currency. `tools/build_money.py` checks it and writes
`common/history/countries/zz_te_late_start_money.txt`, `common/history/treaties/te_late_start_money_treaties.txt` and
`common/scripted_effects/te_late_start_money_controls.txt`. The rest is by hand in
`common/scripted_effects/te_late_start_money.txt`. Played since the seventh test game.

Left out: countries on coin or gold, where the main mod expects stable prices, and the Soviet Union and Mongolia, where the
plan sets prices. Morocco, Tunisia and British India were moved from gold to paper money for this.

## Inflation

- **The start is the rise from 1945 to 1946** (`cpi_1946`), because the middle of that year-on-year change is about
  January 1, 1946. It is held between -3 and 48. At 50 the main mod's hyperinflation crisis begins. Deeper falls,
  such as Belgium's 11%, were over within months, and starting there gives the simulator a crash about 1950 in most games.
  A figure in `inflation` overrides it, and `note` says why.
- **What people expect decides how long it lasts.** `expected` is 2, and more where prices went on rising in 1947: 2 plus a
  tenth of `cpi_1947`, at most 6. A figure in the cell overrides it.
- **America starts at 2%**, not 8.5%: controls held prices until June 1946. The jump of 1947 is not scripted.
- **Hungary, Romania and China start at 100**, the most the game counts, with a date in `until`. `reform` gives an AI
  country a new currency that day (the forint, the new leu) and a player the main mod's crisis event. `crisis` gives the
  event to both, since China's gold yuan failed.

## Interest rates and controls

`rate` is the central bank's rate in 1946. Left to itself, the main mod's rule for an AI bank answers French inflation with
a rate near 50%, and the simulator (`scripts/analysis/banking_cycle_sim.py`) then has a slump that lasts into the 1950s.
Real governments kept rates far below inflation and held lending down by controls. So each country has price and credit
controls, shown as a modifier, until `until` (January 1, 1948 if empty):

- A bank left to itself keeps its 1946 rate: an AI's, and a player's while it is delegated, which it is at the start. A player may
  take control and set the rate at any time, and gets the 1946 rate back by delegating again.
- A rate below inflation doesn't feed the banking cycle, in the country or in those whose money follows it.
- Nor does a rate above inflation starve it, unless a player set it by hand. Britain's 2% did: prices fell in 1946, which made 2% dear money,
  so the cycle went from 50 to 14 within a year and prices to -10%, the lowest the main mod counts. They stayed there from 1949 to 1955, in
  the twenty-fifth game and in the long six-systems game, and so did those of most of the sterling area.
- What started Britain's fall seems to be the opening itself: goods find their price level in the first weeks, and the main mod compares
  each month with a three-year average. Britain set out with 3.1% and had -0.8% a month later. Until July 1946 the average follows the
  market, for a player too.
- When they end, inflation comes down to at most 6% and what people expect to 3%. Falling prices go to 0% and what people
  expect to at least 1%. A player who sets the rate by hand has to do it.

At first a player started with the rate in hand. Left untouched, that was the worst start of all: in 60 simulated games
of 12 years for each country, without wars, the forgotten low rate gave France, Italy and Japan about 4 crashes, and America and
Britain more than 2. Delegating without these rules gives no crash but 4 to 5 years of slump in France, Italy and Japan, with rates
near 45%; holding the rate and not settling prices gives the same slump later. With both, France has 1 crash and 4 months of slump and
a highest rate of 10%, Japan half a crash, and Italy, Greece and Poland almost none.

In 150 simulated games of each kind the banks stay calm while the controls last, and high-inflation countries have a
downturn, without a crash, about two years after they end. Countries whose prices were falling crash about 1950 in some
30% of games. French inflation falls from 48% to about 20% in a year and stays near 18%; the real figures were 49% in 1947 and 59% in 1948.

America's controls last until March 1951, when the Federal Reserve stopped holding rates down for the Treasury, and
Britain's until November 1951. With rates at 0.5% and nothing to drag on it, America's start is a little stronger than a
normal year, as the survey asked.

## Currency areas

`peg` ties a currency to another by the main mod's `currency_peg` treaty, one treaty for each.

- **Sterling**: Australia, New Zealand, South Africa, Ireland, Egypt, Iraq, Iceland, Tonga. Colonies such as British India follow
  Britain by the main mod's own rule. Transjordan and the Gulf sheikhdoms belonged too, but here they use coin.
- **Dollar**: Canada, Mexico, Cuba, Haiti, most of Central America, Colombia, Venezuela, Ecuador, Bolivia. `dollars` means the
  country used the dollar itself: Panama and the Dominican Republic. Liberia did too, but it is on gold here.
- **Franc**: Morocco and Tunisia, and Indochina and the French zone of Germany by the main mod's rule.

A country tied to another has no rate of its own and can't lead an area. So **Britain and France are not tied to the
dollar**, though both had a parity against it.

## Events

- **The American loan** (events 26 to 28, July 1946): 9% of British GDP, repaid at 3.73% a year from December 1951. The
  real loan was $3.75 billion at 2% over 50 years. Canada's loan of the same year is left out.
- **Convertibility** (event 29, August 1947), only if Britain took the loan. Suspending costs 2.5% of GDP, about the
  billion dollars Britain really lost.
- **The Monetary Fund** (event 30, December 18, 1946, and April 1947 for later members): fix the currency to the dollar,
  declare a parity and keep a rate of one's own, or stay out. AI Britain and France keep their own, and so does nearly
  every AI country with inflation above 10%. The members that asked for more time are left out: Brazil, China, the Dominican
  Republic, Greece, Poland, Uruguay and Yugoslavia. So are those already tied to the dollar or the pound.

## In a test game

`late_start_money` and `late_start_currency_areas` report after a month. If the second is BROKEN and only India is tied,
the treaties failed: its message names a way round. `TE_LATE_START money` lines come with each census, and
`build_money.py game <debug logs>` lists them. Look for:

- A bank cycle far from 50 before 1948: the controls don't hold.
- Britain, Australia or New Zealand under -3% on any January 1: something else than the rate pulls prices down.
- Pegs with high inflation, such as Mexico, Ecuador and Morocco, breaking early: lower `inflation`, or leave the peg out.
- Hungary with a new currency and about 5% from August 1946.

The figures come from the Global Macro Database, whose terms allow research use: this folder cites single figures and holds
no copy of it. Rows that say "a guess" or "from memory" have no source.
