# The Catholic Church on January 1, 2026

The main mod's [Catholic Church](../../../docs/systems/mod_systems/catholic_church.md) stands in every game. This start sets who is pope and who has a concordat;
everything after that is the main mod's.

## The pope

- **Leo XIV**, born in Chicago in 1955 and [elected on May 8, 2025](https://en.wikipedia.org/wiki/2025_conclave). The main mod would have drawn a pope by lot. When he dies is still drawn
  from his age, as for any pope.
- **His temper is a judgment:** Reformer, who in the game speaks for workers and the poor. On May 10, 2025 he said he took his name mainly
  because Leo XIII [addressed the social question in *Rerum Novarum*](https://www.usccb.org/news/2025/pope-leo-pope-nothing-more-humble-servant). Missionary would fit his years in Peru too.
- **The cardinals** are the main mod's draw, by where Catholics live. It gives half of them the last pope's temper. Francis had named
  [108 of the 135 who could vote](https://en.wikipedia.org/wiki/2025_conclave), so four in five of those it drew as Conservatives are Reformers here.

## Concordats

`data/concordats.csv` has 38 countries: every general agreement in force that a source lists, for countries where enough Catholics live to count in the game. The year is the one it was signed.
Left out: agreements about chaplains, universities, visas or single dioceses, China's on naming bishops, and Czechia's of 2024, which isn't in force.

**They stand because the council is over.** The main mod lets a concordat stand only under State Religion or Religious Schools until a council of the Church has met, and after it under any
law but State Atheism (#3422). None of the 38 has either law here, and their agreements stand all the same: since the Second Vatican Council (1962 to 1965) they protect
the Church's freedom and don't ask for a state religion. So the start calls `te_io_ch_hold_council` first. With its concordat of 1984 Italy no longer has its hold on Rome counted against it.

**What they cost:** 10 authority a month each after a council (#3425; 50 before it). By their laws the smaller countries, mostly in Africa, have plenty. Germany, Austria, Argentina and Slovakia have the least,
and Argentina and Slovakia were already short in April of test game 33. An AI country short of authority drops a concordat older than ten years (one chance in ten a month), so these may lose theirs. `TE_MODERN_START concordat_unpaid` names them in February.

A country without a Catholic state religion needs a tenth of its people Catholic to deal with Rome at all. All 38 have it; Albania, at 10.2%, only just.

After a change to the table: `tools/build_concordats.py`. In February `TE_SELF_CHECK modern_start_church` reads both.
