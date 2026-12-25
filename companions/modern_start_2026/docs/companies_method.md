# Companies, 2026: the method

`data/companies.csv` lists the companies considered for each country, how each scores and what it owns. The game's rules, the four marks
and `hand_over()` are those of the 1946 start, in `../../late_start_1946/docs/companies_method.md`. What differs:

- **Size is revenue**, mostly of 2025, from Fortune's list, or of the twelve months to late 2026 where Fortune's list of the
  50 largest doesn't reach. `sources` covers revenue only. Dates, ownership, what a company does and the shares in `holdings` are
  from memory, and the marks are judgment.
- **Slots.** A country of 2026 has six to ten, and leaves one free. Only the United States fills its nine. SpaceX is the first to add.
- **Two giants of one trade** may both be in, such as Boeing and Lockheed Martin. A small firm whose trade a larger one already
  stands for stays out, such as Ferrari beside Stellantis.
- **Old names on new companies.** `name` renames a type for the company that carries on from it: Standard Oil is ExxonMobil,
  El Águila is Pemex, the Hanyang Arsenal is Norinco. Where the thread is thin, `basis` says so.
- **Giants without a type** are missing: Walmart, China's State Grid, oil companies and banks, General Motors, Tesla, BYD, Foxconn, Nestlé, Equinor,
  Orlen, PTT, Turkey's Koç, and every bank and shop. Each would need a company type in the main mod. The largest hole is Chinese oil and power.

85 are picked in 34 countries. `build_companies.py report` shows what each would own.

## Those that wait for their buildings

`build_economy.py` founds a company once its country has enough of its buildings, and gives it at least its own works. Those of the
modern industries came in when the economy was rebuilt: Amazon, TSMC and others. `build_companies.py wanted` lists what is still
missing, mostly works that the map or the plan has no place for: Eni's Egyptian wells, Romania's oil and the advanced materials of a
later age. Roche, Novo Nordisk and OMV Petrom aren't founded for that reason. The other 82 are.

The files that found the companies (`zz_te_modern_start_companies*` and the names) are written by the same run and have to be committed
with the building files: companies founded without buildings are closed by the game.
