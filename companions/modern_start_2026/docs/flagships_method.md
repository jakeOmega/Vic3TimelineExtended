# Company flagships, 2026: the method

Every company the start founds ([companies_method.md](companies_method.md)) has one flagship building in the main mod, which a country
can normally build only after its company prospers. `data/flagships.csv` says for each whether it stands on January 1, 2026 and where.
`tools/build_flagships.py` writes those that do into `common/history/buildings/te_modern_start_flagships.txt`, one level each, owned by
the company. It reads which companies are founded, so run it after `build_economy.py`. It needs no game files.

## What stands

60 of 83 do. A flagship stands if the site its name points to is in use today by that company, or by the one that carries its type
on, and lies in the company's own country: the main mod removes a flagship whose owner lacks the company, so Shell's Pernis
refinery (the Netherlands) and Sony's studios (California) can't be placed. It stands in the state the site is in, not at the
headquarters: the Skunk Works is in California, Carajás in Pará. Sites that closed (Billancourt, Besshi) or changed use (Lingotto,
Nokia's Cable Factory) don't stand, and neither do names that fit no one place (TikTok's Data Fortress). Those stay open for the
country to build. Places and closures are from general knowledge, not looked up one by one. Close calls:

- San Miguel's first brewery in Manila is closed; it stands for the one the company runs in the metropolis.
- Amazon has hundreds of fulfillment centers; the one placed is in its home state.
- Pemex's refinery at Ciudad Madero, beside Tampico, is the one El Águila built.

## What they add to output

An estimate, made January 1, 2027, before any test game with them. In millions of pounds a year: *own* is the building's output
less its inputs at base prices, fully staffed. *State* is what its bonuses add to the other buildings of its state, from their
sales and costs on February 1 of test game 35. The last column is both as a share of the country's GDP on January 1. Bonuses on
trade, migration and learning aren't counted, and neither is the fall in prices that more output brings, so the large figures are
upper ends.

**Together they add about 0.7% to the world's GDP, once.** The flagships' own output is 0.03%. Nearly all the rest is bonuses on
industries that this start had already sized to real output: 21% of GDP in Taiwan (Fab 18 raises all its chip works by half), 10% in
Saudi Arabia (Abqaiq does the same for its oil) and 1.8% in the United States. They take effect as the flagships hire, so
most of it would show as growth in the first months of 2026. If that is too much, set those rows to `no` with an
empty state; the two largest are nearly half of the total. Or size those industries down in `build_economy.py`.

Minus signs are universities and offices that do more work at the state's expense.

| Flagship | Company | Country | Makes a week | Own | State | % of GDP |
|---|---|---|---|---|---|---|
| TSMC Fab 18 | TSMC | TWN | 150 Electronic Components | 0.55 | 72.2 | 21.36 |
| Abqaiq Plant | Saudi Aramco | ARA | 250 Oil | 0.48 | 38.3 | 10.39 |
| Nvidia Endeavor Campus | Nvidia | USA | 50 Electronic Components | 0.16 | 31.4 | 0.63 |
| Skunk Works | Lockheed Martin | USA | 80 Aeroplanes | 0.27 | 21.5 | 0.43 |
| Apple Park | Apple | USA | 60 Consumer Appliances | 0.17 | 16.5 | 0.33 |
| The Googleplex | Alphabet | USA | 50 Software | 0.20 | 8.8 | 0.18 |
| Carajás Mine | Vale | BRZ | 200 Structural Metals | 0.37 | 7.6 | 1.15 |
| Samsung Digital City | Samsung | SKO | 40 Consumer Appliances | 0.10 | 6.6 | 1.28 |
| Standard Oil Refinery | ExxonMobil | USA | 30 Explosives, 20 Chemicals, 20 Tools | 0.09 | 4.0 | 0.08 |
| ASML Veldhoven Campus | ASML | NET | 150 Tools | 0.26 | 3.3 | 1.62 |
| Automated Fulfillment Center | Amazon | USA | 416.5 Transportation | 0.62 | 2.8 | 0.07 |
| The FANUC Forest | FANUC | JAP | 100 Industrial Robotics | 0.38 | 3.0 | 0.35 |
| Microsoft Redmond Campus | Microsoft | USA | 80 Software | 0.38 | 1.9 | 0.04 |
| Tata Jamshedpur Works | Tata | BHT | 40 Steel, 10 Tools | 0.05 | 2.0 | 0.07 |
| Toyota Kaikan Museum & Plant | Toyota | JAP | 50 Automobiles | 0.21 | 1.9 | 0.22 |
| Sibur Tobolsk Petrochemical Complex | Sibur | RUS | 320 Chemicals | 0.45 | 1.4 | 0.17 |
| Mount Whaleback Mine | BHP | AST | 150 Structural Metals | 0.25 | 0.99 | 0.42 |
| Cenpes Research Center | Petrobras | BRZ | 100 Chemicals | 0.12 | 1.0 | 0.16 |
| Bengal Coal Raniganj Mine | Coal India | BHT | 30 Energy and Carbon Minerals, 10 Structural Metals | 0.04 | 0.92 | 0.03 |
| Hyundai Ulsan Factory | Hyundai | SKO | 40 Automobiles | 0.13 | 0.75 | 0.17 |
| The Roche Tower | Roche | SWI | 150 Drugs | 0.37 | 0.38 | 0.81 |
| El Águila Tampico Refinery | Pemex | MEX | 20 Explosives, 15 Chemicals | 0.02 | 0.65 | 0.15 |
| Rolls-Royce Derby Works | Rolls-Royce | GBR | 20 Automobiles, 10 Aeroplanes | 0.04 | 0.58 | 0.08 |
| Ford Rouge Plant | Ford Motor Company | USA | 20 Automobiles, 20 Tools | 0.09 | 0.49 | 0.01 |
| JSW Vijayanagar Works | JSW Steel | BHT | 150 Steel | 0.29 | 0.24 | 0.02 |
| NIOC Masjed Soleyman Oil Field | National Iranian Oil Company | PER | 20 Explosives, 15 Chemicals | 0.02 | 0.50 | 0.18 |
| IKEA Älmhult Campus | IKEA | SWE | 100 Furniture | 0.12 | 0.38 | 0.43 |
| Mayak Production Association | Rosatom | RUS | 300 Electricity | 0.42 | 0.00 | 0.04 |
| Jamnagar Refinery | Reliance Industries | BHT | 150 Chemicals | 0.11 | 0.30 | 0.01 |
| Boeing Everett Factory | Boeing | USA | 25 Aeroplanes | 0.00 | 0.38 | 0.01 |
| Cainiao Logistics Park | Alibaba | CHI | 250 Transportation | 0.37 | 0.00 | 0.01 |
| LKAB Kiruna Iron Mine | LKAB | SWE | 30 Structural Metals, 10 Energy and Carbon Minerals | 0.05 | 0.32 | 0.31 |
| Vostochny Cosmodrome | Roscosmos | RUS | 40 Launch Capacity | 0.36 | 0.00 | 0.03 |
| CATL Gigafactory | CATL | CHI | 2 Advanced Materials | 0.35 | 0.00 | 0.01 |
| Novo Nordisk Kalundborg Plant | Novo Nordisk | DEN | 140 Drugs | 0.30 | 0.00 | 0.44 |
| Siemens Erlangen Campus | Siemens | GER | 30 Electronic Components, 15 Wired Telecommunication Gear | 0.12 | 0.16 | 0.03 |
| Biocon Park | Biocon | BHT | 120 Drugs | 0.27 | 0.01 | 0.01 |
| Nintendo Development Center | Nintendo | JAP | 25 Consumer Appliances | 0.06 | 0.20 | 0.03 |
| Jean-Luc Lagardère Plant | Airbus | FRA | 70 Aeroplanes | 0.24 | 0.00 | 0.03 |
| Dassault Merignac Plant | Dassault Aviation | FRA | 70 Aeroplanes | 0.24 | 0.00 | 0.03 |
| Volkswagen Autostadt | Volkswagen | GER | 166.5 Transportation | 0.21 | 0.00 | 0.02 |
| BAE Systems Samlesbury Aerodrome | BAE Systems | GBR | 60 Aeroplanes | 0.20 | 0.00 | 0.03 |
| Infosys Mysore Campus | Infosys | BHT | 40 Software | 0.18 | 0.00 | 0.01 |
| Tencent Seafront Towers | Tencent | CHI | 30 Software | 0.11 | 0.00 | 0.00 |
| The Lakhta Center | Gazprom | RUS | 50 Oil | 0.09 | 0.00 | 0.01 |
| Mitsubishi Nagasaki Shipyard | Mitsubishi Heavy Industries | JAP | 60 Merchant Marine | 0.07 | 0.00 | 0.01 |
| Palazzo ENI | ENI | ITA | 40 Oil | 0.06 | 0.00 | 0.01 |
| Rheinmetall Unterlüss Proving Ground | Rheinmetall | GER | 20 Small Arms, 20 Ammunition | 0.05 | 0.00 | 0.01 |
| OCP Khouribga Phosphate Mine | OCP | MOR | 30 Chemical and Industrial Minerals, 5 Energy and Carbon Minerals | 0.05 | 0.00 | 0.09 |
| Izhevsk Arms Factory | Kalashnikov | RUS | 20 Small Arms, 20 Ammunition | 0.05 | 0.00 | 0.01 |
| A.P. Møller Copenhagen Wharf | Maersk | DEN | 30 Merchant Marine | 0.05 | 0.00 | 0.08 |
| Suez Company Ismailia Headquarters | Suez Canal Authority | EGY | 30 Merchant Marine | 0.05 | 0.00 | 0.01 |
| Michelin Clermont-Ferrand Works | Michelin | FRA | 20 Automobiles | 0.04 | 0.00 | 0.00 |
| SECN Ferrol Shipyard | Navantia | SPA | 20 Steamers, 15 Tools | 0.03 | 0.00 | 0.01 |
| San Miguel Manila Brewery | San Miguel | PHI | 30 Groceries, 10 Meat | 0.03 | 0.00 | 0.01 |
| BASF Ludwigshafen Works | BASF | GER | 20 Explosives, 15 Chemicals | 0.02 | 0.00 | 0.00 |
| Thyssen Steelworks | Thyssenkrupp | GER | 40 Steel | 0.02 | 0.00 | 0.00 |
| Bayer Leverkusen Plant | Bayer | GER | 25 Chemicals, 15 Dye | 0.01 | -0.06 | 0.00 |
| SAP SE Headquarters | SAP | GER | 50 Software | 0.23 | -0.98 | -0.08 |
| Huawei Ox Horn Campus | Huawei | CHI | 30 Digital Access | 0.12 | -3.2 | -0.05 |

## To check in a game

- `TE_SELF_CHECK OK modern_start_flagships` on February 1, 2026 and January 1, 2027. The level cap of a flagship comes from its company's
  prosperity, which starts low. Nothing known removes a building above its cap, but no game has shown it. If some are gone by
  2027, give the countries the cap in another way.
- Output of chips in Taiwan and oil in Saudi Arabia, and both countries' GDP, against run 35.
- Navantia's shipyard: its two later methods employ nobody (`pm_modern_company_shipbuilding`, `pm_advanced_company_shipbuilding`), so it
  starts on the first one.
