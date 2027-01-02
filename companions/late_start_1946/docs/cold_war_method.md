# The early Cold War, 1946 to 1955

The war in Greece and the Truman Doctrine, the Marshall Plan, the Berlin blockade, and the rivalry they add up to. The owner's
brief of December 24, 2026: plenty of events for the first five to ten years and the mod's systems after that, no
railroading, sanity checks and alternatives throughout, journal entries where they fit.

Everything is in files whose names start with `te_ecw_` (events `te_ecw.1` to `.94`): the first three chains in
`te_ecw_*`, then the shorter quarrels in `te_ecw_quarrels_*`, Korea in
`te_ecw_korea_*` and the last five chains in `te_ecw_fifties_*`. Comecon and North Korea's trade are in `te_ls_comecon*` and `te_ls_north_trade`. The header of each file in
`common/scripted_effects/` lists its variables. `test_late_start_cold_war.py` checks that each event is
sent, each text exists, and that both contests below run as history did on the script's own figures.

## How it holds together

**Tension** (`te_ecw_tension`, 0 to 100, from 30 in February 1946) moves a point a month toward a level read from the game:
30, less a quarter of US-Soviet relations, plus 10 for NATO, 20 for a blockade, 10 for armed partisans in Greece, 15 for war in Korea, 5 once
both powers have the bomb and 5 while Moscow stays in Austria after being asked to leave. Choices move it by 5 to 20. Three things read it:

- **NATO** (`te_late_start.10`) isn't offered while tension is below 25. It waits, up to the end of 1955.
- **The AI** weighs harder answers more when it is high, and offers or accepts one neutral Germany (`te_late_start.6`, `.7`)
  far more often when it is below 25.
- **The entry ends early**, as a settlement, after a year at 10 or below.

**Score** (`te_ecw_score`): 10 each for the war in Greece, an aid program with eight members or more, and Berlin. In 1956
the side ahead gets some prestige.

## What each chain checks

A country bound by the main mod's Renunciation of War isn't offered a war by our events: `create_diplomatic_play` skips the rule, so each such
option reads `te_has_renounced_plays`. China's and Vietnam's wars don't, being over their own country. The ban can take two weeks to bite after signing.

| Chain | Starts only if | Ends by itself if |
|---|---|---|
| Greece (`.3` to `.11`) | October 1946 to 1947, Greece independent and not Communist | Greece is a subject, gone or Communist by another road |
| American help to Greece (`.5`, `.6`) | the war runs. The US is asked only if Britain isn't paying | the helper is at war with Greece |
| The aid program (`.12` to `.18`) | June 1947 to 1949, four countries in Europe free to answer | the US is gone. A member leaves on war with the US or on losing its independence. The first that turns Communist brings the US one question (`.92`): stop paying such members, pay those outside Moscow's camp, or pay all |
| Berlin (`.19` to `.27`) | June 1948 to 1949, three western zones, a Soviet zone, no war between the powers | the powers go to war, or Germany is no longer split |
| The Straits (`.28` to `.31`) | August 1946 to July 1947, Turkey independent and outside Moscow's camp, no war between them | each answer |
| Prague (`.32` to `.34`) | February 1948 to 1949, Czechoslovakia at peace, voting, not Communist, with the left in its government | each answer |
| The Italian vote (`.35` to `.39`) | March 1948, Italy independent, voting and not Communist | Italy stops voting before April 18 |
| Tito and Stalin (`.40` to `.44`) | March 1948 to 1952, Yugoslavia in the Soviet bloc, **both men alive and ruling** | Yugoslavia or the bloc is gone |
| North Korea's works (`.95`) | August 1946 to July 1947, the north a Soviet subject without a planned economy | sent once |
| The zones of 1949 (`te_ls_terms.1` to `.5`) | April 1949, the British or French zone still theirs, before America is asked about West Germany | The zone changes hands. West Germany is asked about its industry from November 1949 to 1952, if anybody watches it |
| Korea (`.45` to `.63`) | April 1948 to 1950, the south an American subject and the north a Soviet one | either Korea is gone, or a subject again |
| The Soviet bomb (`.64` to `.66`) | **the month after the Soviet program's first device**, on no date at all, if the Americans have one and the two are at peace. The AI may not threaten the program below a nuclear taboo of 50 (`nd_ai_upholds_nonproliferation`), decades away | each answer |
| Coal and steel (`.67` to `.71`) | May 1950 to 1953, France free and West Germany (or one Germany) in the west | West Germany says no |
| Iran's oil (`.72` to `.77`) | March 1951 to 1954, Iran independent and at peace, and the British company still there with wells in Khuzestan | Iran or Britain is a subject or gone, or they are at war; or after four and a half years |
| Stalin's death (`.78` to `.80`) | March 1953 **while he is alive and rules**, and again each March if he recovers; or the month after he dies of anything else | he is overthrown (no event: he is somebody else's prisoner) |
| The Berlin rising (`.81` to `.83`) | a hundred days after his death, whenever that was, from 1950, with East Germany a Soviet subject | each answer |
| West Germany's army (`.84` to `.86`, `.91`) | October 1954 to 1957, West Germany still under the Occupation Statute. Without NATO the choice is an American pact or an unarmed Germany | The statute has ended, or there is one Germany |
| Austria (`.87`, `.88`, `.94`) | April 1955 or later, or any time from June 1947 while tension is below 25; Austria occupied, and the powers at peace | the treaty; or, without one, Austria is a subject, gone or Communist, is at war with either power, or either power is a subject or gone |

**Asked once more.** Six refusals come back once, two years on, if the same checks still hold: Palestine
(`te_late_start.5`), the German zones (`.6`), a South Korean state (`te_ecw.45`), a North Korean one (`te_ecw.49`), NATO
(`te_late_start.10`) and West Germany's sovereignty (`.84`). The second refusal is final, and the option says which of the two it is. `te_late_start_ask_once_more` in
`te_late_start_settlements.txt` does it, and the second question ignores the last date in the table above. Two years is a
choice, as is asking only twice. Austria (`.87`) comes back every two years for as long as Moscow stays, since a final no
would leave an occupation that nothing could end. The north and NATO were added on January 1, 2027: in three of twelve test games North
Korea stayed Moscow's puppet, so no Korean War could come, and America kept out of NATO in four of thirteen.

A country is never told it did something it didn't choose: Britain, Yugoslavia, Albania, Bulgaria, Turkey, Czechoslovakia
and each member of the program all answer for themselves. A neighbor arms the partisans only while it stays in Moscow's
camp, so a Yugoslavia that leaves the bloc closes its border, as it did in 1949.

Spain is invited only if it has left Franco's laws or is on fair terms with the US. The zones follow the powers holding
them and have no event of their own.

## The figures

**Who hears of it.** Moscow and London are told when the war in Greece begins (`te_ls_told.31`), London and Paris when Berlin is cut
off (`te_ls_told.32`), since all of them hear how it ends (`.11`, `.27`).

Every other player hears of the largest events too, wherever they play. Jake asked for this on January 1, 2027, after playing a
China that was never told of Korea's war: better to tell a country that isn't concerned than to leave out one that is. The wars in
China, Greece, Palestine, Vietnam and Korea, the blockade of Berlin and the rockets on Cuba send an event when they begin and
another when they end (`te_ls_world.1` to `.11`, and `te_ls_told.30` to `.32` for three of the beginnings). Partitions, new
countries, risings, pacts, the Soviet bomb and Stalin's death send a notice in the feed (`te_ls_note_world_...`). None of them asks
or changes anything. AI countries get none, since nobody would read them.

- The helpers are `te_ls_world_tell`, `te_ls_world_note` and `te_ls_world_new_country` in `common/scripted_effects/te_ls_world.txt`.
- Each names a trigger from `common/scripted_triggers/te_ls_world.txt` that lists who has heard already: whoever decided it, and
  whoever gets an event or notice of their own. A new notice to one country has to be added there. `test_late_start_event_sets.py`
  checks this.
- What is secret stays secret. If Washington offers Moscow a quiet trade over Cuba, the world hears neither of the crisis nor of its end.
- A war in Vietnam that is overtaken by something else, and one in Palestine that ends without a result, send no news of their end.

**Greece.** The government's hold starts at 50 and moves each month by -1, +1.5 for Britain, +4 for America (+6 after a
year), +1 if Greece pays alone, -1.5 for Yugoslav arms and -0.5 each for Albanian and Bulgarian, and +2 when none of the
three sends any, so that a cut-off war runs down. After
five years it adds 4, so that every war ends: one ran from 1946 to 1956 in a test game. An offensive adds 6, once a year. With the real course and one offensive a year the government wins 32 months in (June 1949. The real war ended in
October). With nobody's help after March 1947 it falls in early 1948.

**Aid.** 0.22% of a member's GDP a month, 2.6% a year, for 46 months. The real program was about 3% of its members' income a
year. The United States pays the sum. Member countries choose industry, homes or debt, and the entry asks for 30% more
output per person, which growth of about 7% a year would bring in that time.

**Berlin.** Stocks start at 45 and move each month by -10, +4 for each of four American steps, +3 for the RAF, -4 from
November to February and -2 while fighters are in the corridors. With a step added every two or three months they
pass 80 in the spring of 1949, when the Soviet Union is asked to lift the blockade. Left at one step the city is empty
nine months in.

**Who defends whom.** Britain drops its guarantee of Greece when it stops paying (`.5`), and the Truman Doctrine (`.6`, not
the quiet answer) and the grant (`.7`) bring American ones for Greece and Turkey for five years. The Soviet Union renounces
its pact of 1945 with Yugoslavia in `.42` unless it lets the matter rest, with a truce of six years. The real renunciation
came in September 1949 (from memory). The rest is in [ties_method.md](ties_method.md).

**The Italian vote.** The Popular Front's chance is about one in fifteen on the real course (American and Soviet money, the
Church's campaign, the news from Prague, the aid program) and about three in five if nobody meddles and Italy keeps every
party in. If it wins and governs, NATO doesn't invite Italy.

**Plans for the Soviet zones.** The base game adds 1 liberty desire a week to a subject whose overlord has a council republic and a
planned economy while it has neither itself. Nothing else outweighs that: in the test game of December 31, 2026 North Korea went
from 58 in April 1946 to 98 in April 1949, when Moscow had kept it as a subject, and the United States joined its war for independence,
which went nuclear in 1950. East Germany was at 65 that July. The zones began with the laws of a military
occupation, and only an independent North Korea ever got a planned economy. So the north gets one when it really did: on [August 10,
1946](https://en.wikipedia.org/wiki/Provisional_People%27s_Committee_of_North_Korea) its big works, 90% of its industry, became the
state's. East Germany gets it with its name (`te_ls_germany.6`), a choice of date: its first plan for two years began in January
1949. By the base game's formula, and with the other terms as the saves had them, the north then peaks at about 67 in August 1946
and is at about 30 by 1949. Both also start on good terms with Moscow (`data/ties/relations.csv`), as its allies do; the base game
allows no play for independence from 20 up. The law ends private investment, and most works in both were in private hands in the
test game. It doesn't hand them over by itself.

In the first game with it (December 31, 2026) North Korea's plan lasted a day. The main mod answers a planned economy with
Societal Tremors (`extra_law_events.36`) unless the country is a council republic, a one-party state or in anarchy, the zones are
none of these, and an AI takes the law back 7 times in 10. The event is now kept away for a week
(`ch_hegemonic_law_backlash_immunity`, which the main mod uses for laws that a hegemon presses on a country), and the zone's AI
doesn't go back to interventionism or laissez-faire while it is Moscow's subject. Czechoslovakia in 1948 and an independent North
Korea become one-party states first, so they never met it. East Germany also got West Germany's Parliamentary Republic that day,
through a law check that West Germany's founding had left in the event's scopes; the main mod's check now asks whose law it is.

**Trade in the bloc.** Only Moscow's subjects, North Korea and East Germany, are in its market. Every independent member has a market of its
own (save of April 1949), and the bloc's principles say nothing about trade. Two things were added on December 31, 2026, neither played yet:

- **North Korea sells to Moscow by treaty** (`te_ls_north_sells`, `te_ls_north.1`), as Canada does to the United States, through the same script
  (`te_ls_contracts.txt`; the reasons are in `independence_method.md`, "Canada"). On independence it leaves Moscow's market, and in game Q its GDP
  went from 7.9 to 4.4 million in a quarter; in game T the weekly sales of its mines, ranches, wharves, forests and plantations fell from
  108,700 to 35,500. It now sells nine tenths of the iron, lead, coal, wood, fish, meat, tobacco and opium that it can't use, from the first
  week on, for ten years. It borders the Soviet Union by land, so no ships are needed. By hand that should bring back most of the 73,000 a
  week. What its few factories lose stays lost, and so do the Soviet tools and steel it bought in the shared market.
- **Comecon** (`te_ls_comecon.1`) is one of the main mod's International Organizations, for trade. The Soviet Union founds it in January
  1949 with those of Bulgaria, Czechoslovakia, Hungary, Poland and Romania that are Communist and in its camp, two at least. Albania
  joined in February 1949 and East Germany in September 1950. Yugoslavia and North Korea were never full members, so the script doesn't seat them.
  - **What a member gets:** 10% trade advantage and 10% trade capacity, times the organization's strength and its share of the world's
    economy (`te_io_power_2`), toward every country. In game Q the six had 8.9% of world GDP in January 1949, so at 200% strength that is about
    +9% each. The strength comes from three rules: attacking a member or putting an embargo on one costs the seat (25 and 50), and leaving
    costs infamy (25).
  - **What members give each other:** Moscow and each independent member exchange Trade Privileges for ten years, in the members' cheaper
    form (`te_favored_nation`), a month or so after a seat is taken. Moscow would pay 50 influence for each and a member 25; both are handed back
    (`te_ls_comecon_influence`). They hold only between two that sit in one organization for trade.
  - **A seat costs 25 influence**, whatever the rank (`te_io_sp`). In April 1949 of game S Czechoslovakia, Bulgaria and Yugoslavia each paid 100 for
    another organization, so the AI can pay it. The founders are held until 1966 (`te_io_hy`), each for as long as it is Communist and
    in Moscow's camp (`te_ls_comecon_let_go`).
  - **East Germany gains little while it is a subject:** it is in Moscow's market already and has no trade centers. It gets its seat, and a deal once it is free.
  - **Why not a shared market or the bloc's Market Unification:** Comecon was deals between pairs of countries, with no customs union. Even
    so, about four fifths of the bloc's exports stayed inside it in 1953, and half of Eastern Europe's trade was with the Soviet Union.
    Market Unification also stays closed to every AI until 1966.
  - Moscow may decline (once in 21). It then names its price to each alone: +5% trade advantage for three years, and 10 relations lost with each.

**Korea.** The south becomes a state a hundred days after the vote is called. From 1950 to 1953 the north asks itself each
spring whether to attack. The AI asks Moscow in a little over half of those springs and Moscow agrees, or looks away,
about two times in three, more often with the bomb and a Communist China next door, seldom while tension is low, and hardly ever if the
Americans signed a pact with the south. So war comes in most games, and not always in 1950. It is a real war on the map:

- The north opens a play that becomes a war the next day, as China's chain does, with one goal on each side: all of Korea.
- Moscow, Britain, Japan and both Chinas are told the next day that it has begun (`te_ls_told.30`), and all of them how it ends
  (`.60`), with France and Turkey if they were asked for a brigade.
- The United States is asked three days in, Moscow, Britain, France and Turkey once the Americans fight, and a Communist
  China on the Yalu after four months or once the north has lost 30% of its land. Each may join, send help or stay out.
- A China on the Yalu that isn't Communist is asked after three months, or once the north has lost 30% of its land or the south 50%,
  with the Americans in or not (`.96`). Jake asked for this on January 1, 2027, and for a way to side with the north too: a China can
  quarrel with Washington without being Communist, as Beijing did with Moscow. So the north's side opens on relations and ties, not laws
  (`te_ecw_china_may_help_north`): relations below -20 with the United States or the south, a rivalry with either, relations of 50 or more
  with the north or Moscow while those with Washington are below 50, Moscow's bloc, or a defensive pact with Moscow or Pyongyang.
  The AI takes it only on the strongest of these (`te_ecw_china_is_against_the_south`): Moscow's bloc, such a pact, a rivalry with the
  United States, or relations with it below -50. Then it arms the north 10, fights for it 6 (12 once half of it is lost) and stays out 12.
  Otherwise it stays out 12, fights for the south 5 (10 once half of it is lost) or asks for an armistice 4. Chiang offered the Americans
  [33,000 men for Korea](https://www.taipeitimes.com/News/editorials/archives/2010/06/30/2003476734) in June 1950, and they declined.
- A Communist China that has fallen out with Moscow gets another event in place of `.57`, at the same time as `.96` (`.97`, from Jake's yes of
  January 1, 2027). It has fallen out (`te_ecw_has_left_moscow`) when its relations with Moscow are below -20 or the two are rivals, it is
  outside Moscow's bloc and it has no defensive pact with Moscow. It can fight for the north, stay out, offer the north guns if it breaks with Moscow, or
  fight for the south. The south's side needs relations of -20 or better with the United States and the south, no rivalry with either, and no
  pact or truce with the north. The AI fights for the south only if its relations with the United States are 20 or more and those with Moscow below -50, or a rivalry
  (`te_ecw_split_china_leans_west`). The weights: stay out 12, the offer 4, the north 6 (14 once half of it is lost) or, if it leans west, the south 6 (12).
- The north answers the offer (`.98`): it stays with Moscow 12, or takes the guns 3, with 8 more once 40% of it is lost and 6 more if Moscow sent
  nothing. It then leaves the bloc and loses Moscow's tanks and pilots. Moscow doesn't count on such a China when it weighs the attack.
  Yugoslavia had been cast out of Moscow's camp in 1948. It [accused Moscow at the United Nations of starting the
  war](https://en.wikipedia.org/wiki/North_Korea%E2%80%93Yugoslavia_relations). The offer of guns is invented.
- **The Nationalists on Formosa** (`.99` to `.101`, from Jake's yes of January 1, 2027) are asked five days into the war, or in the month after they reach the
  island if the war is already on. They offer three divisions 16, keep them 4, raid the coast 3 (6 if relations with the United States are below 20), or call it America's
  war and take Moscow's money. The last needs what `.96` asks of a China that helps the north, and the AI takes it only on the strong form of that (14).
  The United States answers if it is at war with the north, otherwise South Korea. Washington: no 14, guns and officers for the island 5, yes 2 (8 if the south has lost 60%). Seoul: no 6,
  yes 6 (12). If they come, Communist China's weight for volunteers rises by 6. Raids lower it by 6. Joining a war ends any
  truce between the joiner and those on the other side (`te_ecw_join_korean_war`), because the two Chinas may have one.
  Self-check: `late_start_taiwan_in_korea`.
  History: on [June 29, 1950](https://history.state.gov/historicaldocuments/frus1950v07/d159) their ambassador offered about 33,000 men in three divisions, without ships or aircraft. Washington
  [thanked them](https://history.state.gov/historicaldocuments/frus1950v07/d193), pointed to the threat of a landing on the island, and never took them. From memory: American officers and arms went to the island
  from 1951, and Truman had told the Nationalists to stop their raids. The turn to Moscow is invented.
- **Japan** (`.102`, `.103`) is asked for minesweepers in the fourth month of an American war. Secret 18, open 3, no 3. Two answers need a Japan that is no longer
  a subject. It can fight for the south with relations of 20 or more with the United States (weight 1), or close its ports on the terms of `.96` (0, or 14 on the strong form).
  Of the boats sent in secret one is always lost: hidden 14 (found out 35 times in 100), admitted 3, the rest called home 4. Orders from Korea are `te_asia46.10`.
  History: [eight Japanese sweepers](https://history.navy.mil/about-us/leadership/director/directors-corner/h-grams/h-gram-055/h-055-1.html) were at Wonsan from October 10, 1950, at double pay. MS-14 struck a mine on October 17, with one man
  killed and 18 wounded, and MacArthur kept it out of the news. The volunteers and the closed ports are invented.
- After a year, or six months if a side has lost 35% of its land, somebody is offered an armistice, and again every 200
  days. A player can offer one from the entry after six months. Each side keeps the states that it holds.
- Whoever wins takes in the other and becomes Korea (`KOR`). A player of the loser carries on as Korea.

**Iran.** The state's name goes on the wells of Khuzestan, which are taken down and built again because the engine has no
effect that nationalizes a building; a field of more than 24 levels keeps its owners. The boycott takes 70% of the oil until
the quarrel is settled. Iran is asked again after ten months, and the United States about a coup after 26, only if Mosaddegh
is alive, his party governs and Iran still has a shah to sign the decree. A coup works three times in five, and a failed one can make Iran a republic.

**The oil of the north.** Moscow really left Iran in 1946 for a promise: 51% of a joint company for fifty years, half and half
after the first 25, if parliament agreed. So that is the first answer of `te_late_start.1`, with 16 of the 20 parts of the AI's
odds that leaving had, and a plain withdrawal keeps 4. On October 22, 1947 Iran's parliament answers (`.36`): void 16, granted
2 (+4 at relations of 30, +16 in Moscow's bloc), drilled by Iran itself 3. The Soviet Union then sends a note 14, maneuvers 2 or
lets it go 2 (`.37`), or, if Iran kept its word, sends engineers 10 or organizers with them 6 (`.38`). The company brings
modifiers for ten years and no wells, since none paid there. A company at work changes what `.72` and `.75` say, adds 4 to the
odds that the United States backs the coup, and is closed by a shah who takes power in `.76`. The variable
`te_late_start_north_oil` is 1 promised, 2 granted, 3 refused or closed, 4 drilled by Iran.

**Stalin.** Sending for doctors saves him three times in ten. Whoever follows him is a real person made for it, and matters:
Beria may offer East Germany for sale. Either Korea offers and takes an armistice more readily once he is dead. The
Eastern bloc's hold of 1946 (`te_late_start_red_army`) begins to fade when he stops ruling, over five years, and so does
the quiet inside the Soviet Union (`te_late_start_stalins_order`: 0.4 off every movement's anger and 25 legitimacy). Without it the sixteenth test game had a Soviet civil war in 1949.

The engine draws a character's day of natural death when the game is made. Stalin's was March 4, 1950 in the twenty-third test
game, and a man the game made up ruled for a month until the heirs were asked. So he can't die of old age while he rules
before his stroke, and the question of te_ecw.78 comes back every March until it is settled. An election campaign can seat
another man too, though the party is the only one, so the Soviet Union's first election is that of March 14, 1954. Should he
lose office some other way before March 1953, he is put back within the month, unless the Soviet Union has had a revolution or has given up the
council republic or single-party rule.

**1955.** West Germany is independent 190 days after Washington says so, under Adenauer. NATO asks it the next day through
the start's own invitation, unless France refused, or made it wait on the British staying on the Rhine and Britain
refused (`.91`). Without NATO it can be freed with an American defensive pact, signed the day after.

**What each answer costs.** A review of December 27, 2026 read every choice of the start and changed those with one answer
that was simply better. AI weights stayed as they were. Each cost or gain is a reason that people gave at the time, and its
size is a judgment.

| Event | What it weighs now |
|---|---|
| `.3` British help | 3% less prestige for two years: Greece is seen as London's client |
| `.12` Aid for Europe | The full program, for all or for the west, brings the United States 5% more influence for 56 months |
| `.14` Washington's offer | Americans look at the accounts: 3% less influence for four years, gone if the country leaves |
| `.15` Moscow objects | Leaving brings Soviet grain for two years |
| `.19` The new mark | Leaving Berlin out costs 5% prestige for three years |
| `.20`, `.24` and the entry's button | With the western mark in the city, leaving or opening the roads keeps the way out through Berlin open: East Germany has 5 less legitimacy and builds 3% slower for five years. This is what the blockade could win |
| `.40`, `.42` Tito | Sparing him costs the bloc 15 cohesion (5 before), and answering his defiance brings 5 |
| `.66` The inspectors | The Soviet Union shows how few bombs it has: less prestige and legitimacy for five years, and an angry army |
| `.67` to `.70` Coal and steel | Steelmakers dislike the pool in France and its smaller partners, unions and those who want one Germany in West Germany. A Britain that joins angers its unions, and its bloc loses 5 cohesion |
| `.81` June 17 | Giving way costs the bloc 10 cohesion and makes 5% of Poles, Czechs, Slovaks and Hungarians radical. Tanks bring 3 |
| Show Our Strength (the entry's button) | For two years, 5% more prestige, 2 more approval from the Armed Forces and 5% dearer military goods. The Soviet Union, whose May Day and November parades were for the people at home too, also gains 5 legitimacy and pays 8%: consumer goods lost out to the military there. Both pay 5 tension and 10 relations |
| `.85` Germans in uniform | Agreeing angers French unions, the army for a while, and the street |

## Three crowns

`te_crown46.1` to `.42` (events, effects, triggers, modifiers and on-action in files of that name). Each is sent in its own month of 1946 and
only while the country is still a monarchy and not Communist.

| Country | What happened | What the game does |
|---|---|---|
| Hungary | The Assembly proclaimed the republic on February 1, 1946, with Tildy as president | The AI does so 4 times in 5. If the people are asked, in June, the republic wins 60 to 40: a guess, as nobody polled them |
| Italy | The republic had 54.3% on June 2 and 3. The king's ministers took over his powers on the night of June 12, before the high court's ruling of June 18, and he flew to Portugal on the 13th | The republic wins 70 times in 100, 90 if the government speaks for it and 45 if it speaks for the king. De Gasperi leads it if the Devout are in the government |
| Greece | The king had 68.4% on September 1, 1946, in a vote the observers called unfair and thought he would have won anyway. George II came home on September 27 and died on April 1, 1947, and his brother Paul followed | The king wins 95 times in 100, or 70 without the bands. Paul is his heir. Sofoulis leads a republic if the Intelligentsia is in the government |

- **Waiting in Greece** is the promise of November 1945, when London and the government of Sofoulis put the vote off to 1948. The question
  comes once more in March 1948, with no third way out. Paul comes home if George II has died by then.
- **The war in Greece** reads two answers, the fair vote and the open prisons: the government's hold rises by 0.5 more a month for each
  (`te_ecw_front_change`). The real course changes nothing, so the war still ends near its date.
- **Hungary can have a king** (Jake, January 1, 2027; `.40` to `.42`): from July 1946, while it is a kingdom at peace, not Communist, nobody's
  subject and outside Moscow's camp, and again five years after a refusal, up to 1966. Otto comes in two months with his brother Robert as
  heir, and costs 40 relations with Moscow, 20 each with Prague, Belgrade and Bucharest, and 5 tension. A prince from the north, whom the
  game names, costs the Church's approval and some legitimacy. The AI leaves the throne empty 14 times in 19.
- **The ruler of Hungary is called Prime Minister until `te_crown46_has_king` is set**, by either king or by any month as a republic, so that
  a monarchy brought back by law has a king too.
- **George II dies on April 1, 1947** (`.23`), if he reigns with Paul as his heir, as George VI does in 1952. If he never came home he dies
  unseen that month, so a vote in 1948 brings Paul. The date is his own: `lives_on` only keeps people from dying earlier, and in the test
  game of January 1, 2027 he still reigned in 1955. The funeral's 0.06% of a year's output is a guess.
- **Changing the ruler takes three days.** The law goes first, the game picks a head of government of its own, and `te_crown46.30` seats ours and sends
  the king abroad when he no longer rules.

Sources, read on January 1, 2027: the votes in [Italy](https://en.wikipedia.org/wiki/1946_Italian_institutional_referendum) and
[Greece](https://en.wikipedia.org/wiki/1946_Greek_referendum), [George II](https://en.wikipedia.org/wiki/George_II_of_Greece),
[Paul](https://en.wikipedia.org/wiki/Paul_of_Greece), the [Second Hungarian Republic](https://en.wikipedia.org/wiki/Second_Hungarian_Republic),
[Mindszenty's opposition](https://www.mdpi.com/2077-1444/16/10/1219), and the delay to 1948 in
[the American embassy's telegram](https://history.state.gov/historicaldocuments/frus1945v08/d145) and
[Time](https://time.com/archive/6789967/greece-a-king-is-postponed/). [Otto von Habsburg](https://en.wikipedia.org/wiki/Otto_von_Habsburg) and the
[Holy Crown](https://en.wikipedia.org/wiki/Hungarian_crown_jewels), in American hands from 1945 to 1978. From memory too: Charles's two
attempts of 1921 and Robert's dates (1915 to 1996). From memory: how the cardinal argued, the lipstick on the Italian ballots, the Kossuth arms on the
forint, and which Hungarian districts would have voted for the crown. The people in the flavor texts are invented.

## Defaults picked for the owner to change

- The coup in Iran, Beria and a neutral Germany are all possible for the AI, the last two rarely unless tension is low.
- The Warsaw Pact is 10 cohesion and a modifier on the bloc that already exists, not a new bloc.
- Austria's neutrality is a promise with a modifier: 500 leverage resistance for ten years. Nothing stops it from joining a bloc after that.
- The Soviet Union takes no land in the Straits quarrel: its worst outcome for Turkey is a treaty of military access.
- A Czechoslovakia that turns the Communists out may be threatened with a play to change its government. The AI hardly ever
  does it.
- Moscow's pilots in Korea are a bonus to the north's army, never an open war, unless a player chooses one.
- British, French and Turkish brigades are money and prestige. They don't enter the war.

## Sources

Wikipedia, read on December 24, 2026: [Greek Civil War](https://en.wikipedia.org/wiki/Greek_Civil_War),
[Marshall Plan](https://en.wikipedia.org/wiki/Marshall_Plan),
[Berlin Blockade](https://en.wikipedia.org/wiki/Berlin_Blockade). The chains after Berlin are
written from memory, dates included: the Straits, Prague, Italy, Tito, Korea and everything after. Tito's line about loving one's own country
no less is quoted. Also from memory: the British note of February 21, 1947, the
$400 million of March 12, and the details of the Long Telegram. The people who speak in the flavor texts are invented, apart from
Churchill's and Marshall's lines, which are quoted.

For trade in the bloc, read on December 31, 2026: [Comecon](https://en.wikipedia.org/wiki/Comecon) (the founding conference of January 5 to 8, 1949,
the members and their dates) and the Council of Europe's [paper on East-West trade](https://rm.coe.int/09000016807991a1) (the shares of 1953).

For the costs of each answer, read on December 27, 2026: the two currencies of Berlin
([June 1948](https://history.state.gov/historicaldocuments/frus1948v02/d552)), the
[2.7 million who left East Germany](https://www.bpb.de/themen/deutsche-teilung/ddr-kompakt/521542/fluchtbewegung/), the
[votes on coal and steel](https://www.cvce.eu/content/publication/1997/10/13/f0f68935-5ee7-49a2-8dac-418932a47545/publishable_en.pdf),
[Britain's reasons to stay out](https://www.cvce.eu/content/publication/2009/7/6/8737a230-6924-4905-8004-dee4385ad38e/publishable_en.pdf),
the [French vote on German soldiers](https://time.com/archive/6798518/france-reluctant-yes), the
[Soviet view of the Baruch Plan](https://www.wilsoncenter.org/blog-post/soviet-union-and-baruch-plan),
[Soviet grain for Prague](https://history.state.gov/historicaldocuments/frus1947v04/d179), the
[terms of American aid](https://www.congress.gov/crs_external_products/R/PDF/R45079/R45079.3.pdf) and
[June 1953](https://digitalarchive.wilsoncenter.org/essays/east-german-uprising).

For Iran's northern oil, read on December 27, 2026: the
[terms of April 1946](https://digitalarchive.wilsoncenter.org/document/message-prime-minister-ahmad-qavam-ambassador-sadchikov-about-joint-oil-company),
the [communiqué on the troops](https://history.state.gov/historicaldocuments/frus1946v07/d301), the
[vote of October 22, 1947](https://history.state.gov/historicaldocuments/frus1947v05/d685), 102 to 2, and the
[notes that followed](https://history.state.gov/historicaldocuments/frus1947v05/d696).

## Not tried in the game

- Whether `create_diplomatic_play` works between two countries under the start's truce (`te_ecw.26`, an option the AI never
  takes).
- Whether an entry that has ended can be added again at once. Only the government that flees to Crete needs it, and it
  avoids the question: the war's entry stays open until an option is taken.
- Whether the play that opens the Korean War becomes one (`late_start_korea_war`), whether `join_war` brings in the United
  States and China on the right side, and whether `end_play` stops the war for the armistice (`late_start_korea_peace`).
- Whether `leave_power_bloc` frees Yugoslavia at once, so that `te_ecw.42` and `.43` find it outside.
- Whether wells built again by effect belong to Iran (`late_start_iran_oil`), and whether the man chosen in `te_ecw.79` rules
  after `create_character` (`late_start_stalins_heir`).

## Austria under four powers

Asked for by the owner on December 27, 2026. Austria stays one country, as it was: one government, elected in November 1945, for all
four zones. What the map can't show is `te_ecw_four_powers`, on Austria from the first day, and four treaties of military
access. The global variable `te_ecw_occupied` is the occupation, and `te_ecw_austria_month` keeps it.

**What Moscow gets, and what it gives up by leaving.** A player had no reason to refuse the treaty before: refusing cost
relations and tension and brought nothing.

| | While it stays | Once it leaves |
|---|---|---|
| Money | 0.1% of Austria's yearly GDP a month | nothing, or `te_ecw_austrian_oil` for ten years (`.87.b`) |
| Oil | 3% on its own wells | nothing |
| Eastern bloc | 5 cohesion | nothing |
| NATO | Austria can't join | Austria may, though the AI hardly ever does |
| Tension | 5 higher after a refusal, and 5 more at each | 10 lower (`.87.a`) or 5 (`.87.b`) |
| Garrison | 1% on military goods | `te_ecw_leaves_austria`, two years |

The Soviet works made not more than 5% of Austria's output and paid it no taxes, and about $1.07 billion of their profits went east in
nine years. 1.2% of GDP a year is below that, because Austria's buildings were sized for its income of 1946. An Austria in default pays
nothing. The cohesion stands for the peace treaties of 1947, which let the Soviet Union keep troops in Hungary and Romania to guard its
lines to Austria. That ground went in May 1955, the month of the Warsaw Treaty (`te_ecw.86`, 10 cohesion).

**No bloc, no alliance.** `country_disallow_aggressive_plays_bool` ends alliances and defensive pacts. Nothing in the
game reads `country_cannot_join_power_bloc_bool`, so 1,000 leverage resistance does that work: joining, being invited and the
treaty article all ask for leverage. West Germany's statute had the same gap and has the same line now. Script that joins a bloc
doesn't ask, and NATO's invitation (`te_ecw.93`) comes two days after the modifier goes.

Sources, read on December 27, 2026: [Allied-occupied Austria](https://en.wikipedia.org/wiki/Allied-occupied_Austria),
[Administration for Soviet Property in Austria](https://en.wikipedia.org/wiki/Administration_for_Soviet_Property_in_Austria),
[Austrian State Treaty](https://en.wikipedia.org/wiki/Austrian_State_Treaty) and, for the lines to Austria,
[Military occupations by the Soviet Union](https://en.wikipedia.org/wiki/Military_occupations_by_the_Soviet_Union). The figures
in the table are picks.

## Germany and the powers that beat it

In the twenty-fourth test game the main mod's review of colonies freed West Germany in June 1949. It was then in no
alliance, on bad terms with America, and took Austria and a war with twelve countries upon itself in 1953. Five things
hold it now:

- From its founding in 1949 West Germany is its own country with obligations, not America's subject (the owner's idea).
  The United States, Britain and France each guarantee it and may station troops there, by treaties that bind for ten
  years. `te_ls_occupation_statute` lets it start no diplomatic play, join no bloc and run no atomic program until
  `te_ecw.84` ends it. `country_disallow_aggressive_plays_bool` also ends alliances, defensive pacts, investment rights,
  rivalries and embargoes, but not guarantees or military access. Vanilla's plays for German unity don't ask for it, so
  `can_be_formation_candidate` does. The Occupation Statute of September 21, 1949 kept disarmament, foreign affairs and atomic research
  for the three; on September 19, 1950 they declared in New York that an attack on West Germany would be one on them.
  After 1955 the treaties go on, except that an American pact replaces America's guarantee.
- Until America lets it have an army, the AI wants no more than five battalions in the western zones and West Germany
  (`te_ai_army_ceiling`). In that test game it had 159 in 1953; in fact it had none before 1955.
- Both Germanys carry `te_ls_under_four_powers` for 20 years: 50% more infamy, 25% slower to fade, and falling liberty
  desire. The owner suggested infamy at the start. That would fade in a few years and make them cheap to attack meanwhile.
- The AI is no candidate for German, Italian or Yugoslav unity before 1966. The four powers in fact kept their rights over
  Germany's borders until 1990.
- A German state that has Austrian land hears from each of the four powers that is still a major power
  (`te_ls_germany.1`). In the Moscow Declaration of November 1, 1943 the three Allies called the union of 1938 null and
  void; France's committee joined on November 16. The State Treaty of May 15, 1955 forbade another union (article 4). If
  any of them wants Austria free, Germany answers (`te_ls_germany.2`): let it go, keep it as a protectorate, or refuse.

### What the two allies want

Since December 30, 2026 Britain and France hear what America decided about their zones. Now they are asked first (`te_ls_terms_events.txt`).
In April 1949 each is asked what it wants for its zone, and America's question of May (`te_late_start.6`) waits for both answers, up to 100 days.

| Who | Answers, with the AI's weights | What it costs |
|---|---|---|
| France (`.1`) | the zone for an authority over the Ruhr (40), for nothing (6), or not at all (1) | the authority: 15 relations with West Germany. Nothing asked: the army and the petite bourgeoisie. Kept: 30 relations with America, 15 with Britain, and two years of paying for it |
| Britain (`.2`) | the zone with the list of plants cut short (40), after the plants are taken (6), or not at all (1) | cut short: the industrialists. The plants: 25 relations with West Germany. Kept: as France |
| America (`te_late_start.6`) | West Germany on those terms (20), or on none (2), beside the two answers it had | on none: 25 relations with each ally that set any |
| West Germany (`.5`, November 22, 1949) | sign on the Petersberg (20) or refuse (3) | sign: legitimacy and the unions. Refuse: the controls stay, and relations with both |

- **The terms are requests.** America may turn them down, and the zone joins all the same. Only keeping the zone holds it back.
- **A zone kept out** leaves a smaller West Germany, or none if both are kept. Its holder is asked once more after two years (`.3`; 20 to 1 for letting go),
  and the zone then joins at once. While one is kept nobody can agree on one neutral Germany, since that took all four powers.
- **The Ruhr authority** ends with the coal and steel pool, as it did in 1952. If France takes the firmer hold of `te_ecw.67` instead, that replaces it.
- With the AI on both sides the zones all join in 96 games of 100, and the authority stands in about 76 (the weights above; America's other answers left out).

Left out: the Saar, which France joined to its economy; the High Commission; the Military Security Board. The size of every modifier is a guess.

Sources, read on January 1, 2027: the ministers' agreements of April 8, 1949
([FRUS 1949, III, 66](https://history.state.gov/historicaldocuments/frus1949v03/d66)), which confirm the accords on the plants and the Ruhr Authority;
Wikipedia on the [London Six-Power Conference](https://en.wikipedia.org/wiki/London_6-Power_Conference) (France's conditions), the
[International Authority for the Ruhr](https://en.wikipedia.org/wiki/International_Authority_for_the_Ruhr), the
[Petersberg Agreement](https://en.wikipedia.org/wiki/Petersberg_Agreement) (three votes of fifteen, "Chancellor of the Allies") and the
[plans for German industry](https://en.wikipedia.org/wiki/Allied_plans_for_German_industry_after_World_War_II) (706 plants by 1950). The
people in the flavor texts are invented.
