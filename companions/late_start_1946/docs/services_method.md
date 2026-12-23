# How the 1946 services and treasuries are made

`data/services.csv` has one row for each country that starts with more than the least the game allows.
`tools/build_services.py` checks it and writes `common/history/countries/zz_te_late_start_services.txt` and
`common/scripted_effects/te_late_start_treasuries.txt`. Nothing here has been played yet.

## Service levels

Each column is one of the game's institutions. A country only has the ones its laws bring, and the tool refuses a level
for one it lacks. **An empty cell is level 1**, except in `schools`. In 1946 technologies allow up to 6 for schools, 5 for
most services and 2 to 4 for ministries, less in poorer countries; the main mod's ceiling is 9.

- **`schools` follows a rule**, and a number in the cell overrides it. It is the level at which as many children get an
  education as adults could read, by the wealth and literacy in `data/economy/`. A lower level would let literacy slip
  and a higher one would raise it. The rule never saw figures for years of schooling, yet it lands close to most of
  them: 6 for Britain (6.5 years), 5 for Argentina (4.7), 2 for Mexico (2.2) and 1 for China (1.5). America (8.9 years)
  stops at its cap, 6.
- **`health`**: 4 for care free to all (only New Zealand), 3 for a national service or compulsory insurance that reached
  most people, 2 for insurance for some or a system in ruins, 1 for the rest. Britain is at 3 so that its National Health
  Service is still to come.
- **`pensions`**: 3 where social spending was large by the standards of the time, 2 where it covered some, 1 for the
  rest. The effects are strong: a level raises the lowest wages by 10 to 15% and costs the state about 0.4% of GDP.
- **`police`** and **`home`**: 3 for a settled state, 4 for a police state, 2 where the force was new, small or being
  rebuilt, 1 where the government barely held the country.
- **`safety`** and **`labor`**: 3 for the strongest unions and factory inspectors, 2 for the rest of the industrial world.
- **`war`**: a level raises soldiers' pay by 20%, so only the three great powers have 3.
- **`foreign`, `commerce`, `bank`, `intelligence`, `propaganda`, `culture`, `colonial`**: 1 unless the ministry
  mattered well beyond the country's size.

The levels are judgments from the sources in `data/sources/services.csv`, and from memory where a row cites none.

## What they cost

A service level uses 1 bureaucracy for each 100,000 people in incorporated states, at least 10, changed by laws and
technologies. People, states, commanders and buildings the government owns use the rest. `report` prints each country's
total beside what its offices make, and **`needed`: the offices that make 1.2 times what it uses**, which is where the AI
stops building them. `bureaucracy(tag, owned, one).needed` gives the same to another tool. It leaves out generals and
admirals the game makes up itself, and offices that lack workers.

Offices follow population alone in `tools/build_economy.py`, and that doesn't fit: the Soviet Union, the United States,
Yugoslavia, China, Romania and the Philippines come out well short, and Iran, Morocco and Portugal have too many. A
country that is short wastes taxes from the first day. China would need the most offices of all for a single level of its
13 services, because each costs it 4,200. Dropping laws it hardly enforced would help more than offices would.

## Debt and gold

`treasury` is a share, not a sum: -70 is a debt of 70% of what the country may borrow, 60 is gold at 60% of what it may
hold, and an empty cell keeps the game's own start, 25% of the gold. The game's limit is only about half of GDP, so
Britain's real debt of 268% of GDP would bankrupt it at once. The game also keeps either a debt or gold, never both.

1. **A debtor gets 0.26 of its real debt**: 268% of GDP makes 70, and France's 69% makes 20 with rounding.
2. **Half of that if it had a lot of gold or money owed to it abroad**: Canada, Belgium, Australia, New Zealand, South Africa.
3. **No debt at all if the war left it a lender**, whatever it owed its own people: the United States, Switzerland, Sweden,
   Argentina, India. Their gold share is a judgment from the tonnes held in 1945.
4. **The defeated and the occupied** go by reparations and unpaid foreign loans, not by war debts that inflation or the
   occupiers had wiped out. Germany's zones owe nothing.
5. **The Netherlands is held at 35, not the 60 of the first rule.** The AI cuts officials' pay above 25%, stops most
   construction at 40% until the debt is back to 20%, and cuts soldiers' pay above 50%. Most of the Dutch debt was owed at
   home and had just been frozen. So Britain is the only country that starts past 40, on purpose: watch it first.

The limits follow GDP, which history files can't read, so `te_late_start_treasuries` sets the money as the campaign opens.

## In a test game

`late_start_services` and `late_start_treasuries` report after a month. `TE_LATE_START budget` lines come with each census,
and `build_services.py game <debug logs>` sets them beside what this tool expects. Look for:

- `used` far from the figure in brackets: the sums above are wrong, and so is `needed`.
- Britain's debt still growing after a year, or near its limit: lower it in the table.
- A treasury far from its share in the first line but the last self-check OK: money moves faster than expected.

If `late_start_treasuries` says BROKEN with the credit at 0 in the first line, move the call from
`te_late_start_selfcheck_start` to an event two days in, as `te_late_start.20` does for power.
