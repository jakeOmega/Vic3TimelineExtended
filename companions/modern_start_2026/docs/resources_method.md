# Oil, gold and minerals, 2026: the method

Three tables of what each country took out of the ground. Sources are in `data/sources/resources.csv`.

| Table | Unit | Year | Used by |
|---|---|---|---|
| `data/oil.csv` | thousand barrels a day of crude and lease condensate | 2025 | `build_economy.py`, 19 oil for each thousand |
| `data/gold.csv` | tonnes mined | 2025 where the USGS has it, otherwise 2024 | `build_economy.py`, one mine for each ten tonnes |
| `data/minerals.csv` | thousand tonnes | 2025, coal 2024 | `build_economy.py`, for where the world's mines are |

- **Oil** leaves out natural gas liquids, which the Energy Institute's larger figures count. Countries under 5,000
  barrels a day are left out.
- **Divided countries.** Libya, Syria and Yemen are counted whole by the source and split here by who held the fields on
  January 1, 2026. The shares are estimates. All of Sudan's oil is the RSF's, which took Heglig on December 8, 2025. South
  Sudan's troops guarded the field afterwards. Sudan's gold is split about evenly.
- **Fields the map lacks.** `build_economy.py` places no oil rig for Norway (1,858 thousand barrels a day), Angola (1,031),
  Egypt (505), Ghana, Vietnam, Thailand, Turkey, South Sudan, Senegal, Equatorial Guinea, Denmark, Syria, Cameroon and
  about two dozen smaller producers, because no state they hold has an oil field. Their oil is in the table and can't be
  built until one does.
- **Gold** is what governments and the USGS count. Smuggled gold from Sudan, the Congo and the Sahel isn't in it.

## `minerals.csv`

One row for each mineral and country, with `mine` naming the building that digs it: `nickel_cobalt` holds two minerals,
`precious_minor_base_metal` silver and tin, `specialty_alloy_metal` tungsten, molybdenum and niobium. World totals differ
too much between minerals for one unit to mean the same number of levels, so a use of it should share out each mineral's
world output, not turn tonnes into levels.

- Iron, manganese and copper are metal content; bauxite, coal, phosphate and salt gross weight.
- The USGS withholds American lithium. It lists only the larger producers, so a country missing from the table may dig a little.
- Ukraine's coal is its own count. What Russia digs in the occupied Donbas is in neither country's figure.
