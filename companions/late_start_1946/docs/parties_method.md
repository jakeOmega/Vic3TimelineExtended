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
5. **In a one-party state, one row holds the groups that govern** in `data/nations/`, the ruler's among them: only the ruler's
   party is legal. The other rows are names for the day the law changes.
   Turkey's Democrats, founded that month, have groups too, and count from the start.

Two rows of a country may share a name, such as the Kuomintang as `military` and as `fascist`, because the ruler's group may
end up in either. The row with groups has the name; the other has it only while the first party has no members, and shows the
plain name otherwise. So no country shows one name twice.

A country in the table shows a plain name, such as Radical Party, for a type it has no row for. Countries that
are not in the table, such as Spain and Portugal, keep the main mod's names, which move with the years.

## What it does in the game

- `common/parties/zz_te_party_join_weights.txt` replaces the main mod's file of that name. It holds each vanilla party
  whole, from `vanilla_parsed/`, with our names ahead of the main mod's (`common/parties/<party>.txt`) and the main mod's `join_weight` with one term more: 80
  for a group that belongs, above the 65 or so that its leader's views and the parties' positions can add up to. The term comes last, so a full party takes
  the group too. Run the tool again after a vanilla patch or a change to the main mod's files; the test says when.
- A group that belongs may join whatever its leader thinks, short of a fascist. Vanilla would keep Russell's southern
  landowners out of a liberal party, and every communist out of a communist party until its own story of reform or
  revolution has ended.
- **All this ends on January 1, 1956.** The names stay, and the groups choose for themselves. Under First Past the Post the
  two largest parties hold on to most of theirs.
- Ten days in, `te_late_start_join_parties` moves any group that is in the wrong party, before the cabinets are put back.
- **One-party states.** In between, `te_late_start_only_party` makes the ruler's party the only legal one, once a country. The law
  does so as it is activated, but history activates laws before there are rulers, so each of the ten logs
  `set_only_legal_party_from_ig effect [ Invalid target interestgroup ]` while the game loads. Those lines still come, and do no
  harm now. Before, the long game of December 31, 2026 had two legal parties or more in all six of them that were left in 1965:
  an Agrarian Party governed the Soviet Union beside the Communist one. Groups outside the legal party are in none at first. An
  AI's go from the government ten days in unless `data/nations/` seats them (the rural folk of Iranian Azerbaijan, the petty bourgeoisie of
  Mahabad). A state that takes the law later names its party itself.
- **A campaign begun before January 2, 2027** has none of this. In the long game of December 31, 2026 (save of April 1957) seven of
  nine one-party states still had no legal party named, and five of them had two parties or more; Czechoslovakia and Vietnam, which
  took the law in play, were right. Jake's China had two Kuomintangs and the Democratic League. So `te_late_start_end_second_parties`
  looks every month for a one-party state with a second party, names the ruler's once, and tells a player
  (`te_ls_note_one_party`). Groups of the dissolved parties keep their ministries.
- **Turkey is left out** (`te_late_start_bans_other_parties`). Its law is Single-Party State, but it had let other parties in since
  [September 1945](https://en.wikipedia.org/wiki/National_Development_Party_(Turkey)), and the Democrats ran in July 1946. Its AI took
  Universal Suffrage in September 1951 (game Q) and November 1950 (S), and kept the law to 1957 in T. China's small parties were allowed
  too until the League was [banned in October 1947](https://en.wikipedia.org/wiki/China_Democratic_League), but they had no vote before the
  constitution, so China has one party here until its event of December 1946 (below).
- **The Communist ruling parties stay in government.** `te_late_start_hold_parties` keeps the lock `te_late_start_party_governs`
  (`country_block_government_reform_bool`, as in the 2026 start) on the AI's Communist one-party states of 1946 until 1966 while the law stands, and
  puts the ruler's party back within a month if it goes some other way. An AI without elections looks at its government every 30 months and
  drops groups its strategy is against, the ruler's too: the confrontation agenda that State and Revolution gives the Soviet AI is for the trade
  unions and against the intelligentsia. A player is never held.
- **Groups without a party soon join the legal one**, because the engine adds a weight of its own for it (`from_only_legal_party`, "From Single
  Legal Party"), and then they govern with it. In the next long game the Soviet rural folk were in the Communist Party, and so in
  the government, by January 28. That is right for 1946: no other party could exist, and Andreyev, who leads them here, sat in
  the Politburo.

## Turkey and China open up

Both were asked for by Jake on January 1, 2027. `te_votes46_month` (`common/on_actions/zz_te_votes46_on_actions.txt`) asks each once
while it still has Single-Party State, runs its own affairs, isn't in a civil war and isn't Communist. China is asked only while the
Nationalists are the China of the day, whether the truce holds, the war is on or it has been settled. The windows stay open to the end of 1948 and
1949, so a campaign begun before the events existed is asked on the first of the next month. Every player elsewhere reads a notice.

| Event | Asked | Answers, the first as in history | AI |
|---|---|---|---|
| `te_votes46.1` A Second Party in Ankara | February 1946 | Universal Suffrage with the vote of May 14, 1950, and a count behind closed doors until then; a free vote in five months; the Republican People's Party alone | 14, 3, 2 |
| `te_votes46.2` The End of Tutelage | December 1946 | Universal Suffrage and women's suffrage, and a vote in 13 months; the same with the Communists' clauses, while the truce holds; one party as before | 10, 3, 3 |

- **Turkey voted in 1946 too**, [on July 21](https://en.wikipedia.org/wiki/1946_Turkish_general_election): an open ballot, a secret count, 395 seats of 465 for
  the ruling party and 64 for the Democrats. The game can't hold a vote that is counted that way, and in two test games a campaign in 1946
  cost İnönü his office. So the first answer leaves that vote to a modifier (legitimacy -10 for four years) and dates the free one
  [May 14, 1950](https://en.wikipedia.org/wiki/1950_Turkish_general_election), which the Democrats won. İnönü had
  [told the Assembly](https://en.wikipedia.org/wiki/%C4%B0smet_%C4%B0n%C3%B6n%C3%BC) on November 1, 1945 that an opposition was lacking.
- **China's constitution** was [adopted on December 25, 1946](https://en.wikipedia.org/wiki/Constitution_of_the_Republic_of_China) and in force a year later. The
  country voted for a [National Assembly in November 1947](https://en.wikipedia.org/wiki/1947_Chinese_National_Assembly_election) and for a
  [legislature on January 21 to 23, 1948](https://en.wikipedia.org/wiki/1948_Chinese_legislative_election), without the Communists and without the Democratic League, which
  was banned that October. 13 months is the legislature's date. The ban has no event. Women voted, hence the second law. That the party's branch secretaries and generals
  were against it, and who gains or loses approval, are this mod's reading.
- **The dates hold.** Saves of games Q, S and U show that a voting law passed in play leaves the date of the next election as it was: China's AI
  had Universal Suffrage from March 1948 in game U and would still not have voted before March 1954.
- **What it costs.** Opening up ends Single-Party State's 250 authority and risks the next vote. Staying closed costs approval, relations with the United States
  and, in China, legitimacy. In Turkey it makes the ruler's party the only legal one (`te_late_start_name_only_party`), which nothing did before.

## What was checked, December 24, 2026

The table was checked against web sources, mostly Wikipedia, in four passes: Europe, North America and the big countries;
Latin America; Asia, the Middle East and Africa; and how groups voted in Europe, North America, Japan, Australia and New
Zealand. Links for the voters are listed row by row in the project's files, `late_start_1946/parties/`.

- **Names and dates** were confirmed or corrected for nearly every country.
- **Groups** follow their leader in `data/leaders/`. Votes by class are seldom recorded for 1946, so for a group without a
  leader, or one whose leader stood outside the parties, most placements rest on who founded, paid for or organized a party.
- **Against the vote, on purpose**: New Zealand's and Japan's rural folk follow their leaders into Labour and the Socialists,
  though most farmers voted for the right.
- **Not settled**: votes by occupation in Britain, France and Germany; Japan's devout; most of Greece.
- **Left out on purpose**, though their leaders had a party, because it would change a cabinet wrongly: India's
  industrialists (Birla backed Congress), Colombia's unions (Gaitán ran against his party) and Sudan's devout (al-Mirghani
  was the Ashigga's patron).
- **No rows**: the short-lived republics of Azerbaijan and Mahabad, of which only Mahabad names a legal party (in the game of December 31 the ruler of Iranian Azerbaijan was in no party), and the countries of Latin America without a real vote.
