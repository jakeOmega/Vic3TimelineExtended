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
| Italy | 1.6 million in 1947, 1.8 million in 1948, about 8% | Reached only from Campania and Abruzzo to Sicily, see below |

So in poor countries few were without any work, and many had too little of it. In the game the second kind are peasants:
the target is 3% to 5% without work in all of these but Italy, and the rest on the land. The sources are in
`data/sources/unemployment.csv`, by the keys in the table. India's survey of 1956 and 1957, which also counted people who
had stopped looking, found 6% and 7%.

## What was wrong

1. **Shared states had too little land.** The technology of 1946 adds half as much land again or more, but the main mod gave
   it only to state regions one country holds whole. Madras (with French Pondicherry), Bombay and Gujarat (Goa), Guangdong
   (Macau), Sichuan (Tibetan Kham), Henan and Xi'an (the two Chinas) and most of the German zones' states are shared.
   There 25% to 40% of the workers stood idle, and hardly anywhere else more than 12%. Working out the land without the
   technology gives each of these states' idle workers within a few points of what the games logged.
   Since PR 3050 the main mod gives it to shared regions too, and later technologies' land as well. The twenty-fourth test
   game still played our own version, `te_late_start_add_split_land`, now removed.
2. **The land left a tenth without work on purpose.** `free_land` used the same tenth as the buildings (`IDLE`), who leave
   it for the jobs the game adds. Those came to about nothing, so it now uses the table.
3. **Expellees had no land to go to.** The zones take in 4.5 million by event. The table's `newcomers` (thousands) counts them.
4. **The log read a fifth too high.** It took a quarter of the people as working, and since the twenty-first game it is 30%.
   The true figures were about 11% in India, 14% in China and 13% to 18% in the zones.

## The United States

Its peasants are not idle workers without land. Two things make them grow. Its people grow, and the main mod's census draws the share who
work from 30 in 100 toward 33.9, within a few years of 1947. Counting the armed forces, the real share went from about 43 in
100 of all people in 1946 to about 41 in 1954. So `te_late_start_home_and_college` takes 4 points off on the first day,
fading over eight years: the census then heads for 30 at first, 32 in 1950 and 33.9 from 1954.

It faded over twenty years at first, because peasants were expected at 17% in 1954 with it and 23.5% without. The
twenty-fourth test game had 14% in 1948, but 1% in 1954 and 0% to 2% without work: jobs had grown faster than people, and
America had run out of workers. The twenty-fifth had 11% in 1948, 2% in 1951 and 0.6% in 1955, nobody without work, and 7% of its
factories' places empty. Really about 4% lived off small farms and 4% to 5.5% were out of work. Over eight years there
are 2% more workers in 1948, 5% more in 1951 and 7% more in 1954 and 1955. Empty factories take some of them, so expect 5% to 8%
as peasants or out of work from 1951 on. Too little is better than too much (the owner).

Sweden (34.8), Norway, Denmark, Australia and Canada head up in the same way and have no such hold.

## Italy

Its target is 8%, but the effect only adds land, and the north's own fields already have room for everybody. So only the
five southern states get less: Sicily 29 units instead of 35, Calabria 20 instead of 23, Abruzzo 11 instead of 14, Apulia 6
instead of 11 and Campania none instead of 7. By the files 2.8% of Italians are without work on the first day, instead of
1.5%, all of them there. Taking land from the north would need an effect nobody has tried (`add_arable_land` below nothing).

## Room for a crowd

The Bonin Islands, America's four provinces of the Kanto, opened with 1,000 people and 32 units of land. The engine shares a region's
land among its owners by their provinces, not by what the provinces are like, and the Kanto is among the richest regions of all. Peasants
came for the free plots. In the saves of the long game F:

| Thousands | January 1946 | October 1947 | About 1951 | January 1956 |
|---|---|---|---|---|
| The Bonin Islands | 1 | 34 | 109 | 124 |
| The Chagos | 2.5 | 60 | 150 | 180 |
| The Falklands and Saint Helena | 7 | 60 | 127 | 179 |
| Gibraltar | 20 | 49 | 184 | 228 |
| The Yukon | 13 | 100 | 148 | 268 |
| Eupen and Malmedy | 58 | 132 | 242 | 350 |

`te_late_start_few_newcomers_places` puts a modifier on 36 such places that stops migration both ways, so they should grow by births alone.
They are the parts with fewer than 85,000 people in `data/economy/` that grew by half or more in that game, where nothing like it
happened. Left out are places that really drew people, such as Kuwait, Alaska and the Soviet north, and the Arab parts of the Syrian
desert. Script can't take land away from one owner's part alone: `add_arable_land` works on the whole region.

In the long game M the Bonin Islands stayed at 1,450, but Gibraltar grew to 62,028 by January 1961. It had three sources, read from
the eight saves kept:

| Gibraltar, the year to May | Births less deaths | Refugees | Other migrants |
|---|---|---|---|
| 1949 | 367 | 0 | 1,093 |
| 1951 | 455 | 622 | 1,202 |
| 1952 | 487 | 1,026 | 269 |
| 1955 | 516 | 1,352 | 1,340 |
| 1957 | 556 | 1,232 | 1,456 |
| 1960 | 715 | 4,097 | 481 |

- **Refugees.** The main mod moves them by script, which a quota doesn't stop, and it sent each group to the host's state with the
  strongest pull, whatever its size. Now the group's size against the state's people and the state's quota both count
  (`te_demog_rf_state_score`). Bedouins and Nguni came this way. So, very probably, did the 56,000 Chinese in French Guiana
  and the 22,000 Vietnamese in the New Hebrides by January 1950, years no save shows.
- **Other migrants.** The quota was -1, but the main mod's Land Hunger adds up to +0.3 where a few own the land. Gibraltar's stood at 2%
  to 4% of the usual, British Honduras's, Bermuda's and the Bahamas' at 6% to 14%, the Chaco's at 18%. The Bonin Islands have no farming
  and stood at nothing. The quota is -1.5 now.

## Everywhere else

The twenty-fourth game had 0% to 2% nearly everywhere from 1951. A worker without a job takes any free plot, so the game only
leaves people without work where the land is full, and new jobs empty the land first. Nothing cheap holds a share of people
idle, so this stays as it is.

## What to expect

By the files, on the first day: India 3% idle, China 2%, Japan 3%, southwestern Germany 4%, and the other zones none until the trains come.
With what the games add, 3% to 7% everywhere. Buildings are unchanged. The new peasants grow and sell a little, so money
incomes should rise by some 7% in China, 2% in India and 1% in the zones (from `PLOT`, not played).

- `late_start_split_land` BROKEN: the shared states' land did not arrive.
- `arable_shared_region` BROKEN, the main mod's own check: the land would be given again every year, or not at all.
