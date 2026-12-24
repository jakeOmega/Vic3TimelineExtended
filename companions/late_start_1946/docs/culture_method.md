# Culture and famous people

What each country is known for in January 1946, who its famous people are, who held the last Games and prizes, and whose
monuments stand where. The tables are in `data/culture/`. After an edit run `tools/build_culture.py`, which checks them and
writes `common/scripted_effects/te_late_start_culture_tables.txt`, the characters and their names. How the lists are laid
down is written by hand in `common/scripted_effects/te_late_start_culture.txt`. Every part follows its own game rule.

## Luminaries (`luminaries.csv`)

Real people alive on January 1, 1946, under the country they lived in, not the one they were born in: Einstein is
America's and Schrödinger Ireland's. The main mod opens a game that starts after 1836 on eight years of random births;
these replace them. The 68 are about what its own birth rate would keep alive in the world.

- `job` is one of the mod's sixteen; it has no economists or architects. `since` is the month they made their name. A
  pioneer's fame fades over ten years from it, and an athlete retires ten years after it.
- `laureate` is the year of a prize won by 1945. The mod's prize passes over them afterward. Those who won later
  (Faulkner, Eliot, Hesse, Yukawa) are left able to.
- Nobody may also be in `data/leaders/`.
- Dates of birth and `since` are from memory where the note names no source.

## World events (`events.csv`)

Past Fairs, Games, World Cups and the prizes of 1945, for the World Events window. `how` is the mod's code for how it is
remembered (1 a triumph, 3 a protest, 11 accepted, 21 peace). The mod keeps hosts, not winners, so Italy's Cup shows
as France's of 1938.

The next ones are in `te_late_start_place_world_events`: London in August 1948 and Brazil in July 1950. Both were chosen in
the summer of 1946, after the start, so this follows history. Neither host pays the mod's building costs. The World Prize
stands founded in Sweden under Alfred Nobel's name with no company; the next award is Science in December 1946.

## Specialties (`specialties.csv`)

`name=0.8` is how established it is, from 0 to 1. A country has one slot, and one more each for Film, Mass Media and
Television. AI countries fill any slot left empty at the first census. The German zones are left to that.

## Monuments (`monuments.csv`, `trophies.csv`)

The main mod's own lists of landmarks and archaeological sites are read from its files, and each goes to whoever holds its
state on our map. A row here is needed only to say something else:

- whose it was, in a state several countries hold (the tool asks);
- `gone`, `buried` (a site not yet found) or `stands`. Every archaeological site needs one of these;
- another `dedication`. Palaces of peoples under colonial rule are kept as `historic`, so that they don't
  praise the colonial power's own crown.

A monument to a crown or a republic its country no longer has starts as heritage; otherwise a contest opens over each
as it is placed. The mark goes on just before the monument, because placing one refreshes its owner at once. In the seventh
test game it went on after, and the self-check failed. Such a monument has to stand alone in its state. `trophies.csv` lists what stood in another country, which that country may ask back. One landmark can
have one trophy.
