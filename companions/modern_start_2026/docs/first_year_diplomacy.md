# Wars and alliances in the first year

What eight test games (30 to 37) did with the world's diplomacy, read from 36 saves in January 2027. Games 30, 33 and 34 ran to September, 31
and 32 to July, 35 and 36 to December, and 37 to January 2027. `tools/read_diplomacy.py` prints the same from any plain-text save.

## What happens every time

- **No new wars.** Ukraine and Sudan were the only wars in every save, beside Yemen's march on the south in January, which is the start's own
  event ([disputes_method.md](disputes_method.md)). South Yemen was gone by February to July in six games and stood in 35 and 36.
- **No country changed its type of government** between February and the last save, and no land changed hands but South Yemen's and Sudan's: the RSF took
  the last of Sudan between July and September in game 36.
- **The alliances of day one hold.** No treaty the start makes was lost. The EU kept its 27 in every game but 33 (Austria, since fixed).
- **All 14 embargoes of day one stand.** Ukraine adds its own on Russia in six games.
- **New treaties look right for the most part:** Germany with Britain, France, Poland, Italy or Spain, Japan with South Korea, Australia
  with Indonesia, Turkey with Pakistan. The odd one that repeats is a defensive pact of Japan with Ukraine, in the middle of its war (games 33,
  36 and 37); Japan was not in the war in any save.
- **Rivalries:** Germany and Russia (six games) and Japan and Russia (seven) look right. Myanmar and Malaysia, and Pakistan and Iran, were rivals in
  all eight, and Chile and Argentina, the Emirates and Iraq, and Jordan and Syria in seven. That is the AI's choice of a strongest neighbor, not history.

## What looks wrong, and its cause

- **Plans against friends**, in every game: [ties_method.md](ties_method.md), "No plans without a quarrel".
- **Everyone embargoes North Korea, its allies too.** None beyond day one's three did in games 30 to 33, then 10 to 23 more in each of games 34 to 37: China
  in 35 and 36 (relations 51 and 53, with a defensive pact), Russia in 37 (71, with a pact), Cuba and Vietnam in 36. Since the main mod
  counts a bomb held in breach of the treaty as a cause (#3410), its embargo action waives relations and relevance for North
  Korea. The AI's own rule for proposing one, vanilla's, asks for neither: it relied on the action, and a council republic is reason enough for
  it. The main mod's yearly choice leaves friends out, so it can't be what China and Russia went by. The fix is the main mod's.
- **Part of the United States preparing to secede**, once (game 36): the feminist movement, over Pro-Natalist Subsidies, which the government
  began to enact on June 1. 11 states and territories from New York to Puerto Rico were ready to go, at 59% on December 1. In vanilla a movement that
  no interest group backs secedes instead of starting a revolution. The fix is the main mod's.
- **Revolutions under way**, one each: Laos (game 33), Vietnam (36), Tanzania (37). None had broken out by the last save. Two of the three followed
  the enactment of a harsh law.

## How Ukraine's war ended in the long game

The long test game (c8f51a6fc) went on past January 2027. Russia proposed peace on March 25, 2027, and on March 27 took the rest of Taurida, its only goal;
what it held of Kharkiv, Kherson and Chernihiv went back to Ukraine, with a truce to 2032. Ukraine most likely accepted the deal. Giving up would
leave the same save. The goal didn't enforce itself: it stood at 1 of 100 on January 1.

- **Likely cause:** Russia was 5.3 times as strong on March 1, and Ukraine's war support was 69 on January 1. It was under 75 again on February 1 and March 1, when the monthly
  help came. The AI's wish for peace counts both.
- **The start's holds don't cover a peace deal.** The monthly help with war support lowers the odds of one at most, and no trigger or
  effect was found that forbids one.
- **In the log from now on,** not played yet: `TE_MODERN_START war_support` gives each country at war its war support every month, rounded down to a
  multiple of 5, and `TE_MODERN_START war_ending` says `peace deal signed`, `capitulation`, `goal enforced` and `over`. A number of -1 at the
  ending means that the war was already gone when the line was written.

## Wars and alliances of the long game, 2027 to January 2031

Read from sixteen saves and the log of the long test game (c8f51a6fc), which didn't have the quarrel rule. Four wars or demands between countries began in
four years. "Stopped" says what the rule would do by the relations and claims in the saves; this game didn't have it.

| Case | How it came about | Stopped by the rule |
|---|---|---|
| Malaysia and Brunei, 2028 | A plan to conquer since January 2027, for land alone, at relations of -8. Brunei backed down | Yes, if dropped before mid-2028, when relations reached -20 |
| Israel and Palestine, 2030 | See below | No: Israel has a claim on the whole of Palestine from the start, and relations were -80 to -100 until June 2030 |
| Saudi Arabia and Jordan, 2030 | See below | Yes: no claim, and relations never under +8 before the attack |
| The US and Cuba, January 31, 2031 | A plan to dominate since the second half of 2028, relations -76 then and -98 at the end | No: poor relations |

- **Palestine:** a socialist revolution won on June 21, 2030. In July Israel demanded the land, war came on August 27, and it was over on September 16 with all of
  Palestine Israel's. Palestine had no army, no barracks, no ally and no pact in any year of the log, and nobody joined it. Each had planned to conquer the other
  since January 2027 at the latest. Why Israel waited until after the revolution isn't in the save. Iran alone laid sanctions.
- **Jordan:** Saudi Arabia began to plan its conquest between July and December 2027, at relations of +42, because it is a neighbor with land it wants.
  The demand came on September 2, 2030, and the war on October 25, for Hejaz, Hail and Transjordan. **Iraq fights on Jordan's side**, by their defensive pact
  of January 2027. Jordan's army hold (`TE_INFO ai_army_hold`) is the main mod's rule for an AI invaded at home, working as meant. On February 1, 2031 the war
  was still even. Nobody laid sanctions on Saudi Arabia.
- **Alliances and defensive pacts** grew from 64 (January 2027) to 90 (January 2029) and 98 (February 2031). New since 2029 and believable: Canada with France, South Korea
  with Taiwan, Germany with Spain, Bulgaria with Greece, the Netherlands and Belgium with Slovakia, India and Bangladesh with Myanmar, Malaysia with Thailand.
- **Three were lost since 2029, each after a revolution in one of the two:** North Korea and Vietnam, the Emirates and the RSF, Russia and Abkhazia.
- **Embargoes:** Britain lost its own on Russia and North Korea on March 1, 2028, and Germany its own on Russia on August 29, at relations of -100. The log says
  `TE_SANCTIONS lost`, so the cause still stood. Too little influence is the likely reason, not recorded. About 30 countries ended theirs on North Korea in
  October 2029 (`cause_gone`).

## The second long game, 2026 to February 2031

Main of January 2, 2027 with this branch's aftermath for southern Yemen (the log and saves `2026_long2_*`).

- **China's rising of June 2030** (four southwestern provinces, 146 million people) was an anti-communist movement with about 5% support, in a
  country with full legitimacy and almost no radicals. Its activism was 0.72 in January 2028, of which 0.30 comes from China's laws as they are
  (council republic, single party, cooperative ownership, secret police, cultural exclusion). On October 3, 2028 the United States began a covert
  destabilization, whose `covert_destabilization_resist` adds 0.20 to every movement's activism, times 1.65 and, from the second phase, 3.3: 0.66.
  Activism reached 1.0, where civil wars start, by January 2030. The modifier ran out on May 2, a month too late. China's own earlier war was a side
  in a civil war (Palestine, then South Sudan), not its rising.
- **How a war ends.** War support falls by 2 a week for every time the casualties equal today's army (`war_support_from_casualties`; this reads
  `military_size` as battalions of 1,000), and the casualties count from the war's first day. So an army that shrinks makes old losses weigh more, and the monthly 20 of our hold no longer keeps up. By
  estimate that is most of Ukraine's fall from 65 to 25 in autumn 2027; occupation (9%), the length and loans together are under 2 a week.
- **Sudan** reached 0 first, with no land lost. The Nyala government's war goal is all of Sudan, so it annexed a country twice its size, and the day after
  nearly all of that broke away as Kordofan with 39 million people.
- **France's two warheads** went by a treaty with Britain in February or March 2026 that limits both to 8: three quarters of the larger arsenal is what
  the AI asks for. The 2026 copies of the AI's values guard its own ceilings, not a treaty's.
- **Britain's nuclear crisis of January 2030** was a threat to Kordofan, because Britain guarantees Turkey and Turkey had joined the war against
  Kordofan. It lapsed when that war ended.

## The first year with the quarrel rule

Game 38 (dab9284c9, January 1, 2026 to January 2, 2027) is the first with the rule. It also drafts infantry only (#3536).

- **No new wars, no land taken, no government overthrown.** A revolution was building in Vietnam (12% on January 1, 2027).
- **Rivalries:** six pairs, all on poor terms: Germany and Japan with Russia, Yemen with the Houthis, Sudan and South Sudan with the RSF, Syria with
  the northeast. All 14 embargoes of day one stand. Among the new ones: Pakistan on India, Afghanistan on
  Pakistan, Taiwan on China, Russia on Britain and Japan, and the US and Venezuela on each other. Nobody else embargoed North Korea.
- **Pacts:** 11 new defensive ones since February, all in Europe (Britain with Germany and Turkey, Germany with Poland and Spain). One was lost, Belgium's with France, signed
  after July and gone by December, at relations of 50. Why isn't recorded; both are in NATO.

**Ukraine held better than in the long game, but Russia still outgrew it:**

| January 1, 2027 | Long game | Game 38 |
|---|---|---|
| Russia's strength over Ukraine's | 6.5 | 3.2 |
| Occupied | 8% | 3% |
| Ukraine's men, regular and drafted | 76,000 and 48,000 | 176,000 and 67,000 |
| Russia's men, regular and drafted | 245,000 and 243,000 | 245,000 and 244,000 |
| Months of help for war support under 75 so far | 3 | 1 |

- Russia's regular army didn't grow. Its drafted men did, from 8,000 in February to 256,000 in October, then stopped, and the ratio has stood between 3.0 and 3.4 since.
- Men explain a ratio of 2.0. Most of the rest is likely experience and equipment: Russia's drafted battalions are at level 4.4, Ukraine's at 3.0, and only
  Russia's army has extra supplies, flamethrowers and chemical weapons switched on.
- Ukraine's war support fell from 98 in October to 81 in December and under 75 on January 1. So the same peace is still possible in 2027, but later and less likely.

## How to read it in a save

- `diplomatic_plays` keeps a play as long as its war lasts. An ended one leaves no trace, so wars between two saves can be missed.
- `civil_war` holds a movement's uprising while it is still growing: `uprisen_country=4294967295` means that it hasn't broken out.
- `ai` has an entry for each pair of countries: `secret_goal`, `attitude`, and the reasons with their scores. `AI_REASON_WANTS_TERRITORY` comes from culture,
  `AI_REASON_NATURAL_ENEMY` most often goes with `AI_REASON_THREATENING_NEIGHBOR`.
- A mutual treaty article names its treaty, not its two countries.
