# Companies, 1946: the method

`data/companies.csv` lists the companies considered for each country, how each scores and what it owns.
`tools/build_companies.py` turns the ones picked into companies that exist on January 1, 1946.

## What the game asks for

- A country holds only as many companies as its technology and laws allow, from two to seven in 1946. Over the limit, all
  of them lose their bonuses.
- A company needs at least five levels of the buildings on its list, or the game closes it
  (`COMPANY_MINIMUM_LEVELS_PER_HQ`). Every company vanilla starts with has five or more.
- Vanilla founds its first companies in `common/history/countries` (`add_company`, then the founding date and the home
  state) and names them as owners in `common/history/buildings`. The headquarters needs no placing. This mod does the same.
- A company raises the throughput of a building in proportion to the levels it owns there: 10%, up to 20% more for the
  country's prestige, 5% for mass media and 10% for trust busting laws. That comes to about 45% in the United States, a
  third in the other great powers and 15 to 20% elsewhere.

## The score

Out of 100, from four marks between 0 and 5:

| Mark | Weight | What it asks |
|---|---|---|
| `size` | 40 | Revenue, assets or workers, next to the country's own economy |
| `strategy` | 25 | What the state could not do without: steel, oil, arms, coal, ships |
| `fit` | 20 | How well the game's company matches the real one of 1946: its name, its home and its buildings |
| `politics` | 15 | How far governments listened to it, or fell over it |

Profit isn't a mark, because few figures for 1945 are to hand and wartime contracts and occupation bent them. The figures
for size and dates have a source where `sources` names one. The marks, and every row without a source, are judgment.

A company needs 50 points. A country takes the highest scores, but not two companies with the same main business, and at
most one fewer than its limit, so that the player and the AI can found one of their own. `status` says what became of each:
`pick`; `no`, with the reason in `basis`; `blocked`, where the start itself keeps it out (seized German trusts, railways and
ports, which the start gives to the state); and `abroad`, a company that was really a branch of one in another country,
which owns its buildings instead.

Three kinds of country needed an answer of their own:

- **State-run economies.** The Soviet companies are state plants, under their Soviet names. The state gives up their levels,
  and the game then runs the headquarters with officials and pays the state most of the profit.
- **Germany.** Only works that ran under Allied orders: Bayer, BASF, Volkswagen and Siemens. IG Farben, Krupp and the steel
  trust were seized, so they stay out.
- **Japan.** The four great family groups are whole, because their breakup was approved in November 1945 and not begun.

Only company types that the game or the main mod already has are used, since a new one would need Private Actors, prestige
goods and pictures in the main mod. So General Motors, ICI and Union Minière are missing. `name` renames a type that would
be out of date, such as Bolckow Vaughan (Dorman Long by 1946).

## From the table to the game

`holdings` gives each company a percentage of the country's levels of a building, or of a subject's (`DEI:oil_rig=60`).
`hand_over()` takes those levels from whoever build_economy.py gave them to, first in the company's home state and then
where most are. The highest score chooses first. If the percentages come to fewer than five levels, the company gets more of
the same buildings, and if there aren't five at all, it is left out until there are. So nothing here depends on today's
building levels.

Holdings may lie in any country: Anglo-Iranian owns Iran's wells, and Standard Oil (New Jersey), Shell and Anglo-Iranian
share Venezuela's and Iraq's. Vanilla starts with companies owning land only in their country's subjects, but with Dutch
investors owning part of a trade center in independent Japan, without a treaty on investment. So this should work, and the
self-check `late_start_companies_abroad` says whether it did. If it didn't, set `ABROAD = False` in the tool and run
`build_economy.py`: the wells go back to local owners. No treaty gives these companies the right to build more there.

`build_economy.py` calls `hand_over()` as its last step. Without it, `python3 tools/build_companies.py` does the same to the
building files on disk, once. `report` prints each company's score and levels, `wanted` what the start lacks for the ones
left out, and `--check` what is wrong. `test_late_start_companies.py` runs the check.

`debug.log` says `TE_SELF_CHECK OK late_start_companies` in the first month and again in January 1947 if every company is
still there. If not, `TE_LATE_START company gone` names each missing one.
`common/character_templates/zz_te_late_start_executives.txt` corrects two executives, by hand.

## What they do to the economy

Measured with `estimate_economy.py`'s method on the buildings of December 23 (092c29c), with the companies' throughput
added: 69 companies in 31 countries own about 6% of the world's factories and mines. World GDP rises about 1%, the United
States' 2.7%, Britain's 2%, the Soviet Union's 1.8% and France's 1.2%. In small countries the estimate moves by a few
percent either way, because trade in it settles differently after any change. Not in that figure:

- A company's headquarters employs half as many people a level as the financial district it takes over from.
- In a state-run economy the headquarters employs 100 people a level where the state's ownership employed none.
- The AI builds what its companies want far more eagerly, and in time a prosperous company gives its country a bonus.

`estimate_economy.py` itself still counts every level of a building for its first owner and knows no throughput bonus.

## Buildings the start lacks

`build_companies.py wanted` prints the current list. After 18ed049 the gaps that history argues against, whatever the
companies need, are: South Africa without gold; Saudi Arabia and Kuwait without oil, and Iran and Iraq with next to none;
Japan without silk; Bolivia with one mine; Chile and Austria without arms factories. Thirteen more companies are a few
levels short of five, in Cuba, Brazil, Sweden, Switzerland, Denmark, the German zones and elsewhere.

## To check in the game

1. `TE_SELF_CHECK OK late_start_companies` in the first month and in January 1947.
2. `TE_SELF_CHECK OK late_start_companies_abroad` at the same times. `TE_LATE_START company abroad` lists each country's
   holdings in another; the ones marked `(subject)` are what vanilla does too, so if they say NO, the check is wrong.
3. A few headquarters stand in the right states, with the levels that `report` gives: US Steel (Pennsylvania), Azneft
   (Azerbaijan), Royal Dutch Shell (Holland, once the East Indies have oil) and Bayer (North Rhine).
4. The Soviet headquarters runs as "government run", and its levels no longer count as the state's.
5. No country is over its limit in the companies panel: the United States shows 6 of 7.
6. Private Actors gives each company its firm in the first month, and nothing in `error.log` names a company.
7. The new names show, such as Pemex and Vickers-Armstrongs, in the panel and in Private Actors.
8. Misr isn't led by Talaat Harb.
9. The census of August 1947 against the run before: GDP of the big six, and offices' share of jobs.
