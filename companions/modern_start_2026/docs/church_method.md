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

**They wait for the main mod.** It lets a concordat stand only under State Religion or Religious Schools, and ends any other in its first month, with 20 Standing held
against the country. None of the 38 has either law here: Italy, Spain and Poland open with Total Separation, and their agreements stand all the same, because since the
Second Vatican Council (1965) they protect the Church's freedom and don't ask for a state religion. So each is set only where the main mod would keep it
(`te_io_ch_keeps`), and the log says which were left out. Until that rule changes, Italy opens 20 lower with Rome for holding the city without a concordat.

After a change to the table: `tools/build_concordats.py`. In February `TE_SELF_CHECK modern_start_church` reads both.
