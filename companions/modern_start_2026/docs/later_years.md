# After the first year

What this start holds in place for a time, and when each hold ends. Worked out on January 1, 2027, from the script and the logs of test games 35 to
37, all of which ended within a year. "Projected" is a straight line from one year's figures. Update the tables when a hold changes.

## When holds end

| Date | What ends | Where | How it ends |
|---|---|---|---|
| March 2026 to January 2028 | the AI's governments: +50 legitimacy and no change of coalition | `te_modern_start_settle_governments` | spread, each on its own day or at its election |
| December 31, 2026 | the US treaty with Ukraine stops binding | `history/treaties/te_modern_start_treaties_aid.txt` | the AI may leave. In test game 29 it was still there in April 2027 |
| December 31, 2027 | the other fourteen treaties with Ukraine, 475,500 a week, stop binding | the same | the AI may leave. All end at the peace, or from January 2028 if it came before |
| each treaty's end | Ukraine's 25 influence for it | `te_modern_start_aid_follows_war` | with the treaty |
| its cause | extra defense in Sudan | `te_modern_start_static_front_follows` | with the peace, or for each side when it learns `unmanned_aerial_vehicles` |
| December 31, 2027 | vanilla's death of an old party leader in an election campaign may come again | `election_leader_death_cooldown` | everywhere, but each only at a campaign |
| its cause | the AI's war support in the two opening wars, up to 20 a month | `te_modern_start_fronts_resolve`, from 2028 `te_modern_start_front_goes_on` | with peace, half the country lost, or from 2028 the attacker's bankruptcy |
| January 1, 2028 | rebellions can't end for lack of anger | `te_modern_start_rebellions_keep` | the earliest end follows six quiet months later |
| January 2028 | the EU takes no new members | `te_df_close_union` | each needs the members' votes |
| January 2028 | five members of the EU wait with the euro | `te_modern_start_keep_own_money` | by their own support and inflation |
| January 2028 | the nine keep their nuclear doctrine | the main mod's 24 months | reviewed twice a year |
| February 1, 2028 | prime ministers put back | `te_modern_start_restore_rulers` | |
| the end of its war | fewer men to draft in Russia, Ukraine and Sudan, and no General Mobilization | `te_modern_start_draft_follows_one` | with the war, whenever that is |
| December 31, 2030 | the AI keeps obsolete ships | `OBSOLETE_SHIP_DISBAND_GRACE_DAYS` | all navies, by vanilla's limits at most 5 ships or 5% at a time |
| December 31, 2030 | Germany's and Britain's influence for embargoes without a cause | `te_modern_start_sanctions` | at once |
| its cause | 23 currencies tied to the euro | `te_modern_start_euro_ties` | each by itself: a currency crisis or a war (the main mod), a quarrel with Germany or a euro far too dear (the game's AI, below -50), or a new government that wants its own money for a year |
| 2031 | the other currencies tied to another | `te_modern_start_money_treaties.txt` | four in February, the dollar's twenty on June 1 stop binding. The AI then leaves only for the same reasons |
| January 1, 2031 | the AI leaves federal and unitary laws alone | `zz_te_modern_start_law_weights.txt` | at once |
| January 2031 | the start's amendments on schools, language and party-led unions can't be repealed | `cooldown = 60` | each by vote, about seven school acts at once. Those on central banks have no date: see "Acts on banks and schools" |
| January 1, 2036 | parties' groups, regional unions, new blocs, arsenals, threats over a war | `te_start_date_triggers.txt`, `te_modern_start_parties.txt`, forces values | see their own documents |
| 2046 | national unions, irredentism, freeing empires, disarming | the same | |

A war goal held since the start is full after about 100 weeks, in December 2027, so what ends at New Year 2028 bears on wars near their end.

## What the first year points to

Test game 37 unless named.

- **Ukraine's credit.** It owed 75 of 92 million on January 1, 2027, with six weeks left on December 16. Its forces cost 3.8 million a week, 0.5 in February. Partners
  paid about 1.5 million, as much as the rule lets them. In games 35 and 36 the same line runs out in August and late 2027.
- **Russia's** runs out between April and August 2028 in all three games (projected).
- **Small countries** run out one by one: about 19 in 2027 and 8 to 10 in each later year (projected). No wave.
- **The financial cycle doesn't move together.** Changes in the 45 largest economies had a correlation of 0.015, and cycles spread from 49 to 51 in February to
  25 to 68. Japan alone has a bubble, and may crash late in 2027 (projected with `scripts/analysis/banking_cycle_sim.py`, which leaves out contagion).
- **People without work** rose from 2.6% to 4.4%, and peasants from 10% to 14% in the United States and 11% to 15% in Germany.

## What to read

`te_modern_start_log_later_quarter` prints the first year's monthly lines each January, April, July and October from April 2027 on, with
`in_default` and `weak_government` lines for countries that can't pay or can't govern (legitimacy under 25). `draft free again` says that one of the two
opening wars has ended for a country. Unplayed.

## Would the ties to the euro hold without a binding date?

By the script, yes. An AI leaves an unbound treaty at an acceptance below -50. A small country in a calm tie is near -15 (`110_currency_peg.txt`: -25, and
10 for a greater partner), before what the game adds for how the two get on. A euro too dear for it takes off 2 a point from 5 points on, 40 at most.
On December 1, 2026 of test game 37 that was 9.9 points for São Tomé, under 1 for three others and nothing for the other nineteen, and confidence
in all 23 ties was between 95 and 100. So the date in 2031 would hardly have untied many, only those with a reason by then, all at once. Look for
`TE_MODERN_START euro tie` and, in the money lines, `tied=0`.

## Acts on banks and schools

In the long test game 60 acts on central banks and schools went in January 2031, the month their five years of protection ended: 30 of 100
on banks, and 30 of 103 on schools. The date only bunched them. The fault was the reason the AI needs:

- **Banks.** The main mod lets the AI drop an inflation target when a powerful group in government dislikes the gold standard, the
  law the act stands for. Trade unions do, and 21 of the 28 countries that dropped one had them in government.
- **Schools.** Any group in government that dislikes public schools is enough, however small. All 29 acts on free tuition and adult education
  went where the Devout were in government.

The main mod has since changed its rule for every start (PR 3571): a government repeals an act only when the groups that dislike the
act's parent law hold over half of its clout. Worked out on the long game's yearly saves, by each group's and its leader's ideologies:

| Acts | In force at the start | Against on February 1, 2026 | Against on January 1, 2031 | New ones in between |
|---|---|---|---|---|
| Inflation target | 114 | 39 | 28 of 88 | 43 |
| Dual mandate | 9 | 6 | 4 of 12 | 5 |
| Free tuition | 51 | 6 | 4 of 51 | 3 |
| Adult education | 51 | 0 | 3 of 49 | 4 |
| Guaranteed places | 2 | 0 | 0 of 3 | 0 |

- **Schools follow the main mod's rule.** One or two new reasons a year is believable. They keep the five years of protection, because six of the
  governments against free tuition on the first day, of the Gulf, Morocco and Iran, have lived with it for years. About seven acts then go in January 2031.
- **Banks don't.** The governments of Britain, Germany and Canada would count as against their own bank's target on the first day, since an
  inflation target stands for the gold standard. So `common/amendments/zz_te_modern_start_acts.txt` keeps its own reason for the two bank acts:
  a powerful group in government against the bank's independence. No government in the six saves had one, so these acts end only in a real turn,
  such as communists coming to power, and they have no date. If the main mod asked about independence too, this file could go.

Not yet played. Look for the number of these acts in a save of 2028: nearly all should still stand.
