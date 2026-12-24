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
