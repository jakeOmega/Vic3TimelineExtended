# People, cultures and faiths on January 1, 2026: the method

`tools/build_population.py` turns three tables in `data/people/` into the `population` and `state_pops` columns of
`data/economy/`, and into the peoples and faiths that `build_economy.py` writes as pops. Don't edit those columns by hand.
`build_population.py report GER` lists what a country, or a state, comes out with.

## How many people

1. **The total** of each place comes from the UN's World Population Prospects 2024, medium variant, on January 1, 2026
   (`totals.csv`). Places the UN lists apart, such as Puerto Rico or Hong Kong, stay apart until step 3.
2. **The spread** within it follows the latest regional figures (`regions.csv`, about 3,060 provinces): Eurostat's NUTS 3
   regions of 2025, national statistics offices by way of Wikipedia's and Wikidata's tables, and where neither has a figure,
   the Kontur population grid of 2023. Only their proportions count, since the total is the UN's.
3. **The game's states** get each province by where its people live: the provinces' borders (Natural Earth) are laid over the
   game's map, and the Kontur grid says how many people live in each overlap. `states` holds the result, such as
   `KABUL:AFG=0.7819;CENTRAL_HIGHLANDS:AFG=0.2181`.

### Where the total is not the UN's

| Place | Here | Why |
|---|---|---|
| Ukraine without Crimea | 32.6 million, 3.1 million of them under Russian occupation | The UN has 39.7 million with Crimea: its forecast of 2024 let most refugees return by now. An estimate for the start of 2026 has under 29.5 million where the government rules, and more than 3 million in the occupied parts |
| Crimea | 2.5 million, in Russia | Russia's census of 2021. The UN counts it in Ukraine |
| Northern Cyprus, Abkhazia, Somaliland, the Sahrawi Republic, Wa State | A fixed part of their UN country | Counts or estimates of their own; the rest keeps what is left |
| The camps at Tindouf | 173,600 Sahrawis, taken from Algeria | The Sahrawi government runs them. With only the 40,000 east of the berm its economy also had no solution in the model |
| Christmas Island, the Cocos Islands, the Torres Strait, Easter Island, the Halaib Triangle, Diego Garcia | A few thousand each, set by hand | The game puts them in states of other countries, where a share by area gave Australia 5.1 million people |

Kiribati and Palau have no land in the game and are left out.

## Which peoples and faiths

`cultures.csv` has a row for each place, or for some of its regions (`places`: region names, or `@STATE`; a region's own row
comes first, then its state's, then the whole place's). `cultures` and `faiths` are shares of all the people. `own_faiths`
gives a people's own faiths; the others share what is left. The row `*` gives what small minorities (under a tenth) keep
wherever they live, such as Turks in Germany.

- **Sources** are each country's latest census or survey as its Wikipedia article gives it, and the articles of regions.
- **`basis`** says `count` where a census or survey gives about these shares, and `estimate` where they were fitted by hand:
  to the game's list of peoples, to regions no census splits, or in countries that count no peoples (France, Turkey, Iran,
  Nigeria). About seven in ten rows are estimates. The note says what stands for what: Kurds include Yazidis, Hui are Muslim Han.
- **No faith** counts as atheist, folk religion in China as Confucian, and Alevis, Alawites and Druze as Shiite.
- **Merged cultures** (`data/merged_cultures.csv`) are joined after the faiths are worked out, so the table can still tell
  Cantonese from Mandarin.
- **Small groups are dropped**, because every pop costs the game memory: a people or faith needs 2% of the place or 400,000
  people (`SMALL_SHARE`, `SMALL_PEOPLE`). That leaves about 4,600 pops, against 4,235 with the peoples of 1836.
  `data/people/kept.csv` names the exceptions: the largest groups that would vanish from a whole country, such as Germany's
  Ukrainians and America's Muslims, each in the few states where most of them live.

**Primary cultures** follow the same figures: `data/countries/` for this mod's own countries, two hand-written files in
`common/country_definitions/`, and `te_modern_start_people_setup` for vanilla's tags, whose definitions can't be read here.

- **South America:** vanilla's Argentina, Chile, Colombia, Ecuador, Paraguay, Peru, Uruguay and Venezuela have only the Platinean or Andean people of
  1836 (and Paraguay the Guarani). The start makes their people of today primary too. Before January 2, 2027 it didn't, and most of their people weren't of a primary culture.
- **Lost in January:** the main mod's decision `adopt_local_culture` gives a country whose own peoples have no homeland on its land the
  peoples of its capital instead, and the AI always takes it. In the long games Israel turned Mashriqi, the Comoros Malagasy, Nauru
  Melanesian and the M23's area Luba, all in January 2026. Mauritius, São Tomé, the Seychelles and Tuvalu have no such homeland either.
- `TE_SELF_CHECK OK|BROKEN modern_start_primary_cultures` at the opening and on February 1 covers every country but the United Arab Emirates and Qatar, where
  citizens are a minority. `build_population.py` writes it: the peoples named here, and each country's largest.

**African Americans** are not a primary culture of the United States. Its laws already give them nearly the full acceptance of
one (Multicultural citizenship and minority protection; worked out at 85 to 90 of 100), and primary status would leave nothing of the
discrimination that remains. So their communities open 20 points lower (`te_modern_start_community_start`), with the game's own
penalty for a people new to a state. It fades by a point a year. The 20 is a judgment, not a measurement.

- The penalty is on every people of African heritage, because a people assimilates into the most accepted one of its heritage group
  in a state: with it on one alone, African Americans would turn into Afro-Caribbeans.
- `te_modern_start_people_communities` takes the heritage group as a parameter, so it serves any country.
- As a side effect the Petty Bourgeoisie, which only takes primary cultures, loses its African American supporters.
- Brazil, Cuba and the Dominican Republic still count their peoples of African descent as primary.
- Not seen in a game yet. `TE_SELF_CHECK modern_start_communities` reads Georgia on February 1.

## After a change

Run `build_population.py`, `build_ages.py` and `build_economy.py`. The next steps depend on people, because buildings and jobs
are worked out from them.

## Literacy

The `literacy` column of `data/economy/` takes each country's latest figure since 2005 from Our World in Data's
[literacy rate](https://ourworldindata.org/grapher/cross-country-literacy-rates), 98 at most, and the row's note gives the year.
Where there is none it stays the estimate from income, which put North Korea at 52 and Guinea at 80 against measured rates of
100 and 40. A government that holds part of a country takes that country's figure, where it has one.
