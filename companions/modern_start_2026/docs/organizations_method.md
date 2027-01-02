# NATO, the CSTO, ASEAN, the African Union and eight others

Twelve real organizations open with the campaign, in the main mod's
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
| ANZUS | Defense | None | 3: the United States, Australia, New Zealand [9] | the same |
| Five Eyes | Shared intelligence | None | 5: the United States, Britain, Canada, Australia, New Zealand [11] | the same |
| Gulf Cooperation Council | Trade and defense | None | 6: Saudi Arabia, the Emirates, Bahrain, Kuwait, Oman, Qatar [12] | the same |
| Mercosur | Trade | None | 5, with Bolivia since July 2024 [14] | those, and Venezuela, suspended since 2016 |
| RCEP | Trade | None | 14: China, Japan, South Korea, nine of ASEAN, Australia, New Zealand [15] | those, Myanmar, and Bangladesh, Chile, East Timor and Sri Lanka |
| Red Cross | Relief | None | Every country, with Switzerland as host [16] | anyone |
| European Space Agency | Shared space agency | None | 23, with Slovenia since January 2025 and France as host [19] | those, and its associates and cooperating states in Europe: Latvia, Lithuania, Slovakia, Cyprus, Bulgaria, Croatia and Malta |
| ITER Organization | Joint project | None | 34: the 27 of the European Union, the United States, China, Russia, Japan, South Korea, India, and Switzerland since January 1, 2026 [22] | the same |

Any other country may still apply and is much less welcome.

The main mod turned its charter into rules on December 28. `level` in the table is its rule Shared Authority, 1 to 3 for none, 25 and 50.
Where this file says charter level, read that. `staying_out` and `attacking_a_member` are rules of their own.

## Choices

Jake agreed to these on December 27, 2026, from the
[design](https://claude.ai/artifact/TzF31JNqNU1RkKST4i4Zub), except where it says otherwise.

- **A seat costs 50 influence**, for every member alike. By the main mod's own price a NATO seat would cost 245, and 490 for
  a great power.
- **Loyalty comes from years of membership**, by the main mod's rule since December 31, 2026, and not from a hold until 2036 as before.
  `founded` and `joined` in the table give each member's real year: up to 30 years count, a point each, on wanting to stay and on
  answering a call. By the start's relations and rules, every member of the four wants its seat by 30 points or more; the lowest are East Timor
  (31), Morocco (32), South Sudan (40), Sweden (41) and Finland (42). Under 0 the AI may leave, and influence below 0
  for three months running takes 100. No member was that short in the thirtieth test game. A player may leave at any time. A member of NATO or the CSTO that attacks another loses its seat, and in all four so does one that loses its own foreign policy.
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
- **How surely NATO's allies answer**: 40% by its rules, 0.4 for each point of relations with the victim and against each with the attacker,
  a point for each year that *both* have been members (30 at most), up to 20 for a danger they share, and 25 less for a member below a
  great power on another continent. 95% at best. Until December 31, 2026 the table added 80 for NATO, which made every pair 95% but Greece
  and Turkey. Since the main mod counts the shorter of the two memberships, which left 24 of 31 for Finland, Sweden and North Macedonia, NATO has
  20 again (`readiness`, the main mod's `te_io_rd`) until the rule counts the answering country's own years. Worked out for Russia attacking, at the
  start's relations, with a danger of 50 (10 points; test game 33 showed 40 in February and 64 in April):

  | Attacked | Of 31 allies, expected to answer | Without the 20 |
  |---|---|---|
  | Estonia, Poland, Norway | 29 | 27 to 28 |
  | Montenegro | 29 | 25 |
  | Finland, Sweden, North Macedonia | 28 | 24 |

  The least willing is Turkey, at 59 to 87%. The United States answers at 95%, the most the rules allow.
- **The danger names one country.** It counts only against an attack by that one. Russia is likely to be it, but China has far more
  soldiers and the United States, NATO's strongest, opens at -30 with it, so it could come first. `TE_MODERN_START shared_danger` says which.
- **NATO members begin at 30 with each other** where `data/ties/relations.csv` and the EU's figure don't cover them
  ([ties_method.md](ties_method.md)). At 0, seven of them wanted a looser charter by the main mod's rule, which any of them could have
  put to a vote.
- **The defense treaties stay beside NATO and the CSTO**: the 31 of the United States with its allies, and Russia's four. The game's
  own AI knows an ally by its treaty and not by an organization, and so do the main mod's World War, Non-Alignment and
  nuclear systems. An ally with a treaty is asked by the organization too.
- **Who stands first** (a choice of this file): the game wants one founder. The United States and Russia lead theirs. Indonesia
  is ASEAN's largest member, and Ethiopia the African Union's seat.
- **The AI may found others** as in any game, up to four for each purpose.

Left out for now (January 1, 2027): BRICS, the Arab League and the Organization of American States would be little more than labels, and the three countries of the
Alliance of Sahel States have defense treaties already. The main mod has names for the first two and the last.

## ANZUS and Five Eyes

Added January 1, 2027, at Jake's word, and played in test game 37 (main mod of that day, no attack on a member came).

- **The gap between the United States and New Zealand** is in the rules. In 1986 the United States suspended its obligations to New Zealand, over its ban on nuclear
  ships. Australia's ties to both stand, and New Zealand's own word to the United States was never withdrawn [9]. The alliance was never formally restored, but the
  Wellington Declaration (November 2010) and the Washington Declaration (June 19, 2012) brought most of the practical cooperation back [17]. So a call for New Zealand
  asks the United States too, which owes nothing: no rule moves it, and staying out costs it nothing (Jake found it odd that it wasn't asked at all). This is the main mod's
  `te_io_duty_suspend`, asked for by `suspended` in the table. The full duty is back at relations of 80. They open at 50.
- **ANZUS calls for home soil** in Oceania (with Hawaii and Micronesia) and the United States. Articles IV and V name an attack in the Pacific on a member's
  own territory, its islands there or its forces there [10]. Ships and bases can't be told apart from other targets here, and the American East Coast counts, as it did in 2001.
- **Staying out costs 25 relations**, between NATO's price and the CSTO's: each acts "in accordance with its constitutional processes".
- **How surely they answer**, against China at the start's relations and before any shared danger: the United States for Australia 95% and for New Zealand 72%, Australia and New Zealand for each
  other 91%, Australia for the United States 58% and New Zealand 50%, both being smaller countries an ocean away. Worked out from `te_io_call_chance`.
- **Nobody shares authority**, since ANZUS has no common command, and the United States, Canada and Australia were short of it at times in the test games.
- **Other memberships are allowed** in ANZUS, as the United States sits in NATO. NATO keeps the main mod's default, which bars a second defense
  organization to whoever comes in and not to whoever sits there. So the United States' two seats stand, but the page says otherwise of NATO. Allowing them would cost NATO 25% strength.
- **ANZUS is at 85% strength.** The United States has its bonus from NATO, the stronger one; for Australia and New Zealand ANZUS is the only one.
- **Five Eyes** is the main mod's shared intelligence ([shared_intelligence.md](../../../docs/systems/mod_systems/shared_intelligence.md)): capacity from what the others know, networks that
  count for each other, a watch on whoever is caught in one of them, and the seat lost for spying on a fellow member. All five have the ministry it asks for.
  Nothing is founded with the Covert Warfare rule off, since the main mod would close it within a month.
- **Years:** the UKUSA Agreement is of March 5, 1946. Canada joined in 1948, Australia and New Zealand in 1956 [11]. All are past the 30 years that count.
- **Each seat costs 50 influence**, like the others. By the main mod's price the United States would pay 400 for ANZUS and 240 for Five Eyes before the
  rise for a second defense. The United States now pays 150 in all for its seats, Britain and Canada 100, Australia and New Zealand 150 with RCEP. They can: see below.
- **Canada opens at 70 with Australia and New Zealand.** The table had nothing for those pairs, which meant 0.
- **With ANZUS the world has three defense organizations**, so the AI may found one more, not two.

## The Gulf Cooperation Council, Mercosur, RCEP and the Red Cross

Added January 1, 2027, picked by Jake from a longer list, and played in test game 37.

- **Influence is there.** The lowest-ranked country has 600 by the game's own figures, 100 and at least 500 by its rank, and pays at most 150 for these seats. In test game 35 the AI
  took on far more by itself: by December China and Japan paid 300 each for seats, the United States and Britain 350. `TE_MODERN_START seat_influence` prints what five of them have left in April.
- **Real trade groups take the AI's place.** In game 35 it founded one for countries outside any bloc: 13 members with China in the chair and 57% of the world's GDP. The AI founds no
  more of a purpose once the world has four, so now it may found one for trade and one for defense.
- **Trade is the Gulf's first purpose**, and defense its second, so it counts toward the four for trade. Its customs union works, and its joint defense has yet to: by the agreement of 2000 an
  attack on one is an attack on all, but when Qatar was struck in 2025 the others sent sympathy [13]. So staying out costs 5 relations, as in the CSTO. Against Iran, at the start's relations,
  each answers for another 40 to 84% of the time, Saudi Arabia for Kuwait 64%.
- **Each tariff stays its own.** The main mod's rule 12 lowers a member's tariffs toward everyone, because the game has no tariff by partner. Mercosur and the Gulf keep a common
  tariff toward outsiders, and RCEP lowers them among members, so none of them fits that rule.
- **All agree** on admissions and big decisions: Mercosur decides by consensus and every member ratifies an entry [14], and the Gulf's Supreme Council is unanimous on what matters [12]. For RCEP it
  is this file's guess.
- **Attacking a member** costs the Gulf seat. In Mercosur and RCEP it costs nothing, since a trade agreement says nothing of wars, and RCEP seats both Thailand and Cambodia.
- **RCEP dates from its signing** in November 2020. It came into force between January 2022 and June 2023. Myanmar signed too, but whether its ratification counts is disputed [15], so it is
  among those that may join. Indonesia stands first because ASEAN proposed it there in 2011; China is by far the largest. With six years behind it, RCEP is held together by its
  nearly 30% of the world's GDP (25 points) and not by loyalty.
- **The Red Cross takes no influence** and seats rivals side by side. In game 35 the AI founded it in 2026 and it had 201 members by December. Now it has its real year, 1863 [16], and all three of
  the main mod's conventions: the wounded 1864, prisoners 1929, civilians 1949 [18].
- **Every country falls short of the third convention**, and the 71 with Traditional Rules of War of the second too, by the main mod's list of laws that keep them. Each costs 2% prestige, and makes the
  laws that would keep it 10% likelier to pass. Most of it is the same for everyone, so ranks hardly move.
- **Relations** for the fifteen pairs of the Gulf and the ten of Mercosur are in `data/ties/relations.csv`, judgments like the rest. Saudi Arabia and the Emirates have none, which means 0:
  they stood on opposite sides in Yemen that December.

## The European Space Agency

Added January 1, 2027, on the main mod's shared space agencies ([space_agency.md](../../../docs/systems/mod_systems/space_agency.md)). Played in test game 37. Until then Germany, France, Italy and
Britain each had the whole reward for Europe's probes, and the other 19 had nothing.

- **Years:** ten countries signed the Convention in May 1975 and Ireland that December; the rest have the year they ratified it [20]. Canada takes part by an agreement and sits nowhere.
- **France is the host**: the headquarters are in Paris [21]. Its Space Program is built as the campaign opens and flies in Earth orbit, the cheapest mission.
  Nobody else in Europe has one.
- **A vote each time** it could fly further, and not always the most advanced: members choose their programs one by one. A new member needs everyone's yes, as the
  Convention has it (Article XXII, from memory), and other decisions take two for each against.
- **The deep-space probe is shared**, for Giotto, Huygens at Titan, Rosetta and JUICE [21]. Each member has a part of the ordinary reward by the size of its economy, as each
  pays for the real science program by its national product [21]: Germany 18%, France and Britain 13%, Italy 11%, Estonia 0.2%. Each has the 1% of research speed in full.
  The parts are worked out in `tools/build_systems.py` from `data/economy/`, because on January 2 of a test game 15 of the 23 still had a GDP of 0. The main mod now goes by population for
  those, and keeps parts set by hand, which are the real figures.
- **People in space are not shared.** Europe's astronauts fly on American and Russian ships, so nobody has those milestones.
- **A seat takes no influence**, by the main mod's rule.
- **Budgets can carry it.** The bill is 500 Launch Capacity times the program's throughput, and each step of funding adds a quarter to that. Test game 37's France took its funding to 10 steps, and the price
  of Launch Capacity rose from 200 to its most, 350: 104,000 a week in March 2026, 400,000 in April, 700,000 in January 2027. That was 1.6 to 2.7% of a member's income, more than the 0.4 to 0.6% first
  worked out here, which left funding out. The AI stops adding funding at 10%. All 23 paid in full, with Croatia and Slovakia, which joined in the year, and France 12 to 13% of it.
- **Members want their seats**, by what a seat is worth (35), a place on the list (20), years of membership (up to 30) and relations. Hungary's relations are the worst of the 23, and
  still not below 0 on average.

## ITER

Added January 1, 2027, on the main mod's joint projects, which may begin before their technology is known ([joint_projects.md](../../../docs/systems/mod_systems/joint_projects.md)). Played in test game 37, but for its new pace.

- **Members:** seven signed in November 2006. The European Union sits here as its 27 countries, with Romania and Bulgaria since 2007 and Croatia since 2013. Switzerland took part until 2020 and is
  back from January 1, 2026 [22]. Britain left with Euratom and decided in 2024 not to return [23], so it has no seat. Nobody else may join but by a vote of all.
- **In Provence**, where Cadarache lies, with France as host. The vote on the host is long over: a quarter of the bill is paid.
- **The bill** is 10 million pounds: the main mod's 10,000 construction at 1,000 each, France's price as the campaign opens. It is written out because France's GDP, which that price reads, is still 0 then.
- **Three fifths are paid** (a judgment). No count of the whole was found: the United States has made over 54% of its parts [24], and Europe had 65% of its credits by the end of 2023 [25].
- **Who paid:** Europe 45.4% and each of the other six 9.1% [23]. France gives about a fifth of Europe's part as host [25]; the rest comes from the EU's budget, so it is shared here by the size of each economy.
  What Switzerland paid until 2020 isn't counted.
- **Research so far:** two of the four steps toward Fusion Power, 1.5 to 7.5% of it, for the seven members that know Directed Energy Defenses ([research_method.md](research_method.md)).
- **Embargoes don't count in it.** The United States, Germany and Japan have one on Russia, which would have made the AI's Russia leave at once. In reality it stays and delivers.
  The main mod's `te_io_heeds_embargoes`, new with this, leaves out the collider and the reactor beside the Red Cross.
- **They want their seats:** by the start's relations every member is at about 30 or more, India and Russia lowest.
- **When it opens:** not before 2034, when operation is to begin [23]. The main mod spreads a whole bill over four years, which would have had the four million left paid by the autumn of 2027 (test
  game 37 had paid 2.3 million of it by January 2027). So `te_io_jpn` spreads this one over 20 years, half a million a year: about the pace so far, and eight more years. It needs France to have Fusion Power
  too, over six years of its research. Everyone pays by the size of its economy, France double as host, and an AI less only once it owes over half its credit limit. In game 37 all 34 paid.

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
| February 1, 2026 | `TE_SELF_CHECK modern_start_nato_open`, `_csto_open`, `_asean_open`, `_african_union_open`, `_anzus_open`, `_five_eyes_open`, `_gulf_cooperation_council_open`, `_mercosur_open`, `_rcep_open`, `_red_cross_open`, `_space_agency_open`, `_iter_open` | OK | `TE_MODERN_START organization <code> lost` names who has no seat. 901 is NATO, 902 the CSTO, 903 ASEAN, 904 the African Union, 909 ANZUS, 910 Five Eyes, 906 the Gulf Cooperation Council, 913 Mercosur, 914 RCEP, 701 the Red Cross, 1201 the European Space Agency, 915 ITER |
| February 1, 2026 | `TE_SELF_CHECK modern_start_anzus` | OK: the United States owes New Zealand nothing | `te_io_duty_suspend` found no seat to mark |
| April 1, 2026 | `TE_SELF_CHECK modern_start_five_eyes` | OK, with five `TE_MODERN_START five_eyes` lines: influence left above 0, and capacity above 0 | The line with capacity 0 names who has no bonus. Influence near 0: such a member may leave, so lower `SEAT_INFLUENCE` for it |
| April 1, 2026 | `TE_SELF_CHECK modern_start_newer_organizations` | OK, with five `TE_MODERN_START seat_influence` lines well above 0 | A bonus is missing in Kuwait or Brazil: the second purpose was lost in the draft, or `te_io_refresh` didn't run. No host: Switzerland is at war |
| April 1, 2026 | `TE_SELF_CHECK modern_start_space_agency` | OK, with a `TE_MODERN_START space_agency` line for the bill, about 400,000 a week in game 37, `paying=23` or more, and `host_part` about 0.13 | No program in France: the AI closed it for want of money. Then the agency should move to another host (`TE_ORGANIZATIONS agency_host`) |
| April 1, 2026 | `TE_SELF_CHECK modern_start_iter` | OK, and the `TE_MODERN_START iter` line has about 6,080,000 paid of 10,000,000, with some 95 months left | 6,400,000 and 18 months, as in game 37: `te_io_jpn` isn't read |
| January 1, 2027 | `TE_MODERN_START iter` and `iter_paying` | About 6,460,000 paid, 34 members and `paying=34` or near it | The same sum as in April: `te_io_jp_collect` didn't run. Fewer paying: those members owe over half their credit limit. Fewer members: see `iter_hold`, Russia first |
| January 1, 2027 | `TE_SELF_CHECK modern_start_iter_paid` | OK: France has paid since April, by `iter_host` some 20,000 | France is deep in debt, or no longer hosts |
| Once 7,500,000 is paid, about 2029 | `TE_ORGANIZATIONS project_research` with quarter=3 | Members' Fusion Power moves on | The start's two quarters weren't counted as given, if quarter=1 or 2 appears |
| A month after members first pay | `TE_SELF_CHECK te_io_agency_repaid` | OK, ratio near 1 | The main mod's own check, `docs/testing/organizations-playtest.md` |
| January 1, 2027 | `TE_MODERN_START space_agency` | `paying` is 23 still, or near it, and France has its program | A missing `pays` line names who stopped: its debt has passed half its credit limit, or it left. `host_part` says what that costs France |
| Any time | `TE_ORGANIZATIONS agency_motion`, `agency_host`, and `founded` with purpose 10 | Members vote on a mission or a host now and then. An AI country outside Europe may found an agency of its own | Never seen in a game of the main mod either |
| Any milestone of the agency, as a member that isn't the host | The notice | It names the European Space Agency and says how large our part is | Mended by the main mod since its test, and not seen since |
| February 1, 2026 | `TE_SELF_CHECK modern_start_seats` | OK: Estonia and Egypt pay for their seats and have the bonus | The main mod's `te_io_refresh` didn't run for a member |
| February 1, April 1, January 1, 2027 | `TE_MODERN_START seats_unpaid` | Few lines, and no more each time | Many `authority` lines for NATO's members, each short by less than 50: lower it to level 2 (25 authority) |
| January 1, 2027 | `TE_SELF_CHECK modern_start_nato_hold` and the other eleven | OK | A member left, unless it is gone, a subject, or (NATO and the CSTO) attacked a fellow member: its loyalty was too low, or its influence ran out |
| February 1, April 1, January 1, 2027 | `TE_MODERN_START shared_danger` | 901 (NATO) fears Russia, 40 or more | It fears China, or nobody: nothing is added against Russia, and Finland and Sweden can count on some 21 of 31 |
| A week into any war against a member | `TE_SELF_CHECK modern_start_organization_fights` | OK, one line for each member that fights for another, the United States (`member=USA`) among them | BROKEN: it stood with the victim in the play and isn't in the war. The main mod's `te_io_answer` then needs `join_war` as the war starts |
| Eight days into a war against Britain, France, the United States or the Netherlands, if NATO was called only once it had begun | `TE_SELF_CHECK modern_start_organization_late` | OK | BROKEN: nobody came in. `join_war` in the main mod's `te_io_answer` has never been seen to work for the AI |
| A day after a call | `TE_SELF_CHECK te_io_backers` | OK | The main mod's own check, `docs/testing/organizations-playtest.md` |

No attack on a member may come by itself within a year. All of Estonia's land is home soil, so Russia against Estonia still calls NATO as the play
opens, whatever is demanded. For the late call, have Russia demand a home state of Britain. To force one, open a play by Russia against Estonia as
`docs/testing/probes/organizations_2026_12_28/org_attack.txt` does against Belgium, then let the game run until it is a war or
Russia has backed down. About 27 of 31 should answer, the United States among them (24 for Finland or Sweden).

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
9. https://en.wikipedia.org/wiki/ANZUS
10. https://avalon.law.yale.edu/20th_century/usmu002.asp (the treaty, Articles IV, V, VII and VIII)
11. https://en.wikipedia.org/wiki/Five_Eyes
12. https://en.wikipedia.org/wiki/Gulf_Cooperation_Council
13. https://arabcenterdc.org/resource/israels-attack-on-qatar-and-the-failure-of-gcc-defense-cooperation/
14. https://en.wikipedia.org/wiki/Mercosur
15. https://en.wikipedia.org/wiki/Regional_Comprehensive_Economic_Partnership
16. https://www.icrc.org/en/who-we-are/history/founding
17. https://www.everycrsreport.com/reports/R42993.html
18. https://en.wikipedia.org/wiki/Geneva_Conventions
19. https://www.esa.int/About_Us/Welcome_to_ESA/Member_States_Cooperating_States
20. https://en.wikipedia.org/wiki/Enlargement_of_the_European_Space_Agency
21. https://en.wikipedia.org/wiki/European_Space_Agency
22. https://www.iter.org/node/2270 and https://industryportal.f4e.europa.eu/articles/welcome-back-switzerland-in-f4e
23. https://en.wikipedia.org/wiki/ITER
24. https://usiter.ornl.gov/wp-content/uploads/2026/02/PROJECT_UPDATE_fact_sheet2026_02_17.pdf
25. https://data.consilium.europa.eu/doc/document/ST-13999-2026-INIT/en/pdf
