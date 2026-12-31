# How the 2026 political map is made

The rules for the owner, claim, country and subject tables in `data/`. The owner approved the first two on 2026-12-24; the
rest are proposals until the owner approves the map picture. The 1946 start's
[map_method.md](../../late_start_1946/docs/map_method.md) explains the table formats, which are the same except for the
split rule `p:`, which names provinces one by one.

## Whose land is it

1. **The map shows January 1, 2026.** Later changes, however soon, belong to play. Yemen's government took the south back
   in January 2026, and Syria's took most of the northeast, so on this map neither has happened.
2. **The owner is whoever controlled the land that day**, not who has the better title, with claims for the other side.
   This says nothing about who is right.
3. **A government that few or no others recognize is a country** when it ran the towns, courts and taxes of at least one
   whole province that day, separately from the state it is legally part of. An armed group that only raids, or shares
   an area with the state, is not one; phase 2 may give it an uprising instead.
4. **Land under military occupation** goes to the occupier if it governs or has annexed it, and otherwise stays with the
   government that runs the towns.
5. **A province is never cut.** It goes to whoever held its main town, or the larger part if it has none. Microstates and
   islands smaller than a province are left out.
6. **Overseas land** with its own government but another country's defense and foreign affairs is owned directly and
   unincorporated. Land that is part of the homeland by law, such as the French overseas departments, is incorporated.
7. **A country is a subject** only where a treaty gives another control of its defense or foreign affairs. Alliances,
   bases and aid don't make one.

## Who claims it

Country X gets a claim on a state when X is on the map, doesn't own the whole state, and its government officially claimed
land there on January 1, 2026. A claim covers a whole state region in the game, so one over an area smaller than a
province is left out unless the dispute is over the wider region. Every claim has a note saying what was claimed, and a
source.

## How a row is made

1. `tools/match_world.py` fits Natural Earth's modern borders to the game's provinces, and `tools/draft_states.py` writes
   the owners from that by `data/modern_tags.csv`. Natural Earth is public domain, and is the source for borders that
   nobody disputes.
2. Provinces that lie nearly evenly in two countries are settled by hand, by rule 5.
3. Disputed land is settled by hand from sources dated close to January 1, 2026. A row with a source is never overwritten
   by the draft.
4. `tools/build_map.py` checks the tables and writes the game files.

The game's `provinces.png` is Paradox's: read it from the installed game, and never commit it.

## Where the first draft stands (December 24, 2026)

202 countries. Undisputed borders are Natural Earth's. The lines inside Ukraine, Sudan, Yemen, Syria, Libya, Somalia, Congo
and Myanmar were placed by hand, province by province. Rows for disputed states now cite sources, many of them Wikipedia
pages read in part through a summary, and few give a holder for January 1, 2026 itself. Where no dated source was found, the
row's note says so: Marib, Taiz and Mokha; Sirte, Ghadames, Sabha and Ghat; Uvira. A row with no source is an undisputed
border, except Palestine and Israel, whose claims still need one.

`localization/english/replace` gives existing countries their present names, such as Iran and Thailand.

Left out so far: Kachin and the smaller armed groups of Myanmar, Transnistria and South Ossetia (no whole province), Gaza
(smaller than a province), Iraqi Kurdistan and Puntland (part of a recognized state's own system).

A claim covers a whole state region, so some reach land nobody disputes: Ukraine's reaches Russia's own Rostov oblast,
Syria's reaches northwest Iraq, and China's on Arunachal Pradesh reaches Bhutan.

## Canals

Suez (Egypt), Panama (Panama) and Kiel (Germany) stand on January 1, 2026, in `common/history/buildings/te_modern_start_canals.txt`. In the
saves of test games 10, 13, 20, 23 and 25 the list of straits held only the nine natural ones, so every ship between Asia and Europe went
round Africa and every ship between the two American coasts round Cape Horn.

- **Who owns and pays.** The state. Each canal employs 5,000 people and uses 10 tools and 15 coal a week. It gives its owner 100 prestige and
  its state more immigrants.
- **Tolls.** None at the start. A country charges tolls only where it has a naval fortification on the shore, and no canal state opens with
  one, so ships pass free and the owners earn nothing. A save still lists `low_tolls` for every strait. An owner that builds one can charge
  5% of the goods' value, doubled because one country holds both shores, raise the tolls, shut out warships or close the canal.
- **Trade.** Distance makes trade centers choose nearer partners and use more merchant marine: 15% more for each multiple of the expected
  distance. Shorter routes should move trade toward Asia with Europe, and need fewer supply ships.
- **To check in a game.** `TE_SELF_CHECK OK modern_start_canals` as the campaign opens. In a save, `strait_manager` lists `canal_suez`,
  `canal_panama` and `canal_kiel`. Then, against the last game without canals: Egypt's and Panama's income and GDP, trade centers losing
  money, the price and demand of merchant marine, prices of oil and electronics in Europe, whether an AI closes a canal or sets high tolls,
  and whether Russia, Ukraine, Israel or Iran is shut out of Suez.
- **First game with canals (run 30, to September 5, 2026).** All three stayed open to everyone. Singapore was the only country with a naval
  fortification on a strait, as in the games before. Its tolls at Malacca from Europe, Russia and the Mediterranean were about 540,000 a week
  in July, against about 20,000 in runs 24 and 25, so ships between Asia and Europe now take Suez. No clear change beyond the spread between
  games in the GDP of Egypt, Panama and Germany, European oil and electronics prices, merchant marine, or trade centers losing money.
