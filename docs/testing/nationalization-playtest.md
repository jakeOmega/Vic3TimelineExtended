# Nationalization of foreign property: play-test list

What only the game can show of [`nationalization.md`](../systems/mod_systems/nationalization.md). Written 2026-12-25, unplayed. Off by default: set the Nationalization of Foreign Property rule to Expanded first.

## Self-checks

| Line in `debug.log` | When | BROKEN means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN te_nz_transfer` | Three days after a takeover (OK once a game) | `play_opened=0`: the engine refused the Force Nationalization play (first suspects: `can_start_diplomatic_plays_against` in `common/scripted_rules/`, which asks for an interest in the war goal's region and bars members of a bloc that forbids war among them). `play_opened=1`: it was resolved for us and moved less than 90% of the levels | In the script: nothing is owed and the player is sent to vanilla's Nationalize button, open once the treaty is gone. If always BROKEN, the takeover has to become that button: keep notice and answer, and let `te_nz_watch` find what was taken |
| `TE_SELF_CHECK OK\|BROKEN te_nz_ultimatum` | The first month after an ultimatum (OK once a game) | `dp_humiliation` never opened, or ended within the month with no humiliation | The claim goes on as a pressed one. If always BROKEN, open it a day later from a hidden event |

Every takeover writes `TE_NATIONALIZATION country= owner= reply= terms= levels= worth= infamy_before= infamy_play= infamy_now= treaty_ended= date=` (reply blank or 0: found by the watch on vanilla's button).

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | Money and infamy | After a takeover at a third: `infamy_now` is `infamy_before` plus the tooltip's figure (more means the engine charged the play's infamy after the effect that ran it), there is no truce, a sixtieth of the bill leaves the treasury each month and reaches the owner's investment pool, and it stops after 60 months | `te_nz_infamy_fix`, `te_nz_undo_play`, `te_nz_pay_month` |
| 2 | What the AI does | In an observer game to 1900 and one from 1946, count the `TE_NATIONALIZATION` lines: a few a decade, not every country every ten years. What was taken isn't privatized within ten years | `te_nz_ai_from`, `te_nz_ai_chance`; `nationalization_desire` |
| 3 | Vanilla's button | As a player with the entry open and no treaty with an owner, nationalize ten of its levels without compensation: its claim arrives within a month or so. With compensation: nothing | `te_nz_watch` |
| 4 | The ultimatum's end | Backed down or beaten: the whole claim joins the bill. The claimant backed down: the claim goes. Paid while the play runs: the play ends | `te_nz_threat_month`, `te_nz_settle` |
| 5 | A revolution | An owner with a claim or a debt due to it loses to a revolution: the entry names the new government's country and the payments go on | `te_nz_repair_after_civil_war` |
| 6 | Rule switched off mid-game | With a claim, a bill and a boycott open, the entry and its modifiers go within a week or two and nothing more is paid. Switched on again, the entry is back within a month | `te_nz_close`, `te_nz_month` |

## How to run

An observer game with the rule on, about 30 minutes to 1848 or 70 to 85 to 1954 from the 1946 start, reads the self-checks and check 2 from the log. Checks 1 and 3 to 6 need the QA harness: play a country with foreign property (Persia, Mexico), set `te_nz_who` and call `te_nz_order`.
