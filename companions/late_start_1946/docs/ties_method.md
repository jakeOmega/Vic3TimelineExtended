# Relations, pacts and guarantees, 1946: the method

`data/ties/` says how countries stood to each other on January 1, 1946, and who would have come to whose defense.
`tools/build_ties.py` checks it and writes `common/history/diplomacy/te_late_start_camps.txt`,
`common/history/treaties/te_late_start_guarantees.txt`, `common/history/countries/zz_te_late_start_ties.txt` and
`common/scripted_effects/te_late_start_ties.txt`. Sources are in `data/sources/ties.csv`. `build_ties.py report ROM` shows one
country's ties. Truces, rivalries and the pacts themselves stay in the files written by hand. Not played yet.

## Why

In the twenty-fourth test game West Germany stood alone in 1953 against most of Europe. The AI doesn't answer for a friend:
it joins a play for an alliance, a pact or a guarantee, and good relations only tip the scales. Nor does a bloc oblige
anyone. The Eastern Bloc and the Pan-American Union have Defensive Cooperation I, which forbids war inside the bloc.
Members can call each other only from its third tier. So Romania, Bulgaria, Hungary and Albania had no claim on Moscow.

## Relations

- `relations.csv` has a row for each pair somebody judged. Rows without a source date from before the table and are
  judgments.
- `camps.csv` gives a figure for every other pair in a camp. A pair in two camps gets the better one, and a row in
  `relations.csv` beats both, so Poland and Czechoslovakia stay at odds over Teschen, and Transjordan and the Saudis at odds.
- 20 is cordial, 50 amicable and 80 friendly. The figures are judgments. The sources are for who was in the camp.

## Pacts and guarantees

`commitments.csv` has them all. `kind` is `pact` (each defends the other, written by hand in `te_late_start_treaties.txt`) or
`guarantee` (one defends the other). `basis` is `formal`, `occupation` or `informal`: the last two stand for troops on the
ground, a declaration or what governments expected, not for a treaty.

What a guarantee does (vanilla 1.15.3, `guarantee_independence`): a country that is attacked can call its guarantor, whose AI
nearly always comes. The attacker's AI counts the guarantor's army before it opens a play, so it mostly works by
deterring. It costs the giver 50 influence. It ends if the giver falls below the receiver in rank or either becomes a subject.

The United States gets 250 influence a week for ten years to pay for its own (`te_late_start_american_reach`): with Truman's
two and West Germany's treaties they cost about 375, and it had 243 to spare in 1947 and 138 in 1950 in the twenty-fourth
test game.

To keep great powers out of small wars:

- Only the defender can call, so a guaranteed country can't start a war and send for help.
- The AI plans no conquests before 1956 (`te_late_start_conquest.txt`).
- Nobody is guaranteed where a revolution was likely, because a government facing one is a defender too. Greece is the
  exception, and its war is a journal entry and not a war of the game's own.

`months` counts from `since`: once a treaty's binding time is over the AI may leave at any time. In the twenty-fourth game the
Soviet treaty with Mongolia was gone by 1948, after its ten years, and Britain's with Portugal, dated 1373, by the first save.
So each binds until the event that replaced it. The Portuguese date may also have been refused outright: the log said
nothing.

`aloof` is the number of months a country has `te_late_start_no_strings`. A pact or guarantee gives the stronger side's bloc 300
leverage, and the modifier takes 300 away. Iraq and Greece joined the Commonwealth in the twenty-fourth game. It ends by
January 1949 for the countries NATO asks. The Truman Doctrine gives it to Greece and Turkey for five years. The members of Moscow's bloc don't have it: there the leverage is wanted.

## Judgment calls

- **Norway and Denmark** had no promise from Britain. Norway's planners counted on one, and British staff knew they had nothing
  to send. They have a guarantee because the Soviet AI went for Denmark in the twenty-third game.
- **Austria** has all four occupiers, who had declared in 1943 that Germany's annexation of it was void. Whoever tries to take it
  before May 1955 faces all four.
- **Albania** had no Soviet treaty, but Moscow held off Greece's claim to its south at the peace conference of 1946.
- **Italy, Iran and Saudi Arabia** had words from Washington and no promise.

## Left out

| Who | Why |
|---|---|
| Belgium, the Netherlands, Luxembourg | No British promise before the Brussels treaty of March 1948, and nobody near who would attack |
| Finland | The Soviet treaty came on April 6, 1948. An armistice until then |
| China | American money and arms, no promise. A guarantee would put America into the civil war |
| Syria and Lebanon | Britain had stepped in for them against France in 1945, and left in 1946 |
| Panama | A real treaty (1939, article X), but nobody attacks it, its bloc forbids war inside, and America is short of influence |
| The rest of Latin America | The Act of Chapultepec promised to consult. Coups and revolutions would call America in |
| France and Britain, the Soviet Union and either, China and the Soviet Union | The alliances of 1942 to 1945 bound only against Germany or Japan |
| Azerbaijan and Kurdistan | Soviet troops kept Iran out until May 1946, which the truces do |
| West Germany and the zones | The occupiers' relations and roles are set with the German events |

## What comes later

- **By event:** Britain withdraws from Greece and America guarantees Greece and Turkey (te_ecw.5 to .7, if America takes up the
  doctrine; helping quietly gives no guarantee). Moscow renounces its pact with Yugoslavia (te_ecw.42). A Communist Greece
  and an Italy under the Popular Front drop their guarantees. NATO, Japan, the Philippines, South Korea, Taiwan,
  Transjordan and Malaya have events of their own.
- **Dunkirk, Rio, Brussels, ANZUS and the Balkan pact** have events of their own: [pacts_method.md](pacts_method.md).
- **No event yet:** the Soviet treaty with Finland (April 1948) and the Arab League's joint defense treaty (1950). The Soviet
  treaties of 1948 with Romania, Hungary and Bulgaria are covered by the guarantees, which bind as long as those did.

A treaty in the game has two sides, so a promise by several countries, such as the Moscow Declaration, takes a treaty for
each.

## Checks

`late_start_treaties` counts every treaty in the first month. With each census a `TE_LATE_START commitments` line gives how many
of the pacts and guarantees of 1946 stand, and `TE_LATE_START tie gone` lines name the others.
