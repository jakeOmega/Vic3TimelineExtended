# Leaders, armies and navies, 1946: the method

Phase 3's two tables in `data/`: who led each country on January 1, 1946, and what it had under arms. `tools/build_people.py`
checks them and writes the characters, formations and naval bases (battalions bring their own barracks); `report` shows what each country has.
The United States rows in `americas.csv` are the worked example. Treaties, power blocs and relations are written
by hand in `common/history/`, so leave them out.

Write from your own knowledge first and add sources where they are easy to find, governments before armies. Cite keys
from `data/sources/<group>.csv`, and say in the note what is an estimate.

## Leaders: `data/leaders/<group>.csv`

One row a person: `tag,first,last,roles,born,female,culture,religion,interest_group,ideology,traits,home,sources,note`

1. **Every country needs one `ruler`**: the person the game puts at its head. In a monarchy that is the monarch, in a
   republic the president, or the party leader or prime minister where the president was a figurehead (Stalin, not
   Kalinin). For a dominion or colony use the governor-general, viceroy or governor; for an occupation zone the military
   governor. Japan's is the emperor.
2. **Monarchies also need an `heir`** if there was one.
3. **`ig_leader`** heads an interest group: the prime minister or party leader a player would expect. Give the ruling
   groups first. For the United States, the Soviet Union, Britain, France, both Chinas, India and Japan aim for six of the
   eight groups; elsewhere one to three. A ruler can hold this role too (`ruler;ig_leader`).
   The game replaces a ruler who doesn't fit the government, so: without a vote for the head of state (monarchy, theocracy,
   autocracy, oligarchy) the ruler leads **no** interest group; an elected or single-party president **leads** one; in a
   parliamentary republic the ruler is best the leader of the strongest governing group. Where a president matters more
   (de Gaulle, Mannerheim, Beneš) give the president: `te_late_start_restore_rulers` puts the table's ruler back as the
   campaign opens.
4. **`general` and `admiral`**: one to four for a country with a real army, more for the big ones. A row of `forces` names
   the one who commands it; the others wait in reserve.
5. `born` is a full date, `1884.5.8`. If only the year is known use July 1 and say so. `female` is `yes` or empty.
6. `culture`, `religion`, `ideology` and `traits` use the game's names without prefix (`liberal_leader`,
   `communist_leader`, `vanguardist`, `moderate`, `market_liberal`, `reformer`, `state_socialist` and so on). An empty religion is
   the culture's own, and an empty ideology is `moderate`. One to three traits, separated by `;`, among them at most one
   of each skill.
7. Only people alive on that day, in the post they held that day. Those jailed or in exile are left out.
8. Names in plain English spelling with their accents. The first name can hold a title (`King`, `Sir Alan`).

## Forces: `data/forces/<group>.csv`

One row for each army or fleet: `tag,name,kind,base,men,mix,ships,raised,commander,sources,note`

1. **Strength is what the country was coming down to by the end of 1946**, not the wartime peak still under arms on
   January 1, because the game has no demobilization and the wartime armies would ruin every budget. For a country at war
   or arming, such as both Chinas, Vietnam or Indonesia, use what it had. The tool counts one battalion for 5,000 men.
2. `men` is in thousands, soldiers and airmen together. A police force or militia counts only if it fought as an army.
3. `base` is the state where the headquarters stood, and the country must hold land there. A garrison overseas is its own
   row, based there: Britain's in Palestine, France's in Indochina. Small countries get one army. Aim for at most eight
   rows for a great power and three for anyone else.
4. `raised` lists the states the men came from, weighted: `NEW_YORK=3;TEXAS=2;OHIO`. Empty means the base. Name them
   for any army over 150,000. For a garrison overseas, name states at home.
5. `mix` is the percentage that is not infantry: `armor`, `artillery`, `aircraft`, `marines`, as `armor=10;artillery=15`.
   The tool gives each the best type the country's technology allows. Without tanks, `armor` is cavalry; without bombers,
   `aircraft` is infantry.
6. `ships` counts real ships in commission or ready reserve, as `carrier=8;battleship=4;heavy_cruiser=12;light_cruiser=20;
   destroyer=120;submarine=60;transport=80;coastal=2`. One ship in the game stands for one real one, or for four
   destroyers, submarines or transports. Leave out patrol craft and mothballed ships. A fleet has no `men` or `mix`.
7. A state can't raise more battalions than its country's army law allows: 5 under `national_militia`, 25 under
   `peasant_levies`, 100 under `professional_army` or `mass_conscription`. Give a country with a real army one of the last two.
8. `commander` is the last name of a general or admiral in `leaders`.
