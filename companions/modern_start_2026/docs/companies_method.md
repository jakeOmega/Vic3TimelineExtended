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

`build_economy.py` doesn't build software, networks, chips, robots or modern mines yet, and hardly any aircraft in the richest
countries. In a trial run with this table, 64 companies were founded in 29 countries and 21 got fewer than five levels and were left
out by themselves: Amazon, Microsoft, Alphabet, Nvidia, Apple, Boeing, Tencent, Alibaba, TSMC, Siemens and others. Once their buildings
are in, the next run of `build_economy.py` founds them, with no change here. `build_companies.py wanted` lists them.

The files that found the companies (`zz_te_modern_start_companies*` and the names) are written by the same run and have to be committed
with the building files: companies founded without buildings are closed by the game.
