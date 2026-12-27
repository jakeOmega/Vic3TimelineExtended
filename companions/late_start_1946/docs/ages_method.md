# Ages and sexes, 1946: the method

The main mod's census keeps the people of each state by year of birth and sex. Left alone it makes up a smooth pyramid
from the state's own birth and death rates, which knows nothing of the war. `tools/build_ages.py` gives it the real one.

## Where the figures come from

The UN's World Population Prospects 2024 counts every country's people by single year of age and sex, but only from 1950.
`build_ages.py import` takes those of January 1, 1950, makes everyone four years younger and gives back those who died in
between, by the UN's life table for 1950. The result is `data/ages/un_1946.csv`, in thousands.

Three corrections, each a constant at the top of the tool:

- **Korea** uses the life table of 1955, because the one of 1950 holds the war.
- **Taiwan** has as many men of 16 to 54 as women at most. The men of 1950 include the army that crossed in 1949.
- **Ceylon** has 113 men to 100 women, as its census of 1946 counted. The UN has 125.

## Who takes which

`data/ages/places.csv` has one row for a country, or for some of its states: `owner,states,countries,note`. An empty
`states` is every state without a row of its own. `countries` are the UN's (ISO codes); several, separated by `;`, count
equally, and one named twice counts double. So the Soviet Union's Ukrainian states take Ukraine's ages, and Britain's
colonies those of the countries they became.

Places whose pyramids hardly differ share one between them (`ALIKE`), which leaves about 83. Big countries keep their own.

## In the game

The tool writes `te_demog_start_ring`, a scripted effect the main mod has empty. The census calls it whenever it opens a
state's books: at the start, again at the state's first yearly pulse, and when a state changes hands, as India's do in
1947. It answers until the end of 1950 and also knows the children born since 1946. A state opened later than that gets
the made-up ages, as in the main mod. A state's total is always the game's own: only the shares by age and sex come from
here.

## How well it fits

| | Here | Counted | Source |
|---|---|---|---|
| Soviet men, women, start of 1946 | 74.6 and 97.1 million | 74.4 and 96.2 | Rosstat, after Andreev, Darsky and Kharkova |
| Soviet boys and girls under 16 | 28.4 and 28.5 million | 28.5 and 28.7 | the same |
| Soviet men to 100 women aged 20 to 29 | 69 | 65 | Brainerd, after Andreev and others |
| Soviet women beyond men aged 20 to 39 | 9.8 million | 10.2 | the same |
| German men to 100 women, all ages | 83 | 80 (October 1946) | the occupation's census |

Sources: [Rosstat](https://rosstat.gov.ru/storage/mediabank/VOV_ENG(1).pdf), p. 32;
[Brainerd](https://web.williams.edu/Economics/brainerd/papers/rfwomen.pdf);
[the German census](https://paperspast.natlib.govt.nz/newspapers/BPB19470319.2.33), Bay of Plenty Beacon, March 19, 1947;
[UN World Population Prospects 2024](https://population.un.org/wpp/), CC BY 3.0 IGO.

## Defaults

- **Prisoners of war and soldiers abroad count at home**, because they were home by 1950. Germany's prisoners are most of
  the gap in the table.
- **No detail inside a country** beyond the UN's: every American state has the same ages, and so has every German zone.
- **Moves between 1946 and 1950 are not undone.** The Germans of the lands Poland took are a half-and-half guess.
  Palestine's Jews are in part those who came after 1948.
- **Where there was no census** (much of Africa, Afghanistan, China's interior) the UN's figures are estimates.

## What it does to the workforce

Every country's people open with about 30 workers to 100, whatever their ages (`WORKING_ADULT_RATIO_BASE`; vanilla's is
25). Through 1946 the laws and technology pull that toward the first column. From each state's first step in 1947 the census
takes over and pulls it toward its own aim, about half the gap a year.

Until the nineteenth test game people opened at 25 and the buildings were sized for that. The United States then grew from
25 to 34 by 1949, a third more workers than jobs, and its peasants went from 9% to 33%. At 30 the big economies have between
a tenth fewer and an eighth more workers to come, and in India or Mexico the few who drop out are peasants.
`build_ages.py report` (needs SciPy) lists every country. Workers to 100 people:

| | The laws' aim, 1946 | The census's aim, made-up ages | The census's aim, 1946 ages | Births less deaths per 1,000, made-up and 1946 | Conscription pool |
|---|---|---|---|---|---|
| United States | 47.5 | 33.1 | 33.9 | -12.6 to +2.8 | +15% |
| Soviet Union | 42.5 | 31.2 | 29.9 | 9.1 to 12.5 | -16% |
| Germany's western zones | 42.5 | 34.4 | 31.0 | -7.5 to +2.0 | -17% |
| Japan | 47.5 | 34.4 | 30.9 | 5.6 to 12.5 | -3% |
| France with its colonies | 47.5 | 31.6 | 30.9 | 1.7 to 6.6 | +3% |
| Britain with its colonies | 47.5 | 31.3 | 29.9 | 1.7 to 7.4 | +5% |
| British India | 35.0 | 24.6 | 25.6 | 16.3 to 18.4 | +14% |
| China (Nationalist) | 40.0 | 27.1 | 28.5 | 10.5 to 12.3 | +8% |
| Mexico | 40.0 | 26.5 | 23.5 | 12.1 to 13.6 | -1% |
