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

## Every topic's terms, on four surfaces (2026-10-16)

Each topic has one terms text, `je_un_terms_<topic>`, shown in four places (docs/systems/journal_entry_systems.md,
"Terms tooltips"). Two of the four rest on patterns that are proven separately but not in this combination: a
`tooltip = "<key>"` whose loc carries a `SelectLocalization` and several `GetStaticModifier(...).GetDesc` lists, and a
tagged hover (`#tooltippable;tooltip:[GetPlayer.GetTooltipTag],<key>`) on a proposal row's title.

| Check | Expect | If it fails |
|---|---|---|
| **Agency icons.** Hover UNESCO, the IAEA and the ICJ in the overview, before and after they are founded. | The agency's name, "Founded." or "Not yet founded.", then its convention's terms with each modifier's effects listed. The ICJ says it has no effects of its own. | A blank or raw tooltip means the direct loc key does not render `SelectLocalization` there: go back to `Concatenate( Localize(...), SelectLocalization(...) )` in `gui/journal_entry_widgets/un_overview_widget.gui` for the name and status, and give the terms a second line. |
| **Proposal titles.** Hover the title of a convention (Cultural Heritage Program), a member topic (Condemnation of Aggression) and a reform in Table a Resolution. | The topic's terms, each modifier's effects, the shared outcomes and, for a convention, when the docket raises it. | Plain text with no effect lists means the tagged form failed on that row; a raw `je_un_chamber_propose_topic_*_tt` means the hover key did not resolve. |
| **The card.** With a resolution in session, hover **Its terms** at the end of the If it carries line, and again after a veto. | The same terms, with the shared outcomes under them. | A word that does not hover: check `je_un_chamber_conseq_<tag>`. |
| **Our Obligations.** As a party to a convention, hover its name. | Its full terms, not only the member modifier. | Only the member modifier means the old `je_un_chamber_conv_<key>_tt` loaded from a stale copy (search `te_unused_l_english.yml`). |
| **Length.** Hover the longest: Decolonization Resolution, Request a Peacekeeping Deployment, Charter Reform II. | The tooltip fits the screen at 1080p. | Too tall: move the shared outcomes (`$je_un_terms_common$`) off the proposal titles and keep them on the card only. |
| **UNESCO in play.** With UNESCO in force, occupy a state with a Grand Monument and carry it off. | The infamy the trophy row shows is twice the figure without UNESCO, matching the agency's tooltip. | A mismatch means `gm_trophy_values.txt` and `je_un_terms_heritage` disagree: `test_un_terms_tooltips.py` should have caught it. |

## What a carried resolution does to the members (2026-10-16)

The same PR fixed seven things the terms audit found the script doing against its own design
(`test_un_vote_consequences.py` pins each offline). What only the game shows:

| Check | Expect | If it fails |
|---|---|---|
| **A held veto.** Vote against a sanctions resolution, have a permanent member veto it, and let it carry in its voluntary form. | `un_vote.3` says the veto left nothing binding; Accept shows no standing gain, and Denounce and stand with the target shows +25 relations with the target, −20 with the proposer and infamy, but no standing loss or defiance record. | A standing line means `un_res_vetoed` was gone by `un_vote.3`: check where `un_vote_effects.txt` removes it. |
| **Standing with the accused.** Vote against a condemnation of another country and let it carry. | `un_vote.3` offers Accept and "Denounce it and stand with X", naming the condemned country; the tooltip shows +25 relations with it beside the costs. | The name is blank: `scope:un_vote_target` wasn't saved by the event's `immediate` when the option name rendered. |
| **Nothing to refuse.** Vote against a charter reform, or as a minor power against an aid request, or against a condemnation of ourselves, and let it carry. | One option, "Very well.", and the description says there is nothing to accept or refuse. | Accept and Denounce both show: `un_vote_3_can_refuse` held where it should not. |
| **Peacekeeping pledges.** As a major power in the Peacekeeping programme, refuse a carried full deployment; as another, pledge to one. | The refuser's End Peacekeeping button stays as it was; the pledger gains Peacekeeping Commitment Active (one copy) and cannot end the programme for ten years. | Two copies of the commitment mean the remove before the add in `un_vote_apply_resolution_compliance` did not take. |
| **Bloc leverage.** As a bloc leader, vote for a peacekeeping request that a veto cuts to observers. | No +50 leverage over the requester. | Leverage means the limit in `un_vote_apply_resolution_compliance` lost `un_resolution_peacekeeping_full`. |
| **Sanctions against us.** Be the target of sanctions and vote for them. | When they carry, the proposer gets no Sanctions Enforcer modifier and can table sanctions again. | An enforcer modifier means `un_res_target_accepted` was not set on the resolution: check `un_vote_cast_yes`. |
| **Expulsion, mandate or referral against us.** Vote for it as its target. | The option reads as an ordinary vote in favour, and no Self-Corrected modifier appears. | "We accept the resolution." means `un_vote.1` option A's name does not read `un_resolution_target_may_accept`. |
| **Decolonization pressure.** Hold an overseas colony when the declaration carries, having cracked down on intellectuals beforehand. | Both Anti-Colonial Backlash and Decolonisation Declaration: International Pressure, each with its own description. | Backlash alone means `un_vote.2` still reads the crackdown's modifier. |

## Lifting sanctions (2026-10-16)

The petition to lift sanctions and the regime's monthly upkeep (docs/systems/un_redesign_design.md §0.12a). Found the
UN with `event te_debug_un.1`, then have a major power table International Sanctions against a rival whose case
strength is 50 or more, and let it carry.

| Check | Expect | If it fails |
|---|---|---|
| **The row.** Under sanctions, open Propose a Resolution. | Lift the Sanctions Against Us shows the enforcer's name and the months in force, and tables. Not under sanctions, it says No Case. | A blank name: `je_un_chamber_propose_preview_lift_sanctions` lost `scope:un_lift_sanctions_enforcer`; check `un_lift_sanctions_chamber_preview`. |
| **A carried petition.** Let one carry. | The modifier and the Assembly's embargoes are gone, and the enforcer's Propose Sanctions row opens again. | The enforcer still blocked: `un_sanctions_lift_regime` did not reach `var:un_sanctions_enforced_by`. |
| **A veto.** Petition against an AI permanent-member enforcer, once while it is your rival and once after the rivalry has ended and relations are above Cold. | It vetoes the first and not the second; a vetoed petition says it was blocked and the sanctions stay. | A veto in the second case: `un_lift_sanctions_ill_disposed` is missing from `un_vote_ai_should_veto`. |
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
| **Own motion.** As a Neutral member that is not a great power, hover Propose on a convention row (Cultural Heritage Program) in Table a Resolution. | General Assembly Resolution Participant for 1825 days, UN Request Cooldown for 3650 days, Sponsoring a UN Resolution for 730 days. | "for 0 days" on the cost: a bare script value reads as 0 as well; write `730` in `un_propose_sponsor_cost`. Every rung listed: the tooltip shows each `else_if`; wrap each ladder in a `custom_tooltip` naming the duration. |
| **The pace.** The same as a great power at Respected, at Exemplary, and as an ordinary member at Disgraced. | 776 and 1551 days; 639 and 1278; 2738 and 5475. | The wrong rung: compare `un_propose_pace_mult` with the bands in `un_propose_effects.txt` (`test_un_propose_pace.py` checks the arithmetic). |
| **The docket's appeal.** `un_events.2`, An Appeal to the Assembly. | The condemnation option shows General Assembly Resolution Participant for the pace's days; the sanctions option shows it and UN Request Cooldown. | As above. |
| **They run.** Table on our own motion, then look at the country's modifiers a month later. | Both marks are there and expire about five and ten years on (less for a great power); a second own-motion proposal stays greyed until the cooldown ends. | Gone at once or never expiring: report it, with the modifier's expiry from the tooltip. |
| **The World Court's windows.** Have a ruling defied, and another found for the holder. | A year on, the claimant may still move for a military mandate over the region without the case of 60 (ten years in all), and a war goal against the region still costs it extra infamy (twenty). | Gone at once: `set_variable` reads a bare script value as 0; write `3650` / `7300` at the four sites in `un_justice_effects.txt`. |

## A motion to expel weighed on its own case (2026-10-24)

A motion to expel no longer carries on the habit of consensus: every member but the target adds the case for expulsion
(veto record, less standing and service) to its lean, and a proposer next in line for the seat costs it 5
(docs/systems/journal_entry_systems.md, "Expulsion Vote"). Quick setup: `event te_debug_un.1`, then veto a binding
resolution as a permanent member.

| Check | Expect | If it fails |
|---|---|---|
| **Our Record.** After the veto, open Our Record (and again as a member that holds no seat: no block). | An Our Permanent Seat block: Veto record 5, and Case for expelling us with our standing and service; its hover lists the three parts with numbers. | No block: the `un_disp_veto_record` row's `visible` failed. A hover with raw `[JournalEntry...]` text: the row tooltip has no journal-entry context; move the figures into the row's own text. |
| **The record fades.** Twelve months on. | About 4.75. | Unchanged or gone: check `un_veto_record_monthly_update` runs from `un_dossier_monthly_update`. |
| **The propose row.** As another great power with no seat, open Table a Resolution. | Motion to Expel names the vetoer with the strongest case and shows Case for expulsion with its parts; when we are the great power with the most prestige that holds no seat, also The seat: we are next in line. | The seat line never shows, or shows for a power that is not first: `un_expulsion_next_in_line` (`prestige > prev.prestige` in an `any_country`) misread; compare the Security Council's in-line list. |
| **The vote.** Table it, then read our lean under the resolution and the Delegations list. | The habit of consensus reads +0 (none on a motion to expel); the case against the target equals the case shown when tabled; a proposer next in line reads 5 less in "ties to the proposer". A neutral Assembly against an Exemplary vetoer that hosts the headquarters leans against. | Consensus still +10: `un_lean_consensus` did not read the topic. The grounds line's "stood at" equal to Our Record's Case strength (never negative) instead of the case for expulsion: `un_resolution_open` could not read the new container's tag; set `un_res_case` in `un_propose_expulsion_effect` instead. |

## The panels after the GUI audit (2026-10-27)

The UN slice of the 2026-10-27 GUI and localization audit (docs/audits/gui_audit/un.md, UN-1 to UN-26). Every journal
entry button is the AI's now (`is_ai = yes` in its `visible`, Banking's pattern), and a human acts through scripted
GUIs that mirror the buttons word for word (`common/scripted_guis/un_action_sguis.txt`, `test_un_actions.py`). Quick
setup: `event te_debug_un.1`, and play a major power. No item here rests on a script fact a `TE_SELF_CHECK` line could
check: each is about what the panel draws.

| Check | Expect | If it fails |
|---|---|---|
| **The AI still acts.** Run five years as an observer. | AI members join, withhold and pay dues, join programs and champion or undermine the order as before: the counts in Programmes and Conventions and the champions list move. | Frozen counts: `is_ai = yes` hid the buttons from the AI as well; check `je_united_nations.txt`'s buttons against `banking_alt_economy_buttons.txt`. |
| **No grid for us.** Open the journal entry as a human. | No button grid under the entry; the UN tab has no Actions section. | A grid: a button lost its `is_ai = yes` (`test_un_actions.py` should have failed). |
| **The overview cells.** Before founding, as a member, during a vote and after voting. | Membership, with Found, Join or an armed Leave in the row under the grid of cells (Leave asks Confirm or Think Again); the session cell says Vote due in red, then Voted for or against; Our Motions says how many are ready or the months to wait; the words are not cut off. | A blank cell: its display code (`un_overview_display_values.txt`) is never set; an elided word: shorten it (`test_un_widths.py` budgets at 8.6 a character). |
| **The inline controls.** Hover a greyed Withhold Our Dues, Pledge Grain, Fund Development, Champion the Order and a programme's Join. | The requirements as requirements (ticks and crosses), then what pressing does, with the modifiers as coloured lines. | Prose instead of modifier lines: the scripted GUI's `effect` tooltip does not print an unwrapped `add_modifier` on the journal entry; wrap it back in `custom_tooltip` with `[GetStaticModifier(...).GetDesc]`. |
| **Our ballot.** With a resolution in session, before and after voting. | Our vote line under the tally, the vote buttons under it, our lean on one row with its terms on hover. | |
| **The proposal list.** Open Propose a Resolution with a convention in force and one topic with a case. | The heading says "(1 ready)" after the next monthly update; the topic is under Ready to Table, the rest under the collapsed No Case Now; the convention in force is in neither, and the intro counts it. A targeted topic with no case names the nearest candidate and the case it needs. | Rows in both lists or neither: `un_chamber_propose_ready_sgui` / `_shelved_sgui` did not receive `op` through `IsValid`. |
| **Our next motion.** Table on our own motion, then look a few months later. | The intro says "Our next motion: in N months", counting down month by month; the overview's Motions cell agrees. | Stuck: `un_propose_wait_monthly` did not run from the entry's pulse. |
| **The mandate from Our Case.** Hold a claim on a state of a country whose case is 60 or more. | Mandates in Force › Our Case has Propose the Mandate, greyed with the same reasons as the list's row. | |
| **Missions.** With a peacekeeping mission in the field, as a major power and as a minor one. | Each row has a progress bar with Month N · ×strength beside it; Send a Contingent hides on an electoral mission and on our own, and a minor power sees one line, "We can send no contingent: …", and no buttons. | A bar at 0 on a mission with progress: the slot's `un_disp_msn_slot_<N>_frac` reads no mission; check `un_mission_in_slot`. |
| **Delegation flags.** A month into a vote. | Each Delegations row starts with its member's flag. | No flags: the mirror (`un_deleg_mirror_flags`) did not run from `un_vote.7`, or `Var('un_deleg_cap_<N>').GetState.GetCountry` does not resolve here as it does for the Security Council's seats. |
| **Mission flags.** Open a mission in one of our states with one contributor (`event te_debug_un.1`, option u); then, as a major power, send a contingent to another country's mission and bring it home. | Under the row's progress bar, "Contributors:" and a flag for each, largest economy first, each naming its country on hover; ours appears as soon as we send a contingent and goes when we withdraw. Past eight contributors the row ends "+N", with its hover. The row's text names no contributor, only "The Standing UN Force serves in it." while the Force stands; ended missions, below, still list theirs by name. | A "+N" where flags should be: the mirror (`un_mission_mirror_flags`) has not run since the change or the load; it runs at every join, withdrawal, opening and close, and monthly. No flags and no "+N": `un_disp_msn_slot_<N>_contributors` finds no mission in the slot. A blank flag: `Var('un_msn_cap_<N>_<K>').GetState.GetCountry` does not resolve here as it does for the Security Council's seats. |
| **The archive.** Open Resolutions on the Record. | One row per resolution, newest first, its title and how it ended; the rest of its card on hover. Voting Details still lists the ballots, without the pledge caveat on each. | A blank hover: `un_chamber_history_card_row_sgui` did not receive `op` in a tooltip. |
| **Type sizes.** Look at the panels at 1080p. | Rows, buttons and notes at 17, subheadings at 20, the overview at 16; nothing elided. | |

## The GUI audit backlog: agency hovers, modifier lines, hidden guards (2026-10-27)

The four #1213 audits went into CI with their backlog fixed. Three UN changes rest on the game.

| Check | Expect | If it fails |
|---|---|---|
| **Agency icons, one hover further.** Hover ITLOS and UNESCO in the overview, wait for the tooltip to lock, then hover **Its terms**. | The agency's name and Founded or Not yet founded, then an underlined Its terms whose hover is the convention's terms, every modifier listed. This replaces the first section's Agency icons row. | No nested hover inside the icon's tooltip: splice the terms back (`$je_un_terms_<key>$` in `je_un_ov_agency_<agency>_tt`) and tag the keys `long_tooltip`. |
| **Veto and Charter Reform.** Hover Veto on a binding resolution, and Propose on Charter Reform. | Under the text, the engine's own lines: Veto Backlash and Diplomatic Isolation After Veto for the veto, UN Reform Champion for the proposal, each with its duration. | No lines: the vote's tooltip hides an `add_modifier` outside a `custom_tooltip` here; put it back with `[GetStaticModifier(...).GetDesc]` in the text. |
| **No raw guards.** Hover Join, Found, Withhold and Pay Dues, Pledge Grain and a mission's Send a Contingent, pressable and greyed. | No line reads a variable name (`un_founded`, `un_fr_pledged`, `un_mission_registry`); a greyed one shows only worded requirements. | A raw line: a test outside `hidden_trigger`, which `button_reason_audit.py` should have caught. A greyed button with every line ticked: a hidden test failed; say it in a `custom_tooltip` instead. |

## The vote event: in the ninth month, once, decide later by default (2026-11-03)

`un_vote.1` now reaches each human member once, in the ninth month of the session (`un_resolutions_monthly_update` at `un_res_months` = 9; it was 30 days in), and its default option is "We will decide later." (it was the vote in favor). It is no longer re-sent at months 9 and 11.

| Check | Expect | If it fails |
|---|---|---|
| **When it arrives.** Let an AI member propose a resolution and don't vote. | No vote event in the first eight months; it arrives in the ninth, with the chamber's lean figures current. Voting in the chamber before then means it never arrives. | It never arrives: `scope:un_resolution` didn't reach the event from the monthly update (the saved scope is set just above the send, as the old month 9 and 11 re-send had it). |
| **Letting it time out.** With auto-pause on events off, let it expire. | The chamber still shows us as not having voted; no vote in favor was cast. | A yes vote on the record: the engine ignored `default_option` on a triggered option (`trigger = { is_ai = no }`); drop the option's trigger, since `ai_chance = { base = 0 }` already keeps the AI off it. |
| **Once a resolution.** Decide later, then let the session run to month 12 without voting. | The event does not come back; the chamber's buttons still take a vote until the results. | |

## The sanctions enforcer's choice (2026-11-12)

When sanctions carry, `un_vote.2` makes the proposer the enforcer and, three months on, asks it how strictly to
enforce them (`un_events.5`, Cargo Under Seal). Its trigger reads the enforcer modifier and the target's regime, both
written in the block that queued it, so on the day it was queued the trigger was false, and a delayed event whose
trigger is false when queued seems to be dropped (#1596). It now waits in the hidden `un_events.43`, which has no
trigger and opens `un_events.5` on the day if the regime still stands. Found the UN with `event te_debug_un.1`, then as
a major power table International Sanctions against a rival and let them carry.

| Check | Expect | If it fails |
|---|---|---|
| **The choice arrives.** Wait 90 days after the results. | Cargo Under Seal, naming the sanctioned country, with Enforce, Partial compliance and Quietly profit. Choosing Enforce gives Strict Sanctions Enforcement. | Nothing: check in the console that `un_events.43` ran (it opens nothing if the enforcer modifier or the target's `un_sanctions_target_on` is gone). A blank country name: `scope:sanctioned_country` did not ride from `un_vote.2` through the relay. |
| **Once a regime.** Answer it, then wait out the regime. | No second Cargo Under Seal for the same regime. | A second copy: something other than `un_vote.2` queues `un_events.43` or `un_events.5` (`test_un_lift_sanctions.py` pins one site each). |
| **A lifted regime.** Carry sanctions, then press Lift Ours (Programmes and Conventions) within 90 days. | No Cargo Under Seal. | It arrives: the relay's limit no longer restates `un_events.5`'s trigger. |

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
| **The last booking.** End the war in the eighth month of fighting, or let the order run out. | One more entry for the months since the last booking (−0.5 for two), then the ending's own entry (delivery for an order kept, credibility for one defied). At most five debit entries over a 24-month order. | A second entry of −1.5 or more means the booking did not put the counter back to 0 (`un_ceasefire_book_accrued_debit`). |
| **An order from before the fix.** Load a save with an order already standing. | No debit for that order, and the log line continues until it ends: its counter was never started. Not a regression. | |

## War goals struck one call at a time (2026-11-18, #1892)

The Standing UN Force's strike (`un_force_strike_goal`) and the AI mandate holder's (`un_mandate_strike_goal_type`) made one `remove_war_goal` call per goal type. A call takes the holder's first goal of the type, whatever it targets (`scripting_best_practices.md` § "`remove_war_goal` Takes One Holder's First Goal of a Type, Whatever It Targets"). So a goal of the type against the host's (or the mandate target's) ally, added earlier, was struck and the goal against the protected country stayed. Each strike now repeats the call, at most 30 times, while a goal of the type against the protected country is left. The loop stops only if `play_participant_has_war_goal_of_type_against` sees each removal inside the block, which was measured only for its war twin. The self-check below reads that test again after the loop.

Setup for the Force: found the UN with `event te_debug_un.1`, raise it with option o until it is Supranational, and as a major power table the Standing UN Force and let it carry. Pick a country to be the host, H, that has an ally. `tag H`, take option u for a peacekeeping mission in one of its states, and `tag` back. The self-check reads once a game for each kind of strike, so use a game whose `debug.log` has no `un_strike_goals: strike=force` line yet.

| Check | Expect | If it fails |
|---|---|---|
| **The ally's goal first.** Open a play against H of any type but `dp_conquer_state` (Humiliate, or Return State with a claim). Once H's ally has joined, add a `conquer_state` goal against the ally, then one against H. | Both `conquer_state` goals are gone at once, and A War Goal Struck arrives, saying a goal of the same kind against another country may have gone with them and its infamy has been returned. The play's opening goal stays. `debug.log` has `TE_SELF_CHECK OK un_strike_goals: strike=force type=conquer_state calls=2`. Note our infamy before adding the ally's goal, after it and after the goal on H: the last is 20 below the second (the surcharge given back, #1896). If it is also back to the first, the engine returns a goal's own infamy when the goal is removed. If not, an AI that re-adds a struck goal on H every day pays that goal's infamy every day; file it. | The goal against H stays and the ally's is gone: the deployed `un_force_strike_goal` is the one-call version. Both gone with a BROKEN line: see the self-check row; no infamy comes back then, by design. No infamy back with an OK line: `un_force_collateral_refund_value` read 0, so check `un_strike_chk_calls` is still set when it runs. |

| Line | What it tests | If BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN un_strike_goals` (once a game for each kind, `strike=mandate` and `strike=force`, after its first strike) | Read again after the loop, in the same block, the holder's `play_participant_has_war_goal_of_type_against` finds no goal of the type against the protected country, and the loop stopped before its cap of 30 calls: the test saw each removal at once. The line gives `strike=`, `type=`, `calls=` and the holder's tag. `calls=` above 1 is the case #1892 fixed. | The goals are gone in the game but the line is BROKEN: the play test did not see the removals inside the block. The strike still works, since the goal against the protected country is usually the holder's newest, but the mandate's loop then makes all 30 calls on every strike. Lower the cap if `error.log` shows a line for each empty `remove_war_goal`. A goal of the type against the protected country still there: the holder holds it in a second play, which the test also reads. Look at the holder's plays |

## A goal on the host's subject struck too (2026-12-02, #2138)

A `liberate_subject` or `transfer_subject` goal targets one of the enemy's subjects, not the enemy (`targets_enemy_subject`), so the Standing UN Force's check and strike, which read goals against the play's target, never found one held against the host's subject. Both are now also read against each of the host's direct subjects (`un_force_goal_strikeable_on_subject`, `un_force_strike_subject_goal_type`), as the UN mandate's were in #1899. The setup of "War goals struck one call at a time" above, with a host H that has a subject S (a puppet or a dominion).

| Check | Expect | If it fails |
|---|---|---|
| **A goal to free H's subject.** Open a play against H of any type but `dp_liberate_subject` (Humiliate, or Return State with a claim), then add a Liberate Subject goal on S. | It is gone at once, and A War Goal Struck arrives, naming H and saying the goal was against it or one of its subjects. The play's opening goal stays. Repeat with Transfer Subject on S in a play of any type but `dp_transfer_subject`: the same. | The goal stays and costs the doubled surcharge: the play's target is not H (the engine made S, or H's overlord, the play's target), or `any_direct_subject` from the target did not reach S. Read `TE_SELF_CHECK nd_play_subject_goal` in the same `debug.log`, which says what a play's subject goal is read against. |
