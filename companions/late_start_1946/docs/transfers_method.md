# The transfers of Germans, 1946 to 1948: the method

At Potsdam the Allies agreed that the Germans left in Poland, Czechoslovakia and Hungary could be moved to Germany. The
start has them still in place, so events 21 to 25 decide what happens and `te_late_start_transfer_month`, in
`common/scripted_effects/te_late_start_transfers.txt`, runs the trains.

## The routes

Each month moves the same number on a route, on the first of the month, for the month before.

| Route | Trains ran | A month | In all | Counted |
|---|---|---|---|---|
| Czechoslovakia to the American zone | January 25 to October 1946 | 145,000 | 1,305,000 | about 1.3 million |
| Czechoslovakia to the Soviet zone | June to October 1946 | 160,000 | 800,000 | about 800,000 |
| Poland to the British zone | February 28 to December 23, 1946 | 119,000 | 1,190,000 | 1,192,788 |
| Poland to the Soviet zone | July to November 1946, April to September 1947 | 87,000 | 957,000 | 427,822 and 529,661 |
| Hungary to the American zone | January 19 to December 1946, with a pause | 17,000 | 170,000 | about 170,000 |
| Hungary to the Soviet zone | August 1947 to 1948 | 6,000 | 54,000 | about 54,000 |

That leaves about 300,000 Germans in Czechoslovakia, 150,000 in Poland and 225,000 in Hungary. A country with fewer than
150,000 left sends no more.

Sources: [Expulsion of Germans from Czechoslovakia](https://en.wikipedia.org/wiki/Expulsion_of_Germans_from_Czechoslovakia);
[Nitschke](https://zbc.uz.zgora.pl/Content/45907/PDF/14_nitschke_wysiedlenia.pdf) for Poland, with the Polish interior
ministry's figures; [Germans of Hungary](https://en.wikipedia.org/wiki/Germans_of_Hungary); the
[plan of November 1945](https://history.state.gov/historicaldocuments/frus1945v02/d650);
[Wolf](https://www.lwl.org/westfaelische-geschichte/txt/wz-9011.pdf) on the trains to the British zone, which were
[suspended on December 23, 1946](https://api.parliament.uk/historic-hansard/commons/1947/apr/30/movement-from-poland).

## The events

| Event | To | When | Choices |
|---|---|---|---|
| 21, 23 | Czechoslovakia, Hungary | February 1946 | Everybody, half, or nobody |
| 22 | Poland | March 1946 | The same |
| 25 | The American and British zones; the Soviet zone | June; October 1946 | Billets (radicals), huts (money) or nothing (deaths and radicals) |
| 24 | The United States, Britain | December 1946 | Stop the trains, as both did, or take the rest of the planned number |

The first choice is what happened, and the AI nearly always takes it.

## Who goes where, and how old

- A country's trains draw on each of its states by the Germans living there. Only states it held when it decided count.
- In a zone each train goes to the state with the most room: its people, less its devastation, by the newcomers it has.
- The main mod's refugees do the moving (`te_demog_rf_move`). It books everybody in the census at both ends with the ages
  of refugees, so a state's own pyramid isn't copied along. The main mod says what those ages are
  (`docs/systems/mod_systems/demographics.md`, "Refugees across borders").
- Where most Germans lived, "Empty Farms" raises migration pull by 50%, fading over five years.

## Left out

- **Deaths on the way.** Most of those who died did so in 1945, before the start. Of 1946 there is no agreed count.
- **Kaliningrad's Germans**, about 150,000, whom the Soviet Union moved to its zone in 1947 and 1948.
- **The Poles who came from the Soviet Union in 1946**, and the settlers from central Poland. The empty farms draw people
  at the game's own pace, which nobody has seen yet.
- **People who crossed from the Soviet zone to the western ones.** The game's own migration has that.

## What it does to the economy

Czechoslovakia loses 16% of its people by November 1946, nearly all from Bohemia and Moravia. Poland loses 9% by October
1947, but the lands it took over lose almost half of theirs. Hungary loses 2.5%. The American and Soviet zones gain about
9% each and the British zone 6%. Buildings are sized for the people of January 1946.
