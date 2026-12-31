# NATO, the CSTO, ASEAN and the African Union

Four real organizations open with the campaign, in the main mod's
[International Organizations](../../../docs/systems/mod_systems/organizations.md). A country can sit in several, beside its one
power bloc. The table is `data/systems/organizations.csv`; `tools/build_systems.py` writes
`te_modern_start_organizations_table.txt` from it, by the main mod's recipe for a start date. First played in the twentieth test
game, January to December 2026: see "What the first game showed".

| Organization | Purpose | Shared authority | Members on January 1, 2026 | May join |
|---|---|---|---|---|
| NATO | Defense | 50 from each member | 32 [1] | those, and three that have been told they may one day: Ukraine, Georgia and Bosnia and Herzegovina [1] |
| CSTO | Defense | 25 | 5: Russia, Belarus, Kazakhstan, Kyrgyzstan, Tajikistan. Armenia froze its part in 2024 and stays out [2] | the same |
| ASEAN | Consultation | None | 11, with East Timor since October 2025 [3] | the same |
| African Union | Consultation | None | 48, the Sahrawi Republic among them [4] | those, and the seven that were suspended after coups: Burkina Faso, Guinea, Guinea-Bissau, Madagascar, Mali, Niger and Sudan |

Any other country may still apply and is much less welcome.

The main mod turned its charter into rules on December 28. `level` in the table is its rule Shared Authority, 1 to 3 for none, 25 and 50.
Where this file says charter level, read that. `staying_out` and `attacking_a_member` are rules of their own.

## Choices

Jake agreed to these on December 27, 2026, from the
[design](https://claude.ai/artifact/TzF31JNqNU1RkKST4i4Zub), except where it says otherwise.

- **A seat costs 50 influence**, for every member alike. By the main mod's own price a NATO seat would cost 245, and 490 for
  a great power.
- **The AI's founding members stay until 2036**, the year of the start's other AI limits. A player may leave at any time. A
  member of NATO or the CSTO that attacks another loses its seat, and in all four so does one that loses its own foreign policy.
- **Attacking a member of ASEAN or the African Union costs 10 infamy, not the seat** (Jake, December 31, 2026). Thailand and Cambodia fought in
  2025, and both stayed. Strength is the same either way. NATO and the CSTO keep the seat as the price, or an attacker could sit in
  the same defense as its victim.
- **Staying out of a CSTO call costs 5 relations** (Jake, December 31, 2026), not 25 and 10% of prestige. Armenia asked for help in 2022 and
  got a monitoring mission. Its members are 30 points less likely to answer than before, and the CSTO is at 175% strength, not 200%.
- **Leaving keeps its price of 10 relations with each member**, though NATO asks only a year's notice (Article 13) [5] and the CSTO six months
  (Article 19) [6]. Free would take 25% off an organization's strength.
- **NATO, the CSTO and ASEAN decide by consensus** (Jake, December 31, 2026): Admission and Big Decisions are both All Agree
  (`admission` and `big_decisions` in the table). A NATO invitation takes unanimous agreement (Article 10) [5], and the charters of the
  CSTO [6] and ASEAN [7] ask for consensus. The African Union keeps the main mod's defaults, which are its own rules: a simple majority
  admits, and other decisions need two thirds where there is no consensus (Articles 29 and 7) [8]. A change that makes an organization
  weaker still takes a majority, by the main mod's rule. No member wants its seat less for it: All Agree on big decisions adds 5.
- **NATO's area** is Europe, North America and Turkey, as in Article 6 [5]: `territory` in the table, in the main mod's codes for parts
  of the world (`te_io_rg`, read because of `te_io_hr`: 1 Europe, 21 the United States and Canada, 41 the Middle East). Turkey's capital and most of its land lie in
  part 41, and no other member has land there. Hawaii, Puerto Rico, French Guiana and the Falklands are outside.
  NATO's calls are for an attack on home soil there (`called_for`), in the main mod's rule of December 31. If all of a member's land is home soil, the call comes as the play opens. That
  is so for 28 of the 32. **Britain, France, the United States and the Netherlands have other land**, so theirs comes a day later if the attacker
  demands the country itself, a day into a war for a home state, or once half of one is occupied. NATO's strength is 225%, not 250%. The odds of an answer don't read strength, so they
  stay as below.
- **Greenland, the Faroes and Bermuda count too**, as Article 6 has it, though they are unincorporated here: with `te_io_hr` every state in the
  regions is home soil. They are the only unincorporated land a member has there on January 1, 2026, so no colony makes a wrong call. One that
  a member takes there later would count.
- **The CSTO keeps Any Attack.** Its members have next to no land outside their own part of the world, so home soil would change little and cost 25% strength.
- **NATO stays for a named list**, not for a region (`te_io_b` 6). A region would leave Turkey out, or with part 41 make NATO as
  open to Iran and Saudi Arabia as to Ukraine.
- **NATO's allies answer a call with near-certain odds, 95% at best.** Charter level 3 costs each member 50 authority and alone gives
  70% to two countries at 0 with each other and with the attacker, and 45% to a small power on another continent. So the table's
  `readiness` adds 80 for NATO (50 until December 28, when level 3 came to give 30 points of its own instead of 60): 95% for every pair at the start but Greece and Turkey, 87%. Bad relations with the victim, good ones
  with the attacker or a war of its own still lower it. The CSTO has none.
  The main mod's `te_io_call_chance` reads it as `te_io_rd`.
- **NATO members begin at 30 with each other** where `data/ties/relations.csv` and the EU's figure don't cover them
  ([ties_method.md](ties_method.md)). At 0, seven of them wanted a looser charter by the main mod's rule, which any of them could have
  put to a vote.
- **The defense treaties stay beside NATO and the CSTO**: the 31 of the United States with its allies, and Russia's four. The game's
  own AI knows an ally by its treaty and not by an organization, and so do the main mod's World War, Non-Alignment and
  nuclear systems. An ally with a treaty is asked by the organization too.
- **Who stands first** (a choice of this file): the game wants one founder. The United States and Russia lead theirs. Indonesia
  is ASEAN's largest member, and Ethiopia the African Union's seat.
- **The AI may found others** as in any game, up to four for each purpose.

Later, if these hold: BRICS, the Gulf Cooperation Council, the Arab League and the Alliance of Sahel States. The main mod has names
for all four.

## Could Ukraine join NATO?

By the relations the start gives (2026-12-31, worked out from the script and not played):

- **It has to want in.** The AI asks, and a member may propose it, only from 30 points. Hungary, at -40 with Ukraine, takes 70 off,
  since a country thinks twice about defending one it dislikes. Its relations with Hungary and Slovakia, the two below 0, have to recover first.
- **Then every member has to agree.** Slovakia, at -20, votes for it 46% of the time and Hungary, at -40, 22%: together about 10% at the start.
- **A player can bring them round.** Ask for a Vote has a member vote for it at once, for an obligation each. A player of Ukraine
  signs Support for Entry with the doubtful, or improves relations.
- **A member that leans for it is certain**: where all must agree, the main mod has an AI member with an opinion of 10 or more vote for it surely.
  That is relations of 0 or better, so only Slovakia and Hungary can stop it at the start. A lost vote can be tried again after three months.
- **Its war doesn't come along.** Only organizations a country sat in when the attack opened can call their members.

## What the first game showed

Run 20 (1e4e7242e), January 1 to December 2, 2026. All four opened with every member. Russia was made to open a play against Estonia
on July 1, and it was a war by August 13.

- **Members who answer do fight:** 25 `modern_start_organization_fights` lines, all OK, and 26 members were at war beside Estonia on
  December 1.
- **The United States stayed out**, though its treaty with Estonia stood. The main mod left it out of the call because of the treaty,
  and nothing else called it.
- **Canada, Iceland, Turkey, Albania and Croatia refused.** By the relations of July 1 in the game before, their chances were about
  63, 70, 45, 70 and 83%, the lowest of all but Montenegro's and North Macedonia's, at 70, and Hungary's, at 74.
- **Ivory Coast lost its seat in the African Union** because it opened a play for land against Liberia, a fellow member, late in July. That is the
  main mod's default for a start, changed since for these two. They were at war in September, and by December it had 5.9 million more people, about as many as Liberia has.
- **Unpaid seats:** the United States, Canada, Norway and Iceland were short of authority on April 1. It costs them some approval among
  groups in opposition. The log now gives the amount: with less than 50 missing, NATO's charter is the cause.
- **The AI founded others:** Russia, Belarus and Serbia; Israel, Cyprus, Azerbaijan, India and two Gulf states; and Mexico, Cuba and
  the United States, though the last two are at -60 with an American embargo between them. Mexico most likely founded it, being on
  terms with both. The main mod asked only for the members' average relations. Since then an embargo keeps two countries out of one
  organization, and none of the four has one between two members.

## What the next game should watch

All of these are lines in `debug.log`.

| When | Line | Right | Otherwise |
|---|---|---|---|
| February 1, 2026 | `TE_SELF_CHECK modern_start_nato_open`, `_csto_open`, `_asean_open`, `_african_union_open` | OK | `TE_MODERN_START organization <code> lost` names who has no seat. 901 is NATO, 902 the CSTO, 903 ASEAN, 904 the African Union |
| February 1, 2026 | `TE_SELF_CHECK modern_start_seats` | OK: Estonia and Egypt pay for their seats and have the bonus | The main mod's `te_io_refresh` didn't run for a member |
| February 1, April 1, January 1, 2027 | `TE_MODERN_START seats_unpaid` | Few lines, and no more each time | Many `authority` lines for NATO's members, each short by less than 50: lower it to level 2 (25 authority; the odds stay at 95% for most) |
| January 1, 2027 | `TE_SELF_CHECK modern_start_nato_hold` and the other three | OK | A member left although it should be held, unless it is gone, a subject, or (NATO and the CSTO) attacked a fellow member |
| A week into any war against a member | `TE_SELF_CHECK modern_start_organization_fights` | OK, one line for each member that fights for another, the United States (`member=USA`) among them | BROKEN: it stood with the victim in the play and isn't in the war. The main mod's `te_io_answer` then needs `join_war` as the war starts |
| Eight days into a war against Britain, France, the United States or the Netherlands, if NATO was called only once it had begun | `TE_SELF_CHECK modern_start_organization_late` | OK | BROKEN: nobody came in. `join_war` in the main mod's `te_io_answer` has never been seen to work for the AI |
| A day after a call | `TE_SELF_CHECK te_io_backers` | OK | The main mod's own check, `docs/testing/organizations-playtest.md` |

No attack on a member may come by itself within a year. All of Estonia's land is home soil, so Russia against Estonia still calls NATO as the play
opens, whatever is demanded. For the late call, have Russia demand a home state of Britain. To force one, open a play by Russia against Estonia as
`docs/testing/probes/organizations_2026_12_28/org_attack.txt` does against Belgium, then let the game run until it is a war or
Russia has backed down. All but one or two should answer, the United States among them.

Worth a look on the screen: the window from the Nation tab lists all four by name, playing a member that isn't the founder (Poland)
brings no invitation on the first day, and memory at the same date is no higher than in the run before.

Since December 31, also: no outsider joins NATO, the CSTO or ASEAN in most games (`TE_ORGANIZATIONS joined`), and playing the United
States, Ukraine's row on NATO's page says why it doesn't want in, and how each member leans.

## Sources

1. https://en.wikipedia.org/wiki/Member_states_of_NATO
2. https://en.wikipedia.org/wiki/Collective_Security_Treaty_Organization
3. https://en.wikipedia.org/wiki/ASEAN
4. https://en.wikipedia.org/wiki/Member_states_of_the_African_Union. Guinea's suspension ended in January 2026; the page gives no day
5. https://www.nato.int/cps/en/natohq/official_texts_17120.htm
6. https://zakonpravo.kz/en/on-the-ratification-of-the-charter-of-the-collective-security-treaty-organization (the Charter, Articles 12, 19 and 20)
7. https://jus.uio.no/english/services/library/treaties/14/14-03/asean_charter.html
8. https://www.jus.uio.no/english/services/library/treaties/01/1-01/african_union_constitutive_act.xml
