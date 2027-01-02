# Nationalization of foreign property: play-test list

What only the game can show of [`nationalization.md`](../systems/mod_systems/nationalization.md). Off by default: set the Nationalization of Foreign Property rule to Expanded first.

## Played so far

Four games of the new systems from the 1946 start, 2026-12-25: a staged one to April 1948 and three AI ones to January 1956.

- **Works:** `te_nz_transfer` OK (Iraq, 2 levels to 0). The three staged takeovers from America charged what their terms say, and the bills were paid down month by month. A boycott and an ultimatum were both settled within ten weeks. After the switch-off the entries were gone and nothing was paid.
- **In the second game nobody took anything by itself:** four notices in ten years (three of them the Question's), one deal and three withdrawals, with five or six countries at a pressure of 53 to 80. The AI has since given notice more often, and withdrawn less once it wants the property badly.
- **In the third game it did:** six notices (four with no survey yet, so probably the Question's on independence), two takeovers, both from America (the Philippines, 5 levels; France, 448 levels), one deal and three withdrawals. The fourth was much the same: five notices (four at independence), one takeover (Venezuela, 30 levels, from America), one deal, three withdrawals. That is the few a decade that check 2 asks for from 1946; the game from 1836 is still to play.
- **Fixed since:** `te_nz_pressure` unset in `te_nationalization.3` for a country asked the Question on the day of its independence; `te_nz_law_broken` left after the switch-off.
- **Left as it is:** `te_nz_share`, a number nothing reads while the rule is off, stays on about 60 countries.
- **Still open:** `te_nz_ultimatum` (the claims of the first game were settled before a month was out, and no claimant went that far in the later ones), and checks 1 and 3 to 5.

## Self-checks

| Line in `debug.log` | When | BROKEN means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN te_nz_transfer` | Three days after a takeover (OK once a game) | `play_opened=0`: the engine refused the Force Nationalization play (first suspects: `can_start_diplomatic_plays_against` in `common/scripted_rules/`, which asks for an interest in the war goal's region and bars members of a bloc that forbids war among them). `play_opened=1`: it was resolved for us and moved less than 90% of the levels | In the script: nothing is owed and the player is sent to vanilla's Nationalize button, open once the treaty is gone. If always BROKEN, the takeover has to become that button: keep notice and answer, and let `te_nz_watch` find what was taken |
| `TE_SELF_CHECK OK\|BROKEN te_nz_price` | The first notice or decree of the game | `points=0`: `this.type.required_construction` reads nothing on a building. `ratio` under 0.02: vanilla's price is a rate a level, not a construction point, and every price is hundreds of times too low | `points=0`: judge by `worth` over `levels` (some £200,000 to £900,000 a level). A low `ratio`: price the property as `te_nz_who_points` × `te_nz_point_price` |
| `TE_SELF_CHECK OK\|BROKEN te_nz_button` | Five days after the button's price is first raised | `raised` about 1: vanilla's price doesn't read `te_nz_button_price` for an owner outside the bloc (a country with no bloc, perhaps), so the button is still cheap and a decree is too low by `rate` | Have `te_nz_button_in_force` give 1, which puts the decree right, and try `building_nationalization_cost_mult`, which raises home owners' price too |
| `TE_SELF_CHECK OK\|BROKEN te_nz_ultimatum` | The first month after an ultimatum (OK once a game) | `dp_humiliation` never opened, or ended within the month with no humiliation | The claim goes on as a pressed one. If always BROKEN, open it a day later from a hidden event |

Every window that opens writes `TE_NZ_WINDOW country= why= date=`, every notice `TE_NZ_NOTICE country= owner= cause= investing= date=` (codes: `nationalization.md` § What Sets It Off), and every matter that ends without a takeover `TE_NZ_END how= country= owner= reply= cause= date=` (`deal`, `withdrawn`, a lapsed decree included, or `dropped`). Every takeover writes `TE_NATIONALIZATION country= owner= reply= terms= levels= worth= infamy_before= infamy_play= infamy_now= treaty_ended= date=` (reply blank or 0: found by the watch on vanilla's button).

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | Money and infamy | After a takeover at a third: `infamy_now` is `infamy_before` plus the tooltip's figure (more means the engine charged the play's infamy after the effect that ran it), there is no truce, a sixtieth of the bill leaves the treasury each month and reaches the owner's investment pool, and it stops after 60 months | `te_nz_infamy_fix`, `te_nz_undo_play`, `te_nz_pay_month` |
| 2 | What the AI does | In an observer game to 1900 and one from 1946, count the `TE_NATIONALIZATION` and `TE_NZ_NOTICE` lines: a few takeovers a decade, not every country every ten years. Since 2027-01-01 a notice needs an occasion: nearly all should have a cause of 1 to 6, some 7 to 9, hardly any 10, and 0 never from an AI. None at all in a decade with several windows means the chance is too low. **Played 1836 to 1890, 2027-01-02:** five notices and no takeover, so the chance after a change was doubled and a notice is withdrawn less often; the next long game should show about one notice in five years after 1860, and some takeovers. Since 2026-12-28 the full price is about twice what it was, so expect more takeovers at a third (`terms=2`) and fewer at the full value. What was taken isn't privatized within ten years | `te_nz_ai_from`, `te_nz_ai_upheaval`, `te_nz_ai_trouble`; `nationalization_desire` |
| 3 | Vanilla's button | As a player with the entry open and no treaty with an owner, nationalize ten of its levels without compensation: its claim arrives within a month or so. With compensation: nothing | `te_nz_watch` |
| 4 | The ultimatum's end | Backed down or beaten: the whole claim joins the bill. The claimant backed down: the claim goes. Paid while the play runs: the play ends | `te_nz_threat_month`, `te_nz_settle` |
| 4a | A decree inside a bloc that forbids war, and one against an ally | `te_nz_transfer` OK. The treaty goes before the play opens, so a refused play has spent it | ask `power_bloc_disallow_war_bool` in `te_nz_owner_reachable` |
| 5 | A revolution | An owner with a claim or a debt due to it loses to a revolution: the entry names the new government's country and the payments go on | `te_nz_repair_after_civil_war` |
| 6 | Rule switched off mid-game | With a claim, a bill and a boycott open, the entry and its modifiers go within a week or two, Nationalization at Construction Prices within a month or so, and nothing more is paid. Switched on again, the entry is back within a month | `te_nz_close`, `te_nz_month` |

## How to run

An observer game with the rule on, about 30 minutes to 1848 or 70 to 85 to 1954 from the 1946 start, reads the self-checks and check 2 from the log. Checks 1 and 3 to 6 need the QA harness: play a country with foreign property (Persia, Mexico), set `te_nz_who` and call `te_nz_order`.
