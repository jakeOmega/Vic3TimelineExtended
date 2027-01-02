# Government services, 2026: the method

`tools/build_services.py` gives each country the levels of its institutions and writes
`common/history/countries/zz_te_modern_start_services.txt`. It also writes `common/scripted_effects/te_modern_start_schooling_table.txt`
from `data/schooling.csv`, what each country's schools offer beyond the law. `build_services.py report` lists every country's levels, what
they cost and the offices they need. Treasuries are in `data/budgets.csv` ([budgets_method.md](budgets_method.md)), so the
`treasury` column of `data/services.csv` stays blank.

A country only has the services its laws bring (`data/nations/`), and technology bounds each level. The scale is the 1946
start's: 1 is a service that barely runs, 2 one that reaches part of the country, 3 a good one, 4 or 5 among the best.

## Where a level comes from

1. **A number in `data/services.csv`**, set by hand, with the reason in `note`. The tool refuses one above what laws and
   technology allow.
2. **Otherwise the rule below**, from `data/service_figures.csv`, `data/budgets.csv` and `data/money.csv`, held to what laws and
   technology allow. So a change of laws needs no change here.
3. **`schools`** follow literacy, as in the 1946 start: the level that teaches as many children as adults can read.

| Service | Level 2 | Level 3 | Level 4 | Level 5 |
|---|---|---|---|---|
| Health: coverage index, and public health spending in % of GDP (the lower of the two) | 50, 1% | 65, 2.5% | 75, 4.5% | 80, 7% |
| Pensions: people with any social protection, and government spending in % of GDP (the lower) | 30%, 15% | 65%, 25% | 90%, 40% | |
| Police and Home Affairs: land the government controls | 80% | 90%, and under 20 murders a year for each 100,000 people | a police state | |
| Safety and Labor: rule of law from 0 to 1, breaches of labor rights from 10 to 0 (the lower); for Safety, deaths at work too | 0.5, 2.5 | 0.8, 1 | | |
| War: military spending in % of GDP | 3.5% | by hand | | |
| Foreign Affairs: embassies and consulates | 110 | 200 | 260 | |
| Commerce: share of world exports | 0.8% | 2.5% | 8% | |
| Bank: rule of law. 1 with a currency peg or inflation from 15% | 0.3 | 0.8 | by hand | |
| Intelligence: a police state, or military spending | 3.5% | by hand | by hand | |
| Propaganda: freedom of expression from 0 to 1, the less the higher | 0.25 | 0.1 | 0.04 | |
| Culture: embassies and consulates | 200 | by hand | by hand | |
| Environment: rule of law, and research in % of GDP (the lower) | 0.7, 0.5% | 0.9, 2% | | |
| Refugees: refugees for each 1,000 people | 3 | 10 | | |
| Science: research in % of GDP | 0.8% | 1.8% | 3% | |
| Consumer Protection: rule of law, and government spending (the lower) | 0.7, 25% | 0.9, 40% | | |
| Religion and Urban Planning | all who have it | by hand | by hand | |

- **A police state** has the secret police law, a rule of law under 0.15, and control of 90% of its land.
- **Small countries** stop at 1 under 200,000 people and at 2 under a million, schools and levels set by hand aside. Until January 2027
  a level cost them as much as a country of a million. Now the floor is 100,000 people (#3596), and the limits stay, or the saving would be spent again.
- **Offices for small countries:** none where the states' own work covers the need, as in Tonga and Tuvalu. Where one office is enough, it runs the
  oldest method that does the job (`lone_office`): drawers in São Tomé, teletype in Barbados and Belize. An office can't run in part, so the newest would cost
  them the computers of a far larger country.
- **A missing figure** counts as the bottom of the scale, except land, murders and deaths at work, which count as average.
- **Environment and Culture have no good measure**, so their figures only stand in for one.
- The figures are each source's latest, mostly 2023 to 2025; a few small countries' are older. Sources are in
  `data/sources/services.csv`. Eight unrecognized governments have none, and their levels are judgments, as are North Korea's
  and Taiwan's.

## Free universities, guaranteed places and adult education

The main mod asks every country about these three in its first months (`te_schooling_events.1` to `.3`). In 2026 each had settled them long
ago, so all three count as asked everywhere (`te_modern_start_schooling`). Each can come back from 2031, at the main mod's 2.5% a year
(`te_edu_again_waits`). Interest groups may petition for other amendments from April 2026: each country rolls once a year on a day of its own, and
one petition keeps the next away for five years, so they don't come in a wave.
`data/schooling.csv` has the countries that open with an amendment, each with a source:

- **`tuition`, Tuition-Free Higher Education (51 countries)**: public universities charge their own citizens no tuition for a first degree.
  Fees for registration, for foreigners, for evening or English courses, or for studying too long don't count against it, and neither do
  entrance exams that few pass. Left out, because many of their own students pay: Russia, Kenya, Uganda, Tanzania, Kazakhstan, Croatia,
  Lithuania and other countries with free places for the best only; Chile and Trinidad and Tobago, by family income; France, Belgium,
  Italy, Spain and Luxembourg, low but real fees; Britain, where only Scotland is free; Turkmenistan, which has let universities charge
  since 2021. Qatar, Oman, Bahrain and Fiji are left out because no source found says either way. Libya, Iraq, the Emirates, Brunei,
  Panama and North Korea rest on one source each.
- **`adults`, Adult Education (51)**: a public open or distance university, or 15% or more of people from 25 to 64 in training in the last
  four weeks (Eurostat, 2025). The United States has neither, but federal law pays for adult classes in every state. Iran's open
  university is public too, but the amendment can't sit on Religious Schools. Many countries outside Europe have adult classes no source
  here counts.
- **`places`, Guaranteed Places (2)**: Germany and Austria, where the law gives a training place to those who find no apprenticeship. The
  European Union's Youth Guarantee isn't enough: it is a recommendation, and a job offer meets it. The amendment needs the full
  demographics rule and Compulsory Secondary Education.

Tuition-Free Higher Education adds 15% to what universities do and to what the schools cost, Adult Education 10% to the schools' cost, and
Guaranteed Places 30%.

From 2031 the AI may repeal one, when most of its government is against it: see `later_years.md`, "Acts on banks and schools".

China, Vietnam and Laos have State-Led Language Reform, where the main mod also asks who keeps the standard and how to treat minority
languages. China has a law on the standard language that the state enforces, and since January 1, 2026 no longer allows schooling in a
minority language. Vietnam and Laos have scholars' institutes without such powers (a judgment), and teach in the national language alone,
small pilots aside. `common/history/extra_history.txt` sets these by hand.

## What they cost

Each level uses 1 bureaucracy for each 100,000 people, at least 10, so rich countries need about twice the offices they
needed with every service at 1. `build_economy.py` builds the offices, so rerun it after a change here.
