# How the 1946 countries are made

The rules for phase 2's two tables in `data/`: what each country's government, laws and technology were on January 1, 1946,
and how many people it had and what they lived on. The aim is a rough world that loads and runs for a year. Leaders,
armies, trade, treaties and exact figures by state are phase 3. If a case fits no rule here, ask the planning thread to
add one.

## Governments and laws: `data/nations/<group>.csv`

One row for each country that owns land, in the group that holds its homeland; `report` lists yours. Overseas lands get
no row here.

1. **Pick the profile that fits best.** `data/law_profiles.csv` gives each one a full set of laws:

   | Profile | For |
   |---|---|
   | `western_democracy` | Elected parliaments with welfare states under way: Britain, France, Sweden, Canada |
   | `latin_republic` | Constitutional republics with a narrow electorate or weak state |
   | `dictatorship` | One man or party over a capitalist economy: Spain, Portugal, the Dominican Republic |
   | `soviet` | The Soviet Union and Mongolia |
   | `peoples_democracy` | Coalition governments under Soviet influence that had not nationalized everything yet |
   | `traditional_monarchy` | Rulers with little modern state: Yemen, Nepal, Tibet |
   | `reform_monarchy` | Monarchies with ministries, courts and an elected chamber of notables: Egypt, Iraq, Iran |
   | `colony` | A colonial administration: Indochina, the Dutch East Indies, Ceylon |
   | `occupation` | Allied military government: the German zones, Japan, the Koreas |
   | `revolutionary` | New movements that governed land: Vietnam, Communist China, Mahabad |

2. **Then list in `laws` every law that was really different**, without the `law_` prefix, separated by `;`. Each replaces
   the profile's law in its group. Check these for every country, because players see them first: governance principles,
   distribution of power, citizenship, church and state, economic system, land reform, rights of women, army model, state
   power, free speech, slavery and caste. Leave the rest to the profile unless you know it's wrong.
3. **Go by what was in force that day**, not what a constitution promised. A single-party state that held elections is
   still `single_party_state`. A law passed later in 1946 belongs to play.
   A campaign can seat another ruler there, though the party is the only one, and without a date the game opens one at the start.
   So give a one-party state the first vote that changed its ruler, or the first after 1952, and leave out those before it that
   kept him. In the long test games Choibalsan was gone in April 1946, Inonu in May 1946, Trujillo in May 1947, Chiang in
   November 1947 and Tito in March 1950, each in a campaign or as one ended.
   A parliamentary republic under one party has a second trap: each cabinet reform there seats a new ruler. İnönü went that way within
   five months in game C, with his election still four years off. So Turkey is a presidential republic, and Albania, like Yugoslavia, a
   council republic.
   Some laws belong to a part of the world or a way to power, and the tool refuses them elsewhere: `homesteading` in the
   Americas and Australasia and `peasant_proprietorship` in the rest, `latifundias` outside Latin America only for Spain,
   Portugal and Italy, `manorialism`, `chiefdom`, `elder_council` and `factory_councils` for nobody here.
   A law ahead of its technology is fine: the game warns once and keeps it, and `te_late_start_log_laws` logs any it drops.
4. The tool refuses laws that bar each other or lack one they need, because the main mod would swap them in the first
   month. When history doesn't fit, take the nearest legal set and say so in the note.
5. **`ruling`** lists the interest groups behind the government, one to three of `armed_forces`, `devout`, `industrialists`,
   `intelligentsia`, `landowners`, `petty_bourgeoisie`, `rural_folk` and `trade_unions`. Name the ones the ruling party or
   ruler rested on. For a colony or an occupation, name the ones that worked with the administration.
6. **`election`** is the date of the next national election that was held, as `1948.11.2`. Leave it empty where none was
   coming or where the country has no vote.

### Read the law's name and description, not its key

Several laws were renamed and kept their keys so that saves still work. Until December 31, 2026 this start went by the keys, and gave 56
countries, some of them inland, a "mighty battlefleet". The traps: `equal_inheritance` is Forced Heirship, `partible` is
Customary Inheritance (no national rule), `professional_navy` is Capital Fleet, `national_supremacy` is Cultural Citizenship and
`cultural_exclusion` is Assimilatory Citizenship. The names are in `localization/`, vanilla's in `vanilla_parsed/localization_english.json`.

**Inheritance.** Did the law of January 1, 1946 reserve a share for the children?

| Law | Who has it |
|---|---|
| Forced Heirship | Yes: most of Europe and South America, and countries where Islamic law fixed the shares |
| Freedom of Testation | No: the lands of English law with Liberia, Mexico and Central America, and Siam since its code of 1935 |
| Customary Inheritance | It depended on the place or the community: British India, Burma, Ceylon, the Indies, Indochina and its new governments, Korea, Sudan, Morocco (Berber custom beside Islamic law), Tangier, Ethiopia, Nepal, Bhutan, Tibet |
| Primogeniture & Entail | One child took it all: Japan, where the next head of the house did until the reform of 1947, and Tonga |

Japan's new constitution brings Forced Heirship in the game (`te_asia46.1` to `.3`). The Soviet decree of March 1945 let a will choose among the
family but kept a share for minor children, so the Soviet Union keeps Forced Heirship. Louisiana and Scotland don't count. Least certain:
Afghanistan, Oman, Yemen and the Maldives, where custom stood beside Islamic law; Nepal, whose code gave sons equal shares; Communist
China and Mongolia, for which no source was read.

**Navy.** By the ships in `data/forces/` and what they were for.

| Law | Who has it |
|---|---|
| Capital Fleet | Battleships kept to impress: the United States, Britain, France, Argentina, Brazil, Chile |
| Diplomatic Fleet | Cruisers or sloops that served far from home: the Netherlands, Portugal, Canada, Australia, New Zealand |
| Jeune École | The Soviet Union: submarines and destroyers, and a building plan of light cruisers, destroyers and submarines |
| Littoral Defense | Every other navy or coast guard. Italy and Turkey had old battleships, but Italy waited for its peace treaty and Turkey watched its straits |
| Merchant Navy | No navy, or no coast. It is what the game gives a country by default |

Most countries lack Littoral Defense's technology (Naval Convoy Defense). The game keeps a law that is ahead of it.

### Where no law fits

Checked for all 103 countries on December 25, 2026. These were left as the nearest legal set, on purpose:

- **State-owned banks** need a command economy, which the two Soviet zones get later (`cold_war_method.md`). Directed credit stands for the nationalized banks of France,
  Czechoslovakia and the Soviet zone. It costs their towns the 20% throughput that lightly regulated banks give, and so
  does the split of deposit from investment banks in the United States and Belgium.
- **A state religion** bars public schools, so countries with both have freedom of conscience: Britain, the Nordic
  countries, Greece, Egypt, Iraq, Iran, Siam.
- **Two official languages** in Belgium, South Africa and Canada. The law for it makes every people with a homeland there more accepted, so
  it would lift the Congolese and the Zulu too, and it is barred beside Canada's assimilation. Finland has it.
- **Turnover tax** paid 58% of the Soviet budget in 1940, and customs most of the bills of poor countries. The law that taxes
  goods takes no income tax at all, so the Soviet Union keeps proportional taxation.
- **No central bank** in Iraq, Panama, the Dominican Republic and Tonga. `data/money.csv` gives them inflation, which needs
  fiat money, which needs a national bank.
- **Factory inspection in India and Burma** covered few people, but the service would cost India about 3,900 bureaucracy.
- **Turkey's land**: sources disagree on how many farmers owned theirs, so it keeps tenant farmers.
- **Finland** had no sickness insurance until the 1960s, but towns and the state ran its hospitals, so it keeps public
  health insurance.

**Laws that announce themselves.** History's `activate_law` fires the hooks of a law passed in play, so a law that is years old
can greet the player as news. Two do, and are kept quiet: the council republic (The Dictatorship of the Proletariat;
`tools/build_nations.py` wraps it in vanilla's own exception, and `te_late_start_settled_revolutions` adds State and
Revolution, which only that event opens) and language reform (its kind of reform is set in `extra_history.txt`). A new council
republic or language reform needs its line in each place; `test_late_start_event_sets.py` says which is missing. Sources for
the reforms: [Mongolia](https://en.wikipedia.org/wiki/Mongolian_Cyrillic_alphabet),
[Vietnam](https://tapchilichsudang.vn/phong-trao-binh-dan-hoc-vu-1945-1946.html),
[the Soviet Union](https://axl.cefan.ulaval.ca/europe/urss-decret-1938.htm),
[Communist China](https://en.wikipedia.org/wiki/Latinxua_Sin_Wenz). Turkey's and Indonesia's, and the Soviet spelling reform of
1918, are from general knowledge.

**The Tradition of Free Elections** (the owner, December 31, 2026). In the first event game twelve governments, France's and
Belgium's among them, were asked on January 2 which party the state's men should help. `extra_history.txt` gives 18 old
democracies vanilla's amendment, which rules that question out. It also adds 10 legitimacy and makes autocracy, oligarchy and
technocracy harder to enact. The test was a government that doesn't rig the vote, and has not for a generation, leaving out foreign
occupation and Uruguay's break of 1933 to 1942. Left out, and able to earn it in play: Italy, Japan and Austria, free again for months; Chile,
where votes were bought until the ballot of 1958; Costa Rica, whose disputed votes of 1944 and 1948 ended in a civil war; South
Africa, where few but white people could vote. All of this is from general knowledge.

**Communist parties in power.** In the owner's game of December 27, 2026, played by the AI, the Soviet Union took Cooperative
Ownership in July 1949, began to enact Anarchy in October 1951 and had it by August 1953. The save showed three causes, and
Tito's fall in October 1949 (game C), after his AI passed Labour Suffrage, had the first of them too:

- The ideology `communist_leader` dislikes Single-Party State, puts Anarchy above it and prefers Labour Suffrage to both.
  `vanguardist` is the one that wants the party to rule. So the Soviet leaders and commanders of `data/leaders/` are Vanguardists, and so
  are the heads of the parties that ruled or came to rule alone: Tito, Zhou Enlai, Zhu De, Tsedenbal, Kim Tu-bong, Pieck, Sokolovsky,
  Gottwald, Malenkov and Khrushchev. Kardelj, who argued for workers' self-management, stays a Communist, and so does Beria,
  who wanted to rule through the ministries.
- The game draws the next leader of an interest group from everybody. By 1952 an Anarchist led the Soviet unions, which is what the AI
  needs to enact Anarchy. Until 1966 such a party fills those posts (`te_late_start_party_appoints`): 85% Vanguardists, 15% Communists.
- In a Council Republic the AI gives Cooperative Ownership 400 and Command Economy 250. Until 1966 the AI doesn't take it while a
  Vanguardist rules a one-party state (`te_late_start_keeps_the_plan`). Yugoslavia may from June 1950, if it has left Moscow's bloc.
- The trade unions want free speech, and Vanguardists have no view on it. In the owner's game of December 30, 2026 the Soviet AI
  took vanilla's confrontation agenda from State and Revolution. That agenda favors the unions alone and counts the Nomenklatura's
  dislike in a law's favor, so on May 24, 1950, under Stalin, it began to enact Protected Speech. Until 1966 the AI takes neither
  that nor Right of Assembly while a Vanguardist rules a one-party state (`te_late_start_party_is_firm`). Censorship stays open to it.
- In the same game Mongolia's AI ended single-party rule in February 1951. Choibalsan, a Vanguardist, still ruled, but the Rural Folk
  under a Communist were the whole government, and it passed Labour Suffrage. The same trigger now keeps the AI from the five voting
  laws. Labour Suffrage is the one that matters: Command Economy rules out the other four.
- In the game to 1966 the Soviet AI had State Eugenics from August 1951, under Stalin and an all-Vanguardist government, and
  Traditional Vassalage from February 1956, a year after it gave up its federation. Mongolia (February 1956) and Yugoslavia took State Eugenics too. The AI of a Communist country takes neither now, whoever leads it and with no end date
  (`te_ecw_is_communist`). A country that turns Communist keeps what it has. The log line `TE_LATE_START State Eugenics or Traditional Vassalage
  in Communist` names one that holds either.
- The Soviet Union starts with the Ministry of Urban Planning, which it had in fact (`soviet_city_plans`). Without it the AI began the
  law in February 1946 in one game and passed it in September 1949 in another, and the Rural Folk strongly dislike it. Held from the start it
  should cost nothing with them: approval from laws in force stops at +5, and theirs adds up to far more under a Vanguardist.
- That frees the AI for the next law years earlier. It had Communal Child-Rearing, a fifth fewer births, in November 1950, so it doesn't take that
  while Stalin rules (`te_late_start_stalin_rules`).

The way out stays open: a Communist at the head of the state, Beria among them, a revolution, or a player. The Red
Army no longer opens with the Tsarist views that vanilla gives Russia's army in any campaign.

**Migration laws decide who grows.** The game sends mass migrations of hundreds of thousands to whichever country takes them. With Border Inspection and Cultural Exclusion nobody is turned away, and in the long game of December 27, 2026 Denmark took in 1.35 million people by 1955 and Chile 1.98 million. So both western profiles have Migration Controls, and Border Inspection is given by name to the countries that did let people in (Britain, France).

## Technology

`production`, `military` and `society` say how far a country had got in each category. The number is the last era it had
finished, and the decimal is how much of the next one it had, in the order the tool sorts them. `5.5` is everything up to
era 5 and half of era 6. Era 5 ends about 1920 and era 6 about 1945.

| Level | Meaning | Guide |
|---|---|---|
| 6 | The front line of 1945 | the United States |
| 5.5 to 5.9 | A great industrial power, behind in places | Britain, the Soviet Union, Germany's zones, Sweden |
| 5 to 5.4 | Industrial, without the newest things | Italy, Japan, Czechoslovakia, Argentina |
| 4 to 4.9 | A modern city or two over a farming country | Brazil, Turkey, Egypt, British India |
| 3 to 3.9 | Little industry, imported machines | Iran, Siam, Bolivia, most colonies with a tag |
| 2 to 2.9 | Hardly any modern sector | Ethiopia, Afghanistan, Yemen, Tibet |

- Grade a country on what it **could make and staff itself**, not on what it bought. A colony takes its own level, not
  its ruler's.
- Use `techs` for exceptions: a name adds one, a `-` before it takes one away. **`nuclear_weapons` belongs to the United
  States, Britain and the Soviet Union alone**: the main mod runs a weapons program only for a country that has it, and
  those two had begun theirs. Any other country at military level 6 needs `-nuclear_weapons`. Jet engines and similar era 7 work
  that was flying in 1945 can be added.
- `show TAG` prints what a country ends up with. Read it, and fix anything absurd with `techs`.
- One general source per country is enough for its levels. Consistency between countries matters more than precision, so
  keep to the guide above.

## People and work: `data/economy/<group>.csv`

One row for each **territory**: a country's homeland, or one colony or occupied land. The file belongs to the group that
holds the land, so French West Africa is in `africa` with `FRA` as its owner. Together, a group's rows cover every state
in it once.

- `territory`: a plain name. `owner`: the tag that owns it on the map.
- `states`: the state regions the row covers, separated by `;`, without `STATE_`. Empty means all of the owner's land in
  this group that no other row names. Only the owner's part of a split state counts.
- `population`: thousands, at the start of 1946, for the land the row covers. Use the nearest estimate, after the war's
  deaths and before later expulsions. Germans still living east of the Oder-Neisse line count where they were that day.
- `state_pops`: known populations by state, as `OHIO=7300;IOWA=2400`, in thousands. The rest is spread like vanilla's
  1836 population. **Fill this in wherever a census by state or province is easy to find**, and always where 1836 is no
  guide: land settled since (Canada's prairies, Siberia, the Pampas, Australia), and cities that grew from nothing.
- `gdp`: per person, in 1990 international dollars, for 1946 or the nearest year. The Maddison Project's 2010 release
  has most countries. Estimate the rest from a neighbor and say so. War ruin counts, so take 1946 over 1938.
- `farm` and `industry`: percent of the workforce in farming, forestry and fishing, and in mining, manufacturing, building
  and utilities. Services are what's left.
- `literacy`: percent of adults who could read.
- `cultures`: leave it empty where vanilla's mix still holds roughly. Otherwise give the whole mix, as
  `polish=88;south_german=9;ukrainian=3`, with the game's culture keys. The tools turn those in
  `data/merged_cultures.csv` into the merged one. Split a row in two where the mix differs a lot between regions, as in
  Poland's old and new lands. Must-do cases are the Holocaust, the Americas' immigrants, settlers in Palestine and
  Algeria, and the peoples deported within the Soviet Union.

An example:

```
Puerto Rico and the Virgin Islands,USA,PUERTO_RICO;WEST_INDIES,2100,,2100,39,20,69,,key_of_source,Estimated from ...
```

## Sources

As in [map_method.md](map_method.md): opened and read, not remembered, and listed in `data/sources/<group>.csv`. One good
source per row is enough here, and one reference can serve many rows (Maddison for income, a UN *Demographic Yearbook*
for population, a country study for government). For disputed facts, such as who really governed, use better ones.
If nothing confirms a figure, give your best estimate, leave `sources` empty and say in the note how you made it.

## Doing a group

Run the tool from the repository root as `.venv/bin/python companions/late_start_1946/tools/build_nations.py`.

1. Start from the branch `claude/project-thread-a5tyxd`. Change only your group's rows in `data/nations`, `data/economy`,
   `data/sources`, and what the tool writes from them. Set right any `country_type` in `data/subjects` you find wrong.
2. `report` lists the countries with no row, the owners whose land `economy` has to cover, and the rows with no source.
3. Fill in `nations` first, all rows roughly, then the sources and exceptions. Then do `economy`.
4. Run the tool with no argument. It prints what is wrong, and writes the game files once nothing is.
5. Run `test_late_start_1946.py`, commit, and push to your own branch without a pull request. Tell the planning thread the
   branch, the rows without a source, the laws that history wanted and the game refused, and any call the owner should make.

The planning thread keeps this file, the tools, the profiles and the test. It also turns `economy` into populations and
buildings, and sets up what isn't one country's: subjects, truces and the global settings.
