# Nationalization of foreign property: play-test list

What only the game can show of [`nationalization.md`](../systems/mod_systems/nationalization.md). Written 2026-12-25, unplayed. Off by default: set the Nationalization of Foreign Property rule to Expanded first.

## Self-checks

| Line in `debug.log` | When | BROKEN means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN te_nz_transfer` | Three days after a takeover of one owner's property (OK once a game, only if no level was left) | The nationalization play resolved in our favor didn't move the levels | Already in the script: the rebuild runs at once. If it is always BROKEN, drop the play and let `te_nz_transfer` call `te_nz_take_all` |
| `TE_SELF_CHECK OK\|BROKEN te_nz_ultimatum` | The first month after an ultimatum (OK once a game) | `dp_humiliation` never opened, or ended within the month with no humiliation | The claim goes on as a pressed one. If always BROKEN, open it a day later from a hidden event |

Every takeover writes `TE_NATIONALIZATION country= kind= terms= claimant= levels= worth= date=`.

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | Money and levels | After an industry's takeover the buildings are at their old level, on their old methods and all the government's. The payments leave the treasury and reach the owner's investment pool, and stop after 60 months | `te_nz_take_b`, `te_nz_pay_month` |
| 2 | What the AI does | In an observer game to 1900 and one from 1946, count the `TE_NATIONALIZATION` lines: a few a decade, mostly from countries under pressure, not every country every ten years. None of what was taken is privatized within ten years | `te_nz_ai_from`, `te_nz_ai_chance`; `nationalization_desire` |
| 3 | The ultimatum's end | Backed down or beaten: the whole claim joins the bill. The claimant backed down: the claim goes. Paid while the play runs: the play ends | `te_nz_threat_month`, `te_nz_settle` |
| 4 | Rule switched off mid-game | With a claim, a bill and a boycott open, the entry and its modifiers go within a week or two and nothing more is paid. Switched on again, the entry is back within a month | `te_nz_close`, `te_nz_month` |

## How to run

An observer game with the rule on, about 30 minutes to 1848 or 70 to 85 to 1954 from the 1946 start, reads the self-checks and check 2 from the log. Checks 1, 3 and 4 need the QA harness: play a country with foreign property (Persia, Mexico), set `te_nz_kind` and `te_nz_pick` or `te_nz_who`, and call `te_nz_order`.
