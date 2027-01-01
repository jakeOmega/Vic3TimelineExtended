# Little-known laws and acts, 1946 to 1952

Twelve events about laws and plans that few people know, asked near their real dates. The owner picked the ideas from a list of 31
(January 1, 2027). The limits are the main mod's and are shared with its own such events (`docs/systems/mod_systems/annals.md`):
a player sees two a campaign, each once, and the AI none. A dated event counts toward the two but doesn't wait out the ten years
between general ones. `te_annals46_month` in `common/on_actions/zz_te_annals46_on_actions.txt` sends them; tests: `test_annals.py`.

| Event | Date | Answers, history first (the AI's weights) |
|---|---|---|
| `te_annals46.1` One Roll or Two, France | May 1946 | Two rolls where settlers want them; one everywhere; put it off (14, 4, 3) |
| `.2` The Forty-Hour Week, France | November 1952, only after `.1` | The code; the code and a fifth more pay; wait out the strike (14, 4, 3) |
| `.3` The Silverware Inspection, Belgium | May 1952 | The card after a visit; for anyone who finished school; none (14, 3, 5) |
| `.4` By 161 Votes, Denmark | September 1946 | Dissolve the Løgting; let the islands go; home rule at once (14, 2, 5) |
| `.5` A Price for Greenland, the United States | December 1946 | Offer gold; ask for a lease; ask nothing (10, 8, 4) |
| `.6` The Memorandum From Washington, Denmark | the same month | Refuse; lease; sell, only if asked to (17, 4, 1) |
| `.7` Copenhagen's Answer, the United States | days later | Tells it what Denmark decided, and asks nothing |
| `.8` The Childless Pay Six Percent, the Soviet Union or Poland | September 1946 | Keep the tax; end it; allowances instead (14, 4, 5) |
| `.9` The Equalization of Burdens, West Germany | June 1952 | Half, over thirty years; a small fund; nothing (14, 4, 2) |
| `.10` The Bishops and the Doctor, Ireland | April 1951 | Let the minister go; pass it; a test of means (14, 3, 6) |
| `.11` Three Million Acres of Peanuts, Britain | January 1947 | All of it; one farm; loans to local farmers (14, 4, 3) |
| `.12` Thirty-Six Million Pounds, Britain | January 1951, only after all of it | Write it off; spend more, which works 2 times in 10; give the land away (14, 2, 5) |

The weights matter in one case only: when an American player asks for Greenland, the AI's Denmark answers `.6`. It sells 1 time
in 22 and leases 4 times in 22.

## What an answer does

- **The Faroe Islands** are Denmark's part of the state of Iceland on the game's map. Letting them go founds `FAR` there, with
  Denmark as its origin. The self-check `late_start_faroes` says whether it exists the same day.
- **Greenland.** The price is 0.045% of American GDP, which is about 100 million dollars of 1946's 220 billion. A lease pays 0.01% and is
  a treaty of 20 years in which Denmark lets American troops through, because no article covers a single island. Without the
  packs that bring treaties there is only the money and the modifier. Denmark keeps its islands otherwise.
- **The two rolls** ended in June 1956 whichever way this went. Nothing in the mod reads the answer after its modifiers end.
- **French acceptance.** None of these answers changes the acceptance of any people. The laws of 1946 and 1956 do that
  (`systems_method.md`).
- **The groundnut scheme** costs 0.2% of GDP at once. Its real cost, 36.5 million pounds over four years, was about 0.35% of one
  year's GDP. The chance of 2 in 10 for one more try is a guess. In fact nobody made it pay.

## Sources

Figures were checked against a second source where one could be reached.

| Event | Source | What it gave |
|---|---|---|
| `.1` | [Digithèque MJP, Outre-mer 1945 to 1946](https://mjp.univ-perp.fr/france/1945outremer.htm), [Chad's election of 1946](https://en.wikipedia.org/wiki/1946%E2%80%9347_Chadian_Representative_Council_election) | Who voted on which roll; 835 voters for ten seats and 27,919 for twenty |
| `.2` | [Morgenthau, on French West Africa](https://webguine.site/bibliotheque/histoire/morgenthau/10.html) | The strike of November 1952 for the code, and the quarrel over pay for shorter hours |
| `.3` | [Évolué](https://en.wikipedia.org/wiki/%C3%89volu%C3%A9) | The commission's visits; 217 people passed by 1958 |
| `.4` | [The referendum](https://en.wikipedia.org/wiki/1946_Faroese_independence_referendum), [Trap Færøerne](https://trap.fo/en/society-and-business/styre-og-forfatning-pa-faeroerne/) | 5,660 to 5,499, 481 blank or void; dissolved September 25, elected November 8, home rule April 1, 1948 |
| `.5` to `.7` | [Proposals to purchase Greenland](https://en.wikipedia.org/wiki/Proposals_for_the_United_States_to_purchase_Greenland) | The memorandum of December 1946, 100 million dollars in gold, and the bases |
| `.8` | [Pravo.ru](https://pravo.ru/story/259057/) for the Soviet law, [the Polish decree of January 8, 1946](https://eli.gov.pl/eli/DU/1946/14/ogl/pol/pdf) | Men of 20 to 50 and women of 20 to 45, 5% of earnings from 1941 and 6% from 1944, when parents of one or two began to pay too. In Poland 20% more income tax for the unmarried and 10% more for couples without children, above an income limit. English Wikipedia gives other ages for the Soviet tax; the Russian source was followed |
| `.9` | [Lastenausgleich](https://en.wikipedia.org/wiki/Lastenausgleich), [Federal Agency for Civic Education](https://www.bpb.de/themen/zeit-kulturgeschichte/deutschland-chronik/131403/14-august-1952/) | Half the value, over thirty years; who paid and who was paid |
| `.10` | [Mother and Child Scheme](https://en.wikipedia.org/wiki/Mother_and_Child_Scheme) | The scheme, the letters and the resignation of April 1951 |
| `.11`, `.12` | [Esselborn, Environment and History of the groundnut scheme](https://environmentandsociety.org/sites/default/files/key_docs/ge11_esselborn.pdf), [the House of Commons, July 18, 1950](https://api.parliament.uk/historic-hansard/commons/1950/jul/18/overseas-food-corporation), [History Today](https://www.historytoday.com/archive/britain-abandons-groundnuts-scheme) | Nine weeks in Africa; less than 7% of the land cleared by 1951; more nuts imported as seed than the scheme ever grew; 36.5 million pounds written off in January 1951 |

The flavor texts are invented, and no quotation in them is real. The numbers in Chad's polling instruction are the real ones.

## Defaults picked for the owner to change

- Two a campaign. With the Faroes and Greenland, Denmark has had its two by the end of 1946, and a Britain that got the peanuts
  has room for one more.
- The Soviet Union and Poland are both asked about the childless; each country counts for itself.

## Not tried in the game

All of it. `docs/testing/late-start-1946-playtest.md` lists what only the game can show.
