# The pacts of 1947 to 1955: the method

Five treaties followed the war's own: Dunkirk (March 4, 1947), Rio (September 2, 1947), Brussels (March 17, 1948), ANZUS
(September 1, 1951) and the Balkan pact (Ankara, February 28, 1953; Bled, August 9, 1954). All files and names start with
`te_pact46`. NATO, West Germany, Japan, Korea and the Philippines have events elsewhere. Not played yet.

## Who is bound to what

The game's own defensive pact works in every war its holder is attacked in, a colony's revolt included, and the AI answers. The
treaties didn't. Dunkirk named Germany alone, Rio let no country be made to send troops (article 20), and ANZUS has each act
"in accordance with its constitutional processes". So most of them ask and don't bind:

| Treaty | In the game | Why |
|---|---|---|
| Dunkirk | A question, only if the attacker is Germany, the Soviet Union or in its camp | A real pact would bring Britain into Indochina |
| Rio | A question to the United States, if a country outside the treaty attacks | Consent (article 20). Coups would call America in |
| Brussels | Britain and France each guarantee Belgium, the Netherlands and Luxembourg, five years | Automatic in fact (article IV). A small country can't be made to fight for Malaya, so it works one way |
| ANZUS | A question to the United States | Dominions are subjects here and can hold no guarantee |
| Ankara | A question to the two others | Meetings and staff talks, no more |
| Bled | Defensive pacts of Yugoslavia with Greece and with Turkey, one year | An attack on one was an attack on all |

- **The question** is `te_pact46.50`, An Attack on a Friend: weapons (10), war (4), a note (4). War weighs 20 more under
  Dunkirk, whose attackers are the ones it was written for, and 3 less for a country already at war or weaker than the
  attacker. It comes once for each country attacked in three years, never for a revolt, a secession, a subject's war or a
  war between two members, and not where a pact, a guarantee or NATO calls already.
- **The Netherlands** gets its guarantee once it no longer rules the East Indies. The treaty covered Europe only, and a guarantee
  would send Britain and France to Java.
- **NATO** has Defensive Cooperation III, so its members can call each other. From December 1950, when it took over the
  Western Union's staffs, it ends the guarantees for each of the three that is in it.
- A Dunkirk treaty against anyone already binds Britain and France, and Brussels goes ahead all the same
  (`te_pact46_france_and_britain_get_on`).
- `te_late_start_no_strings` keeps the guarantees from drawing the three into Britain's bloc.
- Influence: 150 each for Britain and France, 200 for Yugoslavia, 100 each for Greece and Turkey. Nothing for America, which is
  short of it.

## The events

The first weight is what happened.

| Event | Country | Sent | AI weights |
|---|---|---|---|
| 1 Fifty Years with France | Britain | February 1947 | Against Germany 20, against anyone 2, not yet 3 |
| 2 The Draft from London | France | 8 days later | Sign 20, for the Ruhr's coal 5, refuse 2 |
| 10 A Treaty at Petrópolis | United States | August 1947 | Sign 20, with weapons 4, put off 2 |
| 11 The Rule of Two Thirds | Argentina | 6 days later | Sign 20, demand a veto 3, stay out 2 |
| 12 Copper, Tin and Rubber | United States | 14 days after 10 | Next year 20, a fund 3, companies 6 |
| 20 Western Union | Britain | February 1948 | Five 20, alone 3, wait 2 |
| 21 Not Another Dunkirk | Belgium, for the three | 8 days later | Five 20, Britain only 3, neutral 1 |
| 22 The Table at Brussels | France | 15 days later | Sign 16, ask for divisions too 10, refuse 1 |
| 23 Senator Vandenberg's Paragraph | United States | June 1948 | Pass 20, stay out 2, quiet talks 4 |
| 30 The Price of a Soft Peace | Australia | February 1951 | Treaty 20, the president's word 3, Britain 2 |
| 31 Across the Tasman | New Zealand | 5 days later | Treaty 20, word 4, Britain 2 |
| 32 Three for the Pacific | United States | 195 days after 30: signed on September 1, 1951 | Three 20, Manila too 3, a statement 2 |
| 33 Not Invited | Britain | 6 days later | An observer 20, protest 5, relief 3 |
| 40 The Roads to Athens and Ankara | Yugoslavia | January 1953 | Sign 20, weapons only 4, neither 3 |
| 41, 42 A Communist at the Table, Old Neighbors | Turkey, Greece | 8 days later | Sign 20, by halves 5, refuse 2 |
| 43 From Friends to Allies | Yugoslavia | July 1954 | Alliance 18, not needed 5, Trieste first 3 |
| 44 The Treaty of Bled | Greece, Turkey | 12 days later | Sign 20, not yet 5, America is enough 2 |
| 45 Visitors from Moscow | Yugoslavia | May 1955 | Let the treaty sleep 20, keep it 8, refuse them 1 |

Bad relations, high tension and a conciliatory America shift them. Brussels needs a western bloc that doesn't exist yet: it isn't
asked once NATO stands. The Balkan pact needs a Yugoslavia outside Moscow's camp.

## Left out or simplified

- Nicaragua and Ecuador missed the signing at Rio over their coups. Here every free republic signs that is on fair terms with
  Washington. Rio also covered wars between members, which the game's question leaves out.
- Italy and West Germany joined the Brussels treaty in 1954 as the Western European Union. NATO's events cover that.
- Greece and Turkey have no pact with each other at Bled: they were NATO allies in fact, though NATO doesn't invite them here.
- Trieste stays under British troops from the event of 1947 until the memorandum of October 1954 (`te_late_start.35`), so it is open in July.
- The speakers in the flavor texts are invented. "Presidents come and presidents go" and "the richest prize" are quoted.

## Checks

`late_start_brussels`, `late_start_bled` and `late_start_friend_joins`. `TE_LATE_START` lines give the date of each signing, who
was asked about which attack, and who joined.

## Sources

Read on December 25, 2026.

- Dunkirk: [Wikipedia](https://en.wikipedia.org/wiki/Treaty_of_Dunkirk),
  [the text](https://www.cvce.eu/content/publication/1997/10/13/1fb9f4b5-64e2-4337-bc78-db7e1978de09/publishable_en.pdf).
- Rio: [the text](https://avalon.law.yale.edu/20th_century/decad061.asp), [a study of the
  negotiations](https://core.ac.uk/download/158826996.pdf),
  [Wikipedia](https://en.wikipedia.org/wiki/Inter-American_Treaty_of_Reciprocal_Assistance).
- Brussels: [Wikipedia](https://en.wikipedia.org/wiki/Treaty_of_Brussels); the Benelux governments' note, which calls Dunkirk an
  "inadequate basis" and points to Rio ([FRUS 1948, III, 19](https://history.state.gov/historicaldocuments/frus1948v03/d19), and
  [13](https://history.state.gov/historicaldocuments/frus1948v03/d13)); [NATO's chronology of
  1948](https://www.nato.int/docu/update/45-49/1948e.htm).
- ANZUS: [Robb and Gill](https://nottingham-repository.worktribe.com/file/773551/1/6%20Robb%20and%20Gill%20v2%2020150728.pdf),
  [Watt's minute of February 15, 1951](https://www.dfat.gov.au/about-us/publications/historical-documents/Pages/volume-21/48-minute-from-watt-to-spender),
  [Wikipedia](https://en.wikipedia.org/wiki/ANZUS).
- The Balkans: [a study in Balcanica](https://balcanica.rs/index.php/journal/article/download/154/306),
  [Wikipedia](https://en.wikipedia.org/wiki/Balkan_Pact_(1953)).
- From memory: the gambling ban that emptied the Quitandinha's casino in 1946, the Franco-Soviet pact of December 1944, France's
  appeal to Washington on the day of Brussels, and the Soviet visit to Belgrade of May 26, 1955.
