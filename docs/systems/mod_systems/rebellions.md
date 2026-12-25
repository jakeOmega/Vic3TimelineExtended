# Rebellions

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

A rebellion is an armed rising inside a country that is not yet a war. It has a seat (a state), a cause and a Strength from 0 to 100, and it can spread over neighboring states of the same country. The government answers it, talks to it, or fights it when it becomes a war. Vanilla's revolutions and secessions are the engine's and start at once; this system is the years before, and works from 1836 on. It reads conditions and never a date.

**The switch** is the trigger `te_reb_on` (`common/scripted_triggers/te_rebellion_triggers.txt`), `always = no` until the owner turns it on (2026-12-25). Everything starts from it. The monthly pulse also runs for a country that holds `te_reb_open`, so a save's records end when the switch goes off. **Before turning it on**: work through `docs/testing/rebellions-playtest.md`, add the player guide text kept in the design (`docs/superpowers/specs/2026-12-25-rebellions-design.md`, last section), and translate the new texts. The audits skip what stands behind `always = no`, so after an edit run them on a scratch copy with the switch at `yes` too.

Files: `te_rebellion_*` in triggers, values (every figure), effects, modifiers, on-actions, scripted GUIs, diplomatic actions, the play and `events/te_rebellion_events.txt`; `te_rebel_victory` and `te_rebel_suppression` in war goals; the entry `je_te_rebellions` and its panel `gui/journal_entry_widgets/te_rebellions_widget.gui`. Tests: `test_rebellions.py`.

The text names a place and a cause, never whose people the rebels are.

## The Record

The record is on the seat; the header of `te_rebellion_effects.txt` lists every variable. A rising state holds `te_reb_in`, its seat. The country holds `te_reb_open`, which the entry stands on, and what is its own: War Weariness, the bill, the border. The panel's list `te_reb_list` is drawn again from living states each month.

A seat that changes owner is found at the half-yearly look (`te_reb_change_hands`): a rising for self-rule ends if its people are accepted by the new owner, and any other goes on at 75% of its Strength. The new side of a civil war (revolutionary or secessionist) runs nothing until the war decides whose the states are.

## How One Starts

Twice a year (`te_reb_look_over`) a country with fewer than three rebellions, none begun in the last two years and no open war with rebels takes the state with the highest Grievance outside the capital. Above 35, the chance is 0.8% a point, at most 30%.

| Grievance (`te_reb_grievance`) | Points |
|---|---|
| Turmoil | 60 × turmoil, at most 30 |
| Poorly accepted people (`decol_iw_severe_share`) | up to 25 |
| People below their expected standard of living | up to 15 |
| Legitimacy | (50 − legitimacy) ÷ 5, from −5 to 10 |
| An unincorporated state | 5 |

The cause is drawn from who lives there: **self-rule** (1) where 40% or more are poorly accepted, by that share; then **land** (2) by the share of peasants, a fifth as likely once the land law no longer favors landlords; otherwise **power** (3).

## Strength

Strength moves toward `te_reb_heading` by at most 3 a month up and 2 down:

Grievance × 0.75 + ground + from abroad + leftover arms + Bitterness − the answer

- **Ground** is 15, 10, 5 or 0, read once from `te_reb_ground_generated.txt`. A state cannot iterate its provinces, so `scripts/generators/gen_rebellion_ground.py` works it out from the terrain file.
- **Leftover arms** are 8 where the state carries `decol_arms_leak_modifier` or `te_ins_bitter_peace_modifier`.
- **Bitterness** runs from −40 (goodwill) to 40.

At 40 it has a 10% chance a month to reach a neighboring state with Grievance of 25 or more, at most four states. Under 25 it falls back to its seat. Rising states carry `te_reb_rising_modifier` × 1 to 4.

## The Answers

| Answer | Takes off the heading | Bitterness a month | A year's cost, × the rising states' share of our people |
|---|---|---|---|
| 0 Garrison | 10 | falls 0.3 toward zero | none |
| 1 Sweeps | 30 × Army's Reach | +1.2 | 2% of GDP; Intelligentsia −1 |
| 2 Guarded Villages | 40 × Reach × built (ten months), at least 10 | +0.5 | 4% of GDP; farms and plantations there −20% |
| 3 Reform | 5 | −1.5 | 3% of GDP; 50 authority; Landowners −1 |

**The Army's Reach** (0.3 to 1) sets half the army against 20 soldiers for every 1,000 people in the rising states. Hard ground takes up to 40% of it, another war 50%, and a helper adds up to 0.25. The share of our people is held to 2% to 50%, so the bill has a floor and a ceiling.

The AI looks at its answer every half year (`te_reb_ai_month`): Garrison under 20 or in default, Guarded Villages from 50 if it has the money, otherwise Reform or Sweeps by its government.

## Talks and Terms

Talks can be offered at any time, then not for a year. The chance is 70 − 0.7 × Strength − 0.75 × Bitterness, 15 more under Reform and 10 less with foreign arms, held to 5% to 95%. The terms last ten years: Autonomy (self-rule), a Land Settlement (land), a Place in Politics (power). A state that leaves a finished rebellion is quiet for ten years (`te_reb_quiet`).

## War Weariness

Patience at home, 0 to 100, on the country. Each rebellion adds 0.75, 3, 2 or 1 a month by its answer, × Strength ÷ 100, × 1.5 in a state separated from the capital. The free speech law scales the sum (0.5, 0.75, 1, 1.25), an open war with rebels adds 2, and 1 a month fades (2 once nothing is left). Each point costs 0.15 legitimacy. At 50, `te_reb.7` presses for a way out.

It counts only a country's own rebellions. A country that sends an army to someone else's civil war is in the engine's war exhaustion.

## From Abroad

- **Back the Rebels** and **Help the Government** (`te_rebellion_actions.txt`) are public, one-sided pacts with a country that holds `te_reb_open`. The pact is the whole record: the target's own month counts it, bills it and cools relations (`te_reb_from_abroad`).
- Backers add 10 × (their GDP ÷ ours), at most 20.
- **Camps** over the border add 10 in a backer's land, 5 in a hostile neighbor's or where that side is in rebellion itself.
- **A sealed border** leaves 30% of the camps and 50% of the arms, for 1% of GDP × the same share.
- When the war comes, a backer goes on as Send Arms if `te_px_may_arm` lets it, and `te_px.10` asks the great powers.

## How One Ends

- Strength 5 or less after six months: it dies out (`te_reb.12`).
- Talks succeed (`te_reb.8`).
- Strength 80 for three months (`te_reb_countryside`). A colony that can declare independence goes to the mod's own wars of independence (`decolonization_events.70`). The rest ask us (`te_reb.10`): give in, fight, or one last effort, once.

**The open war** has the shape of `dp_te_independence_war`, and `te_colonial_war_play.txt` explains why: no effect starts a revolution, so the rising states become a dynamic country (`te_reb_break_away`) that opens `dp_te_rebellion_war` the next day. The monthly settle (`te_reb_war_month`) reads the end:

| End | Result |
|---|---|
| The rebels are annexed | We won; the states are ours |
| They win, self-rule | They are independent |
| They win, land or power | `te_reb.13`: their interest groups take the government, the law may change, and the day after we annex the country they made and play on |
| A white peace | They keep the country they made |

## Starting One From a Script

`te_reb_start = { CAUSE = 1 STRENGTH = 40 }` on a state begins one with no event; `te_reb_set_answer = { N = 2 }` and `te_reb_bitter` may be set after it. It obeys no lull and no Grievance, so the caller tests `te_reb_on` and `te_reb_can_reach`. A chain of scripted events can hold the seat and read `te_reb_strength` in place of a counter of its own.
