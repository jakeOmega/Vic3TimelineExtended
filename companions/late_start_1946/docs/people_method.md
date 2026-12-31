# Leaders, armies and navies, 1946: the method

Phase 3's two tables in `data/`: who led each country on January 1, 1946, and what it had under arms. `tools/build_people.py`
checks them and writes the characters, formations and naval bases (battalions bring their own barracks); `report` shows what each country has.
The United States rows in `americas.csv` are the worked example. Treaties, power blocs and relations are written
by hand in `common/history/`, so leave them out.

Write from your own knowledge first and add sources where they are easy to find, governments before armies. Cite keys
from `data/sources/<group>.csv`, and say in the note what is an estimate.

Every row for Europe and the Americas was checked on December 24, 2026. A leader with the source `wikidata_people` has the
date of birth Wikidata gives (where it gives several, one of them), and the note says where sources disagree. Posts were read
in Wikidata's terms of office or on Wikipedia. Army sizes are held against the Correlates of War's military personnel by
country (`military_personnel_1946`), which counts sailors too and repeats round guesses for some small countries. How an army
divides into rows, its mix and its home states are still estimates.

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
   **`agitator`** is for someone with a following and no place in the country's parties, who leads a movement and no
   interest group (the African National Congress in South Africa). A country has only a few places for them, so give at
   most three.
5. `born` is a full date, `1884.5.8`. If only the year is known use July 1 and say so. `female` is `yes` or empty.
   Anyone under 16 takes the ideology `child` and the trait `trait_child`, which the game exchanges at 16.
6. `culture`, `religion`, `ideology` and `traits` use the game's names without prefix (`liberal_leader`,
   `communist_leader`, `vanguardist`, `moderate`, `market_liberal`, `reformer`, `state_socialist` and so on). An empty religion is
   the culture's own, and an empty ideology is `moderate`. `communist_leader` is against single-party rule: the leaders of a party
   that ruled alone are `vanguardist` (`nations_method.md`, "Communist parties in power"). One to three traits, separated by `;`, among them at most one
   of each skill.
7. Only people alive on that day, in the post they held that day. Those jailed or in exile are left out.
8. Names in plain English spelling with their accents. The first name can hold a title (`King`, `Sir Alan`).

### What has been checked

On December 24 and 25, 2026 the rows of Africa, the Middle East, Asia and the Pacific were read against each person's page
in the English Wikipedia (`wikipedia_people` in `sources`), or the other source named, for birth date, birthplace and post.
Of 239 rows, 15 had a wrong birth date and five another wrong fact; eight that had only a year got the day or month.
Not settled: the birthdays of Li Dingming and Adun Adundetcharat (no page found) and the years of Imam al-Khalili and
Muhammad ibn Ibrahim. Interest group, ideology and traits are judgment, not sourced.

**Old age: `data/lifespans.csv`.** The engine draws a character's day of natural death as it makes them, about 75 years after
the birth. In the twenty-third test game 74 of these people were to die before 1956, Gandhi, Blum and Adenauer within ten
weeks of the start. So everyone born by 1892 has a row here with the year or date they really died, read from Wikidata on
December 25, 2026 (`Recalled` in the note: from memory, to be looked up). Old age can't take them before then; afterwards the
engine's draw holds, so they die within months of the real date or live on. War, coups and events may end anybody sooner. Seven
people have no row, as no date was found: Jacob Smit, Kim Tu-bong, Daniel McKenna, Luís Magalhães Correia, Ben Roberts, Paw
Tun and Ludolph van Oyen. Stalin has none either: `te_ecw.78` decides about him. A new leader born by 1892 needs a row.

**Marriages: `data/married.csv`.** Vanilla lets a Christian monarchy ask another for a royal wedding while its ruler or heir is
single, and takes everybody without the variable `is_married` for single: in the test game of December 30, 2026 there were 14
in the first year. So each Christian ruler or heir of a monarchy who had married by 1946, was widowed or divorced, or as an
archbishop never could, has a row with the spouse. Elizabeth, Regent Charles, Jean, Michael and Siaosi were single and have none, nor do
the children. A new Christian ruler or heir needs a row or a place in that list (`test_late_start_event_sets.py`).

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
5. `mix` is the percentage that is not infantry: `armor`, `light_tanks`, `artillery`, `aircraft`, `marines`, as
   `armor=10;artillery=15`. The tool gives each the best type the country's technology allows. Without tanks, `armor` and
   `light_tanks` are cavalry; without bombers, `aircraft` is infantry. `armor` is the game's heavy tanks, which stand for
   medium ones too. `light_tanks` also stands for armored cars. From 5% of an army each group counts for the main mod's
   combined arms bonuses. An army with two or three battalions of tanks may have them all under `armor`. Keep
   infantry and marines at 40% or more, and at half or more with `armor`: below either an army opens with a penalty.
6. `ships` counts real ships in commission or training at the end of 1946, as `fleet_carrier=6;battleship=1;
   heavy_cruiser=7;light_cruiser=13;destroyer=80;escort=15;submarine=50;transport=80`. The kinds are `fleet_carrier`,
   `light_carrier`, `escort_carrier`, `battleship` (built after 1930), `old_battleship`, `heavy_cruiser`, `light_cruiser`,
   `coastal`, `destroyer`, `escort` (frigates, sloops, torpedo boats), `submarine` and `transport`. One ship in the game
   stands for one real one, for four destroyers, submarines, transports or escort carriers, or for six escorts. Leave out
   corvettes, patrol craft and mothballed ships. A fleet has no `men` or `mix`.
7. A state can't raise more battalions than its country's army law allows: 5 under `national_militia`, 25 under
   `peasant_levies`, 100 under `professional_army` or `mass_conscription`. Give a country with a real army one of the last two.
8. `commander` is the last name of a general or admiral in `leaders`.

The sizes for Africa, the Middle East, Asia and the Pacific were compared with a count of military personnel by country for
1946 to 1948 (`cow_personnel`; its round numbers are guesses, and 1946 is an average still partly at war) and with the pages
named in the rows. Still estimates: the split of the Chinese armies by command, Burma, Yemen, New Zealand, the Dutch colonial
army and the Gulf's guards, which are one battalion each whatever the number.

Naval bases get berths for 1.25 times the men the ships need, which is what the AI wants.

### Ships' names: `data/ship_names.csv`

`tag,fleet,kind,name,flagship`: the ships that carry their real name, prefix included. `fleet` is the row's name in
`forces`, which must have at least as many ships of that kind. One ship a country can be the `flagship` (`yes`). The game
names the rest itself. Name battleships, carriers, cruisers and coastal ships only, since one destroyer in the game is
four real ones.

### Ships' designs: `data/ship_designs.csv`

`type,slot,module,note`: the design a type of ship starts with; a slot left out takes its medium module. The game has no
effect that makes a design, and `create_ship` always uses the country's first one. So a design can't belong to one
country, and it can't have a name: the game calls it "Mod. 1946". What differs between countries is which types they
have. Every country that can build the type must have the module's technology, which the tool checks.

`common/defines/zz_te_late_start_defines.txt` makes the AI slower to scrap obsolete ships, because by the main mod's
technologies most of the ships of 1946 are obsolete at the start.
