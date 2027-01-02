# China's truce of January 1946

On day one the Nationalists (CHI) and the Communists (PCN) are under the truce of January 10, 1946. This chain decides
whether it breaks. The sixteenth test game (to February 1952) played its first version: no war, and a truce that lasted to 1951,
with strain never above 27 after the spring of 1946. The weights below are the second version, not yet played.

It should not run on rails (the owner, December 24, 2026): the first months follow what came up in 1946, every event has
alternatives, and what comes later follows the state of the truce or the war, not the calendar.

## Files

All are named `te_late_start_china*`. Events and script use the prefix `te_china_1946`, so that neither the settlements'
event ids nor their tests are shared.

| Part | File |
|---|---|
| The months, how war starts, how it ends | `common/scripted_effects/te_late_start_china.txt` |
| When they run | `common/on_actions/zz_te_late_start_china_on_actions.txt` |
| 27 visible events and two hidden steps | `events/te_late_start_china_events.txt` |
| The truce's and the war's journal entries | `common/journal_entries/te_late_start_china_entries.txt` |
| Their six buttons and the strain bar | `common/scripted_buttons/`, `common/scripted_progress_bars/` |
| The war itself | `common/diplomatic_plays/`, `common/war_goal_types/` |
| The odds outside the game | `tools/estimate_china.py` |
| Tests | `test_late_start_china.py` at the top of the repo |

## The truce

**Strain** starts at 30 of 100 and rises 3 a month: 1 less with relations of -40 or better, 1 less again from 0, 2 less
once the armies merge, 1 more if the American mission has gone. A truce that settles nothing wears thin: 1 more from July
1946 and 1 more again from January 1947, unless the armies are merging. Choices move it by 5 to 25. At 100 one side, more
often the stronger, must attack or pull back.

The buttons move it by 10 or 15. The AI sees nothing to defuse below 40 (truce teams: 50). In the first version it pulled back
at any strain, and two sides doing so twice a year outran the monthly rise for good.

Sending the truce team to the burned train (`.12`) calms things and annoys the side's own army for a year.

**The term** is six months, as at the start. A week before it ends the Nationalists attack, or offer another year, a
line between two countries, or (strain 35 or less) one government. The Communists answer. A renewed truce that is
still holding in January 1951 ends the chain. The AI trusts the truce less each time it is given more time (twice at most):
both sides then lean further toward attacking, unless the armies are merging.

| Month of 1946 | Who decides | Choices, the first as in history |
|---|---|---|
| February | Nationalists | The political conference: accept and revise, accept, reject |
| March | Communists | One army of 50 and 10 divisions: sign and delay, sign and merge, refuse |
| April | Soviet Union | Manchuria: leave the villages and depots to the Communists, hold the cities for the Nationalists, just leave |
| May | Communists | Land: divide it, or keep to lower rents |
| May | Nationalists | Siping: break through, stop, run the Northeast jointly |
| June | United States | Stop the arms, arm the Nationalists, more truce teams, go home |
| June | Nationalists | The truce runs out |

`tools/estimate_china.py` plays the truce outside the game with the weights in the files. War breaks out in 76 to 88% of
games, half the time by the summer or autumn of 1946 and nine times in ten by 1948; one government comes in 6 to 15%, a truce to
1951 in 3 to 9%, a line before any war in up to 5%. The range covers what the files don't say: how often the AI looks at
the buttons, whose army is the stronger, and relations on day one. An earlier sketch gave the first version 83% war. It
put the American envoy's event after the end of the term instead of before it. With that right the first version gives 60 to
80% as the sixteenth game had it, without the Manchurian event, so that game was not a rare one. The AI offers a line only when its army is the weaker.

## The railway to Harbin

Until December 28, 2026, Changchun and Harbin (2.9 million people) and Qiqihar (96,000) were islands in Communist land. In the
game a state with no way to its market buys and sells nothing, so they starved from the first day. No Communist state was cut off.

- **Transit rights don't help.** Tried in a test game, with military access too: both states stayed without a market. Such a
  treaty only lets a country reach the world market through another's port.
- **Land does.** One district in each of three states is enough, about 530,000 people: Tieling's, the one
  east of Kaiyuan, and Hulan's across the river from Harbin. The other twelve along the line changed nothing.
- **Jake's choice** (December 28, 2026): the Nationalists hold the three from the start and keep them. The war, not the end of
  the truce, decides who has them after.
- **How true it is.** The line itself was in Soviet hands, owned jointly with the Nationalist government, and carried passengers
  again from the end of January 1946. The Soviets had made the Communists leave the cities on it. The Nationalist governor of Nenjiang went
  up it from Harbin to Qiqihar on January 21. Kaiyuan, where the first two districts meet, had a county government of each side that month. No
  source was found for who held the three districts themselves, so they are a stand-in for a railway open to both. Siping, on the same line, stays Communist, and
  the April event about it still fits.

The check `late_start_china_connected` reads it in March 1946.

## The war

`te_china_1946_attack` ends the truce and opens `dp_te_china_1946_civil_war`. A hidden event the next day turns the play
into a war (`te_late_start.32`), since the engine doesn't honor `war = yes` during a game. Until the eighteenth test game the
play ran its three weeks, and there the AI's Communists gave way twice. Both sides hold the goal Rule over China. If one gives way before the fighting, nobody
wins China for nothing: the truce comes back for a year. The same happens if the engine refuses the play.

- The Nationalists' **overstretch**, 0 to 10, takes 4% off their army's attack and defense and 1 off legitimacy a point. It starts at 1, and
  rises with Siping, bad money and every four months of war. American aid and a smaller army lower it.
- The Communists get Armed Villages for as long as the war lasts, and Land for the Tillers if they divided the land. They
  start with under half the men and older weapons. With 3% every six months, and 20% on defense from Armed Villages, the
  Nationalists won both wars played so far, within 11 and 14 months (the nineteenth and twentieth test games). Armed Villages
  gave 50% on defense and 15% on attack from the twenty-first. In the twenty-first game the front then hardly moved, but the Communists'
  war support still fell by 9 to 12 a month, because the enemy's goal is their whole country, and the AI gave in after 12
  months at 41. They regain 10 a month while little enough of their land is occupied. In the twenty-second the
  Communists held Manchuria, and after 18 months, at 16 war support against 43, the AI made a peace that gave it back. The Nationalists won the twenty-third and the twenty-fifth (22 months), and the twenty-fourth
  ended in a line after 30 months, so the Communists had won no war at all. Since then Armed Villages gives 75% on defense and 30%
  on attack, and they regain war support up to 40% occupied. They still gave in after 25 months in the long game C and 18 in D,
  with a fifth of their land lost and nobody's front moving much. In D their regulars fell from 207 battalions to 106, though
  they had money and kept their barracks, while the Nationalists stayed at 437: by January 1948 five times the army power.
  The saves show why: the 207 units were all there, but 149 of them had under 100 men, because a million had fallen and the
  barracks trained too slowly to replace them. War support was still 49 a month before the end. Armed Villages now adds 200%
  to training, as the base game's uprisings do, instead of 50%.
  Since then they regain 20 a month, and from the tenth month on Peasants at the Front (`te_china_1946_peasants_join`) adds 6% on attack, 2%
  on defense and 5% on training a month, up to fifteen times. Unplayed, and guesses. Aim:
  the Communists win about as often as not, after two years or more.
- Both lose war support 60% more slowly to casualties and lost battles (`te_china_1946_no_terms`). In the eighteenth game it
  was gone within a year, while both also fought revolts, and the AI made a peace that settled nothing.
- Events wait on the war: Soviet arms from month 3, American aid once the Nationalists have lost 10% of their land and
  five months have passed, or from month 14, prices from month 10, a garrison's terms at 15%, a line at 35% or after two and a half years.

An AI side gives out, and the other wins, once the war is six months old, the enemy holds a tenth of its land and more than it
holds itself, its war support is under 25 and the enemy's over 35 (`te_china_1946_gives_out`). A player is never made to.

| Ending | What happens |
|---|---|
| Communists win | They take everything but Formosa, where the Nationalists go on. Without Formosa they are annexed |
| Nationalists win | They annex the Communists |
| A line | Each keeps what its armies hold, claims and rivalry go, five years of truce. Agreed between the two, or drawn when the war ends without a winner after three months or more while an army holds the other side's land (each state's holder is written down monthly) |
| One government | The Nationalists annex the Communists peacefully. A Communist player goes on as China |
| A peace without either | Neither held any of the other's land, or the war was under three months old: claims stay |
| One side gone or a subject | The entries close without a word |

China's seat in the United Nations stays with the Nationalists while they hold Formosa, as it did until 1971. If they are
annexed, the seat goes with them.

No step here forms a country. The main mod's late China (ZHO) bears the same name, so the Nation Formation tab shows it only to a side
that isn't China (`te_ls_is_china`): the Communists until they win, the Nationalists once they are left with Formosa. It asks
for 65% of the Chinese homelands and would change the tag. `te_ai_may_found_unions` keeps the AI from it until 1966.

## Hong Kong

The Communist armies reached the Hong Kong border on October 17, 1949, and stopped. Here Britain is asked what it will do about forty days
after a Communist China holds the rest of eastern Guangdong, however it came to power (`te_ls_hongkong.1`, once a game, until 1966). Jake
chose this on January 1, 2027. Files: `te_ls_hongkong*`.

| Who | Answers, with the AI's weights | What it costs |
|---|---|---|
| Britain (`.1`) | recognize them and stay (20) | 10 relations with the United States, 25 with the Nationalists on Formosa, 3% on military goods for two years |
| | every battalion and no recognition (5; 6 more below -20 relations, 6 more at a tension of 60) | 30 relations with China, tension +5, 8% on military goods for three years |
| | offer it back (1; 4 more from 20 relations) | 20 relations with the United States, the army and the industrialists |
| | a government of its own (2): Hong Kong becomes a dominion (`HKG`) | 20 relations with China, the industrialists, the city's taxes |
| China, if the city stays (`.2`) | leave it and trade through it (20) | the army |
| | close the border for three years (4; 8 more below -20 relations, 3 more if Britain sent every battalion) | 25 relations, and 3% of both sides' trade capacity |
| | demand it (1; 6 more below -50 relations) | 40 relations, tension +5, 5 infamy |
| China, if it is offered (`.3`) | take it (12), with investment and trade rights for Britain for ten years | the window on the world's trade |
| | not yet (8) | the army |
| Britain, if it is demanded (`.4`) | refuse (20): China gets a claim on the state | 20 relations, tension +5, 3% on military goods for three years |
| | give it up (1; 5 more in a war, 1 less with every battalion there) | prestige -5% for five years, 20 relations with the United States, the army |

- No war comes of it by itself. A claim is there for whoever wants one.
- **History.** Attlee told Australia on [May 30, 1949](https://www.dfat.gov.au/about-us/publications/historical-documents/Pages/volume-14/282-attlee-to-chifley)
  that Britain would reinforce the city a second time. Bevin told Acheson in [September](https://history.state.gov/historicaldocuments/frus1949v09/d88)
  that it would stay, and talk about the city's future only with a friendly and stable government of a united China. Parliament heard on
  [October 20](https://api.parliament.uk/historic-hansard/commons/1949/oct/20/hong-kong-situation) that the border was quiet. Britain recognized the new government on
  January 6, 1950 (from memory), and China left the city alone.
- **The city's own government** goes further than the [Young Plan](https://en.wikipedia.org/wiki/Young_Plan_(Hong_Kong)) of 1946, an elected council for
  the city that London approved in 1947 and dropped in 1952. The offer, the demand and the size of every modifier are invented.
- Left out: Macau, the refugees, and the embargo of 1951 during Korea's war.

## Sources

- The truce, the conference and the end of the talks: ANU Press, chapters 4 and 7 of the book at press-files.anu.edu.au,
  number n10954.
- The army agreement of February 25, 1946: *Foreign Relations of the United States*, 1946, volume IX, document 100.
- American policy: the same series, 1946 volumes IX and X, and 1948 volume VIII.
- From memory: the dates at Siping and Changchun, the fall of Yan'an, the May 1946 land directive, the 1948 aid act and
  the gold yuan.
