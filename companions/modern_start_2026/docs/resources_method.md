# Oil, gold and minerals, 2026: the method

Three tables of what each country took out of the ground. Sources are in `data/sources/resources.csv`.

| Table | Unit | Year | Used by |
|---|---|---|---|
| `data/oil.csv` | thousand barrels a day of crude and lease condensate | 2025 | `build_economy.py`, 19 oil for each thousand |
| `data/old_fields.csv` | million barrels of proven reserves, the countries with under 1,000 | not dated | `build_economy.py`, which leaves their fields room for half as many rigs again |
| `data/gold.csv` | tonnes mined | 2025 where the USGS has it, otherwise 2024 | `build_economy.py`, one mine for each ten tonnes |
| `data/minerals.csv` | thousand tonnes | 2025, coal 2024 | `build_economy.py`, for where the world's mines are |

- **Oil** leaves out natural gas liquids, which the Energy Institute's larger figures count. Countries under 5,000
  barrels a day are left out.
- **Divided countries.** Libya, Syria and Yemen are counted whole by the source and split here by who held the fields on
  January 1, 2026. The shares are estimates. All of Sudan's oil is the RSF's, which took Heglig on December 8, 2025. South
  Sudan's troops guarded the field afterwards. Sudan's gold is split about evenly.
- **Fields the map lacks.** Norway (1,858 thousand barrels a day), Angola (1,031) and Egypt (505) got fields on December 25, 2026, in
  `deposits_config.json`: 65 levels in Western Norway, 65 in North Angola, and 25 in Sinai and 20 in Matruh. The levels are the EIA's figures
  at what a rig pumps in the 2026 files, about 600 oil a week for the richest countries and 320 for Iran, with a little to spare.
  `build_economy.py` still places no rig for Ghana, Vietnam, Thailand, Turkey, South Sudan, Senegal, Equatorial Guinea, Denmark, Syria,
  Cameroon and about two dozen smaller producers, because no state they hold has an oil field.
- **Gold** is what governments and the USGS count. Smuggled gold from Sudan, the Congo and the Sahel isn't in it.
- **Mines the map lacked.** On December 25, 2026, deposits were added to `deposits_config.json` for every country that digs 1% or more of
  the world's bauxite, manganese, graphite, lithium or nickel and had nowhere to put the mine: bauxite in China (Shanxi, Guangxi, Henan,
  Guizhou), Indonesia (West Borneo), Russia (Ural), Saudi Arabia (Nejd) and Kazakhstan (Akmolinsk); manganese in Ghana, Ivory Coast and Brazil
  (Pará); graphite in Russia (Chelyabinsk) and India (Orissa); lithium in Brazil (Minas Gerais), Mali and Canada (Quebec); nickel in Brazil
  (Goiás). The figures by country are the USGS's, in `minerals.csv`; the states, and how large each deposit is, are judgment. The map is the main mod's, so games
  that start in 1836 or 1946 have these deposits too, undiscovered. Potash (Russia, Laos), phosphate and salt have gaps of the same kind,
  left alone because `build_economy.py` places none of those mines.

## `minerals.csv`

One row for each mineral and country, with `mine` naming the building that digs it: `nickel_cobalt` holds two minerals,
`precious_minor_base_metal` silver and tin, `specialty_alloy_metal` tungsten, molybdenum and niobium. World totals differ
too much between minerals for one unit to mean the same number of levels, so a use of it should share out each mineral's
world output, not turn tonnes into levels.

- Iron, manganese and copper are metal content; bauxite, coal, phosphate and salt gross weight.
- The USGS withholds American lithium. It lists only the larger producers, so a country missing from the table may dig a little.
- Ukraine's coal is its own count. What Russia digs in the occupied Donbas is in neither country's figure.
