# NATO, the CSTO, ASEAN and the African Union

Four real organizations open with the campaign, in the main mod's
[International Organizations](../../../docs/systems/mod_systems/organizations.md). A country can sit in several, beside its one
power bloc. The table is `data/systems/organizations.csv`; `tools/build_systems.py` writes
`te_modern_start_organizations_table.txt` from it, by the main mod's recipe for a start date. **Not played yet.**

| Organization | Purpose | Charter | Members on January 1, 2026 | May join |
|---|---|---|---|---|
| NATO | Defense | Level 3 | 32 [1] | the same |
| CSTO | Defense | Level 2 | 5: Russia, Belarus, Kazakhstan, Kyrgyzstan, Tajikistan. Armenia froze its part in 2024 and stays out [2] | the same |
| ASEAN | Consultation | Level 1 | 11, with East Timor since October 2025 [3] | the same |
| African Union | Consultation | Level 1 | 48, the Sahrawi Republic among them [4] | those, and the seven that were suspended after coups: Burkina Faso, Guinea, Guinea-Bissau, Madagascar, Mali, Niger and Sudan |

Any other country may still apply and is much less welcome.

## Choices

Jake agreed to these on December 27, 2026, from the
[design](https://claude.ai/artifact/TzF31JNqNU1RkKST4i4Zub), except where it says otherwise.

- **A seat costs 50 influence**, for every member alike. By the main mod's own price a NATO seat would cost 245, and 490 for
  a great power.
- **The AI's founding members stay until 2036**, the year of the start's other AI limits. A player may leave at any time. A
  member that attacks another loses its seat, and so does one that loses its own foreign policy.
- **NATO's allies answer a call with near-certain odds, 95% at best.** That takes charter level 3, which costs each member 50
  authority. At level 2, the CSTO's, a member on good terms (50) with the victim and bad (-50) with the attacker answers four
  times in five.
- **The defense treaties stay beside NATO and the CSTO** until a game shows that members who answer a call go on to fight.
  An ally with a treaty is called by that and not by the organization. Once it is shown, the 31 treaties of the United States
  with its allies in NATO and Russia's four can go: each costs both sides 100 influence before any increases, and about 200 by the
  main mod's estimate.
- **Who stands first** (a choice of this file): the game wants one founder. The United States and Russia lead theirs. Indonesia
  is ASEAN's largest member, and Ethiopia the African Union's seat.
- **The AI may found others** as in any game, up to four for each purpose.

Later, if these hold: BRICS, the Gulf Cooperation Council, the Arab League and the Alliance of Sahel States. The main mod has names
for all four.

## What the first game should watch

All of these are lines in `debug.log`.

| When | Line | Right | Otherwise |
|---|---|---|---|
| February 1, 2026 | `TE_SELF_CHECK modern_start_nato_open`, `_csto_open`, `_asean_open`, `_african_union_open` | OK | `TE_MODERN_START organization <code> lost` names who has no seat. 901 is NATO, 902 the CSTO, 903 ASEAN, 904 the African Union |
| February 1, 2026 | `TE_SELF_CHECK modern_start_seats` | OK: Estonia and Egypt pay for their seats and have the bonus | The main mod's `te_io_refresh` didn't run for a member |
| February 1, April 1, January 1, 2027 | `TE_MODERN_START seats_unpaid` | Few lines, and no more each time | Many `authority` lines for NATO's members: lower it to level 2 (25 authority, 80% instead of 95%) |
| January 1, 2027 | `TE_SELF_CHECK modern_start_nato_hold` and the other three | OK | A member left although it should be held, unless it is gone, a subject, or attacked a fellow member |
| A week into any war against a member | `TE_SELF_CHECK modern_start_organization_fights` | OK, one line for each member that fights for another without a treaty | BROKEN: it stood with the victim in the play and isn't in the war. The main mod's `te_io_answer` then needs `join_war` as the war starts |
| A day after a call | `TE_SELF_CHECK te_io_backers` | OK | The main mod's own check, `docs/testing/organizations-playtest.md` |

No attack on a member may come by itself within a year. To force one, open a play by Russia against Estonia as
`docs/testing/probes/organizations_2026_12_28/org_attack.txt` does against Belgium, then let the game run until it is a war or
Russia has backed down. Poland and Germany should answer, and the United States comes by its treaty.

Worth a look on the screen: the window from the Nation tab lists all four by name, playing a member that isn't the founder (Poland)
brings no invitation on the first day, and memory at the same date is no higher than in the run before.

## Sources

1. https://en.wikipedia.org/wiki/Member_states_of_NATO
2. https://en.wikipedia.org/wiki/Collective_Security_Treaty_Organization
3. https://en.wikipedia.org/wiki/ASEAN
4. https://en.wikipedia.org/wiki/Member_states_of_the_African_Union. Guinea's suspension ended in January 2026; the page gives no day
