# The early Cold War, 1946 to 1951

The war in Greece and the Truman Doctrine, the Marshall Plan, the Berlin blockade, and the rivalry they add up to. Jake's
brief of December 24, 2026: plenty of events for the first five to ten years and the mod's systems after that, no
railroading, sanity checks and alternatives throughout, journal entries where they fit.

Everything is in files whose names start with `te_ecw_` (events `te_ecw.1` to `.27`). The header of
`common/scripted_effects/te_ecw_effects.txt` lists every variable. `test_late_start_cold_war.py` checks that each event is
sent, each text exists, and that both contests below run as history did on the script's own figures.

## How it holds together

**Tension** (`te_ecw_tension`, 0 to 100, from 30 in February 1946) moves a point a month toward a level read from the game:
30, less a quarter of US-Soviet relations, plus 10 for NATO, 20 for a blockade, 10 for armed partisans in Greece and 5 once
both powers have the bomb. Choices move it by 5 to 20. Three things read it:

- **NATO** (`te_late_start.10`) isn't offered while tension is below 25. It waits, up to the end of 1955.
- **The AI** weighs harder answers more when it is high, and offers or accepts one neutral Germany (`te_late_start.6`, `.7`)
  far more often when it is below 25.
- **The entry ends early**, as a settlement, after a year at 10 or below.

**Score** (`te_ecw_score`): 10 each for the war in Greece, an aid program with eight members or more, and Berlin. In 1956
the side ahead gets some prestige.

## What each chain checks

| Chain | Starts only if | Ends by itself if |
|---|---|---|
| Greece (`.3` to `.11`) | October 1946 to 1947, Greece independent and not Communist | Greece is a subject, gone or Communist by another road |
| American help to Greece (`.5`, `.6`) | the war runs. The US is asked only if Britain isn't paying | the helper is at war with Greece |
| The aid program (`.12` to `.18`) | June 1947 to 1949, four countries in Europe free to answer | the US is gone. A member leaves on war with the US or on losing its independence |
| Berlin (`.19` to `.27`) | June 1948 to 1949, three western zones, a Soviet zone, no war between the powers | the powers go to war, or Germany is no longer split |

A country is never told it did something it didn't choose: Britain, Yugoslavia, Albania, Bulgaria, Turkey, Czechoslovakia
and each member of the program all answer for themselves. A neighbor arms the partisans only while it stays in Moscow's
camp, so a Yugoslavia that leaves the bloc closes its border, as it did in 1949.

Spain is invited only if it has left Franco's laws or is on fair terms with the US. The zones follow the powers holding
them and have no event of their own.

## The figures

**Greece.** The government's hold starts at 50 and moves each month by -1, +1.5 for Britain, +4 for America (+6 after a
year), +1 if Greece pays alone, -1.5 for Yugoslav arms and -0.5 each for Albanian and Bulgarian. An offensive adds 6, once a
year. With the real course and one offensive a year the government wins 32 months in (June 1949. The real war ended in
October). With nobody's help after March 1947 it falls in early 1948.

**Aid.** 0.22% of a member's GDP a month, 2.6% a year, for 46 months. The real program was about 3% of its members' income a
year. The United States pays the sum. Member countries choose industry, homes or debt, and the entry asks for 30% more
output per person, which growth of about 7% a year would bring in that time.

**Berlin.** Stocks start at 45 and move each month by -10, +4 for each of four American steps, +3 for the RAF, -4 from
November to February and -2 while fighters are in the corridors. With a step added every two or three months they
pass 80 in the spring of 1949, when the Soviet Union is asked to lift the blockade. Left at one step the city is empty
nine months in.

## Sources

Wikipedia, read on December 24, 2026: [Greek Civil War](https://en.wikipedia.org/wiki/Greek_Civil_War),
[Marshall Plan](https://en.wikipedia.org/wiki/Marshall_Plan),
[Berlin Blockade](https://en.wikipedia.org/wiki/Berlin_Blockade). From memory: the British note of February 21, 1947, the
$400 million of March 12, and the details of the Long Telegram. The people who speak in the flavor texts are invented, apart from
Churchill's and Marshall's lines, which are quoted.

## Not tried in the game

- Whether `create_diplomatic_play` works between two countries under the start's truce (`te_ecw.26`, an option the AI never
  takes).
- Whether an entry that has ended can be added again at once. Only the government that flees to Crete needs it, and it
  avoids the question: the war's entry stays open until an option is taken.
