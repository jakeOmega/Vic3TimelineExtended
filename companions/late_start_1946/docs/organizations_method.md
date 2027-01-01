# The Arab League, the Red Cross, UKUSA and GATT: the method

Four real bodies as the main mod's International Organizations (`docs/systems/mod_systems/organizations.md`). Everything starts with
`te_ls_orgs`. Comecon came first and is in `cold_war_method.md`, "Trade in the bloc". Built January 1, 2027, not played yet.

With the International Organizations rule off none of this happens. UKUSA also needs Covert Warfare.

| Body | In the game | In life |
|---|---|---|
| Arab League | Day one. Egypt is the founder, with Syria, Transjordan, Iraq, Saudi Arabia, Lebanon and Yemen | Pact of March 22, 1945; Yemen signed on May 5 |
| Red Cross | Day one. Switzerland is the host, with 55 more | Committee of February 17, 1863; conventions of August 22, 1864 and July 27, 1929 |
| UKUSA | Asked of Washington, then London, on March 5, 1946; Canada in January 1949; Australia and New Zealand in January 1956 | The same dates by GCHQ's account. Wikipedia gives 1948 for Canada |
| GATT | Asked of Washington on January 2, 1948. The other 22 of Geneva may sit | In force between the first countries on January 1, 1948, for all 23 by 1949 |

## Choices

- **A seat costs 25 influence** in the three that charge (`te_io_sp`), as in Comecon. At the main mod's price a great power would pay several
  times that. The United States had about 243 to spare at the end of 1947 and 138 in 1950 (game S).
- **Held until 1966** (`te_io_hy`): the Arab League and UKUSA. Nobody left either before then. Yemen has Isolationism, which alone takes 60 off
  what it thinks of a seat, so it would walk out at once. UKUSA has two members for three years, and the AI would otherwise found others beside it.
  The Red Cross and GATT are open to leave: China, Lebanon, Syria and Liberia left GATT in fact.
- **Players:** the seats of day one are theirs without a question, like the 2026 start's. Later seats are asked for, by an event, those of GATT's later rounds too (`te_ls_orgs_open_to`).

**Arab League.** One vote each, big decisions by all (articles 6 and 7), infamy for attacking a member (article 5), leaving costs relations
(article 18: a year's notice). It is for Egypt's heritage, so Arab states that become free may ask. Seven members give about 70% of the full
bonus of a council: +2% prestige, 3.5% faster infamy decay, 7% faster relations.

**Red Cross.** The members are those whose society the Committee had recognized by January 1, 1946, by the Federation's table, if the country is
on the map and runs its own foreign policy. India, Burma and Japan were recognized but don't; once free they may ask. Austria's society was
at work, though the table marks it as never formally recognized. Syria, Lebanon, Saudi Arabia, Transjordan, Yemen, Mongolia, Afghanistan and
Liberia came later, so they stay out. **The Soviet Union was recognized in 1921 and is left out on purpose:** its relations with Geneva were close
to broken off until the late 1950s, and here it opens with Total War, under which the AI would leave at once and pay for it. Members under
Traditional Rules of War fall short of the convention on prisoners, which is more than five years old, and lose 2% prestige for it. The
convention on civilians (August 12, 1949) is left to the members.

**UKUSA.** A seat needs the Ministry of Intelligence and Security. The United States and Britain have it from day one. Canada, Australia and New
Zealand don't, so taking the seat enacts it. Other countries get no notice of the founding (`te_io_lg_old` is set while it opens): the agreement
was published in 2010. The name isn't "Five Eyes", which the 2026 start uses. Who declines keeps its own books: +5 covert military defense for five years,
and 10 relations lost. The price of sharing was real: the spy Alan Nunn May had been arrested in London on March 4, 1946.

**GATT.** Trade, for 23 named countries and those of the later rounds. The AI ones are put down as willing, so the main mod seats each that can pay and has no
quarrel with a member. India and Pakistan were at war over Kashmir that month, so one of them may be missing at first. Denmark, the Dominican
Republic, Finland, Greece, Haiti, Italy, Liberia, Nicaragua and Sweden may ask from May 1950, Austria, West Germany, Peru and Turkey from October 1951,
Uruguay from December 1953 and Japan from September 1955.

- **Leaving is free** (sixty days' notice under the protocol), which takes 25% off the strength. So a member gets about 0.7 of the
  full bonus: +7% trade advantage and trade capacity. The bonus is toward every country, so this is mostly more trade in the world, and a
  slight loss of place for who stays out.
- **Tariffs stay each member's own** (rule 12). Halving them would be closer to the spirit, but it halves the highest rate toward everyone,
  outsiders included, and most of these governments open with Protectionism and live on that money. The members can vote for it later.
- **Without it:** the wool growers. Truman vetoed a bill for higher wool tariffs on June 26, 1947 because it would have ended the talks.
  The rural folk approve, the industrialists don't, and relations with all 22 fall by 10.

## Sources

Read on December 31, 2026 and January 1, 2027:

- [Pact of the League of Arab States](https://avalon.law.yale.edu/20th_century/arableag.asp)
- [GCHQ, A brief history of UKUSA](https://www.gchq.gov.uk/information/brief-history-of-ukusa)
- [WTO, the GATT years](https://www.wto.org/english/theWto_e/whatis_e/tif_e/fact4_e.htm) (45,000 concessions), its
  [table of contracting parties](https://www.wto.org/English/res_e/booksp_e/gatt_ai_e/appendix_e.pdf) (who and when), and
  [General Agreement on Tariffs and Trade](https://en.wikipedia.org/wiki/General_Agreement_on_Tariffs_and_Trade)
- [The veto of the wool bill](https://history.state.gov/historicaldocuments/frus1947v01/d484)
- [The Federation's table of recognized societies](https://ifrc.soutron.net/public/catalogue/en-GB/DownloadImageFile.ashx?objectId=32175&ownerType=0&ownerId=14775)

From memory: Nunn May's arrest and the old date of each society before 1916, which changes nothing in the game. The people in the flavor texts are invented.
