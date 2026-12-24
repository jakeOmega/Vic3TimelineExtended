# The parties of 1946: the method

`data/parties.csv` names the parties of the countries that voted, or soon would, and says which interest groups belong in
each. `tools/build_parties.py` checks it and writes the game files; `cabinets` lists the groups a ruling party brings into
a cabinet that `data/nations/` leaves them out of.

Without it the game sorted the groups by its own weights and used vanilla's names, most of which stop around 1920. Britain
voted between Whigs and Tories, and America's Democrats were its conservative party.

## The table

`tag,party,name,groups,note`, one row a party. `GUK;GUS` in `tag` is a row for each.

1. **`party`** is the game's type without `_party`: `socialist`, `communist`, `liberal`, `conservative`, `religious`,
   `agrarian`, `radical`, `military`, `free_trade`, `fascist`. Pick the one the real party was closest to in 1946, not in
   1836: America's Democrats are `liberal`.
2. **`name`** is the party's usual English name, or the name everybody uses (`Venstre`, `COPEI`). A party founded within a
   few years counts, with the date in the note.
3. **`groups`** are the interest groups whose leader in `data/leaders/` belonged to it, and those without a leader whose
   people mostly voted for it. Each group has one party at most. Leave out a group that stood outside politics, such as
   most armies. A row without groups only names the party, should a group join it.
4. **A party governs whole**, so check `build_parties.py cabinets` against the government of the day.
5. **One-party states get names only.** Their groups stay where the engine puts them, because the Eastern bloc's
   cohesion was tuned with those cabinets.

A country in the table shows a plain name, such as Radical Party, for a type it has no row for. Countries that
are not in the table keep vanilla's names.

## What it does in the game

- `common/parties/zz_te_party_join_weights.txt` replaces the main mod's file of that name. It holds each vanilla party
  whole, from `vanilla_parsed/`, with our names ahead of vanilla's and the main mod's `join_weight` with one term more: 60
  for a group that belongs, above the 45 or so its leader's views can add up to. The term comes last, so a full party takes
  the group too. Run the tool again after a vanilla patch or a change to the main mod's file; the test says when.
- A group that belongs may join whatever its leader thinks, short of a fascist. Vanilla would keep Russell's southern
  landowners out of a liberal party, and every communist out of a communist party until its own story of reform or
  revolution has ended.
- **All this ends on January 1, 1956.** The names stay, and the groups choose for themselves. Under First Past the Post the
  two largest parties hold on to most of theirs.
- Ten days in, `te_late_start_join_parties` moves any group that is in the wrong party, before the cabinets are put back.

## What was checked, December 24, 2026

- **Names and dates** against English Wikipedia: Britain, America, Canada, Australia, New Zealand, South Africa, Ireland,
  France, Germany, Italy, Japan, China, India, the Low Countries, the Nordic countries, Austria, Switzerland, Greece,
  Hungary, Czechoslovakia, Romania, Poland, Turkey, Siam, the Philippines, Argentina, Brazil, Bolivia, Peru and Cuba.
- **Groups** mostly follow the leaders in `data/leaders/`, whose parties are known. Voters were looked up for America
  (Gallup, 1948), South Africa, Brazil, Japan, Romania, Italy and the Punjab. Sources seldom say how a class voted, so the rest is
  judgment.
- **Not checked**: the smaller countries of Asia, the Middle East, Africa and Latin America.
- **Left out on purpose**, though their leaders had a party: India's industrialists (Birla backed Congress, but they sit
  in the Viceroy's cabinet and would bring Congress in) and Colombia's unions (Gaitán ran against his party in 1946).
