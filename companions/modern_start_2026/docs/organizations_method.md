# NATO, the CSTO, ASEAN and the African Union

Four real organizations open with the campaign, in the main mod's
[International Organizations](../../../docs/systems/mod_systems/organizations.md). A country can sit in several, beside its one
power bloc. The table is `data/systems/organizations.csv`; `tools/build_systems.py` writes
`te_modern_start_organizations_table.txt` from it, by the main mod's recipe for a start date. First played in the twentieth test
game, January to December 2026: see "What the first game showed".

| Organization | Purpose | Shared authority | Members on January 1, 2026 | May join |
|---|---|---|---|---|
| NATO | Defense | 50 from each member | 32 [1] | the same |
| CSTO | Defense | 25 | 5: Russia, Belarus, Kazakhstan, Kyrgyzstan, Tajikistan. Armenia froze its part in 2024 and stays out [2] | the same |
| ASEAN | Consultation | None | 11, with East Timor since October 2025 [3] | the same |
| African Union | Consultation | None | 48, the Sahrawi Republic among them [4] | those, and the seven that were suspended after coups: Burkina Faso, Guinea, Guinea-Bissau, Madagascar, Mali, Niger and Sudan |

Any other country may still apply and is much less welcome.

The main mod turned its charter into rules on December 28. `level` in the table is still read (`te_io_charter_end`): 1 to 3 are the rule
Shared Authority at none, 25 and 50, and from 2 on staying out of a call costs what it did. Where this file says charter level, read that.

## Choices

Jake agreed to these on December 27, 2026, from the
[design](https://claude.ai/artifact/TzF31JNqNU1RkKST4i4Zub), except where it says otherwise.

- **A seat costs 50 influence**, for every member alike. By the main mod's own price a NATO seat would cost 245, and 490 for
  a great power.
- **The AI's founding members stay until 2036**, the year of the start's other AI limits. A player may leave at any time. A
  member that attacks another loses its seat, and so does one that loses its own foreign policy.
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
  main mod's rule. They were at war in September, and by December it had 5.9 million more people, about as many as Liberia has.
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
| January 1, 2027 | `TE_SELF_CHECK modern_start_nato_hold` and the other three | OK | A member left although it should be held, unless it is gone, a subject, or attacked a fellow member |
| A week into any war against a member | `TE_SELF_CHECK modern_start_organization_fights` | OK, one line for each member that fights for another, the United States (`member=USA`) among them | BROKEN: it stood with the victim in the play and isn't in the war. The main mod's `te_io_answer` then needs `join_war` as the war starts |
| A day after a call | `TE_SELF_CHECK te_io_backers` | OK | The main mod's own check, `docs/testing/organizations-playtest.md` |

No attack on a member may come by itself within a year. To force one, open a play by Russia against Estonia as
`docs/testing/probes/organizations_2026_12_28/org_attack.txt` does against Belgium, then let the game run until it is a war or
Russia has backed down. All but one or two should answer, the United States among them.

Worth a look on the screen: the window from the Nation tab lists all four by name, playing a member that isn't the founder (Poland)
brings no invitation on the first day, and memory at the same date is no higher than in the run before.

## Sources

1. https://en.wikipedia.org/wiki/Member_states_of_NATO
2. https://en.wikipedia.org/wiki/Collective_Security_Treaty_Organization
3. https://en.wikipedia.org/wiki/ASEAN
4. https://en.wikipedia.org/wiki/Member_states_of_the_African_Union. Guinea's suspension ended in January 2026; the page gives no day
