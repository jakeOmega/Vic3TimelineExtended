# United Nations tooltips play-test checklist

What the next play-test should look at in the UN panel's tooltips. In-game checks do not gate a merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can
show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The United Nations journal entry, or the UN tab of the Diplomacy panel: the overview's agency
  icons, the General Assembly's Table a Resolution rows, the resolution in session, and Our Obligations.
- **Quick setup.** `event te_debug_un.1` founds the UN and seats the great and major powers, and can have another member
  table a condemnation (`events/te_debug_un_events.txt`). Founding activates each country's entry at the engine's next
  check, within two weeks, and a seat needs an active entry, so run it again two weeks on if the chamber still says
  "non-member".
- **Logs.** Read `debug.log`, not `error.log`. Search it for `Failed parsing localized text`, `je_un_terms_` and
  `je_un_ov_agency_`.

## Lifting sanctions (2026-10-16)

The petition to lift sanctions and the regime's monthly upkeep (docs/systems/un_redesign_design.md §0.12a). Found the
UN with `event te_debug_un.1`, then have a major power table International Sanctions against a rival whose case
strength is 50 or more, and let it carry.

| Check | Expect | If it fails |
|---|---|---|
| **An orphaned regime.** Have the enforcer leave the UN. | The next month the sanctions lapse, with The Sanctions on Us Lapse in the feed. | Still sanctioned: check `un_sanctions_regime_orphaned` on the target. |
| **A revolution.** Let a revolution win in a sanctioned country. | The winner is under the sanctions again within a month. | |

## Proposal durations (2026-10-23)

`add_modifier` reads a duration given as a script value written as a block, or computed, as 0 days: Planned Capital's
option said "for 0 days" (`scripting_best_practices.md`, "Modifier & Cooldown Duration Units"). The proposal pace's two
marks were computed and the sponsor's cost a `{ value = 730 }`. The marks are now a ladder of literals over
`un_propose_pace_mult` (`un_propose_add_sponsor_mark`, `un_propose_add_request_cooldown`), the cost a bare
`un_sponsor_cost_days = 730`, and `modifier_duration_audit` keeps the form out. The World Court's two windows are
`set_variable` lifetimes, made bare too though that form was never seen to fail.

| Check | Expect | If it fails |
|---|---|---|
| **The World Court's windows.** Have a ruling defied, and another found for the holder. | A year on, the claimant may still move for a military mandate over the region without the case of 60 (ten years in all), and a war goal against the region still costs it extra infamy (twenty). | Gone at once: `set_variable` reads a bare script value as 0; write `3650` / `7300` at the four sites in `un_justice_effects.txt`. |

## The panels after the GUI audit (2026-10-27)

The UN slice of the 2026-10-27 GUI and localization audit (docs/audits/gui_audit/un.md, UN-1 to UN-26). Every journal
entry button is the AI's now (`is_ai = yes` in its `visible`, Banking's pattern), and a human acts through scripted
GUIs that mirror the buttons word for word (`common/scripted_guis/un_action_sguis.txt`, `test_un_actions.py`). Quick
setup: `event te_debug_un.1`, and play a major power. No item here rests on a script fact a `TE_SELF_CHECK` line could
check: each is about what the panel draws.

| Check | Expect | If it fails |
|---|---|---|
| **The AI still acts.** Run five years as an observer. | AI members join, withhold and pay dues, join programs and champion or undermine the order as before: the counts in Programmes and Conventions and the champions list move. | Frozen counts: `is_ai = yes` hid the buttons from the AI as well; check `je_united_nations.txt`'s buttons against `banking_alt_economy_buttons.txt`. |
## The vote event: in the ninth month, once, decide later by default (2026-11-03)

`un_vote.1` now reaches each human member once, in the ninth month of the session (`un_resolutions_monthly_update` at `un_res_months` = 9; it was 30 days in), and its default option is "We will decide later." (it was the vote in favor). It is no longer re-sent at months 9 and 11.

| Check | Expect | If it fails |
|---|---|---|
| **Letting it time out.** With auto-pause on events off, let it expire. | The chamber still shows us as not having voted; no vote in favor was cast. | A yes vote on the record: the engine ignored `default_option` on a triggered option (`trigger = { is_ai = no }`); drop the option's trigger, since `ai_chance = { base = 0 }` already keeps the AI off it. |
## The ceasefire order's debit (2026-11-15)

A Binding Ceasefire's order is meant to cost the UN's peace and order 0.25 for each month the aggressor fights on,
booked every six months and when the order ends (docs/systems/un_redesign_design.md §0.12 item 6). It never did: the
month added to a counter nothing had set, and `change_variable` on an unset variable does nothing (#1818, found in the
logs of a 1952 to 1954 order). `un_ceasefire_order_impose` now starts the counter. `test_un_ceasefire_order.py` and
`change_variable_init_audit` hold the script; only a game shows the entry. Found the UN with `event te_debug_un.1`,
raise it with the console event's "Raise the UN one tier" until Charter Reform II is in force, then have a member that
started a war against another member named in a Binding Ceasefire and let it carry without a veto.

**This debit is live for the first time.** The figure is the design's and has never run in a game: an order defied
to the end, 24 months of fighting on, now costs the UN's peace and order up to 6 points (24 × 0.25), in four entries
of −1.5, on a pillar that runs from −20 to 0. Until now it cost nothing. Watch what one or two such orders do to UN
authority in a long game before judging the 0.25; `un_cf_order_debit` in `common/script_values/un_order_values.txt` is
the one number to change.

| Check | Expect | If it fails |
|---|---|---|
| **The first booking.** Let the aggressor fight on for six months under the order. | In the sixth month the authority ledger gains one Peace and Order entry of −1.5, "a war fought on under the Assembly's ceasefire order by" the aggressor. `game.log` has no `change_variable effect [ Variable not of the 'value' scope type. Type: empty ]` line from `un_order_effects.txt`. | The log line is back and no entry: `un_ceasefire_order_impose` no longer sets `un_cf_debit_months`. No line and no entry: `un_cf_order_debit_accrued` read 0 where `un_ledger_entry_on` takes its `POINTS` (a script value that reads the aggressor's variable from the ledger's scope); store the figure in a variable on the aggressor first and pass that. |

## War goals struck one call at a time (2026-11-18, #1892)

The Standing UN Force's strike (`un_force_strike_goal`) and the AI mandate holder's (`un_mandate_strike_goal_type`) made one `remove_war_goal` call per goal type. A call takes the holder's first goal of the type, whatever it targets (`scripting_best_practices.md` § "`remove_war_goal` Takes One Holder's First Goal of a Type, Whatever It Targets"). So a goal of the type against the host's (or the mandate target's) ally, added earlier, was struck and the goal against the protected country stayed. Each strike now repeats the call, at most 30 times, while a goal of the type against the protected country is left. The loop stops only if `play_participant_has_war_goal_of_type_against` sees each removal inside the block, which was measured only for its war twin. The self-check below reads that test again after the loop.

Setup for the Force: found the UN with `event te_debug_un.1`, raise it with option o until it is Supranational, and as a major power table the Standing UN Force and let it carry. Pick a country to be the host, H, that has an ally. `tag H`, take option u for a peacekeeping mission in one of its states, and `tag` back. The self-check reads once a game for each kind of strike, so use a game whose `debug.log` has no `un_strike_goals: strike=force` line yet.

| Check | Expect | If it fails |
|---|---|---|
| **The ally's goal first.** Open a play against H of any type but `dp_conquer_state` (Humiliate, or Return State with a claim). Once H's ally has joined, add a `conquer_state` goal against the ally, then one against H. | Both `conquer_state` goals are gone at once, and A War Goal Struck arrives, saying a goal of the same kind against another country may have gone with them and its infamy has been returned. The play's opening goal stays. `debug.log` has `TE_SELF_CHECK OK un_strike_goals: strike=force type=conquer_state calls=2`. Note our infamy before adding the ally's goal, after it and after the goal on H: the last is 20 below the second (the surcharge given back, #1896). If it is also back to the first, the engine returns a goal's own infamy when the goal is removed. If not, an AI that re-adds a struck goal on H every day pays that goal's infamy every day; file it. | The goal against H stays and the ally's is gone: the deployed `un_force_strike_goal` is the one-call version. Both gone with a BROKEN line: see the self-check row; no infamy comes back then, by design. No infamy back with an OK line: `un_force_collateral_refund_value` read 0, so check `un_strike_chk_calls` is still set when it runs. |

| Line | What it tests | If BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN un_strike_goals` (once a game for each kind, `strike=mandate` and `strike=force`, after its first strike) | Read again after the loop, in the same block, the holder's `play_participant_has_war_goal_of_type_against` finds no goal of the type against the protected country, and the loop stopped before its cap of 30 calls: the test saw each removal at once. The line gives `strike=`, `type=`, `calls=` and the holder's tag. `calls=` above 1 is the case #1892 fixed. | The goals are gone in the game but the line is BROKEN: the play test did not see the removals inside the block. The strike still works, since the goal against the protected country is usually the holder's newest, but the mandate's loop then makes all 30 calls on every strike. Lower the cap if `error.log` shows a line for each empty `remove_war_goal`. A goal of the type against the protected country still there: the holder holds it in a second play, which the test also reads. Look at the holder's plays |
