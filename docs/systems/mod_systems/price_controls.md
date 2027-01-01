# Price Controls and Rationing

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Price Controls and Rationing

A country with inflation can hold prices down by law. **Controls buy time**: what they hold back is stored as Pent-up Prices, and comes out later, all of it. It is one row of the banking dashboard's Monetary Policy block, under Monetize Deficit, with no journal entry of its own. Built on December 25, 2026, from the 1946 start's list of missing systems (candidate 11), and **switched off**: `te_prc_on` in `common/scripted_triggers/te_price_controls_triggers.txt` is `always = no`. Not yet played.

Files, all `te_price_controls_*`: triggers, values (every figure), effects, static modifiers, concepts, customizable localization and `events/te_price_controls_events.txt`. The variables are listed in the effects file's header. The row's two buttons are ops 15 and 16 of `banking_mon_control_sgui`.

**Controls move the price band and nothing else.** `te_inflation` is never written. `te_prc_month`, called by step 6b of the [monetary update](monetary_policy.md) just before the price band, works out what people pay (`te_prc_paid = inflation − held + out`), and only the band's ladder reads it. Expectations, the rate the government pays, a delegated bank, wage bargaining and the hyperinflation crisis read inflation itself. The first version took what was held back off the headline instead. That made controls a free gift, because expectations followed the lower figure and never came back up, and it also raised the interest on debt.

**The arithmetic.**

| Quantity | Rule |
|---|---|
| Held back, a year | inflation above 2%, up to 5 points under Price Ceilings and 10 under Rationing, × (1 − Evasion). Nothing from 50% inflation |
| Let out, a year | Pent-up Prices × 1 with no controls, × Evasion under them. They wait from 50% inflation |
| Pent-up Prices | each month + (held − out) / 12, and nothing else, so nothing is ever forgiven |
| Evasion | 40% under Price Ceilings, 25% under Rationing, + 15% without a war against a great power, − 3% for each level of the police institution, ± 15% from an event for two years or until controls end; 20% to 80%. Worked out when read; there is no stock of it |

**Letting prices out has its own cost** (`te_prc_release_modifier`): for each point a year that comes out beyond what is held back, up to 10, the tax waste and investment losses of the High band at the same rate a point. A price band is wide, so a release that stays inside one would otherwise be free, and switching controls off and on would beat holding them. For the same reason controls can't return for a year after they end. Someone who switches controls off and on for decades still beats holding them where inflation sits just over a band's edge: in a scratch model with the best police, a steady 9% wasted 2 to 3% of taxes against 5%, and 24% wasted 9.5% against 12%, for 3 to 7% of bureaucracy, approval, and under Rationing living standards. At 12% it gained nothing. Just over an edge it gains more: 20.5% wasted about 6.6% against 12%, and leaving the Very High band also spares a country that band's minting and bubble costs. That is left as it is: smoothing prices has a price of its own here, and a stiffer charge would make ending controls after a war ruinous.

Held for good, controls stop working: Pent-up Prices grow until as much leaks out as is held back, and the costs go on. In a scratch model of step 6b, with 6 points of pressure through 54 months of war:

| | Months of war at High or worse | Months at High or worse in the ten and a half years after, Very High in brackets |
|---|---|---|
| No controls | 36 | 52 (0) |
| Rationing, lifted at the peace | 7 | 55 (9) |
| Rationing, then Price Ceilings for three years | 7 | 64 (0) |
| Rationing for good | 7 | 73 (0) |

**A stage is worth its cost only where it takes the country out of a price band**, so each button previews what people would pay and the band that gives (`te_prc_paid_at_0` to `_2`, `te_prc_band_at_0` to `_2`). For a fresh country at war with a great power that is about 8 to 11% and 20 to 23% inflation for Price Ceilings, and up to about 15% and 27% for Rationing. Controls can't be brought in at 2% inflation or less, or at hyperinflation (`te_prc_worth_holding`).

**Each stage's cost** is in its modifier: bureaucracy, approval, and under Rationing the living standards of the middle and upper strata. Under either stage no real-wage dividend is paid (`te_monetary_apply_wage_dividend`): the comfortable band is not real then.

**Who can use it** (`te_prc_runs`). Any country with its own money and inflation: not a command economy, not a dollarized one, and only under the full Banking System rule. No technology or date gates it. A stage lasts at least 90 days, and controls can't return for a year after they end, a currency reform's end included. The exception is a war with a great power that begins after they were lifted in peacetime (`te_prc_lifted_in_peace`; owner, 2027-01-01); lifted during such a war they stay locked, or ending and restarting them would beat holding them. They can be lifted before the financial cycle has started, when the block's other buttons are closed.

**The World War entry's Impose Rationing** sets the second stage where this system runs (`te_prc_sets_war_rationing`; at 2% inflation or less, with no controls, it is the entry's own rationing), and End Rationing goes back to the first. Its own modifier is only for games without this system, and goes when a stage is chosen in a country that got it before the system ran there.

**Organized crime.** Each stage adds 10 to the Opportunity a country has from banned goods (`te_prc_crime` in `te_crim_o_ban_now`, under that part's own limit of 40). There is no black market of this system's own.

**The AI** (`te_prc_ai_choose`) starts controls only in a war with a great power, with 12% of its bureaucracy spare and nothing left pent up. It takes the lowest stage that would bring it out of the High or the Very High band (`te_prc_ai_worth`), with 2 points to spare when it starts and half a point later, and none if neither would. It keeps the stage it has while that still puts it in a lower band (`te_prc_ai_helps`). Otherwise it goes back to Price Ceilings while Pent-up Prices are at 8 or more, or letting go would put it into the Very High band, and they still fall by a point a year, then lets go. Pent-up Prices can only fall while it waits, so it always gets out. It gives a stage back when bureaucracy runs out. In a scratch model it spends the war in a lower band and pays for it afterwards: over a war and seven years after it, taxes wasted came out between a quarter less and four tenths more than with no controls.

**Ends.** What the events left (Goods Held Back, Raids on Traders, Traders Left Alone, Stocks Seized, and their change in Evasion) ends with the controls it was about, and an event still open then closes. The record goes when nothing is pent up and no controls are left, and at once with a new currency, a command economy, dollarization, or the Banking rule leaving Full (`te_monetary_leave_full_system`). The lock and the event timers are left to run out, so a new record can't get round them.

**Civil wars.** Rebels and secessionists keep no record while they fight (`is_revolutionary = no`, `is_secessionist = no`), so a rebel winner inherits the old government's variables, and the next pulse puts the modifier back. `te_prc_repair_after_civil_war` drops the timed ones for them, since nothing shows that an inherited timed variable still runs out.

**The modifiers** run two months at a time and are added again each month, the stage's from `te_prc_refresh` and the release's from `te_prc_refresh_release`.

### What was considered and left out

- **A journal entry with its own bars and a Black Market** (the first version). It ran beside Monetary Policy, the World War entry's rationing and Organized Crime and repeated a part of each.
- **A third stage with a wage freeze.** The largest cap at the largest cost, and nobody would have needed it.
- **Cheaper military goods under Rationing.** At low inflation, where nothing is held back, it was a standing discount.
- **An AI that sets ceilings in peacetime.** It would pay the costs for months and get the same price rises later.

### Moving the 1946 start over

The companion (`companions/late_start_1946`) has a "Price and Credit Controls" modifier that lasts until a date, an effect that holds AI banks' rates and settles inflation at the end, and British bread rationing as a penalty. They stay as they are until this system is on and played. Then:

1. As the campaign opens, after `te_inflation` is seeded, run `te_prc_choose_stage` for each country of `data/money.csv` with controls and set `te_prc_pent`. Pent-up Prices of about 15 for the United States would give the jump of 1946 and 1947, which isn't scripted today.
2. Drop the end dates and `te_late_start_end_controls`. The AI's own rule lets go.
3. Keep `te_late_start_hold_money`, with `te_prc_controlled = yes` in place of its modifier test. This system doesn't hold a bank's rate, and AI banks would answer French inflation with a rate near 50%.
4. Britain's rationing events read or move the stage instead of adding `te_amer46_bread_rationed` and `te_amer46_last_coupon`. Britain kept rationing to 1954, longer than the AI would, so its events would have to hold the stage.

### Switching it on

Set `te_prc_on` to `always = yes`. In the same change:

- take `shown_in_encyclopedia = no` off its two concepts (`test_hidden_while_off.py` asks for it);
- a paragraph in the player guide's banking chapter after "Inflation and price bands" (draft below);
- the text of `banking_dash_mon_band_tt` and `concept_banking_inflation`, which say that inflation sets the price band; the text of Organized Crime's "Banned goods", which then counts controls; and `WW_WARTIME_RATIONING_BUTTON_DESC` and `WW_STOP_WARTIME_RATIONING_BUTTON_DESC`, since ending it leaves Price Ceilings. They were left alone because editing an English line drops its translations;
- translations of what has changed since #3122, and a game with `docs/testing/price-controls-playtest.md`. Consider a game rule.

Draft for the guide:

> **Price controls.** Under Monetize Deficit you can set Price Ceilings or Rationing. They hold back up to 5 or 10 points of the inflation above 2%, so your country sits in a lower price band. They don't lower inflation itself, and they cost bureaucracy, approval and, under Rationing, the living standards of the better off. The buttons show the price band you would get. If it is the band you have, don't bother. What they hold back becomes Pent-up Prices, which come out when controls end, or slowly while they last, and waste taxes and investment as they do. Use them to carry a country through a war, fix the deficit or raise the policy rate in the meantime, and go down a stage at a time.
