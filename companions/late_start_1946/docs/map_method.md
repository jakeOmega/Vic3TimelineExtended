# How the 1946 political map is made

The rules for the owner, claim, country and subject tables in `data/`. The owner approved the choices marked (owner) on
2026-12-23. If a case fits no rule here, ask the planning thread to add one rather than deciding it for one region.

## Whose land is it

1. **The map shows January 1, 1946.** Later changes, however soon, belong to play.
2. **The owner is whoever controlled the land that day** (owner), not who had the better title. A government counts when it
   ran the towns, taxes and police of the area, so Communist China, Vietnam and the Indonesian Republic exist from
   the start.
3. **Land under military occupation** goes to an occupation country where one is on the map (the four German zones, the
   two Koreas, Japan), and otherwise to the occupier, unincorporated, if the occupier governed it, as Britain did
   Tripolitania. Where the towns were run by a government on the map while foreign troops stood there, the land is that
   government's: Austria and Hungary stay whole, and Soviet-occupied Manchuria is split between the two Chinas.
   A local government that foreign troops shielded still counts under rule 2, such as Tabriz and Mahabad in Iran.
4. **A province is never cut.** It goes to whoever held its main town, or the larger part if it has none. The exception is
   Burgenland, whose province goes to Austria for its larger part, though its main town, Sopron, was Hungarian. Leave out
   anything smaller than a province. Berlin is one province, so it's in the Soviet zone, with the four-power status left to
   phase 4 (owner).
5. **A colony is a country of its own** when it had its own government and army or budget on a large scale (British India,
   the Dutch East Indies, French Indochina). Other colonies are owned directly and unincorporated. In Africa, only
   Sudan, Morocco, Tunisia and Southern Rhodesia are countries under an overlord (owner).
   Two more cases:
   - **Princely states inside British India** stay part of it, though they ran their own affairs. Name the large ones in
     the notes. The owner may change this at the end of phase 1.
   - **A protected state outside a colony**, with its own ruler and administration and its own treaty with the
     protecting power, is a protectorate if the game has a tag for it and it fills at least a province: the Gulf states,
     Tonga, Bhutan, the Maldives. One under military administration that day, such as Brunei, is the occupier's land. In
     Africa the list above stands.
6. **Incorporated or not:** a state is incorporated where its people had the rights and administration of the homeland, and
   otherwise takes a `*`. League mandates, protectorates run directly, occupied land and colonies are unincorporated.
   French Algeria's three departments are incorporated.
   A homeland's own territory counts as incorporated when national law made it part of the nation and its people full
   citizens, even without a vote for the legislature: Alaska, Hawaii, Yukon, and the national territories of Argentina,
   Brazil and Mexico. Canada's Northwest Territories, run from Ottawa by an appointed council, are unincorporated.
7. **A condominium** goes to the partner that did most of the governing. If they shared it evenly, as in the New Hebrides,
   pick one. The other partner gets a claim, whether or not it disputed anything, and the note says it was ruled jointly.
8. **Subject or independent:** a country is a subject when a treaty or an occupation gave the overlord formal control of its
   government or foreign affairs. Aid, influence or troops nearby don't make one, so Tabriz and Mahabad are independent.
   Canada, Australia, New Zealand and South Africa are the exception: they ran their own foreign policy, but stay British
   `dominion`s, their title at the time. The main mod gives a dominion its own UN seat. The owner may change this at the end of
   phase 1.
9. A country holds at most one part of a state region, and it can't be half incorporated. Homelands stay vanilla's until
   phase 3.

## Who claims it

Disputed regions carry claims (owner). In the game a claim covers a **whole state region**, so one on a split region reads
as a claim on every other owner's part.

Give country X a claim on a state when all three hold:

- X is on the map, and doesn't own the whole state already.
- X's government claimed land in that state **on January 1, 1946**: in its constitution or law, in a note to the
  other side or an international body, by fighting for it, or by an open dispute it hadn't settled.
- A source says so, and the claim was still open. A border treaty in force closes it, even if the loser raised it again
  later. Write that in the note if a reader would expect the claim.

Then:

- **Rival governments of one country claim each other's land**: Nationalist and Communist China, and a colonial power
  against a republic that broke from it, both ways where the republic claimed more than it held.
- **Occupation zones claim nothing.** They had no government to claim with. The same goes for a country that isn't on the
  map, such as the Baltic states: say so in the note.
- A claim on something smaller than a province gets no claim, unless the dispute was over the wider region. Say so in the
  note.
- Popular irredentism, a party's program and a claim first made after January 1, 1946 don't count. Note a claim that came
  soon after, because phase 4 may use it.
- Every row with a claim has a note saying what was claimed.

## Sources

Every row needs at least one source, opened and read, not remembered. The draft tables were filled from general
knowledge, so treat each owner as a guess to check.

- One source can cover many rows. A reference that lists a country's territory on that date does for all its undisputed
  states.
- A split needs a source for where the line ran. A claim needs a source for the claim itself.
- For anything disputed, prefer the treaty or agreement, the US State Department's *Foreign Relations of the United
  States* and *International Boundary Studies*, national archives, UN documents, or a named historian. Wikipedia is fine for
  undisputed ownership and as a way to find those.
- Where good sources disagree, pick the better supported one and say so in the note.
- Don't copy a border, table or file from another mod. Cold War Era (1950) is for method only.
- If nothing confirms a row, leave `sources` empty and write what you looked for. An honest gap beats a weak citation.

## The tables

Each group of regions has its own files, so groups never touch each other's.

| Group | State tables | States |
|---|---|---|
| `europe` | `west_europe`, `south_europe`, `east_europe`, `russia`, `siberia` | 241 |
| `mideast_north_africa` | `middle_east`, `central_asia`, `north_africa` | 97 |
| `africa` | `subsaharan_africa` | 60 |
| `americas` | `north_america`, `central_america`, `south_america` | 146 |
| `south_asia_pacific` | `india`, `indonesia`, `australasia` | 69 |
| `east_asia` | `east_asia` (with Indochina and Thailand) | 63 |

- **`data/states/<area>.csv`**: `state`, `owner`, `splits`, `claims`, `sources`, `note`. `owner` is a tag, with `*` if
  unincorporated. `claims` and `sources` are lists separated by `;`.
- **`data/countries/<group>.csv`**: only countries neither vanilla nor the main mod has. `type` is `recognized`,
  `unrecognized` or `colonial`; `tier` and `cultures` (separated by spaces) use the game's keys; `capital` is a state name
  without `STATE_`, and the country must own land there.
- **`data/subjects/<group>.csv`**: `subject`, `overlord`, `type`, `country_type`. The file belongs to the subject's
  group. The game allows `dominion` and `colony` only for a colonial country, and `protectorate` and `puppet` only for a
  recognized or unrecognized one. `country_type` is what the subject should be in 1946; phase 2 sets it, since many are
  something else in vanilla.
- **`data/sources/<group>.csv`**: `key`, `title`, `url`. Keys are lower case with underscores, and the other tables cite
  them.

`splits` cuts a state between owners, as `rule>TAG` parts separated by `;`. The first rule a province matches wins, and the
rest go to `owner`. A rule is one or more of these joined by `&`:

| Rule | Provinces |
|---|---|
| `old:TAG` | the ones `TAG` holds in vanilla's 1836 |
| `lon<X`, `lon>X`, `lat<Y`, `lat>Y` | with their center on that side; west and south are negative |
| `box:W,E,S,N` | with their center in that box |
| `near:LON,LAT` | the one nearest that point |

Coordinates are fitted to the game's map, good to about half a degree on land and worse in the Pacific, so choose a line
from the province list, not from an atlas alone.

A finished row, from `central_america` (Guatemala's region includes British Honduras):

```
GUATEMALA,GUA,old:GBR>GBR*,GUA,belize_country_study,British Honduras; the 1945 constitution claimed it for Guatemala
```

## Changes already in motion

The owner asked on 2026-12-23 for a list of territorial changes that were plausibly under way on January 1, 1946, as vanilla's
Conference of London settles the Dutch-Belgian border. It's a catalog for now. Phase 4 decides which become journal
entries or events, and the owner approves that list first. Nothing in it changes the map or adds a claim.

**`data/pending_changes/<group>.csv`**, one row per question to be settled, in the group that holds the land:

- `key`: lower case with underscores. `title`: a few plain words, such as "Trieste settlement".
- `stage`: `scheduled` (a law, treaty or public promise set it, like Philippine independence), `negotiating` (talks or a
  conference had it on the table), or `demanded` (a government had asked for it and got no answer).
- `states`: the state regions, separated by `;`. `from` and `to`: who would lose and gain, as tags where one exists and in
  words where none does yet.
- `basis`: what was under way that day, with dates.
- `outcome` and `date`: what happened in history, and when. Leave out a change that nobody had raised by January 1, 1946,
  however soon it came.
- `sources`: as in the other tables. `note`: other ways it could plausibly have gone, which are the player's choices.

A demand counts when a government made it. One from a party, a movement or local leaders counts only if the government in
control had it on the table that day, in talks, a promised settlement or an official vote. So Pakistan is listed. A Karen
state, Moroccan, Tunisian and Algerian independence, South Schleswig and Sicily are not. The main mod's decolonization
system covers independence movements in play.

Cover transfers, independence, unions, partitions, plebiscites, and occupations due to end. Leave out anything smaller
than a province unless it was a quarrel between governments, and say so in the note. A dispute across two groups
goes once, with the group that holds most of the land.

## Doing a group

Run the tool from the repository root as `python3 companions/late_start_1946/tools/build_map.py`.

1. Start from the branch `claude/project-thread-a5tyxd`. Change only your group's files in `data/`, and what the tool
   writes from them.
2. `report <group>` lists the rows with no source. `where <area or state>` lists each province's old owner and center.
3. Compare the draft's borders with modern ones first, and explain or fix every difference, because the game's regions
   often reach across a border. Use `late_start_1946/tools/match_borders.py` in the project's files: it lines up Natural
   Earth's countries (public domain) with the provinces before comparing. Never move a province on its center alone. The
   coordinates drift by up to 0.35 degrees, enough to put a province by a border on the wrong side.
4. Check each owner, split, subject and new country against sources. Then go through the region's open disputes on that
   date and add the claims.
5. Run the tool with no argument to write the game files. It prints what is wrong in the tables, such as a claim by a
   country that isn't on the map, and writes nothing until that is fixed.
6. Look at the result: `map provinces.png out.png <area>` draws one area. The picture of the game's provinces is in the
   project's files at `late_start_1946/provinces.png`; it's Paradox's, so never commit it. Drawing needs NumPy and Pillow.
7. Run `test_late_start_1946.py`, commit, and push to your own branch without a pull request. Tell the planning thread the
   branch, the rows you changed, the claims you added, the rows still unsourced, and any call Jake should make.

A dispute that crosses groups goes in the table of the state's own group. If it needs a country from another group, tell
that thread and the planning thread. The planning thread keeps this file, the tool, the test and the combined map, and
merges the groups.
