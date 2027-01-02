# 1946 start play-test list

What only the game can show about `companions/late_start_1946`. Twenty-four test games had run by December 25, 2026, none
with a crash: the first through 1946, most to August 1947, the sixteenth to February 1952, the eighteenth to twentieth and
the twenty-second and twenty-third to January 1954, the twenty-first to January 1948 and the twenty-fourth to January 1956. Games A to M came after; the last of them ran to February 1961.

Holding since the fourteenth: no empire freed whole before 1951. India divided on June 1, 1947 in all but two games since the
tenth; in those Britain's AI chose a dominion (21st) or refused (20th), and three such answers in 23 are the odds it is
given. In all four long games the Marshall Plan, the airlift, NATO, the two Koreas and the Soviet bomb came near their dates.
Fixed and seen to work in the nineteenth and twentieth: no wars the AI planned from the first day before 1951, no Atlantic
Union, no Soviet civil war, starting cabinets back in office, private construction, America solvent after March 1948 (an
exponent in `te_ecw.35` had taken five times its GDP), and war in China whenever the truce breaks. Korea had its war in the
twentieth (June 1951 to April 1952).

Seen to work in the twenty-first and twenty-second: American peasants steady to 1948 (18.5%), Soviet towns well staffed (86% in
1954) with half the centers, no American territory lost and no empire fallen apart, stability at 20 or more, India divided
or a dominion, Israel alive in 1954, no `TE_CM_PRIVATE_CAP` line outside India. NATO was founded with ten members in April
1949 and all stayed until 1953. By January 1954, 13 of the 16 biggest economies were larger than in the twentieth.

Seen to work in the twenty-third: nobody united Germany, Italy, Yugoslavia or the Balkans; Afghanistan stayed free; no Dominion
became a colony; the 1946 parties took (`late_start_parties`), ten groups moved into theirs; NATO in May 1949 with nine
members. By the logs: China's war ended in April 1949 with a Nationalist victory, Vietnam settled without a war or a
treaty, Palestine became one state, and 237 self-checks were OK.

Seen to work in the twenty-fourth (build 838db2d): NATO in May 1949 with Britain, France, the Netherlands and Portugal, and no
war between it and Moscow after that; no atomic bomb used in ten years; Stalin ruled until March 1953 and an heir followed;
Japan's peace treaty, Libya, the Sudan, Ghana's first government, the Malayan and Kenyan emergencies and Morocco's sultan near
their dates; a third of the people out of work in the first days of 1946 and hardly anybody from 1948 on, in India and China
too, where 80% are peasants; American peasants 14% in 1948 and 1% from 1954; American cars 42% under their base price in 1948
and back near it by 1955. 249 self-checks were OK. Six were BROKEN, five of them the main mod's own.

What the twenty-fifth plays first:

| Seen before | Changed |
|---|---|
| West Germany took in Austria in February 1953 and at once claimed 17 states of eight neighbors to unite Germany. It stood alone against the Soviet Union, France, Italy, Poland, Belgium, Denmark, Yugoslavia and their subjects from May 1953 to August 1954, and lost Austria and two zones (24th; Austria went in the 22nd too) | Until 1966 the AI takes in no country of its own nation (`te_ai_may_found_unions`) and is no candidate for a major union, since `ai_will_do` alone didn't stop the claim. A German state that takes Austria, a player's too, hears from the four powers (`te_ls_germany.1`, `.2`; `TE_LATE_START ... holds Austria` in the log) |
| Stalin died of old age on March 4, 1950, a day the engine had drawn when the game was made (23rd, probably the 22nd too). The day is drawn anew each game: April 1966 in the 24th | Nobody dies of old age before they really did (check `late_start_old_age`, September 1946), and Stalin not before his stroke. Expect te_ecw.78 in March 1953 and the check `late_start_stalins_heir` a month or two later |
| Israel had 3 battalions in its war and lost it: of the 12 barracks it opens with, 3 went with the land given to Transjordan the same day, and the AI closed 6 within two months, since vanilla has it want 2 or 3 in so small a country (24th) | The land goes first, the AI wants 12 for six years (`te_ai_army_floor`, read by the main mod), and the gifts from abroad pay for them. Check `late_start_israel`; the `Palestine month=` lines count the manned battalions |
| The main mod's review of colonies freed West Germany in June 1949, 24 days after it became a protectorate: no alliance, -62 with America, and none of the events of 1954 (24th) | It is independent from its first day, under the Occupation Statute and guaranteed by America, Britain and France, who may station troops there (`te_ls_statute_begins`). It opens on better terms with all three. Look for `West Germany sovereign` in 1955 |
| Shared states got their farmland from an effect of ours | The main mod gives it to them (PR 3050): `late_start_split_land` and `arable_shared_region` should both be OK |
| Britain's treaty with Portugal was gone by the first save, and the Soviet one with Mongolia by 1948 (24th) | Dated 1943 instead of 1373, and binding for twenty years instead of ten. `late_start_treaties` counts all 66 treaties in the first month |
| Romania, Bulgaria, Hungary and Albania had no claim on Moscow, nor Greece, Norway, Denmark, Italy, Iran or Austria on anybody (24th) | Fourteen guarantees (`data/ties/commitments.csv`). `TE_LATE_START commitments` lines with each census say how many stand, and `tie gone` lines which don't. Watch for a great power in a war over one of them, and America's spare influence: 243 at the end of 1947, and its guarantees cost 50 each, 200 at the start, 100 more with the Truman Doctrine and 50 for West Germany |
| Iraq joined the Commonwealth in March 1946 and Greece in January 1947 (24th) | Leverage from pacts and guarantees is canceled for the years before NATO (`te_late_start_no_strings`) |
| No treaty of 1947 to 1954 but NATO existed (24th) | Dunkirk, Rio, Brussels, ANZUS and the Balkan pact (`te_pact46`). `TE_LATE_START ... signed` lines give the dates; `is asked about an attack on` and `joins a friend's war` lines name every use of them. Watch for a power that joins a small war more than once in a game |
| Moscow was bound to defend Yugoslavia after their break (24th) | It renounces the pact in te_ecw.42, with a truce of six years |

After the twenty-fifth, for the next long game:

| Seen before | Changed |
|---|---|
| Britain opened with more prestige than the Soviet Union and Italy as a major power, above China in the list (Jake's game of December 27) | Three percentages (`docs/systems_method.md`, "Standing"). The census lines give `prestige=`: the Soviet Union should be second from the first day to 1948 at least, and Italy a minor power until about 1950 |
| Vietnam's talks closed with French terms in October and November 1946 (24th, 25th). In the 24th Hanoi's AI backed down while its play still ran | The play becomes a war the next day (`te_late_start.32`), and the AI gives way to the ultimatum less often. Look for `late_start_vietnam_war`, then the monthly `Vietnam month=` lines: does the war last two years or more, and who gives in? If Hanoi still gives in within a year, raise the limits in `te_vietnam_hills_hold`; if neither side ever does, look for te_vietnam.15 from month 48 |
| The Communists had won no war in China: the Nationalists won the 23rd in April 1949 and the 25th in May 1948, and the 24th ended in a line | Armed Villages gives 30% on attack and 75% on defense, and they regain war support up to 40% occupied. They should win about as often as not, after two years or more. If they win every time and early, go halfway back |

The long game with the six new systems switched on (build 9a9ca0ee, to January 1956, no crash; five small wars and an
organization were staged in it) showed:

- **Conquests.** No great power attacked a neutral country: the plans to dominate are dropped too now.
- **Vietnam.** The war came and ended with France expelled on June 23, 1948, after 20 months, so Hanoi may be a little strong.
- **China.** The Nationalists won again, on June 26, 1949, after 35 months.
- **Yugoslavia's civil war** (July 1949 to May 1950) put the United States, Japan and West Germany against the Soviet Union and East
  Germany, which held three West German states by January 1950. All had joined the play before NATO's truce existed. Now
  `te_late_start_keep_superpowers_apart` sends such backers home. Look for `late_start_superpowers_apart` and the `goes home=` lines. If it is
  BROKEN, read a month later whether they left; the next thing to try is `remove_initiator_backers` and `remove_target_backers`.
- **Rulers of one-party states** went too soon: Choibalsan in April 1946, Inonu in May 1946 (both in the twenty-fifth too), Trujillo in May 1947,
  Chiang in November 1947 and Tito in March 1950, each in an election campaign or as one ended. Their first elections are now in June 1954,
  May 1950, May 1952, March 1954 and November 1953. The rulers should stand until then.
- **Britain's prices** fell 10% a year from 1949 to 1955, here and in the twenty-fifth, with most of the sterling area behind them. The fixed 2% rate
  no longer counts as dear money while the controls last (`te_late_start_hold_money`), and falling prices are settled at 0% when they end.
  The start's own price fall no longer counts either: the three-year price average follows the market until July 1946.
  Britain should stay between -3% and 8% in the `TE_LATE_START money` lines.
- **No Korean War.** The North asks each spring from 1950 to 1953, and Moscow may refuse, so about one game in four should have none.
  The `TE_LATE_START Korea:` lines now give each answer.

Game C, the same six systems with those fixes (build b5202a54, to January 1956, no crash, 279 self-checks OK) showed:

- **Seen to work:** Britain's prices rose 0.7% to 2.3% a year from 1947 to 1955, and Australia's, New Zealand's and South Africa's between
  -0.1% and 3.8%. China's builders: 98 of 128 levels staffed in January 1950. No great-power war. Trujillo ruled to the vote of 1952.
- **İnönü** was gone by June 1, 1946: a cabinet reform replaced him, not a campaign. Turkey is now a presidential republic and Albania a
  council republic, unplayed. The rulers should stand until their first vote.
- **Other one-party rulers:** Choibalsan went between June 14 and July 1, 1947, early in a three-month campaign that a new law or an event must have called, and Andreyev followed Khrushchev the
  day after the Soviet campaign of March 1954. Tito lost office in October 1949 after his AI passed Labour Suffrage, and Chiang to a rival
  that October, which are the game's own turns.
- **Greece's civil war** still ran after 110 months, at a hold between 0 and 23, with one neighbor sending arms. The partisans now lose 4 a
  month more after five years, and 2 more once no neighbor arms them, so it should end by 1954 at the latest.
- **Hawaii** declared its independence in July 1953 and was retaken in January 1954. It and Alaska are now left out of the main mod's
  wars of independence while America owns them.
- **A Soviet civil war** ran from June 30, 1948 to March 2, 1949, 8.7 million people in 11 states, and the government won. The log doesn't
  give a cause. One in a game may be chance; if the next game has one too, find out why.
- **America's gold** went on the main mod's Asset Relief: about 47 million within weeks of April 1952, and again in May 1954, when its debt rose from
  40 to 113 million. It ran a deficit of 0.8 million a week besides. That is the banking cycle at work, not a fault of the start.
- **Argentina** became an American protectorate by treaty in May 1952 and was freed in June 1954. Its AI signed it with a full treasury.
- **China:** the Nationalists won again, in August 1948. The Communists have won none of the wars played.
  They gave in to the war goal itself after 25 months, before our own rule for a beaten side applied. The monthly
  `TE_LATE_START China month=` lines now give the land each side has lost and its army: read them before changing the balance again.
- **`late_start_superpowers_apart`** said nothing: no civil war had both powers in it.

Game D, all eleven new systems with game C's fixes (build d95d9c4f, to January 1956, no crash, 277 self-checks OK) showed:

- **Seen to work:** Greece's war ended on May 1, 1949, after 30 months, for the government. No line names Hawaii or Alaska, and there was no Soviet
  civil war. Hoxha ruled to 1955, and Malenkov followed Stalin in April 1953.
- **Trieste**, free since early 1947, had an uprising on July 25, 1951 that still stood in January 1956, each side with half the city. Britain's
  garrison now stays until October 1954, as it did, and `te_late_start.35` asks again. Unplayed.
- **China:** the Nationalists won in January 1948, after 18 months, in a peace on their terms. They had lost no land, the Communists a fifth of
  theirs, and Communist regulars had fallen from 207 battalions to 106 with money in the bank and 207 levels of barracks. The Communists now regain 20 war
  support a month instead of 10, and from the tenth month Peasants at the Front adds 6% a month to their attack. Expect a war of two years or
  more that either may win. If the Communists win every time, halve `te_china_1946_peasants_join`.
- **One-party rulers** still go with a campaign: Choibalsan in January 1947, İnönü in May 1950, which is about when he lost the vote.

**Methods given twice.** A building that is given a method it already runs lists it twice, and works and employs double. By game D's saves,
662 of 663 town centers and 67 synthetic rubber plants did in February 1946, with 9,998 workers a staffed level instead of about 5,150. 47.5 million
jobs existed only because of it, 6.7% of the world's workforce: 20% in America, 9% in France, 7% in Britain, 6% in the Soviet Union. Since then
switches ask first.

**The short game of December 25, 2026** (build a2563e15, the 1946 start alone, to January 1948, no crash, 201 self-checks OK) was the first without
the doubles:

- **No building of 14,896 had a method twice**, and town centers had about 5,000 workers a level. America's town services stood at 17% under their
  base price, not 27%. In January 1948 17% of Americans were peasants and hardly anybody was out of work, there or in
  most of Europe.
- Beside America nearly every country was too rich, by a tenth to a fifth, and the Soviet Union by 28%. The buildings have been sized by this game since
  (`data/measured.csv`): 1,200 fewer levels in all, nearly half of them Soviet. Unplayed. Expect Soviet consumer goods to be dear (tobacco, sugar and
  liquor a third to two thirds over base) and shipyards in Britain at 27 levels.
- **Bavaria** had 38% of its workers idle in January 1948, after 17% in July 1947, and Baden 35%. The American zone now starts with a tenth more works.
- **China:** the Communists lost 18% of their land in 18 months and nearly half their army, though Peasants at the Front was on.
  29% of their barracks were staffed. Game D's saves showed the same: a million dead, and barracks that trained too few to replace them.
  Armed Villages now adds 200% to training. In the monthly `TE_LATE_START China month=` lines the Communists' army should hold or grow.
- Trade centers made by an event now come with their method. The line `TE_LATE_START new_building` says whether script sees a building it has just made: the main
  mod wants to know.

**The long game F** (build 226314c2, December 25, 2026: cce3c348 with all eleven new systems on, to January 1956, no crash, 272 self-checks OK) showed:

- **The new sizes hold at the start.** Income a head beside America's was within a fifth of the real ratio nearly everywhere from July 1946 to 1948: the Soviet Union 1.09 to
  0.95 of it, where it had been about 1.4. Later most countries fall behind as America grows: by 1955 Britain stands at 0.86, France at 0.77, India at 0.70 and Sweden at 0.52
  of their 1946 ratio, when Europe should have gained. American peasants run out by 1951. Nobody has looked for the cause.
- **Japan** grew to three times its real place by 1954 on American-owned works, 2,202 levels of them, and fell back when it took them over.
- **China** formed one government in May 1947, so the Communists' faster training is unplayed. **Trieste** went to Italy in 1947, so the garrison of 1954 is unplayed.
- **Iran's wells** were not taken over in 1951 (`late_start_iran_oil` BROKEN). The script knew fields of up to 12 levels and now knows 24, on the guess that the field had
  grown. Unplayed. If it says BROKEN again, look for `TE_LATE_START Khuzestan has over 24 levels`.
- **Script sees a building it has just made**, and `create_building` sets its methods at once: `new_building` said "seen with its method" all 12 times.
- One-party rulers: İnönü and Hoxha stayed. Choibalsan still went, in December 1946.
- The eleven systems' lines went to their own threads and are not in the repository.

**The long game G** (build d9fd8188, December 27, 2026: main to PR 3172, all eleven new systems off, to January 1956, no crash, 262 self-checks OK) showed:

- **Iran took its oil** in May 1951. **China's** war ended in a cease-fire line in January 1949, after 24 months, with both Chinas alive in 1955. Korea's war ran from
  June 1950 to February 1951, France left Vietnam in September 1948, and West Germany became sovereign on May 1, 1955. Trieste went to Italy in 1947 once more, so the
  garrison of 1954 is still unplayed. Hungary had a civil war in 1951 and 1952 and never recovered.
- **Britain, France, Italy, the Soviet Union and Canada** stood within about a fifth of their real 1946 income beside America's in 1955. But America itself grew too fast: 56% a
  head from 1948 to 1955 against 20% in fact, because its investors put 14% of GDP into new buildings in 1948 and 26% in 1955, at home and in 2,169 levels abroad. Its investment is
  now held back by a modifier that fades over 20 years (`te_late_start_spending_at_last`).
- **India** stood at three quarters of its real place in 1955, after a fall at the partition: its private owners and its trade center all stood in East Bengal and went to Pakistan. Portugal's stood in
  Mozambique. `SEATS` in `tools/build_economy.py` puts both at home.
- **Denmark, Chile, New Zealand and Luxembourg** took in mass migrations (1.35 million people in Denmark by 1955) and grew poor. Western countries now start with Migration Controls,
  New Zealand with National Quotas (`companions/late_start_1946/docs/nations_method.md`).
- **Small traders:** the trade centers of Belgium, Denmark, Finland and Switzerland ran out of cash and closed.

**The long game H** (build 990ae1c3, the same day, to January 1956, no crash, 259 self-checks OK) played the first fixes:

- **Migrants:** none to speak of in Denmark, Chile and Qatar. The Maldives still grew fivefold, all from Ceylon, and now have closed borders. Canada lost 974,000 people and Australia
  214,000, mostly to Britain and New Zealand. Both now draw settlers for fifteen years (`te_late_start_settlers_wanted`).
- **Income beside America's in 1955**, against the real ratio of 1946: Britain 1.16, France 1.02, Italy 1.19, Japan 1.18, the Soviet Union 0.97, India 1.07, the Netherlands 1.12, West Germany 1.42,
  Sweden 0.58, Denmark 0.44, Finland 0.32.
- **America** still grew 59% a head from 1948 to 1955, though it put only 3.5% of GDP into new buildings in 1948 and 15.3% in 1955. The hold-back bit too early, and now fades over forty years.
- **China:** the Communists won the mainland in 1948, for the first time in any game. **India** stayed whole as a dominion, so its owners' new seats haven't been through a partition.
- **Small traders** lasted a little longer. Tariffs took 13 to 32% of what their centers earned, so Belgium, Denmark, Luxembourg, the Netherlands, Norway, Sweden and Switzerland start with free
  trade, and five of them have an advantage abroad (`te_late_start_trading_nation`).
- **Construction by treaty** bankrupted the Dominican Republic, Costa Rica and Albania, about 10,000 a week each. Treaties can't promise it any more (`common/treaty_articles/13_goods_transfer.txt`).
- **Arabia's wells** closed: its trade center could sell a quarter of their oil. Its trades now carry twice as much (`te_late_start_oil_tankers`).
- Germans expelled from Czechoslovakia and Poland all went to Luxembourg, 103,000 in November 1948: the main mod sends each group to one state, whatever its size. Not changed here.

**The long game I** (build 83168230, the same day, to January 1956, no crash, 257 self-checks OK) played the second round:

- **Free trade works.** The trade centers of Denmark, Belgium, the Netherlands, Norway, Sweden and Switzerland still had their staff and money in 1955, and Switzerland reached 0.90 of its
  real place. Finland, without free trade, faded again (0.40), so it has it now too.
- **No treaty gave construction**, and the Dominican Republic stayed solvent (1.08).
- **Settlers overshot:** Canada took in 3.25 million and Australia 2.06 million. The mass-migration half is gone and the pull is 0.5.
- **America** grew 67% a head from 1948 to 1955. Its investment is now about a sixth of GDP at the end and its firms own 616 levels abroad, not 2,169, but holding investment back doesn't slow
  it: small farmers moving into jobs and new technology do that. Left as it is.
- **Arabia's wells** closed again. The United States now buys half their oil by treaty and pays for it (`te_late_start_treaty_arabian_oil`).
- **Iceland and Luxembourg** went bankrupt again and again: two levels of offices buy more paper and telephones than they raise in taxes. Each has an income of its own now
  (`te_late_start_base_dollars`, `te_late_start_customs_share`). Luxembourg's steel mill still can't pay for its coal and iron.
- **India** became a dominion again, whole, on 2 chances in 23. The partition's weight is 40 now, not 20.
- **Bolivia's** revolution of 1952 put a group in revolt into government, an error in the log. `te_amer46_joins` skips one now.

**The long game J** (build 10229b05, the same day, to January 1956, no crash, 261 self-checks OK) played the third round:

- **India's partition** came on June 1, 1947: Pakistan took 13% of the works outside farming and 20 of 100 trade center levels, and India went from 255.9 to 219.1 million people.
- **Arabia's wells** stayed open to the end. It joined America's market in 1953 with NATO's (below), which ends the oil article; the money goes on.
- **Canada** had 15.3 million people in 1955 (about right) and Australia 10.0 million (a million over).
- **Britain** lost its steel, engines, chemicals and cars: on December 31, 1946 its economic system became Extraction Economy, which vanilla keeps to subjects.
  The second answer to the mines event (`te_amer46.56`, 5 chances in 28) enacted Factory Councils, which Interventionism forbids, and the main mod's law sweep put that law in its place.
  The answer no longer changes a law, nor does Bolivia's (`te_amer46.19`), and the sweep never hands the law out (`NEVER_REPLACEMENT`, `gen_law_consistency.py`).
- **NATO became one market.** Nine days after its founding the AI gave it Market Unification: 27 countries shared America's market by July 1949 and 49 by 1955, against one to three in
  G, H and I. So about 800,000 Danes left, mostly for Belgium, and Austria, outside it, stopped trading and lost two thirds of its GDP. J's figures after April 1949 don't compare with the
  other games'. No AI may take that principle before 1966 now (`te_ai_may_unify_markets`).
- **Expelled Germans**, 587,000 of them, went to Luxembourg: the four zones had Closed Borders, and the expulsions pass such states over. They have Migration Controls now.
- **Iceland and Luxembourg** still went bankrupt, twice and once. Their incomes are 3,000 and 5,500 a week now.
- `late_start_iran_oil` read BROKEN wrongly: Iran's own oil company had bought 5 of the 7 levels from the state. It counts them now.
- Unexplained: Finland's trade faded again by 1955.

**The long game K** (build 58441bd9, the same day, to January 1956, no crash, 234 self-checks OK) played the fourth round:

- **Britain** kept Interventionism and its steel (86 levels in 1948, 168 in 1955) and stood at 1.14 of its real place in 1955. No country took up Extraction Economy.
- **Austria and Denmark** grew steadily: Austria from 7.0 to 15.2 million of GDP and Denmark from 7.7 to 20.4, with 4.35 million people.
- **Arabia's** four wells and both oil articles lasted to the end.
- **NATO** wasn't founded: the United States took one of the other two answers (3 chances in 23), so the hold on Market Unification hasn't been seen at work. The log names the answer now.
- **Expelled Germans** still passed the zones by: 237,000 went to Luxembourg, which has the highest pull (see game L).
- **The flu pandemic** of vanilla (`plague.1`) broke out in late 1949 and reached 131 states by 1951, and in the worst the census read a life expectancy near zero (`demog_runaway`).
  It waits for 1957 now (`te_late_start_flu_may_come`).
- **Iceland and Luxembourg** went bankrupt once each, in 1952 and 1950.
- Incomes against America's in January 1955, as a ratio to the real 1946 figure: Britain 1.14, France 1.23, Italy 1.44, West Germany 1.41, Japan 0.94, the Soviet Union 0.87, Austria 0.85,
  the Netherlands 1.02, Belgium 0.79, Switzerland 1.12, Norway 0.86, Hungary 0.83, India 0.98, Canada 1.13, Australia 1.09. Behind: Sweden 0.61, Denmark 0.63, Finland 0.48, Communist
  China 0.64, the Dominican Republic 0.31, Arabia 0.35. Luxembourg (0.07) and Iceland (0.05) are far too poor from 1948 on in every one of these games.
- **History:** the Communists won China in October 1948, Korea became one neutral country by event in April 1948, France left Vietnam in May 1949 and Algeria's war was still on at the end.
- Not looked into: 2.1 million people left East Germany and 40,000 left Iceland during 1954.

**The short game L** (build 041e72a2, the same day, to January 1949, no crash, 211 self-checks OK) checked the last two fixes:

- **The flu** was held back in every save. That it may come from 1957 is unplayed.
- **Expelled Germans**, 237,000 of them, still went to Luxembourg, though its rule now put a country of their own nation first: German is one of Luxembourg's own cultures. A state must be
  their homeland as well now (`te_demog_rf_expulsion_pull`), unplayed. Look for "TE_INFO expulsion" with German people going to the zones. Hungarians went to Hungary, as they should.

**The long game M** (build d8e89f09, December 28, 2026: main with PRs 3187 to 3193, to February 1961 for the first time, 2 h 17 min on the laptop, no crash, memory 52.6 of 55.3 GB at
the highest) played the fixes of December 27 and 28. 276 self-checks OK; the one BROKEN, `delayed_state_event`, is the main mod's and expected.

- **Works:** `late_start_china_connected`, `decol_top_prestige`, `late_start_small_places`, `late_start_truces` and `late_start_german_truces` all OK. On February 1, 1946 none of the closed journal entries
  was open for Britain, the two Chinas, Spain, France, America or the Soviet Union, and no state had a rubber rush. The flags of Spain and China can't be read from a log or a save: look at them.
- **Colonies.** Territories a release could take, each January:

  | | 1956 | 1958 | 1959 | 1960 | 1961 | Bar at 0 |
  |---|---|---|---|---|---|---|
  | Britain | 39 | 36 | 28 | 25 | 22 | July 1958 |
  | France | 32 | 21 | 12 | 5 | 2 | July 1957 |
  | Belgium | 6 | 0 | 0 | 0 | 0 | July 1957 |
  | Netherlands | 1 | 1 | 0 | 0 | 0 | January 1959 |
  | Portugal | 12 | 12 | 11 | 4 | 3 | no entry |
  | America | 3 | 3 | 3 | 3 | 3 | never |

  After its first three territories France let one go every 90 days or so for three years, and Britain for two (21 `TE_INFO decol_wave` lines). Nobody freed everything at once. America's bar stood at 100 from July 1950 and its entry
  ended as a success in 1955, so it can't come back; it kept Hawaii, Puerto Rico and Ryukyu.
- **Britain fell for one law.** Its bar rose to 77 by January 1952 at a drift of about 0. In the second quarter it replaced Cultural Exclusion with Cultural Citizenship (`law_national_supremacy`), and the
  acceptance term went from 0 to -11.06. The law takes 20 points from every people without a shared trait: animists from 22 to 2, Muslims from 28 to 8. All stood just above the line at 20 before, so 39 of 40 colonies
  crossed it together. Changed the same day, on the owner's choice: people count by degree, from nothing at 40 to full weight at 0, and `colonial_low_acceptance_per_colony` is -0.1. By this game's figures the same law
  would have moved the term from -1.1 to -2.4, and Britain's bar would have stood at 19 from 1950 and reached 0 in 1957 (`docs/systems/mod_systems/decolonization.md`, "Acceptance counts people, by degree"). Unplayed.
- **Corsica** was freed as France's colony in February 1960. West Africans (Fulbe) were 15% of the island by January 1950 and 27% in 1958. One people distant from the French over a tenth of a state made it distant as a whole,
  so the near-island rule no longer joined it to France. Fixed the same day: where a people at home in the state is over a tenth, only such peoples count. French Pondicherry left as "Madras" in 1961.
- **Portugal** never researched Decolonization, so it has no Colonial Empire entry. It lost its colonies between 1959 and 1960 to secessions by cultural minority movements (Colonial Exploitation, Cultural Citizenship,
  Discrimination; nearly everybody at an acceptance of 0).
- **The Bonin Islands** left America from June 27, 1957 to January 1958. We had given their 1,000 people as four fifths Japanese. They are part of Kanto, a Japanese homeland, and the game makes a minority movement where a fifth
  of a homeland state is of that people (vanilla `movement_cultural_minority`), though Japanese are 0.2% of Americans. All of America's 300,000 Japanese, most of them in California and Hawaii, could join it, and these islands were
  the only state it could secede with. It formed in October 1948, was preparing to secede by January 1956 and at war from September 24, 1957; America got the islands back. Fixed the same day: the US Navy let no Japanese live there
  until 1968, so the 1,000 are now Americans. Unplayed.
- **Wars of independence:** East Hausaland against Britain ran 32 months and the rebels won in March 1958. None stalled. Four territories were won back: Ivory Coast, South Cameroon, West Indies, Fiji.
- **People.** The Bonin Islands have 1,451 and the Yukon 14,888 in January 1961. Gibraltar grew from 20,048 to 62,028, mostly by migration (British, Bedouin, Nguni), though `te_late_start_few_newcomers` still
  stands there: a quota of -100% doesn't stop everybody. Found the same day: refugees placed by script, past any quota, and Land Hunger raising the quota to 2% to 4%. Both fixed, unplayed (`companions/late_start_1946/docs/unemployment_method.md`, "Room for a crowd"). Puerto Rico fell from 2.06 to 1.36 million and Ryukyu from 589,000 to 542,000, by people leaving; births are well above deaths in both.
- **Soviet Union:** Single-Party State and Command Economy to the end, under a Vanguardist (Klementiy Trepov) in 1961; nine leaders appointed by the party. Yugoslavia took Cooperative Ownership in February
  1954 and Albania ended single-party rule in November 1954.
- **Yugoslavia's merge** had reached 15.8 of 100 in January 1961 (1.6 in 1950, 8.2 in 1956), with "Memories of the War" from day one.
- **China:** Changchun, Harbin and Qiqihar had market access of 0.98 in February 1946, but 0.56 a year later, and 1.3 million were starving around Changchun in July 1946. The Communists won in November 1947, after 17 months, as they had in
  games H and K in 1948.
- **Communist China's GDP fell by a third in one quarter,** from 273 to 186 million, when Collectivized Agriculture passed in February 1956: all 13,246 manor houses went, with their owners' spending. It stood at
  199 million in January 1961, with 91% peasants, 37% of all building levels staffed, and a new war against Formosa since August 1960.
  Cause, from the saves of January and April 1956: the farms' profits (£1.2 million a week) went from landlords and clergy, who spent them, to peasants, who buy only 5% of what they need.
  Services fell from about £20 to almost nothing. Changed the same day: peasants under the law buy 15% (`docs/systems/mod_systems/pops_and_migration.md`, "What Collectivized Peasants Buy"). Unplayed.
- **America** has run a deficit since 1954 and owed 1,316 million in January 1961. Its credit limit then printed as -2,147,395,419, an overflow of the figure in the log at least.
- **NATO** wasn't founded: America took "stay out" at 1 chance in 23 (`te_ecw_us_line` was 1, the firm line).
- **Stamp Out Monarchism** (`je_abolish_monarchy`) is open on day one for France and Nationalist China, both long republics. The inventory keeps it for Italy and Bulgaria. Fixed the same day: every country
  holds a monarchy as the game loads, so a republic's law opened it; history now marks each republic around that law.
- **Script errors** not in game F: 6,384 lines from `un_ladder_effects.txt`, all on December 13, 1958 (`remove_modifier` of modifiers nobody has); 222 from `ch_specialty_variant_triggers.txt:321` (`has_law_or_variant` given a
  variant). `read_census.py` keeps the last of two countries with one tag, so rebels can hide the country they left.

For the next long game, against M: Gibraltar near 25,000 in 1955 (`late_start_small_places_later`), Britain's stability bar (19 from 1950, no jump when its citizenship law changes, 0 about 1957), Corsica still French in 1961, `late_start_no_old_kings`, and
a country's GDP in the quarter after it passes Collectivized Agriculture (expect a fall of about a tenth, not a third).

**The short game N** (December 30, 2026: the starting air wings and rebellions, with the air war, Rebellions, Proxy Warfare and International Organizations all on; January 1946 to
June 1, 1947, on the laptop) was closed early on Jake's choice, because the laptop's memory kept filling up. No crash. A month took 7 to 14 minutes with no RAM left, so its
pace says nothing about the mod. A test mod made the Soviet Union attack Turkey in June 1946. 196 self-checks OK, two BROKEN: `delayed_state_event` (expected) and `late_start_air_wings`.

- **Air wings:** all 13 countries had their bases and wings. A third to two fifths were supplied in February, while the bases hired, and 0.87 (America), 0.93 (Soviet Union), 0.95
  (Britain) and 0.53 (France) in April. The check looked in February; it now looks in April. America kept its 30 bases, though the AI wanted three fewer. Only Italy built more (2 to 4).
- **The bombing war:** the AI Soviet Union bombed Turkey, which had no Air Base, every month from the July report on: 12 states hit at most, 106,504 dead, Turkey's GDP from 21 to 8 million. It turned all its
  interceptors into bombers and wanted 97 more bases, but built none; its gold fell from 34 to 4 million. Turkey gave in by itself in March 1947 and lost Kars and Erzurum. The air
  war's entry closed by May 1, damage healed about a tenth a month, and Erzurum got a garrison of 2. Kars needed none. Britain, asked by the test setup, stayed out.
- **Rebellions:** all three began on February 1, 1946 (`late_start_rebellions` OK) and ended in July at their sixth monthly step, still holding 17 to 28 of the ground. The log doesn't say why;
  the timing fits six months of activism under 40%. Changed the same day, unplayed: `late_start_rebellions_last`. No other rebellion began, and nobody armed one.
- **Organizations:** one founded, by America with 20 Latin American countries in 1947. None called anybody into a war.
- **Not reached:** NATO, 1948, and a bombing war between equals.

**The long game T** (December 31, 2026, build 3b318796c, to February 15, 1966, 1 h 57 min on the desktop, no crash, memory 67.7 of 76.1 GB at the highest) is the first whose quarterly saves were
read next to two earlier long games with other draws, Q (build 1172341c0) and S (build ef53944d with the branches of PRs 3377, 3381 and 3386), both to early 1966.

- **Britain and the Soviet Union.** The Soviet Union had more prestige than Britain every January from 1946 to 1960, 2.2 times as much in 1958, as it should; in S it was ahead only until 1948 and in 1950. Prestige in January,
  Q / S / T:

  | | 1950 | 1955 | 1960 | 1966 |
  |---|---|---|---|---|
  | America | 32,235 / 32,510 / 30,462 | 43,009 / 35,387 / 46,246 | 46,878 / 42,578 / 54,258 | 51,362 / 57,219 / 43,758 |
  | Soviet Union | 8,196 / 10,674 / 8,078 | 11,125 / 3,340 / 13,021 | 13,785 / 8,461 / 12,133 | 18,237 / 1,121 / 8,187 |
  | Britain | 9,181 / 9,249 / 7,879 | 12,026 / 13,837 / 9,276 | 12,983 / 16,021 / 7,294 | 11,940 / 24,119 / 11,283 |
  | France | 2,171 / 2,543 / 2,805 | 3,280 / 3,456 / 5,254 | 4,861 / 5,709 / 12,618 | 6,645 / 8,482 / 19,918 |

  Luck had a part: Moscow threatened Britain over its bomb on August 1, 1950, Britain gave way, and its program stood still for ten years.
- **Two bankruptcies.** Communist China went to war over Xinjiang on May 25, 1957, with the Soviet Union and East Germany, against Xinjiang and America. The war ran until the third quarter of 1961. The Soviet Union went bankrupt on
  October 24, 1960 and America on July 29, 1961, and each lost about half its prestige within a quarter. Xinjiang ended independent. No save says why America joined; it stood at 88 with Xinjiang and -54 with China.
- **The bomb:** the Soviet Union on June 1, 1950, France in March 1962, Britain in April 1963. Warheads in January 1966: America 36, the Soviet Union 35, Britain 11, France 3. One nuclear crisis (August 1950), no launch, and 22 false
  warnings from November 1957 to May 1962, none of which led to a crisis: 20 while America and the Soviet Union were at war over Xinjiang (October 11, 1957 to late 1960), 10 to 18 weeks apart for each but for one gap, and 2 outside it, in 1962. Britain's stopped program still gained 12 points on January 22, 1959: "Crash development priority" in `nuclear_weapon_events.18` doesn't ask about the freeze.
- **France kept its empire.** In January 1966 it held 91 million people, against 46 million in S, where its African colonies left from January 1962 on. Its acceptance term went from 0 to +13.5 between October 1950 and January 1951:
  all 27 colonies counted as highly accepted (everybody at 60 or more), 0.5 each. Nothing in its laws changed in that quarter. The UN's Declaration of Human Rights did take effect, which raises the acceptance of peoples
  sharing no language trait by 10 and of those in the same language group by 5, both times the UN's strength, and is the likely cause. It passed in neither Q nor S by 1957. The bar rose by its most, 1 a month, from 25 in January 1951 to 100
  by December 1956, held for 60 months, and the entry ended on December 2, 1961 with "Quiet Assimilation" (`decolonization_events.205`), which makes every colony a homeland. So one vote decided it, all or nothing, as Britain's law did in M.
- **France's GDP** went from 317 to 580 million between January 1957 and January 1961 (Q: 240 to 309, S: 278 to 353). Car plants grew from 63 to 202 levels and gave about a third of the gain; in S they went from 55 to 62. No new law, market
  partner or land explains it. Two companies owned nearly all of them: Renault 33 levels in 1957 and 101 in 1961, Hyundai 30 and 93 (S: 34 and 41, 21 and 21). Both were prosperous by 1959, but in S by 1961 too, so why T built so
  many more isn't known. Hyundai has been French since January 13, 1946 in both games: nothing keeps a Korean company in Korea. American spending wasn't checked.
- **Soviet farmers** stayed content: the Rural Folk's approval was 3 or more in every line to December 1955 and 20 in January 1966 (S: 0), and the Soviet Union never took Communal Child-Rearing. Bureaucracy was short on November 1, 1955.
- **Canada** had 8.9% of America's GDP in 1955, 9.0% in 1960 and 11.7% in 1965 (really 7.3, 7.8 and 8.1). Its trade centers were staffed at 14 of 30 levels in 1960 and 26 of 37 in 1966. `late_start_canada_trade_centers` BROKEN.
- **Korea and Germany.** The planned economies of North Korea and East Germany were undone a day after they were given (`late_start_soviet_zone_*` BROKEN). Fixed the same day, unplayed. North Korea was free by October 1948, and its GDP fell from 8.3 to 4.0
  million, mostly for want of Moscow's market. East Germany was still a puppet in January 1966, at a liberty desire of 100.
- **Suez:** the British left Egypt on June 11, 1956, the canal was taken on July 26, and Britain landed on October 24 and held it.
- **NATO** wasn't founded, as in S. America founded it in Q.
- `late_start_iran_oil` read BROKEN wrongly. Iran's AI asked for half the profits on March 15, 1951 and never took the wells, which stayed with the British company. The check looked however the
  quarrel began. Fixed the same day, unplayed: it looks only where Iran took the wells (`te_ecw_oil_taken`), so a game where Iran asks for half prints no line.
- **Wars of independence:** two checks of the main mod were BROKEN. North Borneo was won back in September 1960, about two weeks after it rose, with no war seen (`decol_iw_war_started`). North Cameroon had no army two months into its war in 1962, nor a
  Barracks in the save of July 1 (`decol_iw_rebels_armed`), and Britain won it back in September.
- Also BROKEN: `late_start_air_wings`, `late_start_small_places_later`, `enact_law` (East Germany's Parliamentary Republic, May 1949) and `delayed_state_event` (expected). The first two were not looked into.

For the next long game: whether the Soviet Union stays ahead of Britain without the threat of 1950, and whether the Declaration of Human Rights, when it passes, again carries a whole empire to the top of the bar.

Still open after the twenty-fourth:

- Small rich countries fall behind America: GDP a head against the real ratio went from 0.59 to 0.43 in Denmark and from 0.72
  to 0.46 in Finland between 1948 and 1955. Finland's trade centers are 18% staffed and Switzerland's 33%, and fruit, tobacco,
  copper, rubber and coffee cost far too much there.
- Both Chinas stand still from 1948: the Communists' GDP falls by a quarter.
- Algeria chose home rule in the 24th, which comes in 18% of games. Its war ran in the 25th, at a strength of 45 and a patience
  of 84 on January 1, 1956.

From the balance pass, unplayed (the first game after the twenty-fifth):

- **China's builders.** In the twenty-fifth China's income a head was 0.054 of America's in 1955 (about 0.053 really, Maddison, from
  memory), so watch for one too high.
  95 construction sectors instead of 71 for the Nationalists and 28 instead of 21 for the Communists, at the state's cost.
  Construction should start about 20% over its base price there, not 40%. In the twenty-fifth the Nationalists' sectors were
  short of staff, not levels: 21 of 71 staffed in January 1948, 55 of 97 in January 1950. The AI had moved most from iron frames to
  steel frames, which could not pay their workers (`twentyfifth_china_builders.md` in the project's logs). It now goes by profit in
  every country (`docs/economy_method.md`, "How builders choose their method"): expect most of China's levels on iron frames, about a fifth
  on steel, and nearly all staffed. The `TE_LATE_START builders` lines beside each census give levels, staff and methods by country.
  Watch rich countries too: none should fall back from arc welding.
- **America's workers.** 7% more of them in 1954 than before. Expect 5% to 8% as peasants or out of work together from 1951, not 1% to 3%.
  Over 12%, bring `te_late_start_home_and_college` back toward 240 months.
- **Italy's south.** About 7% to 8% without work from Campania and Abruzzo to Sicily in the first months.

## How to run

1. Deploy the main mod from the same branch: the companion needs its `common/scripted_triggers/te_start_date_triggers.txt`.
2. Run `python3 companions/late_start_1946/tools/build_mod.py <mod folder>/late_start_1946` and put that mod after the main
   mod in the playset.
3. Start a new game as an observer and let it run to January 1947.
4. Run `python3 scripts/analysis/log_triage.py`.

## Self-checks

Each prints one `TE_SELF_CHECK OK` or `BROKEN` line to `debug.log`.

| Name | What it reads | If BROKEN |
|---|---|---|
| `late_start_date` | The game starts on January 1, 1946 | Load order, or the defines file |
| `late_start_map` | Hawaii, the bomb, women's suffrage, no Prussia, two Chinas | A `replace_paths` entry in `.metadata/metadata.json` |
| `late_start_people` | US and Indian population | `common/history/pops` |
| `late_start_settled_revolutions` | As the campaign opens, the Soviet Union has State and Revolution without The Dictatorship of the Proletariat having come | `add_journal_entry` failed that early: call `te_late_start_settled_revolutions` from the first monthly pulse. If the event came after all, the variable around the law in `common/history/countries` didn't hold |
| `late_start_no_old_kings` | As the campaign opens, no country has Stamp Out Monarchism (`je_abolish_monarchy`) | `activate_law` in history runs a law's `on_activate` later than the mark around it: give the entry a hidden outcome that ends it before 1946.1.2, as `je_spain_provisional_government` has |
| `late_start_colonial_peoples` | In February 1946 the Mossi of Upper Volta stand about 15 points below what France's laws give them; the line prints that and their acceptance, about 22 | No community exists yet as the campaign opens: the check adds the penalty again, so read a save of March. In a save after a French law that raises acceptance, a delta near -25 says the law's phase-in adds to the penalty; one near -15 or -10 that it replaces it, and the peoples get near 60 sooner than `systems_method.md` says |
| `late_start_no_caudillos` | Two weeks in or later, no country has vanilla's caudillos: the ideology, the bonus or The Age of Caudillos (`je_caudillo`) | Vanilla's armed forces group gives them after the campaign opens: leave it to `te_late_start_caudillos_again` on the monthly pulse, or empty `age_of_caudillos_modifier` with a `REPLACE` |
| `late_start_married` | George VI and Olav carry `is_married`, so they can't have a royal wedding | `on_created` in `common/history/characters` doesn't keep the variable: set it as the campaign opens instead |
| `late_start_free_elections` | Sweden and the United States hold the Tradition of Free Elections, so no government there is asked to rig a vote (The Right Result) | The amendment given in `extra_history.txt` doesn't stay on the voting law: give it as the campaign opens instead |
| `late_start_old_harvests` | As the campaign opens, America has the arable land of Nitrogen Fixation and Modern Chemical Processes, and no country counts as the first to have found either | History's technologies don't fire `on_acquired_technology` before `te_past_start_date`: call `agdiff_known_from_start` for both from `te_late_start_selfcheck_start`, before the land is worked out |
| `late_start_buildings` | American states with engine factories | `common/history/buildings` |
| `late_start_month` | The first month passed | The crash log |
| `late_start_treaties` | On about January 15, every treaty of `common/history/treaties/` stands, by country pair and article | The `TE_LATE_START tie gone` lines name them. A guarantee gone at once was refused for the giver's rank or interest in the region, or dropped by its AI: create it again with `te_late_start_give_guarantee` in the first month, or drop its row |
| `late_start_brussels` | A month after Brussels is signed by all five, Britain and France guarantee Belgium | `te_late_start_give_guarantee` was refused for rank, or the AI already had a pact with Belgium: read `TE_LATE_START commitments` |
| `late_start_bled` | A month after Bled is signed, Greece or Turkey has a defensive pact with Yugoslavia | `create_treaty` refused a pact with a Communist country, or influence ran out. Fall back on the question of `te_pact46.50` alone |
| `late_start_friend_joins` | A country that chose war for a friend (`te_pact46.50`) is in it a month later | `join_war` as in Korea and Palestine; BROKEN also comes if the war ended within the month |
| `late_start_cabinets` | On January 28, the Soviet AI governs with the cabinet of `data/nations/`, put back on January 11 after the engine formed another. The rural folk may govern with it, inside its party | `te_late_start_seat_cabinets`: the list `te_late_start_cabinet` set in history is empty, or the AI changed it again within 17 days |
| `late_start_parties` | On January 28, the trade unions of Britain, the United States and France are in Labour, the Democrats and the Communists | `te_late_start_join_party`: vanilla never uses `add_ig_to_party`. If it does nothing, the groups still sort themselves out at the first election campaign |
| `late_start_one_party` | On January 28, no one-party state has a second party, and the Soviet ruler has one | `te_late_start_only_party`, called on January 11 and again right after this check. `TE_LATE_START only party taken from` lines say which countries it reached. None on January 11 but some on January 28: a group's new party isn't visible in the effect that moved it, so call it a day later. All reached but a second party left: perhaps the engine dissolves parties only at an election; add the groups to the ruler's party by hand |
| `late_start_truces` | On January 28, a few of the five-year truces between the defeated and their enemies stand, three of them a subject's | `common/history/diplomacy/te_late_start_truces.txt`; if only subjects lack theirs, the game refuses them |
| `late_start_german_truces` | In January 1950, both Germanys still have their truce with Poland | Give the truces again in `te_late_start_two_germanies` |
| `late_start_literacy` | The tables' literacy, which the game replaces as a new game starts, was put back (Americans 96%, Ethiopians 3%) | Empty skilled jobs everywhere; set it in the first monthly pulse instead |
| `late_start_power` | The methods that need electricity, which the game turns off as a new game opens, came back ten days in (electric sewing machines in ten American states or more) | Wood, arms and explosives dear, electricity cheap; send `te_late_start.20` again in the first monthly pulse |
| `late_start_towns` | On January 28, town centers in ten French states or more run trams | `te_late_start_run_towns` found no town centers, or can't read their methods, on the first day: call it from `te_late_start.20` instead |
| `late_start_war_damage` | As the campaign opens, the Ruhr, Hiroshima's state and Nagasaki's still have the damage set in history | It is set again on the spot. If `late_start_war_damage_fades` is OK after that, only the message matters |
| `late_start_war_damage_fades` | A month in, the Ruhr has fallen from 42 points of devastation to about 39 | At 0, the game cleared it after the start: call `te_late_start_war_damage` ten days in. Still at 42, no decay: look for battles or a modifier on `state_devastation_decay_mult` |
| `late_start_split_land` | Two days in, British Madras, which it shares with French Pondicherry, has nearly 700 units of land, not 450 | The main mod's `minor_events_timelineextended.1` (PR 3050); see its own check, `arable_shared_region` |
| `late_start_air_wings` | In April 1946 the United States and the Soviet Union have their Air Bases, a wing for each, and at least half of them supplied. Silent with the air war off | The `TE_LATE_START air` lines give bases, wings and supply by country. No bases: `create_building` as the campaign opens; call `te_late_start_air_wings` from `te_late_start.20` instead. Bases without supply: no people or aeroplanes there |
| `late_start_rebellions` | In February 1946 Eastern Galicia, Lithuania and Lesser Poland are in rebellion. Silent with Rebellions off | `create_political_movement` made nothing, or the engine disbanded the movement within a month: create it in the same effect that starts the rebellion |
| `late_start_rebellions_last` | In October 1946 all three are still being fought. In the test game of December 30, 2026 they had ended in July | `TE_REB why=` just before each end: 2 is low activism, so `te_reb_calm` didn't hold; 3 is a movement that is gone |
| `late_start_small_places` | In January 1948 the Bonin Islands have under 5,000 people and Gibraltar under 30,000 | `te_late_start_few_newcomers`: a quota of -1 doesn't stop people moving in, or something adds to it. Lower `state_migration_pull_mult` there as well |
| `late_start_small_places_later` | In January 1955 Gibraltar has under 30,000 people and French Guiana under 45,000 (62,028 and about 95,000 in the long game M) | `te_dg_rf_in` on the state in a save: refugees, so `te_demog_rf_quota` doesn't read the state's quota. None there but `te_dg_net_migration` high: another line raises the quota above -1 |
| `late_start_ages` | A month in, the census has about 65 Soviet men to 100 women aged 20 to 59, and about 99 American (silent with the census off) | The companion's `te_demog_start_ring.txt` did not replace the main mod's: check the load order, and that the deployed main mod has the file on its own |
| `late_start_transfers` | In December 1946, about 300,000 Germans are left in Czechoslovakia, 1.5 million have come to the American zone and 1.2 million to the Soviet zone | Few left but few arrived: `te_demog_rf_move` lost its count. Many left: it moved nobody, or Czechoslovakia chose late. Compare with `resettle_moves_booked` |
| `late_start_money` | A month in, Hungary is in hyperinflation, French prices rise more than 20% a year, British and American rates are under 3 and 2, and Panama uses the dollar | The main mod did not keep `zz_te_late_start_money.txt`, or its monthly update runs after `te_late_start_money_month` |
| `late_start_currency_areas` | Australia, Egypt and British India follow the pound, Canada and Mexico the dollar, Morocco the franc | If only India is tied, the history treaties failed: set `te_mon_debug_anchor` and `te_mon_debug_anchor_on = 1` on each country instead |
| `late_start_india_asked` | India is still Britain's when Britain is asked about the partition, June 1947 | A player or a war may have freed it. If neither did, look for `decol_ai_review freed` in `debug.log` and check `te_awaits_scripted_settlement`. `TE_LATE_START India partitioned` follows if Britain agrees |
| `late_start_independence_EOT`, `_PHI`, `_BUR`, `_CEY` | Each country is still its overlord's when its question comes up: March 1946, July 1946, January 1947, February 1948 | As for India. `TE_LATE_START <TAG> independent` follows when it is freed |
| `late_start_canada_asked` | In November 1949 Canada is still Britain's | A player or a war may have freed it |
| `late_start_canada_sells` | Two months after Britain frees it (about February 1950), Canada sells the United States more oil by treaty than it has left over; the line gives both | The `TE_LATE_START CAN sells America` lines give each order. None: `create_treaty` was refused, or the markets don't touch. Orders but no oil moved: the treaty is over the market's cap and frozen, so lower the 0.9 in `te_ls_canada_sell` |
| `late_start_canada_pact` | At the same time, Canada and Britain have a defensive pact. Silent if Canada asked for none | `create_treaty` in `te_ls_canada_treaty` was refused, or something ended the pact: look for `DIPLOMATIC_PACT` in `debug.log` |
| `late_start_canada_trade_centers` | Two months after independence at least 12 of the 24 levels of Trade Centers have staff; the line gives the number | None: `create_building` was refused in all three states. A few: they hire too slowly, so make them when Canada asks (`te_ls_canada_ask_london`), ten days or more earlier, or raise their pay |
| `late_start_canada_output` | A year after independence, Canada's GDP is at least 0.9 of what it was the day before; the line gives both | With `late_start_canada_sells` OK, see what else lost its buyers and add it to `te_ls_canada_sell_south`. FALLBACK: a Canada independent in name only, a subject type of its own that may be a major power and stays in Britain's market |
| `late_start_nato` | A month after the US founds NATO (April 1949) and after each country accepts, one line each: the US leads it with Defensive Cooperation III, and the country is a member | The line says which step failed: `create_power_bloc`, a principle above tier I at founding, or `join_power_bloc` |
| `late_start_nato_deters` | A month after NATO, with the AI playing both, America and the Soviet Union have the truce that keeps the AI from attacking across the line until 1955 | `create_bidirectional_truce` inside `every_country`, or the Soviet capital isn't in `geographic_region_europe` |
| `late_start_punjab` | Two months after the partition India's part of STATE_PUNJAB is incorporated and has 500,000 people or more, Lahore is Pakistan's, and 800,000 or more crossed (1.03 million meant) | `crossed` near 0: `move_partial_pop` in `te_late_start_cross_the_punjab` was refused or Pakistan's Punjab has few Hindus and Sikhs. `india` low with `crossed` high: Amritsar emptied for want of work |
| `late_start_superpowers_apart` | Silent unless it comes up: the AI's America and Soviet Union backed opposite sides of a civil war, and at least one of them has left it | `leave_plays_supporting` doesn't work from a play that isn't a war yet |
| `late_start_ports` | In January 1948 at most three countries with a market of their own and three ports have less than a quarter of them staffed while ships cost a quarter over base. Idle ports with cheap ships are no fault: every coastal state gets one. BROKEN in the twenty-fifth game, before the price was asked. The `TE_LATE_START ports` lines beside each census give levels, staff, ports short of an input and the prices of steamers and merchant marine; `read_census.py` lists the idle ones | The shipyards stopped too (no steel or engines), or oil is what's missing. Then start ports there on a method that needs no steamers |
| `late_start_builders` | In January 1950 at least two thirds of Nationalist China's construction sectors have staff. Silent if it has under 20 or a player | See the `TE_LATE_START builders` lines. Mostly on steel frames: the AI still doesn't go by profit, or the main mod's `13_construction.txt` won over the companion's. Then give the methods an `ai_value`, or keep steel frames from poor countries. On iron frames and empty: another cause |
| `late_start_israel` | Two months after it is founded Israel still has nine of its twelve barracks; `army_size` on the line counts the battalions with men in them | The AI closed them: see whether `te_ai_army_floor` is set and read by the main mod's `wanted_army_size_script_value`. Twelve gone at once: `create_military_formation` in `te_late_start_partition_palestine` was refused |
| `late_start_titles` | In the middle of January 1946, fifteen countries, Greece, Belgium and Italy among them, have the government type their ruler's title comes from, and Canada's next governor general is grown up | One type's `possible` fails: compare the countries the line names with `common/government_types/00_te_late_start_government_types.txt`. If all do, the file loads after vanilla's. If one fits on January 1 and the country has another, the other was picked in history and still fits too: make them exclude each other |
| `late_start_titles_later` | Two months after Israel is founded it is a parliamentary republic, Italy's Umberto is no longer Lieutenant, and an independent Transjordan has a king | Israel: `enact_law` was refused, so read `TE_SELF_CHECK` lines of `te_enact_law`. Italy or Transjordan: the type they had still fits, or the game didn't notice that it doesn't. Then re-enact the country's own governance law when the date or the independence comes |
| `late_start_crowns` | A month after Hungary or Italy becomes a republic, or a king comes home to Greece: Tildy rules Hungary, Umberto has left Italy, in Greece George II rules as king, no longer regent, with Paul as his heir, or Paul himself after April 1947, and a king of Hungary isn't titled Prime Minister and has Robert as heir if he is Otto. One line a country | The law: read the `TE_SELF_CHECK` lines of `te_enact_law`. The ruler: `te_crown46.30` ran before the game had picked its own, so send it later. Paul: `disinherit_character` left the place filled for more than a day. The title: the game didn't notice that the old type no longer fits, so re-enact the monarchy |
| `late_start_taiwan_in_korea` | Two days after the Nationalists' divisions are let into Korea's war: they are at war with the north | `join_war` was refused, perhaps over a truce. End it a day earlier |
| `late_start_hungary_1956` | A month after the Soviet army puts Hungary down: Kádár rules, Hungary is Communist and in Moscow's bloc | One of the two laws didn't pass, the ruler fell with them, or `join_power_bloc` was refused. Give `te_thaw46.9` more days |
| `late_start_cuba_turns` | A month after Cuba turns to Moscow (summer 1960): Castro rules, Cuba is Communist | One of the two laws didn't pass, or Castro fell with them. Give `te_thaw46.51` more days |
| `late_start_cuba_rockets` | Three days after Moscow calls the rockets home (October 1962): the treaty is gone | `withdraw` is refused while the treaty binds. Shorten `binding_period` in `te_thaw46_rockets_to_cuba` to a month |
| `late_start_german_firms` | In January 1950 West Germany still has Volkswagen, Bayer and the steel trust, each if the British zone had it when it joined | No free company slot, or `add_company` right after `annex` does nothing. See "Volkswagen and Bayer in 1949" below |
| `late_start_west_germany` | In January 1950 West Germany is its own country under the Occupation Statute, guaranteed by America, Britain and France | The three `West Germany guaranteed by` lines before it say whose treaty is missing. A guarantee ends if its giver ranks below West Germany, and may be refused where relations are poor |
| `late_start_austria` | In January 1947 Austria is occupied, in no bloc or alliance, and paid the Soviet Union last month; `pays=` is the sum | An alliance: `country_disallow_aggressive_plays_bool` came too late to stop it. A bloc: 1,000 leverage resistance wasn't enough. Neither: `te_ecw_austria_month` |
| `late_start_faroes` | Only after Denmark lets the Faroe Islands go (`event te_annals46.4` as Denmark, second option): the country FAR exists | `create_country` refused a part of a state: found it with `origin` left out, or keep the islands and only give the modifiers (`te_annals46_found_the_faroes`) |
| `late_start_china_truce` | In March 1946, the truce entry is open for China and the first event went out | `te_china_1946_start`: the entry was refused, or `should_be_involved` did not take |
| `late_start_china_connected` | In March 1946, with the truce holding, no Nationalist state is cut off from its market. The same three districts, handed over in a running game, connected Changchun, Harbin and Qiqihar (test of December 28); starting with them is new | A district went to the wrong side: compare the map with `docs/china_method.md`, "The railway to Harbin" |
| `late_start_china_war` | The war broke out after an attack was ordered. Silent while the truce holds | `te_late_start.32` did not turn the play into a war (`set_war`, which vanilla never uses), and then the engine refused the play or a side gave way. The truce comes back for a year, so the game goes on. The same event opens Korea's war |
| `late_start_china_settled` | Five days after the war is won or a line agreed, the land has changed hands and nobody is fighting | `te_china_1946_do_settle`. With `late_start_china_peace` BROKEN too, `end_play` doesn't stop a war |
| `late_start_rivalry` | In April 1946 the US and the USSR both have the entry "Two Powers", and tension has a level to move toward | `te_ecw_open_rivalry`: the two countries' entries, or `te_ecw_tension_target`, which reads `relations(c:RUS)` in American scope |
| `late_start_greek_war` | Three months into the war in Greece its entry is there and the government's hold has moved from 50 | Hold still 50: `change_global_variable` doesn't take the script value `te_ecw_front_change`. Copy it into a variable first |
| `late_start_aid` | Two months into the Marshall Plan, money has been paid and a member has the entry | Nothing spent: `te_ecw_pay_aid`. No entry: event `te_ecw.16` didn't reach the members |
| `late_start_berlin` | The airlift has begun, the US has its entry and the USSR the blockade's | `te_ecw_add_entry` |
| `late_start_vietnam_war` | Vietnam's play against France becomes a war within three months of France's ultimatum. No line if the talks don't fail, a third to a half of games | See whether the play exists at all; if one side backed down, `Vietnam closed end=3` or `end=4` says so and `te_late_start.32` did nothing. The fallback is a truce and `end=7` |
| `late_start_vietnam_state` | The month after France sets up the State of Vietnam it is France's subject and in the war (`event te_vietnam.12` as France, first option, at war) | French Indochina didn't change its tag or lost its subject pact. Make the option skip `change_tag` and only rename the country |
| `late_start_vietnam_peace` | The war ends within nine months of an armistice, with `months=` the wait | Neither `end_play` nor, from the month after, removed goals and exhausted war support ended the war. The map changes anyway after nine months; end the war with a capitulation instead |
| `late_start_soviet_zone_NKO`, `late_start_soviet_zone_GSV` | In March 1948, and a year and a half after East Germany is founded (January 1951 at the earliest), the country, if still a Soviet subject, has a planned economy and a liberty desire below 75 | `planned=0`: `te_ecw.95` or `te_ls_germany.6` didn't pass the law, or something took it back (Societal Tremors did in the first game). `planned=1`: another term is at work, support for its independence from abroad first; then calm it with a modifier. Look at its GDP too, since the law ends private investment |
| `late_start_north_sells` | Two months after North Korea is founded it has at least three contracts with the Soviet Union, and iron leaves by treaty; the line gives both | The `TE_LATE_START NKO sells RUS` lines give each order. None: `create_treaty` was refused, or the markets don't touch. Contracts but no iron: the treaty is over a market's cap and frozen, so lower the 0.9 in `te_ls_contract` (Canada uses it too) |
| `late_start_north_output` | A year after independence North Korea's GDP is at least 0.8 of what it was under Moscow; the line gives both. It halved in games Q and T | With `late_start_north_sells` OK, see what else lost its buyers. Tools and steel that no longer come: a contract the other way |
| `late_start_plan` | A year and a half after the Soviet AI first orders Construction Sectors it has more of them; the line gives both counts and the number ordered. No line in a game where it never has idle money | The levels wait in the queue or were refused: see whether the government queue grew, then build them with `create_building` and charge the treasury |
| `late_start_reserves_home` | Three months after the first AI country sent its reserves home, at peace, none is called up again and it has conscription centers. No line in a game where no reserves outstay a war by six months | Called up again: the engine wants them for a reason of its own, so look at the formations' flags in a save. No centers: build them with `create_building` |
| `late_start_licenses` | In January 1948 Britain's investment pool holds under 70% of 24 weeks of its income (about 50% is expected, about 90% without the licenses). No line with the banking rule off, or if Britain took Laissez-Faire | The modifier doesn't reach the pool: see whether `banking_weekly_investment_pool_add` ran for Britain, then halve the private purchase instead |
| `late_start_comecon` | In March or April 1949 Comecon has at least three members, one Trade Privileges deal stands, and the Soviet Union has the trade bonus (about 0.9); the line gives all three and the Soviet influence left | `members` low: see `te_ls_comecon_is_founder`. `deals=0`: `te_favored_nation` was refused; use the ordinary `trade_privilege` in `te_ls_comecon_sign`. `TE_LATE_START Comecon member short of influence` names a member to give a free seat (`te_io_sp`). BROKEN also if a player founder joined alone |
| `late_start_arab_league` | In February 1946 the Arab League has at least six of its seven members and Egypt has the bonus (about 0.7) | `members` low: the `member` lines name who is there; see `te_ls_orgs_seat`. Gone: the first draft failed, so look for `Arab League opened` |
| `late_start_red_cross` | In February 1946 the Red Cross has at least 45 members and Switzerland is its host | The same. Many members leaving in the first year: read their laws on war |
| `late_start_ukusa` | In April or May 1946 both members sit in the UKUSA Agreement and the United States has the bonus; the line gives it. No line if either declined, or with Covert Warfare off | `bonus=0`: the agencies aren't measured yet (`te_ta_world_totals_refresh`). Gone: a member lost its ministry |
| `late_start_gatt` | In February or March 1948 GATT has at least 15 members and the United States has the trade bonus (about 0.7) | `members` low: too few could pay 25 influence, so lower `te_io_sp`. `member short of influence` lines name who can't keep its seat |
| `late_start_standards` | In February 1946 the standards union has at least 70 members and Switzerland has its bonus (about 2.7) | `bonus=0`: the standards weren't set before `te_io_activate`. `members` low: subjects were refused (rule 9 must be 3) |
| `late_start_oas` | In June or July 1948 the Organization of American States has at least 12 members and the United States has the bonus (about 1). No line if Washington declined | `members` low: too few could pay 25 influence, GATT's seat included |
| `late_start_council_of_europe` | In June or July 1949 the Council of Europe has at least 6 members and its founder has the bonus (about 0.8). No line if London and Paris both declined | As above. Later, if West Germany or Greece never gets in: the vote of two for each against is too strict, so open rule 1 |
| `late_start_koreas` | In 1949 South Korea is nobody's subject | `te_ecw.47` didn't reach South Korea, or `make_independent` failed |
| `late_start_korea_war` | The north's play became a war | BROKEN: the engine refused `dp_te_ecw_korean_war`. See `te_ecw_korea_open_play`, and China's `late_start_china_war`, which works the same way |
| `late_start_korea_peace` | The day after an armistice or a victory the two are at peace | `end_play` didn't stop the war: use Vietnam's way, dropping both goals and the war support |
| `late_start_iran_oil` | A month or two after Iran takes its oil, the wells of Khuzestan are the state's. No line where Iran asks for half or leaves the concession alone | `te_ecw_rebuild_rig`: the `country` block of `add_ownership`, or a field over 12 levels. The quarrel runs all the same |
| `late_start_stalins_heir` | A month after Stalin's death the man chosen in `te_ecw.79` rules | `te_ecw_seat_heir`: seat him a day after making him |
| `late_start_japan_peace` | Prints OK with the terms when Japan's treaty takes effect. No BROKEN line: `Japan: the occupation is closed, result 4` means that something else freed it first | Find what freed Japan; look for a war or a revolt |
| `late_start_kashmir_line` | After a line is drawn Pakistan holds a part of Kashmir | `set_owner_of_provinces` in `te_asia46_kashmir_draw_line` |
| `late_start_kashmir_war` | An ordered attack over Kashmir became a war. Silent in most games | As for `late_start_korea_war` |
| `late_start_malaya_independent` | `create_country` made `MLY` | `te_asia46_new_malaya` |
| `late_start_un_seats` | In June 1946 America, Britain, France, the Soviet Union and China hold the five permanent seats. In the owner's game of December 30, 2026 Britain's AI had founded the UN in January and France and China had none | `te_late_start_united_nations`; `founder=` names the headquarters' host, which should be `USA` |
| `late_start_amer46_mccarthy`, `late_start_amer46_mccarthy_gone` | The month after his speech in Wheeling (February 1950 or later) McCarthy is an agitator who can't lead an interest group; one to two months after he leaves he is nowhere. No line if fear stayed under 30 or the president answered him | `companions/late_start_1946/docs/americas_home_method.md`, "Self-checks and log lines" |

`TE_LATE_START ruler put back <TAG>` is the start correcting the game. `ruler lost <TAG>` or `law lost <TAG> <law>`, a month
in, means the table's ruler or law did not hold: look for a death or a reform first.

`TE_LATE_START census` lines give each country's GDP, people, living standards, idle workers and peasants, and the
`prices`, `levels` and `staffed` lines the markets of eight big economies and seven small ones: each half year until 1948, then
each January. `tools/read_census.py <every debug.log>` sets them beside the real incomes. Until the twenty-second game `idle`
was the engine's rate times 4, up to a fifth too high; it now divides by the main mod's count of each state's workers.

## Look for

- **America on the methods it really used** (from January 1, 2027, unplayed). America starts on about twenty methods of the newest era
  (`AHEAD` in `tools/build_economy.py`) with 8% fewer buildings. Its GDP in April 1946 should be near the 826 million of game S, and its growth from there to
  January 1951 clearly under that game's 84% (about 20% in fact). Compare its GDP per person with Canada's, Britain's and West Germany's too. Look
  for trouble in the first weeks: idle workers (the calculator has none), peasants (19% planned), oil, power or engines dear, and
  factories losing their staff.
- **Oil on its real fields** (from January 1, 2027, unplayed). America, Canada and Britain start with rigs only in the states of
  `data/oil_fields.csv`. In a save from January 1951, Canada should pump 1 to 3% of the world's oil (15.4% in game T), none of it in
  Ontario unless the game found oil there since. Canada's GDP per person, 1.65 to 2.19 times its real place among the countries in games S and T, should
  come down. Is oil in America or Britain's market dearer in 1947 than in those games?
- **Electricity by state** (from January 1, 2027, unplayed). In a save from early 1946, Britain's railways should be a mix of diesel and
  electric trains as planned (`te_late_start_power_on`), not nearly all electric. Brazil, 1.2 to 1.5 times too rich in every game, should come down.
- **Volkswagen and Bayer in 1949** (game U, January 1, 2027: Volkswagen came back and stood in 1955, Bayer and the steel trust didn't,
  because West Germany had six companies of seven; fixed the same day, unplayed). The line `founded again in West Germany` should come for
  all three as the zones join, and all three should stand a year later with at least five levels. No line `West Germany has more companies
  than its limit` should come in an AI game: one means that too few ordinary companies closed. No save before 1966 should have IG Farben.
  If `late_start_german_firms` is BROKEN: a full company limit no longer keeps a firm out, so a `founded again` line for the missing one
  means that it closed since, and none that `add_company` failed.
- **Party rule in the Communist states** (from December 28, unplayed). `TE_LATE_START single-party rule ended in` and
  `Cooperative Ownership in` date the change in the Soviet Union, Yugoslavia, Communist China, Mongolia and Albania. In an AI game
  neither should come for the Soviet Union before 1956 in most games. `party appoints` lines name the new leaders: none at all by 1950
  means that `on_new_interest_group_leader` doesn't fire. A Soviet `Cooperative Ownership` line under a Vanguardist means that the
  injected `ai_will_do` isn't read. So does a `free speech in` line under one, or a `single-party rule ended in` line that comes
  with a voting law (both from December 30). Do the Soviet interest groups, happier with their laws now, still leave some unrest?
- **Odd laws in Communist states** (from December 31, unplayed). No `TE_LATE_START State Eugenics or Traditional Vassalage in Communist`
  line should come in an AI game, unless the country held the law before it turned Communist. One for the Soviet Union means that an
  `INJECT` of `ai_will_do` doesn't reach a law of the main mod's.
- **The Soviet farmers** (from December 31, unplayed). `TE_LATE_START Soviet farmers` comes monthly to 1956. `planning` should be 1 from the
  first line, and `approval` should stay at 3 or more, which keeps the farm bonus; without the law it was -4 in April 1946 and -10 in April
  1949. `enacting` names what the AI took up instead (`te_aip_law_enacting`), `made` should stay above `used`, and
  no `Communal Child-Rearing in` line should come before Stalin's death.
- **Ways to the sea** (from December 31, unplayed). Each January `TE_LATE_START ways to the sea` counts the ten transit treaties and
  Switzerland's ships, 11 in all, and 10 once the western zones are one country and the American one no longer needs Britain's ports, after a `tie gone` line for each that is missing. `FRA SWI` should stand past October 1959 and `ITA AUS` and
  `POL CZH` past December 1965, and Swiss GDP shouldn't drop. A war or a revolution may still end one: does the AI sign it again?
- **Companies at home** (from January 1, 2027, unplayed). In a save from a long game,
  `scripts/analysis/pa_save_scan.py SAVE --csv OUT` lists every company and its owner. Before 1967 only a Korea may have Hyundai, and
  before 1982 only India JSW Steel: France had the first from January 1946 in two games, and the Soviet Union or America the second.
  A stranger with either means that the test in `attainable` doesn't hold the AI back. The same goes for Samsung and Ferrari, which
  Britain had in 1965, before 1966. What did France found in Hyundai's place?
- **The seven more that start** (from January 1, 2027, unplayed): Toyota, Ajinomoto, Pfizer, Dassault, Jardine Matheson, IKEA and the
  steel trust. Do they still stand in 1950? America and Japan are at a limit that counts their trust-busting law: does either repeal
  it and then sit over the limit, where all its companies lose their bonuses?
- **Yugoslavia's merge** (from December 28, unplayed). It is worked out at about 38 to 44 years, with "Memories of the War" on
  Yugoslavia from the start. After a Yugoslav civil war, does the winner still have the modifier, at about the strength the
  loser's had reached?
- **The occupation of Austria** (from December 27, unplayed). `TE_LATE_START Austria:` lines say when Moscow stays or the
  occupation ends without a treaty. Does Austria's income still keep pace with the real one, does the AI leave within a few years of
  Stalin's death, and do the four treaties of military access go when the occupation does?
- **The truces after the war** (from December 27, unplayed). In January 1950 East and West Germany should still have theirs. A
  truce also ends covert work between the two, so the Soviet Union can't work against Italy or Finland, nor the United States
  against Hungary, Romania or Bulgaria, before September 1950: does the spying of those years look too thin?
- **The Soviet Union's Total War** (from December 27, unplayed). It should open 1946 with no infamy from the law. At peace the
  AI prefers every other law of the group: `TE_LATE_START the Soviet Union no longer has Total War` dates the change. Its plays
  escalate 25% faster. The guards of `te_late_start_conquest.txt` drop plans before a play starts, so they should hold: does
  the Soviet AI attack Denmark, Sweden, Finland, Turkey or Iran before 1956 more often than in games G to K?
- **Inheritance and navy laws by their names** (from December 31, unplayed). `te_late_start_log_laws` should list no dropped law: 36
  countries open with Littoral Defense ahead of its technology. When Japan takes its constitution, does Forced Heirship replace
  Primogeniture & Entail? Do Italy, Spain, Sweden and Turkey still keep a fleet by 1950, now that they build big ships slowly?
- **Light tanks** (from December 27, unplayed). Every Soviet army opens with 5% of them or more. Once a month has passed, do its
  generals have all six combined arms traits? If the AI recruits other battalions the share falls below 5% again.
- **Growth in the first year.** In the seventh game American GDP rose from 688M in February 1946 to 939M in July 1947.
  Peasants rise in every big country's first year as its subsistence farms fill.
- **Incomes against the US.** On average over the ninth, eleventh, twelfth and thirteenth games, by July 1947: Britain 1.14,
  the USSR 1.16, France 0.99, Italy 1.00, Japan 1.34, India 1.02, China 1.16 (1.0 is right). Low: Switzerland 0.44, Denmark
  0.49, Ireland 0.62, Finland 0.64, Sweden 0.81. The buildings have been sized by these figures (`data/measured.csv`) since.
- **Countries without a coast.** They import the ships their trade centers need. In the twelfth game Austria, Hungary,
  Czechoslovakia, Bolivia and Paraguay did; in the eleventh, with a tenth of the need, one shipment was more than they
  used, so they bought none and lost three quarters of their trade. Don't cut the need again.
  In the twenty-fourth Switzerland still bought too few: 16 of the 57 its center used, at 1.7 to 1.85 times the base price
  from 1948 on, so freight took nearly all a level earned and 6 of 15 levels had staff. A French goods transfer of 60 a week
  (`te_late_start_treaty_swiss_fleet`) makes up the rest since. The census should show Swiss merchant marine below 1.3 times
  the base price; if it stays above 1.6, the treaty is frozen or gone.
- **Incomes in the long games.** The mean distance from the real income against the US was .25 in February 1946, .31 in July
  1947, .35 in January 1950 and .42 in February 1952 (the sixteenth game). The world may diverge; the first two years shouldn't.
- **Trade centers that empty.** Between 5 and 16 of them a game lose nearly their whole staff within a week or so, London's in
  the fourteenth and Switzerland's in every one. In the fourteenth's saves only 3 of 17 emptyings came with a change of method
  and 1 with a lack of cash. Where a center emptied, employers in the state paying a tenth more had hired far more people
  than elsewhere, and a building over half staffed doesn't raise its pay to compete. The fifteenth's saves say more: the city's
  shops and offices (`building_urban_center`) paid more in 11 of 14 emptyings and pleased clerks better in 12, by 60 to 320
  points, and the center's jobs stood open afterwards. There `te_late_start_trade_clerks` was worth 50 points: 11 centers emptied,
  as often as before (1.1% of the well-staffed months against 1.2%), though on average they were 90% staffed against 83%. It is
  worth about 200 since. In the sixteenth none emptied to August 1947, against 6 to 17 a game before, and 4 in six years.
  In the twenty-fourth Finland's went slowly, from 14 staffed levels in 1948 to 10 in 1951 and 3 in 1953: it paid a clerk 0.66 a
  year against the town's 4.03. Its paper exports went with it, and the biggest paper mill fell back to its simplest method.
  The bonus is worth about 500 since, and lasts 20 years. Finland's 17 levels should be over half staffed in 1951 and 1955.
  In the twenty-fifth they were: Finland kept 12 of 19 in 1955 and Switzerland, with its French ships, 14 of 15. Denmark fell from 22 of 26
  to 14, and America from 206 of 229 in 1948 to 252 of 304. Neither had a peasant or an idle worker left, so that is a shortage of
  workers, not of pay. China's 160 and India's 87 are half empty because more were built than there is trade.
- **The Eastern bloc.** In the eleventh to thirteenth games the USSR expelled Poland by May 1946 and Mongolia in April, with
  the bloc's cohesion about 40. `te_late_start_red_army` added 25 at first, and in the fourteenth cohesion stayed
  between 54 and 69 and both stayed. Albania was expelled all the same on April 7 and Romania left on April 22: they began
  with the lowest relations with Moscow, 40 and 20, and begin at 55 and 50 since. In the fifteenth Yugoslavia, Romania and
  Poland were expelled between April 7 and May 2 at a cohesion of 68, all three on friendly terms with Moscow, so neither
  relations nor cohesion is the reason. By the game's own scores none should have come near the 100 that expels a member. The
  companion asks for 250 (`POWER_BLOC_KICK_MEMBER_SCORE_THRESHOLD`), in force since the seventeenth. In the eighteenth nobody was
  expelled at a healthy cohesion, but it fell from 68 to 33 in 1946, a point a week, and to 14 by March 1948. Yugoslavia went in
  December 1947 at 37, Mongolia in March 1948 at 14. In the nineteenth it fell the same way with the right Soviet cabinet and no
  war, to 8 in June 1947. Cohesion heads for 30 plus 0.7 of the leader's legitimacy, and the 75 points that single-party
  rule brings run out on April 1, 1946. So the USSR has 25 more for as long as Stalin rules, and `te_late_start_red_army` is 45.
  Expect about 60; the twenty-second had 41 to 62 from 1947 to 1949. All the members of January 1946 should still belong in March 1948, when the quarrel with Tito may begin.
- **Conquests before 1956.** In the eighteenth game the USSR annexed Persia (war from August 1947), Brazil annexed Uruguay,
  Italy fought Yugoslavia, and Hungary and Poland fought Czechoslovakia. The AI had 66 plans of conquest by February 1946;
  now it drops them monthly (`TE_LATE_START conquests dropped=` says how many, and `plan dropped against=` and `by=` whose). In the
  twenty-fifth the Soviet Union attacked Sweden in April 1952 to make it a protectorate: plans to dominate weren't dropped. They are
  now, but for subjects and members of the same bloc. If such wars still come, the plan isn't
  what decides, and guarantees or truces are the next thing to try. Between the countries of `te_late_start_may_fight` they
  should come as before. The nineteenth, with the rule ending in 1951, had no such war, but 22 plans were back by 1954
  (Mexico against the United States among them), so it runs to 1956.
- **Colonies freed early.** France had lost colonies by July or August 1947 in the tenth game (Mali, Algeria and two more),
  the twelfth (seven states in central Africa) and the thirteenth (Togo and Volta), and none by July 1947 in the ninth or eleventh.
  In the last two, and in the ninth in July 1947, its AI had chosen to free all of them (`ce_planned_decolonization`), and so had the Netherlands in 1946.
  The AI may not choose that before 1956 now (`te_ai_may_free_whole_empire`); it may still free colonies one at a time.
  In the fifteenth France, the Netherlands, Belgium and Portugal kept every state, but the US let Puerto Rico go in October
  1946 (`decolonization_events.13`; also in the thirteenth) and Hawaii in July 1947 (`.9`). Its AI is a fifth as likely to
  answer `.9` that way before 1956 now, and half as likely for `.13`. In the nineteenth the American empire's collapse in 1951
  freed Puerto Rico and the Ryukyus, and the French one's Volta, Algeria and Mali; Belgium's AI pressed the button for the
  Congo. From the twenty-first, `te_late_start_territories` holds the American bar and the button waits for 1956. Expect the
  American bar at 45 or more in 1951, no rising in Hawaii, and Algeria French.
- **Loading time.** `te_demog_start_ring` is 18,500 lines long and runs once for every state at the start. Compare the
  time from the lobby to the map with an earlier test game's.
- **Ages after a partition.** India, Pakistan (1947) and West Germany (1949) keep their ages: West Germany's pyramid still
  has a notch at the men of the war.
- **The workforce.** From the twenty-first game people open with 30 workers to 100, not 25, and a fifth more buildings to
  match. American peasants held at 18% to 19% in the twenty-first to January 1948. Britain's (with its colonies) and France's still
  grew from 48% to 54%.
- **Soviet towns.** In the nineteenth game services cost £0.03 in Moscow, Kiev and Kharkov against a base of 30, town
  laborers spent twice what they earned until their wealth had fallen from 13 to 6, and the town centers went from 79% full to 48%
  during 1946. From the twenty-first there are half as many (707 levels), 72% full in January 1947 and 64% a year
  later, with services in Moscow at £7 to £10. As many levels as before means that `te_late_start_few_shops`, set in history,
  came after the game had sized the towns.
- **The workforce from 1947.** The census takes it over from the laws' figure. `docs/ages_method.md` has where each country
  is headed.
- **India's independence.** India's and Britain's GDP may dip in the summer of 1947 but not halve. In the sixth game
  India fell from 451M to 235M with Pakistan counted, and Britain by a fifth: each had been left without industries that
  the other had. `tools/estimate_economy.py --apart GBR HND` shows it without the game.
- **The independence dates** (`docs/independence_method.md`). Transjordan and the Philippines are free by August 1946, each
  with trade centers and at least half its old GDP, and Transjordan has its treaty with Britain. By February 1948, if the AI
  took history's answers, Burma is a republic with a Burmese at its head and Ceylon a dominion. No Burmese colony may be left
  waiting past 1950.
- **Idle workers.** In July 1947 of the ninth game, 12% in China, 18% in Indonesia and 13% in the British zone. Factories
  now go where people are left over, and `te_late_start_add_farmland` gives land for the rest. The `TE_LATE_START idle` lines
  say where any are left, and whether they have free farmland.
- **Gold mines.** The Rand's are made by using up vanilla's gold fields (`force_resource_depletion`), which no game has tried.
  South Africa should have 36 levels of gold mine, in Transvaal, the Free State and the Northern Cape.
- **Fleets.** Run `tools/read_fleets.py` on a save of 1946 and one of 1947. Each country's `#1` designs should have the
  modules of `data/ship_designs.csv`. If they are all medium, the engine doesn't take `default_modifications` from an
  INJECT, and the types need a REPLACE. 174 ships should carry a name from the table. Britain and the USSR should keep
  their battleships and destroyers through 1947: in the sixth game the AI had scrapped nearly all of them by April 1947.
- **Laws after a month.** A country's laws still match `data/nations/`. The main mod's consistency sweep runs monthly and
  may replace a pair it doesn't allow.
- **Unemployment and prices in the first year.** Goods at the price cap in the US, Soviet, Chinese or Indian market mean
  the building model missed a demand.
- **Vanilla's old events.** None of the technology firsts (`technology_events`, elevators, dynamite) in the first two years:
  the companion adds a false trigger to eight of vanilla's pools. None of the replaced events either (`marx_events.1`,
  `technology_events.40`); the logs should have a `Duplicated event ID` line for each of the 20, with
  `00_te_late_start_retired_events.txt` as the **new** location. The other way round, vanilla's copy won, as all 20 did
  in games three to eight, and Hungary got a king.
- **Companies.** Volkswagen, Pirelli, Pemex and the China Textile Industries Corporation exist, and none closes in the
  first year.
- **Leaders.** Stalin, Tildy and Ho still rule after a month: no `ruler lost` line for `RUS`, `HUN` or `VNM`.
- **Canals.** Suez, Panama and Kiel are open to ships from the first day.
- **Java.** No `demog_runaway` line for it: `te_late_start_add_farmland` gave it land.
- **Armies.** `TE_LATE_START barracks OK` for the ten largest garrisons. In the first test they came out double (Henan 128
  for 64 battalions), because battalions bring their own barracks. `under` means they don't, and `build_people.py` should
  write them out again.
- **Armies.** Barracks full, on the best training method each country knows, and no army disbanded in the first month.
- **Journal.** Any entry about the 19th century that still shows. Retire it in `te_late_start_retired_entries.txt`.
- **Flags.** Spain red, yellow and red; China red with the white sun in a blue corner; the four German zones in blue, white and
  red stripes. If Spain and China are still wrong but the German zones are right, the engine takes no `INJECT:` in
  `common/flag_definitions/`, and vanilla's file has to be replaced whole (unread, 2026-12-28).
- **The United Nations.** Founded in the first months with about 50 members and five permanent ones.
- **A refusal asked again.** Refuse a South Korean state (`te_ecw.45`) or stay in Palestine (`te_late_start.5`): the same
  question should come once more, two years later, with its second text, and never a third time.
- **Storylines that other storylines cut off** (January 1, 2027, counted over the logged long games; unplayed). North Korea stayed
  Moscow's puppet in S, U and H, so no Korean War could come: Moscow is now asked again (`te_ecw.49`) in late summer 1950. NATO is
  asked about again in 1951 after a refusal. France was driven out of Vietnam in 20 to 29 months in six games with a still front,
  and Israel lost four wars of five the same way: `TE_LATE_START Vietnam: Paris holds on` lines should run to month 48 or 72, and
  then come a conference or a collapse. The `Palestine month=` lines should now end in an armistice or an Israeli win about as
  often as a defeat. If France or Israel never loses, lower the 15 in `te_vietnam_paris_holds` or the 20 in `te_meaf46_israel_holds`.
- **A pact for West Germany.** Without NATO, `event te_ecw.84` and the pact: West Germany should have a defensive pact with
  the United States the day after it is independent.
- **The settlements.** India, Palestine and Germany split along the right states (`event te_late_start.4`, `.5`, `.6`).
- **Money.** `TE_LATE_START money` lines come with each census, and `build_money.py game <every debug.log>` lists them.
  Hungary has a new currency and about 5% inflation from August 1946. The bank cycle stays near 50 until 1948. Pegs with
  high inflation, such as Mexico, Ecuador and Morocco, may break early.
- **The American zone's market.** It held through 1946 in the test game of December 30, with access of 1.00 in the five southern states. Bremen, cut
  off, fell from a standard of living of 13.0 to 9.9. Still to see: `late_start_american_zone_market_second_year` (March 1947) should be OK, since
  America's AI is free to take the market back from January 1947. In May 1949
  West Germany should trade through Hamburg. If its centers stand half empty, lower the 14 in `te_ls_statute_begins`.
- **The loan.** Offered in the eighteenth game, where Congress refused it (2 in 22). As the US, `event te_late_start.26`, then as Britain `te_late_start.27`: Britain's debt falls by about 9% of
  its GDP and America's gold by the same sum. `event te_late_start.30` as the Netherlands ties its rate to America's.
- **Newfoundland.** As Canada, `event te_late_start.19`: the first option takes it in as an incorporated state. The second,
  and self-government in `event te_late_start.18`, make it a dominion with universal suffrage.
- **The transfers of Germans.** By 1948, are Lower Silesia's and Pomerania's farms and factories staffed again, or do they
  stand empty? If empty, raise `te_late_start_empty_farms`, or move Poles there by script.
- **China.** Expect a civil war in about four games of five, mostly by the end of 1948 (`tools/estimate_china.py`); the first
  version never broke in the sixteenth game. In the eighteenth attacks were ordered in 1947 and 1948 and the Communists gave way
  both times within days, so the war begins the day after now. The one of June 1949 ended in a year: both sides fought revolts
  as well, their war support fell by two thirds, and the AI made peace. `TE_LATE_START China ending=N` says how it ended (the numbers are
  in `te_late_start_china.txt`). When it comes to war: does it last one to four years, who wins, and does the United States join it? The strengths in
  `common/static_modifiers/te_late_start_china.txt` are guesses. If the Nationalists still win every game, raise Armed
  Villages. From the twenty-second the Communists' war support should stay near 100 while they hold most of their land; if it
  still falls, `te_china_1946_villages_hold` is not reached. After a Communist victory the Nationalists should hold Formosa, with their capital there. As the Communists,
  `event te_china_1946.10`, second option, should carry the player over to China. As China during the war,
  `event te_china_1946.25`, second option, should stop the war and leave each side what it occupies.
  In the nineteenth and twentieth the Nationalists, with three times the army, won in April 1949 and September 1947, after 11 and 14
  months. The Communists' Armed Villages and the Nationalists' overstretch are both much stronger from the twenty-first. Expect a war of two
  years or more that either side may win.
- **Canada** (a game to January 1951). `TE_LATE_START CAN independent` should come in December 1949. Is it in NATO a month later (`late_start_nato
  country=CAN`), if Britain is? Does its influence stay above zero with the contracts (15 back for each)? Do America's oil price and Britain's hold?
- **NATO.** As the US, `event te_late_start.10`: the Pan-American Union goes, NATO stands two days later with two mandates
  to spend, and the AI doesn't leave it within a few years. As Britain, `event te_late_start.12` (NATO must exist): joining
  brings Canada in, and declining keeps the Commonwealth bloc.
- **The early Cold War** (a game to 1952). `TE_LATE_START Greek war`, `American aid begins` and `Berlin` lines give the course.
  Expect the war in Greece won in 1949, aid in ten countries or more from April 1948, the blockade from June or July 1948
  to about May 1949, and NATO in between. If the AI's airlift runs dry, raise the weights of `te_ecw_more_aircraft_button`.
- **Who gets the aid.** Money moves between treasuries every month without a message. The American treasury should fall by
  about 1.5% of its GDP a year, and the zones should be paid too. Nobody should be paid after February 1952.
- **The bars.** Each entry's bar should follow its variable from month to month (`te_ecw_show_bar`).
- **A country gone in the middle.** Greece a subject, one Germany during the blockade, or war between the two powers should
  each end the entry it concerns, with no more event of that chain.
- **Korea** (a game to 1952). `TE_LATE_START Korea closed` gives the result. Did the United States and China join on the right
  sides, and does the winner become Korea with both halves?
- **After 1952** (a game to 1956). `TE_LATE_START` lines date the Soviet bomb, Stalin's end, the coal and steel pool, Iran's
  settlement and West Germany's independence. Is West Germany in NATO a few days after `West Germany sovereign`? A bomb
  before 1948 or after 1953 means that the Soviet program's funding is off.
- **The armed convoy** (`te_ecw.26`, as the US, pushing on): does the diplomatic play open under the truce of 1946?
- **Vietnam.** `TE_LATE_START Vietnam closed end=` says how it went: 1 free state, 2 independence, 3 French terms, 4 Vietnam won,
  5 divided, 6 overtaken by events, 7 no settlement. After `end=5`, South Vietnam holds Hue and the whole Mekong, and nobody's
  land is left behind in the wrong zone. After `end=1` or `end=2`, Cambodia is still France's.
- **Japan** (a game to June 1952). Is it independent between April and June 1952, with a pact with America and still trading?
  Watch its GDP over the year after it leaves the American market. If it falls by more than a tenth, raise the trade centers in
  `te_asia46_free_japan`, or take out its `te_nct_skip` line and let the main mod's rule add to them. No `TE_NEW_TRADE:` line may name
  Japan in 1952.
  If America's subject was called into the war in Korea, does peace with it in 1952 leave it out of that war or in it?
- **Cabinets that events change.** An event moves one interest group (`te_amer46_joins`, `te_amer46_leaves`), but a party governs
  whole. After a French government falls (`TE_LATE_START France, a new government`), is the cabinet the one that the answer
  named, or did the group's party come and go with it?
- **One legal party** (from December 31). `TE_LATE_START only party taken from` should come for eight countries on January 11, all but
  Turkey, left out on purpose, and Iranian Azerbaijan, whose ruler is in no party. In the first game with it that held (Turkey was in then), and by January 28 the Soviet rural folk had joined
  the Communist Party and its government. Legitimacy on April 1, 1946 was 178, against 176 in the game before. The rural folk's approval was
  -4, against 3, and their farm bonus was off: the AI had begun the Ministry of Urban Planning on February 23, which they strongly
  oppose and the trade unions (16, against 5) strongly want. The game before began the same law between April and July. Whether
  the new government brings it forward takes more than one pair of games to tell. In July 1949
  the petty bourgeoisie governed alone, so the AI's ruling party is now held in office (unplayed). `TE_LATE_START ruling party put back`
  should be rare: a line each month for one country means that the effect does nothing under the lock. Still open: the bloc's cohesion later on. Do
  Turkey's Democrats stand beside the Republicans? In a campaign begun before January 2, 2027,
  `only party taken from` lines come on the first of the next month instead, for each one-party state with a second party.
- **Kashmir** (a game to January 1949). `TE_LATE_START Kashmir, India's hold` lines give the course: expect it to stay between 35
  and 75 and to end as `result=3` about the turn of 1949. On the map Pakistan then has the north and west of the state, and India the
  Valley, Jammu and Ladakh. As India, `event te_asia46.21`, third option, tries the open war.
- **Malaya** (a game to 1954 shows half of it). `TE_LATE_START Malaya` lines: expect the hold between 25 and 45 in 1950 to 1952 and rising after. If it
  is near 5 or above 80 by 1953, change `te_asia46_malaya_change`. As Britain, `event te_asia46.56`, second option, founds the country at once: does it
  have the Tunku, a flag and an army?
- **The merger of the zones, told** (May 1949). As the British or the French Zone: do you go on as West Germany, with the event The Zones Become West Germany, instead of
  losing the game (`te_ls_told.txt`)? As the United States, `event te_late_start.6` in the console brings the question at once.
- **A country joined to another one, told** (March 1946 to 1956). As Azerbaijan (AZB), with `event te_late_start.2` given to Iran and its first option: do you go on as Iran, with the
  event Iran's Army in Tabriz? The same helper moves the players of Trieste, Newfoundland, the Dutch East Indies, French Indochina and the losing side in China.
- **Standing** (a game to 1961, and the census lines' `prestige=`). The Soviet Union should be ahead of Britain from about 1950. `the Soviet Union has the bomb`
  should be dated 1949 or 1950: if it is later, look for a nuclear crisis over the program. `Britain has lost` lines name each colony with
  the points so far: India once, about June 1947, and none for a colony that is still Britain's or for one that Britain never held.
- **The Soviet plan** (a game to 1956, `TE_LATE_START plan:` lines and the saves). Do Construction Sectors pass 102, and do tools, automobiles and mines grow? Is the Soviet treasury
  well under the £185M of game T in April 1957? If `idle_points` stays high with `ordered` rising, the queue isn't paid for; if Soviet tools or steel sell under three quarters of
  their base price, order less (`te_ls_plan_order_best`). Communist China and Yugoslavia use it too.
- **Reserves** (`TE_LATE_START reserves:` lines). Does anybody attack a country in the month it has none? Reserves out for years with no such line mean an army is still marked as mobilized,
  which holds the rule back (`te_ai_conscript_refresh_may`).
- **Suez** (July 1956 to November 1956, `TE_LATE_START Suez:` lines). Do Egypt, France, Israel and Britain decide in that order, and do Britain and France
  carry `te_late_start_after_suez` a year later, at 19 and 9? As Britain, `event te_meaf46.46` needs `set_global_variable = { name = te_meaf46_suez value = 1 }` first.
  Since January 1, 2027 each of Egypt's answers logs a line, also where Britain left in 1946 (`te_meaf46_left_in_1946`): the canal should still be
  taken about 8 times in 10 then, and Britain land about every other time.
- **Little-known laws** (`TE_ANNALS` lines, a player's country only). As Denmark, `event te_annals46.6` needs `set_global_variable = { name = te_annals46_greenland value = 1 }` first. Lease: does
  the treaty of 20 years stand, and is the Greenland money paid by both sides? Sell: does Greenland change hands with no war or claim left? If you let the Faroe Islands go, do they keep a market and food?
- **Little-known laws, the cap and the long waits.** As Denmark from the start, no third one by 1956 (`te_annals_count` stays at 2). As Britain, clearing all of it in January 1947: does
  Thirty-Six Million Pounds come about the end of 1950? In any other start, does the harvest (`te_annals.5` or `.6`) come two years after the full plan, and not at all if the colony was lost?
- **Answers that used to do nothing** (the review of January 1, 2027). As Britain with Iran's wells taken, offer half (`te_ecw.73`, third option): does Britain get Half of Iran's
  Oil once Iran accepts? As Hungary, `event te_crown46.1`, first option: does Tildy stay in office from day to day, with no other president in between? As Italy in May 1950 or
  Japan in September 1955, with GATT standing: does the invitation come?
- **Little-known laws, the second batch.** `event te_annals.11` in an 1836 game as Britain: does it name a small coastal country, and not an inland or a great one? As the United States,
  `event te_annals46.19`: do only the Indian peoples gain radicals? As Switzerland, `event te_annals46.25`, second option, a few times: does a win make women's suffrage law?
- **Asked before the decision** (from January 1, 2027, unplayed; `TE_LATE_START` lines `India answers`, `about its zone:`). In an AI game: does India answer about May 10, 1947 and London decide in June, and do France
  and Britain answer about April 5, 1949 and America decide in May? If London or Washington is never asked, `te_ls_india_answering` or `te_ls_zone_answering` was not cleared.
- **Indonesia, asked before the Dutch** (from January 1, 2027, unplayed; lines `Indonesia answers`). In an AI game: does Indonesia answer about October 14, 1946 and August 23, 1949, and do the Dutch decide in
  November both times? As the Netherlands, refuse in 1949: does Indonesia get The Dutch Stay, and does the question come back after six months or two years, with Indonesia asked first? Does the Dutch East Indies
  stay a colony in between, or does the AI's yearly review free it?
- **A zone kept out.** As France, `event te_ls_terms.1` in April 1949, third option: West Germany should be founded without the French zone, with no offer of one Germany. Two years later
  (`event te_ls_terms.3`, first option) the zone should join that day, and as the French Zone you should go on as West Germany.
- **Hungary, 1956** (`TE_LATE_START Hungary:` lines, November 1956). Does the rising come, and does the AI's Moscow answer it? As the Soviet Union, `event te_thaw46.4` needs
  `set_global_variable = { name = te_thaw46_hungary value = 3 }` first. If tanks: do about 150,000 Hungarians turn up in Austria, and is a king of Hungary gone?
- **Berlin, 1961** (`TE_LATE_START Berlin: the wall`, August 1961). Does East Germany then lose no more people by migration, and does the modifier go when it leaves Moscow's camp?
- **Cuba, 1958 to 1962** (`TE_LATE_START Cuba:` lines). After `rockets sent` (June 1962), does `te_thaw46.48` come to the United States in October? If not, `create_treaty` was refused. Do the rockets
  raise false alarms while America and the Soviet Union are at peace? Does `event te_thaw46.48`, third option, open a crisis that asks for the rockets to go (Cuba has to count as next to the United States)?
- **Hong Kong** (`TE_LATE_START Hong Kong:` lines, from January 1, 2027, unplayed). As Britain, `event te_ls_hongkong.1` needs a Communist China at the river: in an AI game where the Communists win, does it come
  about forty days later? Fourth option: self-check `late_start_hong_kong_dominion`, and does the city keep a market and food? After a return (`late_start_hong_kong_returned`): does Jardine Matheson survive without its seat?
- **Poland, 1956** (`TE_LATE_START Poland:` lines, October 1956, from January 1, 2027, unplayed). Does Moscow answer the day after? After `tanks in Warsaw`, does Hungary stay quiet in October? After `let go` (as the Soviet Union, `event te_thaw46.61` needs
  `set_global_variable = { name = te_thaw46_poland value = 3 }` first), is Poland out of the bloc, and do the other members stay?
- **A China that broke with Moscow, in Korea** (from January 1, 2027, unplayed). As Communist China with relations below -20 with Moscow: does Another Party's War come in place of Across the Yalu? Offer the
  guns: if the log says `the north leaves Moscow's camp`, is North Korea out of the bloc the next day?
- **Turkey and China open up** (from January 2, 2027, unplayed; `TE_LATE_START Turkey:` and `TE_LATE_START China: the constitution` lines, February and December 1946). Has Turkey no vote before
  May 14, 1950, and does China vote in January 1948? Who rules each afterward: a party that wins may pick another of its leaders than İnönü or Chiang. Does a China that opened up during the
  war lose it more often (`TE_LATE_START China ending=` lines of several games)? As Turkey, `event te_votes46.1`, third option: do the Democrats go?
