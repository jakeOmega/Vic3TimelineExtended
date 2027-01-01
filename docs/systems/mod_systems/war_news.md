# War in the News

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A country whose people see it behave worse than its enemy tires of the war (owner, 2026-12-31: "the television brings the war home"). Every figure is a first proposal, and none has been seen in game. Files: `te_war_news_*.txt` in `common/`, `events/te_war_news_events.txt`, the row in `te_air_war_widget.gui`, the buttons in `te_nation_tab.gui`. Tests: `test_war_news.py`. The header of `te_war_news_values.txt` lists the variables (`te_tv_*`).

No game rule of its own: with the air war and Resistance off a country has no Conduct, and nothing happens.

## Conduct

`te_tv_month` runs from the monthly pulse for a country at war, and afterwards until nothing is remembered. `te_tv_own`, 0 to 100, rises by at most 10 a month toward the sum of these and falls by 3:

| Deed | Points | Most |
|---|---|---|
| Civilians its raids killed this month (`te_aw_k_dead` against last month's) | 1 for each 500 | 60 |
| People living under its Reprisals (`te_ins_n_act2`) | 1 for each 250,000 | 40 |
| A raid of its broke open a reactor (`te_tv_opened`, six months) | 20 | 20 |

What enemies remember, `te_tv_shown`, is never under it and fades by 1 a month; each nuclear strike adds 40 (`te_tv_note_strike`). Our own strikes don't count at home, where the nuclear taboo has its own price. `te_tv_held` adds infamy / 5 (at most 20) and 10 for a UN condemnation, stored for the enemy to read.

In one war (`te_tv_foe_score`, root = country, `scope:war`) the enemy's score is the largest `te_tv_held` on the other side, plus 1 for each percent of our country it occupies (at most 30), plus 15 if it started the war. People object by our Conduct less two thirds of that (`te_tv_objection`): the same deeds on both sides leave a third, a clearly worse enemy leaves nothing.

## War Reporting

`te_tv_reporting` is the technologies' `country_te_war_reporting_add` times 1 + `country_te_war_reporting_mult`, at least a tenth of the first and at most 125%.

| Source | Reporting |
|---|---|
| Mass Media, Television Broadcasting, Satellite Communications, Social Media | +20%, +40%, +10%, +30% |
| Outlawed Dissent, Censorship, Protected Speech | -80%, -50%, +25% of that |
| Ministry of Propaganda, State-Controlled Internet, State Secrets | -25%, -20%, -15% of that |
| Freedom of Information, Open Government | +10% of that |

At 100% reporting and full objection:

- **War support:** -0.5 a week in that war, also the most it can cost (`te_tv_support`, the "War in the News" line, [War Support Feeds](war.md#war-support-feeds-114-hook)).
- **Peace movement:** +40% attraction (`te_tv_protest_modifier`), by the war people object to most (`te_tv_obj`).

A rebellion's Long Campaign is felt by the reporting too (`te_tv_campaign_mult`): halved with none, x1 at 50%, x1.5 from 100%.

## Cameras at the Front

The Nation tab's Governance section has the standing order, `te_tv_policy`. Only Ask in Each War, the start, brings an event, `te_tv.1`, once a war, when objection reaches 25 and reporting 10%. Its answer holds for that war (`te_tv_answer`); its last option opens `te_tv.2`, which sets the standing order.

| Order | War Reporting | Price while at war |
|---|---|---|
| Let Them Film | | |
| Send Reporters with the Troops | -25% | 50 authority |
| Keep the Cameras Away | -50% | 100 authority, 5 legitimacy |

`te_tv_apply` is the one site that puts the order and the peace movement's modifier in place; the month and the buttons call it. The order is a variable, so a revolution's winner keeps it.

## AI

An AI country with war support under 50 that pays 0.1 a week or more (`te_tv_ai_tires`) sends no bombers to cities and no longer picks Reprisals for a year (`te_tv_ai_minded`), and gives the cameras an order for the war if it has the authority.
