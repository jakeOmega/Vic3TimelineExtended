# Little-known laws and acts, 1946 to 1959

Twenty-six events about laws and plans that few people know, asked near their real dates. The owner picked the ideas from a list of 31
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
| `.13` The Call to Prayer, Turkey | June 1950 | Allow Arabic; keep Turkish; leave the law and don't enforce it (14, 3, 4) |
| `.14` A Country Without a President, Uruguay | December 1951 | Nine, three from the losers; one president; nine from the winners (14, 4, 3) |
| `.15` Land for the Karelians, Finland | May 1946 | Compulsory purchase; the same at a fair price; houses in the towns (14, 4, 3) |
| `.16` The Soldiers From Ambon, the Netherlands | March 1951, if Indonesia is free and has the Moluccas | Camps and discharge; houses and passports; press Jakarta over Ambon (14, 4, 3) |
| `.17` No More Colonies, Portugal | June 1951 | A new name; citizenship for all; keep the word (14, 2, 3) |
| `.18` Born Criminals, India | August 1949 | Repeal with a law on repeat offenders; with land and schools; alone (14, 4, 5) |
| `.19` The End of the Tribes, the United States | August 1953 | Carry it out; keep the treaties; only where a tribe votes for it (14, 4, 5) |
| `.20` Families Moved North, Canada | June 1953 | Move the families; a police post; nothing (14, 4, 4) |
| `.21` Two Hundred Miles, Chile or Peru | June 1947 | Claim 200 miles; keep to three; sell licenses (14, 4, 5) |
| `.22` The Last Night of the Casinos, Brazil | April 30, 1946 | Close them all; leave them open; spare the spas (14, 4, 5) |
| `.23` A Kingdom Without a King, Spain | June 1947 | A kingdom and no king; talk to Don Juan; no king at all (14, 3, 4) |
| `.24` The King's Hunting Trip, Nepal | November 1950, if India is free | Crown the grandson; share the government; send envoys (14, 5, 3) |
| `.25` The Men Vote, Switzerland | January 1959 | Just ask; campaign, which wins 3 times in 10; leave it to the cantons (14, 4, 5) |
| `.26` The Stolen Stone, Britain | December 1950 | Find it and prosecute nobody; prosecute; stop looking (14, 3, 4) |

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

- **Three written soberly.** India, the United States and Canada show what was done to the people it was done to, and no answer is
  a joke. Moving the families north and ending the tribes make radicals among those peoples only.
- **Free answers.** The AI never sees these, so the weights only say what was most likely.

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
| `.13` | [Adhan](https://en.wikipedia.org/wiki/Adhan) | Turkish from 1932, Arabic punishable from 1941 and allowed in June 1950 |
| `.14` | [National Council of Government](https://en.wikipedia.org/wiki/National_Council_of_Government_(Uruguay)) | Six and three, 1952 to 1967, and why it was given up |
| `.15` | [Country Studies, Finland](https://countrystudies.us/finland/24.htm) | The compulsory purchases and 142,000 holdings |
| `.16` | [NOS](https://nos.nl/artikel/2094213-65-jaar-molukkers-in-nederland-een-tijdelijk-verblijf-werd-permanent) | 12,500 people, their discharge and the camps |
| `.17` | [Overseas province](https://en.wikipedia.org/wiki/Overseas_province), [Assimilado](https://en.wikipedia.org/wiki/Assimilado) | The law of 1951; 4,353 assimilados in Mozambique among 6.2 million |
| `.18` | [Criminal Tribes Act](https://en.wikipedia.org/wiki/Criminal_Tribes_Act) | 13 million people in 127 communities, weekly reporting, repeal in August 1949, a law on habitual offenders in 1952 |
| `.19` | [Indian termination policy](https://en.wikipedia.org/wiki/Indian_termination_policy) | The resolution, the tribes it named, more than 12,000 people and 2.5 million acres |
| `.20` | [High Arctic relocation](https://en.wikipedia.org/wiki/High_Arctic_relocation) | 92 people, about 2,000 kilometers, the promise of a return after two years, and the apology of 2010 |
| `.21` | [World Fishing](https://www.worldfishing.net/the-200-mile-limits-origins/937568.article) | The magazine map |
| `.22` | [Brazil's Senate](https://www12.senado.leg.br/noticias/materias/2016/02/12/proibicao-deixou-legiao-de-desempregados-de-garcons-a-cantores) | The decree and about 55,000 jobs |
| `.23` | [Law of Succession](https://en.wikipedia.org/wiki/Law_of_Succession_to_the_Headship_of_the_State) | The vote of 1947 and what it gave Franco |
| `.24` | [Revolution of 1951](https://en.wikipedia.org/wiki/1951_Nepalese_revolution) | November 6, 1950, the grandson, and the agreement at Delhi |
| `.25` | [Women's suffrage in Switzerland](https://en.wikipedia.org/wiki/Women%27s_suffrage_in_Switzerland), [the votes of 1959](https://en.wikipedia.org/wiki/1959_Swiss_referendums) | About two to one against, three cantons for |
| `.26` | [Removal of the stone](https://en.wikipedia.org/wiki/Removal_of_the_Stone_of_Scone_in_1950) | The students, the border, and why nobody was prosecuted |

The flavor texts are invented, and no quotation in them is real. The numbers in Chad's polling instruction are the real ones.

## Defaults picked for the owner to change

- Two a campaign. With the Faroes and Greenland, Denmark has had its two by the end of 1946, and a Britain that got the peanuts
  has room for one more, which is the stone if it still rules Scotland.
- The Soviet Union and Poland are both asked about the childless; each country counts for itself.

## Not tried in the game

All of it. `docs/testing/late-start-1946-playtest.md` lists what only the game can show.
