# Price Controls and Rationing

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Price Controls and Rationing

A country with high inflation, or at war with a great power, can hold prices down by law. **Controls buy time**: what they hold back is stored as Pent-up Prices, and comes out when they end. Built on December 25, 2026, from the 1946 start's list of missing systems (candidate 11), and **switched off**: `te_prc_on` in `common/scripted_triggers/te_price_controls_triggers.txt` is `always = no`. Not yet played.

Files, all `te_price_controls_*`: triggers, values (every figure), effects, on-actions, progress bars, static modifiers, buttons, concepts and `events/te_price_controls_events.txt`. The entry is `je_te_price_controls`. The variables are listed in the effects file's header.

**Two monthly steps.**

- `te_prc_settle_inflation` is called by step 6b of the [monetary update](monetary_policy.md), after the headline and before expectations. It is the only thing the system adds to inflation: `headline = core + cost-push − held + out`. Core is untouched, so a delegated bank goes on steering by the inflation underneath. Expectations follow the headline, which is the real gain from controls and the real cost of ending them.
- `te_prc_month`, from this system's own pulse, opens and closes the record, moves the Black Market, chooses for the AI, and refreshes the modifiers and bars.

**The arithmetic.**

| Quantity | Rule |
|---|---|
| Held back | inflation over the country's own target, up to 4, 8 or 15 points by stage, × (1 − Black Market / 100) |
| Let out | Pent-up Prices × 1 with no controls, × Black Market / 100 under them |
| Pent-up Prices | each month + (held − out) / 12, then × 0.98 without a great war; 0 to 25 |
| Black Market's target | 30, 20 or 30 by stage, + 1.5 × Pent-up Prices, + 15 without a great war, − 4 for each level of the police institution; 5 to 90; 2 a month |

Held for good, controls stop working: Pent-up Prices grow until as much leaks out as is held back. That is meant. The way to win is to end the cause of the inflation (the deficit, the printing, loose money) while controls last. In a scratch model of step 6b with a standing pressure of 6 points for 54 months of war and 1 after it, inflation at month 54 was 14% with no controls and 8% under Rationing. Lifting Rationing at once took it to 16% six months later. Stepping down to Price Ceilings for 30 months first kept it near 10%.

**No gain from switching off and on.** The Black Market fades by 2 a month after controls end and new controls start from what is left. The record stays until both it and Pent-up Prices are nearly gone (`te_prc_keeps`). A stage lasts at least 90 days.

**Who can use it.** Any country that has inflation: not a command economy, and only under the full Banking System rule (`te_prc_runs`). No technology or date gates it. Where it runs, the World War entry's "Impose Rationing" button is hidden. Under the simplified rule that button stays.

**The AI** chooses in `te_prc_ai_choose`, not through the buttons, whose `ai_chance` is 0. In a great war it wants Price Ceilings, Rationing from 6% underlying inflation and Full Controls from 12%. In peace it steps down to Price Ceilings and lets go once underlying inflation is under 6% and Pent-up Prices are under 4, or after 60 months. It sets ceilings in peacetime from 12%, once in ten years.

**Civil wars.** Rebels keep no record (`is_revolutionary = no` in `te_prc_runs`), so a rebel winner inherits the old government's variables, and the next pulse rebuilds the entry and the modifiers.

**The modifiers** run two months at a time and are added again each month from one site, `te_prc_refresh`, so nothing outlives the system by more than that.

### Moving the 1946 start over

The companion (`companions/late_start_1946`) has a "Price and Credit Controls" modifier that lasts until a date, an effect that holds AI banks' rates and settles inflation at the end, and British bread rationing as a penalty. They stay as they are until this system is on and played. Then:

1. As the campaign opens, after `te_inflation` is seeded, run `te_prc_begin` for each country of `data/money.csv` with controls, and set `te_prc_stage`, `te_prc_pent` and `te_prc_black`. Pent-up Prices of about 15 for the United States would give the jump of 1946 and 1947, which isn't scripted today.
2. Drop the end dates and `te_late_start_end_controls`. The AI's own rule lets go.
3. Keep `te_late_start_hold_money`, with `te_prc_controlled = yes` in place of its modifier test. This system doesn't hold a bank's rate, and AI banks would answer French inflation with a rate near 50%.
4. Britain's rationing events read or move the stage instead of adding `te_amer46_bread_rationed` and `te_amer46_last_coupon`. Britain kept rationing to 1954, longer than the AI's 60 months, so its events would have to hold the stage.

### Switching it on

Set `te_prc_on` to `always = yes`. In the same change: a section in the player guide's banking chapter after "Inflation and price bands", a journal icon (`scripts/image_pipeline/icon_prompts.py`; `test_icon_pipeline.py` lists the stand-in), translations, and a game with `docs/testing/price-controls-playtest.md`. Consider a game rule. Draft for the guide:

> **Price controls and rationing.** When inflation reaches 8%, or you are at war with a great power, the Price Controls and Rationing entry opens. Price Ceilings hold back up to 4 points of inflation, Rationing 8 and Full Controls 15. Each stage costs more bureaucracy and approval, and the last two lower living standards, but military goods get cheaper. What controls hold back becomes Pent-up Prices, which raise inflation when controls end. The Black Market weakens controls and wastes taxes. It grows with Pent-up Prices and in peacetime, and Law Enforcement holds it down. Use the time to fix the deficit or raise the policy rate, then step down a stage at a time.
