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
most as many as its limit allows. `status` says what became of each: `pick`; `asked`, one of the seven that the owner wanted
there from the start whatever their score (see below); `no`, with the reason in `basis`; `blocked`, where the start itself keeps it out (seized German trusts, railways and
ports, which the start gives to the state); and `abroad`, a company that was really a branch of one in another country,
which owns its buildings instead.

Three kinds of country needed an answer of their own:

- **State-run economies.** The Soviet companies are state plants, under their Soviet names. The state gives up their levels,
  and the game then runs the headquarters with officials and pays the state most of the profit.
- **Germany.** Works that ran under Allied orders: Bayer, BASF, Volkswagen and Siemens. IG Farben and Krupp were seized, so
  they stay out, and until 1966 nobody can found IG Farben (`te_start_has_seized_ig_farben`): in four test games the American zone's AI
  had founded it by 1949, in two of them by April 1946. The steel trust was seized too, but it is one of the seven.
- **Japan.** The four great family groups are whole, because their breakup was approved in November 1945 and not begun.

Only company types that the game or the main mod already has are used, since a new one would need Private Actors, prestige
goods and pictures in the main mod. So General Motors, ICI and Union Minière are missing. `name` renames a type that would
be out of date, such as Bolckow Vaughan (Dorman Long by 1946).

### Seven more, whatever their score

Whatever nobody has founded is anybody's: by April 1946 Brazil had founded Thyssen and the Netherlands Jardine Matheson. So seven
companies that existed in 1946 and have five levels to own start too, and no slot is kept free for them any more (owner, January 1,
2027): Toyota and Ajinomoto (Japan), Pfizer (United States), Dassault (France), Jardine Matheson (Britain), IKEA (Sweden) and the steel
trust (British zone, `company_thyssen`). Japan, the United States, France and Britain are then at their limit. The American and Japanese
limits count the trust-busting law: a country that repeals it is one over, until a technology adds a slot or a company closes.

- Toyota needs all of Japan's car plants, and the sums gave four. `data/works.csv` adds the fifth, in Tokai. A full run of
  `build_economy.py` now moves about 160 building counts elsewhere whether or not that row is there, because its tables have changed
  since the files were made. So on January 1, 2027 only the plant and the new owners were written, and nothing else was resized.
- Jardine Matheson's seat is Hong Kong (`SHAOZHOU`). Ports belong to the state, so it owns five levels of London's trade center.
- Samsung, HP, Sony and Nintendo can't start: their countries have fewer than five levels of what they own. Disney could, but America
  has no slot left.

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

`build_economy.py` calls `hand_over()` as its last step. `report` prints each company's score and levels, `wanted` what the start lacks for the ones
left out, and `--check` what is wrong. `test_late_start_companies.py` runs the check.

`debug.log` says `TE_SELF_CHECK OK late_start_companies` in the first month and again in January 1947 if every company is
still there. If not, `TE_LATE_START company gone` names each missing one.
`common/character_templates/zz_te_late_start_executives.txt` corrects two executives, by hand.

## Companies kept at home

The main mod ties its companies to no country: whoever meets the conditions founds them, and a campaign from 1836 has had a
century to diverge. In 1946 history hasn't diverged yet, and in both long games of December 31, 2026 France had Hyundai from
January 1946. So here each of the main mod's 75 real companies can be founded only at home at first, and then by everyone (owner,
January 1, 2027):

- until January 1, 1966, if it was founded before then. That holds for the ones that start, too, because a company can close:
  Argentina had Bayer in 1957;
- until January 1 of the year it was founded, if that came later.

How it works:

- **Home** is incorporated land in the region of its headquarters. So either Korea may found Hyundai, and whoever governs
  Bombay may found Reliance, but Portugal's Goa and Macau and America's Bonin Islands don't count. Where the start puts a headquarters
  in another region than the main mod does, home is the start's: Volkswagen's is Hannover, not Saxony. Jardine Matheson's is
  London, because Hong Kong isn't incorporated. Universal Pictures' is California.
- At home a company may come early, as soon as its other conditions are met.
- The list is the `te_company_home_first` lines in the main mod's `extra_companies_flavored.txt`. Hyundai has 1967, when its car
  company was founded, not the builder's 1947. The switch is `te_start_keeps_companies_home`, which only this mod turns on. It can't be
  done from here alone without copying all 75 companies, since a second `attainable` block may not be injected.
- The companies of fiction aren't on it: their technologies are a century away.
- Vanilla's own companies need nothing: nearly all ask for land or a culture of their region already, Iran's oil company of 1951
  included.

The ones that open later than 1966:

| Home | Companies and years |
|---|---|
| United States | Intel 1968, Microsoft 1975, Apple 1976, Genentech 1976, Oracle 1977, Verizon 1983, Boston Dynamics 1992, Nvidia 1993, Amazon 1994, Lockheed Martin 1995, Netflix 1997, Google 1998, SpaceX 2002, OpenAI 2015, Axiom Space 2016 |
| China | Huawei 1987, Tencent 1998, Alibaba 1999, BGI 1999, CATL 2011, ByteDance 2012; Formosa: TSMC 1987 |
| India | Reliance 1973, Biocon 1978, Infosys 1981, JSW Steel 1982 |
| Soviet Union | Gazprom 1989, Sibur 1995, Rosatom 2007, Roscosmos 2015 |
| Japan | SoftBank 1981 |
| Germany | SAP 1972, BioNTech 2008 |
| Canada | BlackBerry 1984, Shopify 2006 |
| Others | Hyundai 1967 (Korea), Airbus 1970 (France), Cochlear 1981 (Australia), ASML 1984 (Netherlands), BAE Systems 1999 (Britain) |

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

`build_companies.py wanted` prints the current list. With oil placed by `data/oil.csv`, the gaps that history argues against,
whatever the companies need, are: South Africa without gold; Chile and Austria without arms factories. Fifteen more companies are a few
levels short of five, in Cuba, Brazil, Sweden, Switzerland, Denmark, the German zones and elsewhere.

## When the German zones join

In test games the British zone's ordinary companies passed to West Germany in 1949, nine in all where its limit was seven, while
Volkswagen and Bayer were dissolved and their works left to themselves. So `te_late_start_join_western_zones` closes the British zone's
ordinary companies first, and founds these two and the steel trust again after the annexation if they are gone
(`te_ls_found_again` in `te_ls_germany.txt`). Each gets five new levels: Volkswagen of car plants in Hannover, Bayer of chemical plants
in North Rhine and the trust of steel mills in the Ruhr. Their old levels stay with the works: script can only move a number of levels
written out beforehand, and emptying an owner's share has crashed the game.

West Germany's limit is seven: six technologies and the trust-busting law. In game U the American zone already had six companies, so only
Volkswagen came back. Now an AI also closes as many of its own ordinary companies as the three need slots, and their works carry on
without them. A player keeps everything, gets the three on top and may be over the limit, which cuts every company's bonuses, until
something closes.

## To check in the game

1. `TE_SELF_CHECK OK late_start_companies` in the first month and in January 1947.
2. `TE_SELF_CHECK OK late_start_companies_abroad` at the same times. `TE_LATE_START company abroad` lists each country's
   holdings in another. `company at home` asks the same about a building that only a company owns in its own country, so
   if that says NO as well, the check is wrong.
3. A few headquarters stand in the right states, with the levels that `report` gives: US Steel (Pennsylvania), Azneft
   (Azerbaijan), Royal Dutch Shell (Holland, once the East Indies have oil) and Bayer (North Rhine).
4. The Soviet headquarters runs as "government run", and its levels no longer count as the state's.
5. No country is over its limit in the companies panel: the United States shows 7 of 7.
6. Private Actors gives each company its firm in the first month, and nothing in `error.log` names a company.
7. The new names show, such as Pemex and Vickers-Armstrongs, in the panel and in Private Actors.
8. Misr isn't led by Talaat Harb.
9. The census of August 1947 against the run before: GDP of the big six, and offices' share of jobs.
