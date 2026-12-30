# Industry, 2026: the method

`data/industry.csv` says what each country makes, one row for each country and product, for tuning the economy.
`build_economy.py` places power plants and nine industries by it ([economy_method.md](economy_method.md)). Sources are in `data/sources/industry.csv`. Every figure was looked up on December 25, 2026; one that had to be
worked out says "Estimate" in its note. A country the sources leave out has no row, which doesn't mean it makes nothing.

`tools/read_industry.py` writes the products marked * from Our World in Data's tables. The other rows were entered by hand.

| Products | Year | Rows | World total here, and the published one |
|---|---|---|---|
| `electricity_*` *: coal, gas, oil, nuclear, hydro, wind, solar, biomass_other (with geothermal), TWh | 2025, or 2024 where that isn't out | nearly all countries | 31,720 of 31,770 |
| `steel_oxygen`, `steel_electric`, `steel_open_hearth`, million tonnes | 2025 | 56 countries | 1,830 of 1,849 |
| `semiconductor_capacity`, thousand 200 mm wafers a month | 2025 | 14 | 33,690 of 33,700 |
| `chip_exports`, `electronics_exports` (all of HS 85), billion dollars | 2024 | 39, 101 | electronics 3,230 of 3,150 without Hong Kong |
| `oil_refining`, `oil_refining_capacity`, thousand barrels of crude a day | 2025 | 69, 68 | 82,200 of 83,100, and 101,600 of 103,800 |
| `motor_vehicles`, thousand | 2025 | 41 | 94,300 of 96,400 |
| `ships`, thousand gross tons of merchant ships | 2025 | 27 | 77,200 of 77,300 |
| `aircraft_revenue`, `aircraft_exports`, billion dollars | mostly 2024, 2023 | 20, 31 | none |
| `software_revenue`, `software_exports` (all computer and telecom services), billion dollars | mostly 2024 | 41, 77 | none |
| `data_centers`, megawatts | 2024 | 76 | none |
| `robots_installed`, `robots_made`, units | 2025, Japan's making 2024 | 12, 2 | none |
| `smartphones`, percent of the world's | 2025 | 3 | |
| `mobile_phones`, `refrigerators`, `air_conditioners`, million | 2025 | China only | |
| `appliance_revenue`, `refrigerator_exports`, `air_conditioner_exports`, billion dollars | 2024, 2025 | 28 European, 50, 38 | refrigerators 65 of 66, air conditioners 68 of 70 |
| `tourist_arrivals`, million, and `tourism_receipts`, billion dollars | 2025 back to 2022 | 124, 100 | arrivals 1,300 of 1,520 |
| `air_passengers` *, million, by where the airline is registered | 2023, or 2022 | 145 | 4,270 of 4,270 |
| `grain` *, `meat` *, million tonnes | 2024 | nearly all countries | 3,130 of 3,130, 374 of 374 |
| `fertilizer_nitrogen`, `_phosphate`, `_potash` *, million tonnes of nutrient | 2024 | 69, 50, 24 | 124, 47, 44 of the same |
| `cotton`, thousand tonnes of lint | harvest of 2025/26 | 23 | 25,600 of 26,570 |
| `plastics`, million tonnes: published for eight regions, and shared out by GDP within all but China and Japan | 2024 | 92 | 425 of 431 |
| `cement`, million tonnes | 2025 for 14, 2023 for the rest | 133 | 3,770 of 3,800 |

**Minerals** (lithium, rare earths, nickel, cobalt, manganese, graphite, platinum metals, bauxite, potash, phosphate) are in
`data/minerals.csv` ([resources_method.md](resources_method.md)) and not repeated here.

## Who gets what

- **Territories** count for the country that owns them on the map: Hong Kong's power is China's, Puerto Rico's America's.
  Trade and tourism leave out Hong Kong and Macau, whose exports mostly pass through and whose visitors mostly come from China.
- **Divided countries** (Libya, Yemen, Sudan, Somalia, Syria, the Congo, Myanmar) are counted whole by the sources and shared
  out here by the people each side holds. That is rough: a dam or a refinery stands on one side.
- **Ukraine's** power is the IEA's for 2024, since the main source stops in 2022. No source says what is made on occupied land.

## Weak spots

- **Steel by process** is published for 39 countries. Thirteen more have a published total and a split worked out from the
  source's rows for groups of smaller countries or a roadmap of Southeast Asia's industry. Of these, Kenya, Morocco, Peru,
  Bangladesh and Pakistan are only assumed to be all electric. For four more in the Middle East the source gives the whole
  group as electric.
- **Chips:** SEMI publishes regions, as a forecast for 2025 made in June 2024. Inside Europe the split follows the turnover of
  makers of electronic components, which counts more than chips. Singapore, Malaysia and Israel are what is left over.
- **Refining** is what plants took in. India, Algeria, Vietnam and Australia took in more than the capacity listed. New Zealand's
  listed capacity is left out, since nothing is refined there. Eurostat's figures for 2024 agree within 20%.
- **Aircraft revenue isn't one measure.** Europe's is the turnover of aircraft makers, America's all of aerospace and defense,
  and those of China, Russia and India are from 2017. Use it for the order of countries, not for shares.
- **Software revenue** lacks Britain, Japan and South Korea, for which no figure was found. Their exports are in. Ireland's
  exports and revenue are swollen by foreign firms that book sales there.
- **Data centers** come from an atlas that doesn't name the source of each figure. A narrower count by Cushman & Wakefield is in the
  notes: it has China at 5,490 megawatts, not 31,900.
- **Phones and appliances:** only China publishes units. Exports show who else makes appliances, but miss what is sold at home,
  above all in India and the United States.
- **Arrivals** for 43 smaller countries are from 2022, still low after the pandemic. Dollars are at each year's average rate.
