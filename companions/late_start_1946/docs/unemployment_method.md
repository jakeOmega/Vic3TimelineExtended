# Work and the lack of it, 1946: the method

In the twenty-first and twenty-second test games 13% of India's workers, 17% of China's and 16% to 22% of those in Germany's
western zones stood idle by January 1948. `data/unemployment.csv` says how many should, and why; `build_economy.py` sizes
the farmland by it.

## What was real

| | Counted as out of work | What stood behind it |
|---|---|---|
| India | 3.5% in 1956, 5% in 1961 | Four village workers in five found farm work for three or four months a year |
| China | 23.6% of the towns' workers in 1949, some 2.6% of all | Farms too small to keep a family busy |
| Western Germany | 820,000 in December 1946, 466,000 in December 1947, 1.6 million (8% to 9%) in December 1949, over 2 million (12%) in February 1950 | Work paid little until the currency reform of June 1948, so few looked for it, and newcomers were put up on farms |
| Japan | 370,000 in 1947, about 1% | Those who came home went to their families' farms |
| United States | 3.9% in 1946 and 1947, 5.5% in 1954 | 8.3 million at work on farms in 1946 (15%) and 6.2 million in 1954 (10%) |
| Italy | 1.6 million in 1947, 1.8 million in 1948, about 8% | Not reached: the game gives nearly everybody a plot of land |

So in poor countries few were without any work, and many had too little of it. In the game the second kind are peasants:
the target is 3% to 5% without work in all of these, and the rest on the land. The sources are in
`data/sources/unemployment.csv`, by the keys in the table. India's survey of 1956 and 1957, which also counted people who
had stopped looking, found 6% and 7%.

## What was wrong

1. **Shared states had too little land.** The technology of 1946 adds half as much land again or more, but the main mod gives
   it only to state regions one country holds whole. Madras (with French Pondicherry), Bombay and Gujarat (Goa), Guangdong
   (Macau), Sichuan (Tibetan Kham), Henan and Xi'an (the two Chinas) and most of the German zones' states are shared.
   There 25% to 40% of the workers stood idle, and hardly anywhere else more than 12%. Working out the land without the
   technology gives each of these states' idle workers within a few points of what the games logged.
   `te_late_start_add_split_land` adds it a day after the campaign opens.
2. **The land left a tenth without work on purpose.** `free_land` used the same tenth as the buildings (`IDLE`), who leave
   it for the jobs the game adds. Those came to about nothing, so it now uses the table.
3. **Expellees had no land to go to.** The zones take in 4.5 million by event. The table's `newcomers` (thousands) counts them.
4. **The log read a fifth too high.** It took a quarter of the people as working, and since the twenty-first game it is 30%.
   The true figures were about 11% in India, 14% in China and 13% to 18% in the zones.

## The United States

Its peasants are not idle workers without land. Two things make them grow. Its people grow, and the main mod's census draws the share who
work from 30 in 100 toward 33.9, within a few years of 1947. Counting the armed forces, the real share went from about 43 in
100 of all people in 1946 to about 41 in 1954. So `te_late_start_home_and_college` takes 4 points off on the first day,
fading over 20 years: the census then heads for 30 at first and 31.5 in 1954. That is about 7% fewer workers in 1954 than
without it. If all of them would have been peasants, 23.5% becomes about 17%, near the 18.5% of 1948. Real subsistence
and small part-time farms kept about 4% of workers, so America still has too many; the rest hangs on jobs, not on people.

Sweden (34.8), Norway, Denmark, Australia and Canada head up in the same way and have no such hold.

## What to expect

By the files, on the first day: India 3% idle, China 2%, Japan 3%, southwestern Germany 4%, and the other zones none until the trains come.
With what the games add, 3% to 7% everywhere. Buildings are unchanged. The new peasants grow and sell a little, so money
incomes should rise by some 7% in China, 2% in India and 1% in the zones (from `PLOT`, not played).

- `late_start_split_land` BROKEN: the shared states' land did not arrive.
- When one country comes to hold a shared region, the main mod takes over: the land already given is in its own variable
  (`arable_land_added`), so it isn't given twice. If the game drops a part's variable as two parts merge, that part's land
  counts as natural, and technology adds half as much on top of it.
- Later technologies give shared states nothing, as in every start of the main mod.
