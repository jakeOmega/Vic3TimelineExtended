# Landmarks of January 1, 2026

This start reads none of vanilla's opening buildings, so until now no monument stood and the AI was digging up Tutankhamun again.
`tools/build_landmarks.py` writes what stands from the tables in `data/landmarks/`. `--check` fails if a monument or wonder of vanilla or
the main mod is in neither list, so a new one has to be decided.

| Table | Holds |
|---|---|
| `buildings.csv` | Every monument and wonder that stands, its state and its owner. `dlc` marks those that need an expansion |
| `not_standing.csv` | The others, and why |
| `monuments.csv` | Changes to the main mod's Grand Monuments, and which sites were dug by 2026 (`stands`, `gone` or `buried`) |
| `trophies.csv` | What stands in another country's capital or museum |

## Rules

- A landmark goes to whoever holds its state in our map, whoever claims it. One that spans two states stands where it has its seat.
- A unique building can stand once in the world. LIGO is in Washington state (its other detector is in Louisiana), the International
  Space Station in Texas, where mission control is, and the Large Hadron Collider in Switzerland, though most of its ring is under France.
- What was destroyed and rebuilt stands: the Cathedral of Christ the Savior, Manila's cathedral, the citadel of Bam.
- The World Trade Center fell in 2001. Its building stands for One World Trade Center and is renamed. Its picture still shows the towers.
- The Sagrada Família opens at its second stage. Its last tower was blessed on
  [June 10, 2026](https://www.theartnewspaper.com/2026/06/04/gaudis-sagrada-familia-finally-shakes-off-its-incompletable-tag-as-pope-prepares-to-inaugurate-tallest-and-final-tower),
  so on July 1 the finished building takes its place, though one facade is still to be built.
- The game creates no building whose technology its owner lacks, not even from history. Three stand in such countries: the Statue of Unity
  in India, the Golden Bridge in Vietnam and the African Union's headquarters in Ethiopia. For this start the tool writes the main mod's
  three buildings again without the technology (`common/buildings/zz_te_modern_start_landmarks.txt`), rather than give the countries a
  technology that would change what they build.
- A crown's monument in a republic starts preserved as heritage; the quarrel over it was settled long ago.
- Trophies are those still abroad on that day. The stela of Aksum (returned in 2005), Machu Picchu's finds (by 2012) and the Bukgwan stele are home.
- The canals are placed in a file of their own. The UN's headquarters and the space programs come from `te_modern_start_systems.txt`.

## What they do on the first day

None uses goods or electricity. A wonder employs 10,000 people and costs only their wages, about £2,000 to £3,000 a week at the wages of
run 25: 0.01% of the United States' income, 0.4% of Kenya's, about 1% of Ivory Coast's. Vanilla's map-only monuments have no staff.

- **Prestige:** 25 to 100 each. That is little beside the United States' 55,000 and much for a small country: the Eiffel Tower adds 100
  to France's 7,000, and Belgium's Continental Union Headquarters 100 to its 960. Grand Monuments add more, most to Egypt and Greece.
- **Power:** the Hoover, Aswan, Itaipu and Three Gorges dams give the hydro plants of their state 25% more output and room for more levels.
  Only Paraná had such plants in our tables, so the other three add nothing until some are built.
- **Growth:** a tenth more tourism in each monument's state, and more trade or services in a few, such as New York and Jiangsu.
  Research centers raise the ceiling on innovation, not innovation itself.

These are read from the script and from run 25's save.

**In a game (run 30, January to September 2026).** Every wonder but one had all its 10,000 workers on February 1; Dubai's had 4,400 and was full
by September 1. They cost £1,000 to £4,000 a week each then. A wonder is under 2% of the paid workers of its state, and 8% in Northern
Norway, where only the seed vault takes a share worth noticing. By July some in the United States and China had lost staff, as American
universities had: Cape Canaveral and Houston had about 1,000 left on September 1, the FAST telescope 5,000, the Empire State Building 7,000
and One World Trade Center 8,400. The other wonders stayed full. A few small
monuments, such as the Statue of Liberty and the Taj Mahal, lost more than half of their few workers. The Sagrada Família was finished as planned.

## Doubtful cases

- **Continental Union Headquarters** stand in Brussels for the European Union and in Addis Ababa for the African Union. The first is
  Belgium's, though Germany leads the bloc here. The Power Bloc Headquarters, which only a leader can have, is left out.
- **The International Space Station** is America's alone, because there can be only one.
- **The Dead Sea Scrolls** were found in the West Bank and are kept in Jerusalem. Their monument goes to Israel, who keeps them.
- **The Golden Bridge** is near Da Nang, but the main mod allows it only in Tonkin.
- **ITER** is left out: it is still being built.

## Checks in a game

`debug.log`, February 2026: `TE_SELF_CHECK OK modern_start_landmarks` (else `TE_MODERN_START missing landmark` lines name each) and
`TE_SELF_CHECK OK modern_start_monuments`. Run 30 had the second OK and the first BROKEN, over the
three buildings above. Worth a look: whether America's and China's wonders keep their staff.
