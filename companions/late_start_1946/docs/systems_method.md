# Empires, spies, rockets and expected living standards

Where four of the main mod's systems start in 1946. The script is `common/scripted_effects/te_late_start_systems.txt`,
sent from `common/on_actions/zz_te_late_start_on_actions.txt`. Played since the seventh test game.

An entry opens some days into the game, so what belongs to an entry waits for the first monthly pulse that finds it,
and a variable on the country keeps it to once.

## Colonial empires

The Colonial Empire entry opens for whoever has Decolonization and a colony. Only the United States had the technology.

| Country | Stability | Why |
|---|---|---|
| Netherlands | 30 | Indonesia declared independence in August 1945 |
| France | 40 | Indochina, Syria and Lebanon were going, and Algeria had risen in May 1945 |
| Britain | 45 | India was promised self-government, but the rest of the empire was quiet |
| United States | 50, the main mod's own | The Philippines had a date for independence. Its other territories weren't looking for a way out [10]: +1 a month until Hawaii's statehood in August 1959 (`te_late_start_territories`) |

Stability moves at most 1 a month (1.5 until December 28, 2026). In the nineteenth test game (to January 1954) Britain's rose to 83 by 1949, and the
Dutch and French bars stood near their start until then. The American one sank to 26 by 1948, since people in Hawaii, Puerto
Rico and the Ryukyus have few rights. Hawaii rose in February 1949, and the empire fell apart in February 1951. Both
times every other empire lost stability too, and the French one collapsed that October, freeing Volta, Algeria and Mali by
March 1952. So the American territories are held, which should hold the rest.

Since December 28, 2026 the main mod measures an empire against the country with the most prestige: +2 a month for that
country, 0 at half its prestige, -2 with none. In the saves of games C and F Britain had 25 to 35% of America's prestige
and France 6 to 12%. By those figures the American bar rises by about 1 a month even without `te_late_start_territories`,
and the British, French, Dutch and Belgian ones reach 20 by the early 1950s, stay there while the AI may not free a whole
empire, and fall on from 1956. They collapse about 1958 to 1959, and a collapse frees a territory every three months for as
long as the bar would still fall. By a model Britain keeps some 14 of its 43 states of 1956 in 1966 and 11 in 1976 (it fights about
four of its territories and wins back half), and
France, Belgium and the Netherlands next to none by 1966. No game has shown it yet.

The AI doesn't press the main mod's button to free a colony before 1956 (`te_ai_may_free_whole_empire`): Belgium gave up the
Congo with it within weeks of getting the entry. Its events still can, and so can a colony's own declaration below 40.

Until 1956 an AI empire's stability doesn't fall under 20 either (`colonial_stability_drift_floor`), so none falls apart
whole. In the twenty-first test game (to January 1948) France's fell from 31 to 17 during 1947 and would have reached 0 in early 1949:
the United States and Britain had not spoken up for the empires, as they did in the twentieth, and the French AI had dropped
its assimilation program for want of authority or bureaucracy. A player's empire can still fall at any time.

Belgium, Portugal and Spain don't get the technology. From 50 they would collapse in 1948 too, and the Congo
went in 1960 and Portugal's colonies in 1975. Their entry opens when they research it.

Decolonization needs Intergovernmental Organizations, so France and the Netherlands get that as well. Together they also
open National Labs, some laws and the main mod's decolonization events, and let subjects want freedom a little more. No
building starts differently.

## Spies

Networks and experience only. No operation runs, because each costs influence and money, and whom to
spy on is for the player or the AI. An unused network fades by 0.75 to 1.5 a month.

| Service | Network in | Strength | Basis |
|---|---|---|---|
| Soviet Union | Britain | 75 | Philby had just taken over the British section against the Soviets [1] |
| Soviet Union | United States | 50 | Over 200 Americans had worked for it, but Bentley named nearly 150 people in November 1945 and Moscow broke off contact [1, 2, 3] |
| Soviet Union | France | 40 | Estimate: Communists held ministries |
| Soviet Union | Canada | 25 | Gouzenko's files exposed up to 26 agents in September 1945 [4] |
| Chinese Communists | China | 60 | Hu Zongnan's private secretary was theirs until 1947 [5] |
| China | Chinese Communists | 20 | Estimate |
| Britain | Iran | 40 | Estimate: a station since 1940, the occupation and the oil company |
| Britain | Poland | 25 | Estimate: what was left of the wartime links to the Home Army |
| United States | China | 25 | Estimate |
| United States | Soviet zone of Germany | 20 | Estimate |

Experience (Tradecraft), all estimates: Soviet Union and Britain 55, Chinese Communists 35, United States and France 25,
China 20. At 60 a service can start the severest operations, so all stay below. The American service is low because the OSS
was abolished on October 1, 1945, and about 400 of its people were left in the field by March 1946 [6].

## Rockets

Nobody had Guided Missiles, and no flight is given: the first American V-2 flew in April 1946 and the first Soviet one in
October 1947 [7]. Guided Missiles needs Inertial Navigation Systems, which nobody has either, and the game refuses
progress on a technology whose requirements are missing. So the head start is on Inertial Navigation Systems, which is what
the V-2's gyroscopes and accelerometers taught.

| Country | Progress of 65,000 | Why |
|---|---|---|
| United States | 32,500 (half) | About 100 finished V-2s, 300 rail cars of parts, von Braun and his designers [7, 8] |
| Soviet Union | 21,500 (a third) | What was left at Nordhausen, and an institute there with German engineers [8] |
| Britain | 6,500 (a tenth) | Three V-2s fired in October 1945 [7] |

The four German zones lose Rocketry. The Allies had taken the rockets and most of the people, and Control Council Law No. 25
closed military research in April 1946. A later German state can research it again.

## Expected living standards

The main mod starts everyone at vanilla's expectations and moves them toward real living standards with a half-life of
ten years. In 1946 that would leave Americans delighted for decades for no reason of the time. So in February 1946, when
the first figures exist, every country comes to expect what it has. It happens again in July, because the opening months
still swing.

Countries the war made poorer expect more: 0.6 of the wealth they lost since 1938. That is what a ten-year half-life leaves
of a loss about seven years old. Wealth follows income as in [economy_method.md](economy_method.md), so the sum is
0.6 × 17 × ln(income in 1938 / income after) / ln(23). `data/prewar_incomes.csv` has the incomes [9]. The highest are Germany and
the Philippines at 2.6 points, and Britain gets 0.3 for rationing.

This touches the economy a little: buildings aim their wages at two thirds of what workers expect, and people below their
expectations turn radical, or to the Trade Unions and the Petty Bourgeoisie.

## Standing

Prestige adds up a country's economy, its subjects', its army, its fleet, its monuments, and what it makes more of than
others. On January 1, 1946 that put Britain at 3,956 and the Soviet Union at 3,548, and made Italy (627) a major power. The
economies are right: without its colonies Britain's was about as large as the Soviet Union's in 1946 [9], and the game's
Britain has its colonies too. What prestige can't see is that Moscow had Eastern Europe, that Britain couldn't pay for its
empire, and that Italy had lost. So each of the three gets a percentage of its prestige (`zz_te_late_start_standing.txt`):

| Country | Modifier | Prestige | Until |
|---|---|---|---|
| Soviet Union | `te_late_start_took_berlin` | +25% | January 1956 |
| Britain | `te_late_start_victorious_and_broke` | -10%, fading | January 1951 |
| Italy | `te_late_start_defeated_country` | -30%, fading | January 1956 |

These add to the percentages of technology (+50% for the two powers with a nuclear program, +30% for Italy) and of monuments,
so they move the total by less. Worked out from the saves of games G to L, not played:

| | January 1, before | After | February, before | After |
|---|---|---|---|---|
| Soviet Union | 3,548 | about 4,100 | 5,600 to 6,200 | about 6,500 to 7,200 |
| Britain | 3,956 | about 3,700 | 5,700 to 6,800 | about 5,400 to 6,300 |
| Italy | 627 | about 480 | 1,000 to 1,100 | about 780 to 870 |

A major power needs 2.5 times the average prestige, about 580 on the first day and 1,090 in April. Italy was barely above that,
with a fleet that counts for more than France's and more monuments than any country but Egypt. It should pass the line again in the 1950s.
Everybody's prestige rises in the first weeks, once monuments count and the first goods are made.

**The list on the first day is out of order.** China stands sixth with a great power's medal. The likely cause is that the
game ranks everyone before the start's history makes China a recognized country, which it isn't in 1836. By April 1 it was
fourth or fifth in games I to K.

## Yugoslavia

Yugoslavia opens with everything its culture merge needs except, at times, a small enough gap in living standards between Croats and
Bosniaks. The owner asked on December 28, 2026, that it be hard for the first generation. `te_late_start_war_memories` takes 60%
from its Culture Merge Speed and fades over 30 years (`zz_te_late_start_war_memories.txt`). A civil war's winner gets the rest of it
back. The main mod's Federal System (-20%) and Multilingual Federalism (-35%) do the rest, against +30% from its schools, radio,
film and Ministry of Culture and 10% more once it learns Mass Propaganda.

Worked out from the start's pops, homelands and literacy by the test `YugoslavMergeTest`, not played. Years from the start of the
merge to the last switch, with Slovenes in the merge or not:

| Yugoslavia | Years |
|---|---|
| Without the penalties and the main mod's new count of mixed homelands | 11 to 14 |
| As it starts | 38 to 44 |
| Unitary State from 1950 and a third level of the Ministry of Culture | 30 to 34 |
| Both federal laws gone in 1950 and a third level | 24 to 27 |
| Devolved Administration instead of Federal System | 48 to 55 |

## Sources

1. Wikipedia, Elizabeth Bentley: https://en.wikipedia.org/wiki/Elizabeth_Bentley
2. Counterintelligence Reader, on Venona: https://irp.fas.org/ops/ci/docs/ci2/2ch4_a.htm
3. CIA, Venona, introduction and chronology: https://www.cia.gov/resources/csi/static/Venona-Front-Matter-Introduction-chronology-abbreviations.pdf
4. Wikipedia, Gouzenko Affair: https://en.wikipedia.org/wiki/Gouzenko_Affair
5. Wikipedia, Xiong Xianghui: https://en.wikipedia.org/wiki/Xiong_Xianghui
6. Fortier Committee, March 1946: https://history.state.gov/historicaldocuments/frus1945-50Intel/d105
7. Wikipedia, V-2 rocket: https://en.wikipedia.org/wiki/V-2, and Spaceflight before 1951: https://en.wikipedia.org/wiki/Spaceflight_before_1951
8. Wikipedia, German influence on Soviet rocketry: https://en.wikipedia.org/wiki/German_influence_on_Soviet_rocketry
9. Incomes: Maddison Project Database 2020: https://github.com/owid/owid-datasets/tree/master/datasets/Maddison%20Project%20Database%202020%20(Bolt%20and%20van%20Zanden%20(2020))
10. Hawaii's vote of 1940, two in three for statehood: Densho Encyclopedia, https://encyclopedia.densho.org/Hawai'i%20statehood/
