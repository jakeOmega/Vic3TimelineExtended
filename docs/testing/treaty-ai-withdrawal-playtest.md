# AI withdrawal from costly treaty lines: play-test checklist

What only the game can show of the AI's yearly withdrawal from aid, swap and lender lines (Treaties 2, 2026-12-18;
`docs/systems/mod_systems/treaties.md` § "AI Withdrawal From Costly Lines"). Only checks that could fail without the
player or the log showing it are listed (CLAUDE.md, "Keep the lists short"). Read `debug.log`, not `error.log`.

## Self-checks

| Line | Expect | If BROKEN or never logged |
|---|---|---|
| `TE_SELF_CHECK OK treaty_ai_withdraw` (OK 2026-12-23, AI-only game 1836 to 1935) | Once a game, `lines_after` below `lines_before`. | BROKEN: `withdraw` from an event left the treaty standing; read whether `te_peg.2`'s Break the Peg ends its treaty, and if not, switch both to a `non_fulfillment` the yearly pulse arms. Never logged in a game that ran past 1900: read the `TE_TREATY_AI withdraw` lines below. |

## What the AI does

| Check | Expect | If it fails |
|---|---|---|
| **How often.** (2026-12-23, AI-only game 1836 to 1935: 7 withdrawals, four of them in 1926 to 1928; the oldest line still in force in 1935 was signed in 1880. Still to read past 1950.) Count `TE_TREATY_AI withdraw` lines in a game run to at least 1950, and with `scripts/analysis/save_world_report.py` or the § A7 scan, the oldest AI-held aid, swap and lender lines in a late save. | Some withdrawals each decade once aid spreads; no AI-only line held for more than a few decades past its need; not a wave of withdrawals in one year. | None: the score never reaches 50 (raise `te_tw_need_met_weight`). A wave, or aid ending within a few years of signing everywhere: raise `te_tw_withdraw_threshold`. |
| **Nothing it shouldn't.** For a few logged withdrawals, look at what the treaty held. | No alliance or defensive pact lost; the donor had no strong reason to stay (an ally, a bloc member still in need). | A treaty with articles the donor valued: raise `te_tw_received_keep_weight`'s magnitude. |
| **A player recipient is warned first.** In a game where an AI donor pays the player a line, watch for `te_treaty_ai.3` before any `TE_TREATY_AI withdraw` line naming the player. | The warning a year or more before the withdrawal; never a withdrawal from the player with no warning before it. | The warned list (`te_tw_warned`) isn't kept: read it with the console on the donor. A donor that never leaves the player though its score is past 50 means the list check fails: compare with the AI-only withdrawals. |

## Negotiated amounts (#544)

| Check | Expect | If it fails |
|---|---|---|
| **The AI's own demands and offers carry a sensible amount.** In a long AI run, read the inputs of its Education, Healthcare and Security Aid, Nuclear Program Aid, Debt Receivership, Lender of Last Resort and Forced Disarmament articles from a late save. | Aid levels 1 to 3; Nuclear Program Aid at 1; receiverships at 10; guarantees at 100; army limits near half the disarmed army when signed. The articles are signed about as often as before. | Every amount at its minimum: the AI's `quantity_input_value` isn't read for that article, or its scope differs from `treaty_articles.md`'s (ROOT = the source). None signed at all: the required input isn't filled for a war goal. |
| **A Creditors' Consortium's rescue still makes its receivership treaty.** | `TE_SELF_CHECK OK cc_receivership_treaty`. | `create_treaty` refused `inputs = { { quantity = 10 } }`, vanilla history's form; the treaty-less receivership stands in. |
| **A disarmed AI keeps to its battalion limit.** In a long AI run, read the `TE_INFO army_limit_ai_cut` lines and the disarmed countries' armies in a later save. | Each country's lines run for some months and stop with `over` at 0; its army stays at or under the limit afterwards; its infamy barely moves. | Lines that never stop: the AI rebuilds what is cut, so the INJECT into `wanted_army_size_script_value` isn't read; bar the AI from new barracks over its limit in `INJECT:building_barrack` instead. `over` unchanged from month to month: `create_building` took no level from a scope value; close whole barracks only. |
| **Partner-scaled articles hold steady, and the AI still signs them.** (2026-12-23, AI-only game 1836 to 1935: every multiplier between 0 and 1, 6 Cultural Exchanges and 10 Currency Pegs in 1935; no Intelligence Sharing or Joint Exercises yet, so the pair is still to read.) In a late save of a long AI run, read the multipliers of `te_ta_cultural_exchange`, `te_ta_intelligence_sharing`, `te_ta_joint_exercises` and `te_ta_reserve_currency`, and count the articles. | Every multiplier is between 0 and 1. An intelligence pair's multipliers stay level from month to month. The articles are about as common as before, and mostly with larger partners. | A multiplier that climbs each month: `var:te_ta_intel_pact_ic` isn't taken off the partner's capacity. Far fewer articles: lower `te_ta_ai_partner_offset`. |

## Visa Waiver and UN Mission Support (#546)

| Check | Expect | If it fails |
|---|---|---|
| **A support agreement ends with its mission.** Sign one for a UN mission (state and sum), and let the mission end or close it from the console. | The article breaks within days, the UN Mission Support Payments line leaves the budget within a month, and a new mission in the same state gets no money. | It stands: `scope:article.input_state.var:un_msn_here` isn't readable in `requirement_to_maintain`. It breaks at once after signing: `scope:article_options.input_state` didn't bind the mission (`un_ms_missions` empty on the donor). |
| **Money reaches the mission.** Note the mission's strength before and a month after. | Higher, by half the donor's share of the cap at the need. | Unchanged: `input_state ?= scope:un_ms_state` fails in `un_mission_funding_weekly`. |
| **How often the AI signs them.** (2026-12-23, AI-only game 1836 to 1935: 41 to 45 Visa Waivers in force from 1896 on; UN Mission Support is still to read.) A long AI run's late save. | Some waivers among friends, not one between every pair; some support while missions run. | Everywhere: lower `te_visa_waiver`'s `evaluation_chance`. |
