# Backing a nuclear crisis: joining the threatening side — design

Date: 2026-12-01. Status: approved by the owner, 2026-12-01.

## 1. Intent

A country can be in only one nuclear crisis at a time (`nuclear_crisis_design.md` §0.3, §0.7). That stays. But it locks out a third power that wants to add its weight to a demand already made. The owner's example: Egypt is building a bomb, the proliferation alert (`nuclear_weapon_events.18`) reaches the player, and the player wants to force a pause, but Great Britain has already opened a crisis with Egypt, so the alert offers only the old one-off denunciation. The defending side already has a way in: an armed guarantor of the target lowers its pressure to yield (`nd_yp_protector_value`: −20, or −10 while Recessed, and −15 more once it honours publicly through `nuclear_crisis.20`). The threatening side has nothing.

This adds the mirror: a nuclear power may **back** the issuer's demand. It raises the target's pressure to yield, stakes some of its own credibility on the result, and costs it relations with the target. It does not become a party to the crisis.

## 2. Goals, non-goals, anti-goals

Goals:
- A player backs, or withdraws backing from, any running crisis from a button on its row in **World Crises**.
- The AI backs and withdraws through **hidden AI-only scripted buttons on `je_nuclear_program`**, which call the same effects as the panel's button (owner, 2026-12-01).
- The target's yield pressure gains a part for its backers, shown in the crisis breakdown like every other part.
- A backer shares part of the issuer's credibility gain or loss when the crisis ends.

Non-goals (owner chose "supporter" over "co-issuer", 2026-12-01):
- A backer gets no deadline event, no strike or carry-out option, no talks, no trade, and no concession of its own. The concession is the issuer's demand, unchanged.
- Backing does not take the backer's crisis slot, and the one-crisis-per-country rule is unchanged.
- Backers do not add to the crisis's danger: they cannot launch in this crisis.
- Nothing changes on the defending side.

Anti-goals:
- Backing must not be free: relations with the target, and credibility at stake.
- No ratchet in the AI. Backing ends when the crisis ends (52 weeks at most), and the AI has a withdraw weight.
- No popups for third parties. The opening notices stay feed notifications.

## 3. Approaches considered

1. **A diplomatic action on the target**, plus an option in the proliferation alert. One path for player and AI.
2. **A button on each World Crises row**, with hidden AI-only journal buttons calling the same effects. **Chosen by the owner** (2026-12-01): the most visible for a player, the AI served by the journal entry's buttons as with the programme's funding.
3. **The crisis-opened notice as a popup** with Back / Stay out. Rejected: a popup per crisis for every nuclear power, and backing only at the moment of opening.

## 4. Who may back (owner, 2026-12-01)

`nd_can_back_crisis = { TARGET = <crisis target> }`, read in the backer's scope, each clause a `custom_tooltip` line so a greyed button says which failed:
- the rule is on, and the backer holds warheads (`nd_is_armed`);
- `TARGET` is the target of a running crisis whose pair is intact (`nd_is_crisis_target`, the issuer's `nd_crisis_pair_intact`);
- the backer is neither party to it;
- the backer backs no crisis now (one backing at a time; my call, the variable is simple and it keeps the choice meaningful);
- **a quarrel of its own with the target, or a place on the issuer's side**: `nd_has_crisis_dispute_with = { TARGET }` (any dispute the classifier knows) **or** at war with the target **or** a diplomatic-play enemy of the target in any play (`nd_dispute_play_with` covers only a play the target leads, so a supporter in a play someone else leads needs the plain `is_diplomatic_play_enemy_of`);
- no non-use pledge with the target (`nd_has_nonuse_pledge_with`), as for opening a crisis;
- not the target's protector: the target is not `nd_is_guaranteed_by` the backer (treaty or umbrella), and the backer is neither the target's direct subject nor its overlord (my call);
- not against the issuer: not at war with it and not its enemy in a play;
- it has not withdrawn from this crisis already (`nd_backing_withdrawn_id` ≠ the crisis's id; my call, so backing cannot be toggled for free; see CLAUDE.md "avoid micromanagement").

A backer may be in a crisis of its own with someone else at the same time.

## 5. The record

On the backer only, in variables (a revolution's winner keeps variables, not lists; CLAUDE.md "the winner continues the nation"):
- `nd_backing`: the issuer (country);
- `nd_backing_id`: the crisis's `nd_crisis_id`.

`nd_backs_crisis_of = { ISSUER }` (backer scope) is "`var:nd_backing ?= ISSUER` and `var:nd_backing_id` equals the issuer's `nd_crisis_id`". The issuer keeps no list: whoever needs the backers walks `every_country` with that trigger. The walk runs in the issuer's weekly tick, at a back or withdraw, and at the close. No panel reads it per frame, since the panel reads stored figures.

## 6. Pressure

A new part of the target's yield pressure, `nd_yp_backers_value` (target scope, `scope:nd_issuer` saved), added to both `nd_yield_pressure_value` and `nd_yield_pressure_unstaked_value`, stored by `nd_crisis_refresh_figures` as `nd_yp_backers` beside the other parts, and cleared with them:
- weight W = the sum over valid backers of each one's weight: 1, halved for a backer at Recessed readiness (it threatens at weeks' remove, as a Recessed protector counts half), and halved again for a backer whose own threat against the target would be a bluff (my call after the builder check, following the owner's "soft caps, not eligibility gates": a steep discount, not a ban). The bluff test is `nd_backer_threat_credible = { TARGET }`, the follow-through classifier's tests read in the backer's scope (`nuclear_crisis_effects.txt`, `nd_crisis_classify_follow_through`): credible when none of No First Use (`nd_threat_bluff_nfu`), the Rules of War (`nd_threat_law_permits`) or reach (`nd_reaches_country`) forbids it, and the doctrine backs it (at war with a permitting doctrine, `nd_threat_backed`, or `nd_threat_uncertain`);
- part = `nd_yp_backer_first` (15) × min(W, 1) + `nd_yp_backer_more` (5) × max(0, W − 1), capped at `nd_yp_backers_cap` (25).

The constants sit with the other tuning constants at the top of `nuclear_deterrence_values.txt`. My call on magnitudes: one ready backer moves the target about one band of the AI's yield thresholds (40/60/80), and a ready protector who honours (−35) still outweighs any number of backers (+25); a Recessed one (−25) matches them. The owner may retune.

A back or a withdrawal refreshes the crisis's figures at once (`nd_crisis_refresh_figures` from the issuer, parties saved), so the change shows before the next weekly tick.

## 7. Backing, withdrawing, lapsing, ending

**Back** (`nd_crisis_back = { TARGET }`, backer scope; the panel's button, the AI's button and the alert's option all call it). The body sits behind the click-only marker, as `nd_crisis_open` does, since a button's tooltip walks it every frame. The preview stays outside the marker, so the tooltip shows it.
- relations with the target −15 (between a private warning's −5 and an ultimatum's −20); relations with the issuer +10;
- the taboo ledger takes the private warning's weight (`nd_taboo_ledger_add_weighted = { POINTS = nd_taboo_ledger_warning }`; my call: backing a threat is a threat);
- writes the record and refreshes the figures;
- feed notices to the issuer and to the target naming the backer;
- the log line `TE_NUCLEAR: type=crisis_backed; …` (crisis id, backer, issuer, target).

**Withdraw** (`nd_crisis_unback`, backer scope): credibility −5 and relations with the issuer −10; nothing back from the target. Sets `nd_backing_withdrawn_id`, clears the record, refreshes the figures, sends a notice to the issuer and logs `type=backing_withdrawn`.

**Lapse** (the issuer's weekly tick, `nd_crisis_backers_revalidate`): a backer that no longer holds warheads, is now at war with or a play enemy of the issuer, now protects the target, or has a non-use pledge with it loses its backing at no cost, with a notice. The quarrel is a gate on entry only: a rivalry that ends mid-crisis does not lapse a backer (my call: a public commitment does not dissolve with the reason for it).

**End** (`nd_crisis_backers_settle`, called from `nd_crisis_close` before the records are cleared): every backer of the crisis is cleared. For any outcome but 9 (invalid) it also gets a feed notice with the result and a credibility change through `nd_change_credibility`:

| Outcome | Backer's credibility |
|---|---|
| 1 target yielded, 4 target backed down natively | +5 |
| 2 issuer backed down, 5 issuer's side backed down natively | −5 |
| 8 expired | −3 |
| 3 stand-down, 6 war ended, 7 nuclear use, 10 no clear winner, 11 trade | 0 |

These are half the issuer's, or less (§0.3's table), and no public bonus applies. It's applied at once, not through a notice option (a backer has no outcome notice), so the feed text gives the figure.

**Stale records**: `nd_country_monthly_cleanup` (runs for every country) drops a backing whose issuer no longer owns a crisis with that id. That covers an issuer annexed, a revolution that dropped the crisis, a close that never ran, and the rule switched off (the cleanup already closes the crisis as outcome 9).

## 8. The player's panel

- **World Crises row** (`nd_world_crisis_row`): a fixed-size button slot at the right, "Back" or "Withdraw". The stage and danger columns narrow to make room: 6 + 40 + 4 + 20 + 4 + 40 + 4 + 120 + 4 + 130 + 4 + 84 + 6 ≈ 466 of 480. A new scripted GUI, `nd_world_crisis_back_sgui`, rooted on the panel's country with the row's issuer added as a scope (`AddScope( 'nd_wc_row_issuer', State.GetOwner.MakeScope )`, the `sr_rival` pattern):
  - shown only for the local player (`Country.IsLocalPlayer` in the binding, so National Info and an observer never see it), when the player is not a party and either holds warheads or backs this crisis;
  - valid when backing this one (Withdraw) or when `nd_can_back_crisis` holds (Back); greyed otherwise, the tooltip `IsValidTooltip` + break + `ExecuteTooltip` (style guide rule for greyed buttons);
  - `ai_is_valid = { always = no }`.
- **Row tint**: a crisis we back is tinted like our own, at a lower alpha.
- **Row hover** (`nd_world_crisis_item_detail_sgui`): one line per backer, "Backed by X". Backing is public, so National Info shows it too.
- **Nuclear Crisis section** (our own crisis, either side): a breakdown line for `nd_yp_backers` (`nd_crisis_breakdown_line`), shown when non-zero, like the protector line.
- **The opening notices** (`nd_crisis_ultimatum_issued`, `nd_crisis_warning_reported`): one more sentence, that a nuclear power with a quarrel of its own with the target can back the demand from World Crises.

## 9. The AI

Two scripted buttons on `je_nuclear_program`, listed beside the funding buttons, `visible` gated on `is_ai = yes` (`nuclear_program_buttons.txt`'s header pattern):
- `nd_ai_back_crisis_button`: `possible` = some crisis target passes `nd_ai_would_back`; the effect picks one (`ordered_country`, by `nd_ai_back_order_value`) and calls `nd_crisis_back`. `ai_chance` is a fixed weight times `nd_taboo_ai_use_factor`, the factor left out where the backer is at war with the target.
- `nd_ai_withdraw_backing_button`: `possible` = backing a crisis and `nd_ai_would_withdraw_backing`; calls `nd_crisis_unback`.

`nd_ai_would_back = { TARGET }`: `nd_can_back_crisis`, and the target is the AI's rival, or the AI is antagonistic, belligerent or domineering toward it, or the AI is allied, in a defensive pact or in a power bloc with the issuer while its relations with the target are below Cordial. It does not hold if the target is the AI's ally, defensive-pact partner or bloc partner, or its relations with the target are Friendly or better. It also does not hold if the issuer's threat is a bluff (`nd_ft_reason` 5 or more: 5 doctrine, 6 Rules of War, 7 No First Use, 8 out of reach), or for a cautious ruler while the crisis is Acute.

`nd_ai_would_withdraw_backing`: a cautious ruler with the crisis now Acute, relations with the target now Cordial or better, or relations with the issuer now Poor or worse.

**Running saves.** The repo's notes say a journal entry records which `scripted_button` declarations it has when it activates (`strategic_reserve_system.md`; `scripting_best_practices.md` § "Journal-Entry Buttons Are the AI's Only Path", which also says it is untested). An armed AI's entry never closes. So in a save from before this change, armed AIs may never get the two new buttons. Their conditions are not the issue: those are read live, as the banking interventions' are. The owner accepted that (2026-12-01: "they can just not use them, that's fine"); a new game is unaffected. Whether a running save picks them up goes on the play-test list: in a save from before the change, with a backable crisis running, do the `TE_NUCLEAR: type=crisis_backed` lines ever name an AI?

These buttons join the entry's one weighted roll with the funding buttons (`scripting_best_practices.md` § "N Buttons for One Decision"). They are possible only while a backable crisis exists, so they borrow from funding's clicks only then. That's accepted.

**The proliferation alert** (my call: it's the owner's own scenario): `nuclear_weapon_events.18` gains `opt_a_back`, "Back [issuer]'s ultimatum", shown when the proliferator is already a crisis target **over its bomb** (the issuer's `nd_crisis_dispute` is 4; my call after the builder check: the classifier ranks a war, a play, a guarantee and a peacetime strike first, and backing one of those freezes nothing, so the option would promise a pause it doesn't deliver; other crises are backed from World Crises) and `nd_can_back_crisis` holds. It calls `nd_crisis_back`. Its `ai_chance` is option a's, zeroed unless `nd_ai_would_back` holds. The one-off denunciation (`opt_a_sabre`) stays beside it.

## 10. Budget, saves, tests, docs

- About four new scripted effects (`nd_crisis_back`, `nd_crisis_unback`, `nd_crisis_backers_settle`, `nd_crisis_backers_revalidate`); the stale check goes into the existing monthly cleanup. 577 to spare today.
- Save-game compatible: new variables only.
- Engine facts: nothing unverified that a self-check could settle. `AddScope` with a country from a datamodel row, AI journal buttons and `post_notification` with saved scopes all have working precedents. The AI's use is visible in the `TE_NUCLEAR` log lines.
- Tests (`test_nuclear_crisis_backing.py`): both pressure totals include the part; the part is stored and cleared; the panel's scripted GUI, the two AI buttons and `.18`'s option all call `nd_crisis_back` / `nd_crisis_unback`; the entry lists both buttons; `nd_crisis_close` calls the settle; the monthly cleanup drops a stale backing; the row's button binding is guarded by `Country.IsLocalPlayer`. Existing panel tests (`test_nuclear_layout.py`) must stay green.
- Docs: `nuclear.md` (crises paragraph), `nuclear_crisis_design.md` §0.21, `journal_entry_systems.md` (World Crises row; CRLF file), play-test items in `docs/testing/nuclear-playtest.md`, and the player guide's nuclear chapter (`14-nuclear.md`) with a short paragraph on backing; rebuild the PDF.

## 11. Left to the builder

Loc wording (the house style, `event-text` skill), the exact AI weights and the order value, the button's width within the slot, the notice keys' names, and where in the files each piece sits.
