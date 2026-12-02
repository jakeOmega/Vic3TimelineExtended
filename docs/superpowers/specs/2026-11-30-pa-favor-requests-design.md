# Private Actors: two more Favor requests, and the company town's employment term

Branch `pa4-invest`. Follows the Favor track (#2185), whose design is `docs/superpowers/specs/2026-11-30-pa-third-pass-favor-design.md`.

## Why

The owner's Favor (2026-11-30) is a peaceful lever: "if I do something they like, I can peacefully get them not to restrict throughput with their cartel or to help me pass a law or support a party or whatever". The Favor track built four requests and deferred the fifth of the approved design, **Invest Here**, because the pull it reuses is written only for states that hold a concession and the state card had no list of firms. The owner then asked for "other private actors feature additions" while away. This branch builds Invest Here, adds the request the owner's own complaint points at (firms that seek Labor Peace and bring unrest instead), and closes one small item the second pass's design left waiting.

## 1. Invest Here

As the Favor design has it (F3, F8 item 3, and the numbers the Favor builder recorded in the system doc's § Later Work): for ten years a firm's investment leans to one of its country's own states.

- **What it does.** The concession family's generated `ai_value` term (§ Legal Bases and Privilege, "The draw": a sibling branch that makes investors favor the firm's building types in the concession's state) also applies in a state the government named for that firm. One mark a firm (the state and the month it ends); one refresh site; removed when the term ends, the state leaves the country, the firm is dissolved or private ownership ends. Whether the engine honors a generated `ai_value` term is the unverified fact the concession draw already rests on (its self-check and play-test item): Invest Here shares that check and adds its own arm, a reading that the term is in force in the named state.
- **Price.** Base 20; `against` +0.5 where the state has none of the firm's building types' resources or buildings, +0.5 under Laissez-Faire, −0.25 under Interventionism and Dirigiste Policy (the Favor builder's reading of which laws direct investment); greyed with its reason once private ownership has ended; held to 100 with Grievance's tenths as every price is.
- **Where the button is.** On the state's own card (the state panel's Private Actors list, `gui/te_state_panel_widgets.gui`), under a line "Ask a Firm to Invest Here": one row for each of the country's firms that could build there (its building types can be built in the state: the test the concession search uses for a site, `te_pa_gen_cn_site_has` or its like), with the firm's Favor, the price and the button. Rows only for the player's own states and firms. If a list that size cannot be built soundly on the state card, the fallback is a row on the firm's Favors card that names the firm's headquarters state only ("Invest at Home"): say which you built and why.
- **The AI** uses it rarely: once a firm's Favor is 60 or more and nothing else was asked that year, for its capital state.

## 2. Keep the Peace

A request for the firm to keep labor peace at its own works, by its own means.

- **What it does.** The firm pays welfare at its works now (the existing welfare verb's effect and cost, through `te_pa_spend_funds`), and for five years breaks no strike, in the open or in secret, and builds no harsh company town (a harsh one it holds stands). Where vanilla's strike entry is active it eases it as welfare already does.
- **Offered** to a firm with staff at a seat and the Funds for one welfare spend; not while an arbitration already holds it to the same.
- **Price.** Base 15; `against` +0.5 while its executive's Paternalism is below 0 (it gives up what it believes in), +0.5 under a Labour Associations law that makes strikebreaking lawful and open (it gives up a right: read which laws from § The Workforce), −0.25 where the law in force already forbids strikebreaking (little is given up; under Corporatized Unions, where there is none, the request is greyed with that reason). The hover names the law, read live.
- **Earned back.** Nothing: it is a request, not a pledge.
- **The AI** asks it of the largest employer in a state in turmoil (the trigger its labor action already reads, `te_pa_wf_ai_target`), before it sends troops.

## 3. The company town's employment term

The second pass's design § 6.3 gave a company town's ceiling +20 "where the firm employs most of the seat" and left it "waiting for a reading of the seat's employment by the firm" (§ Later Work). The reading exists since #2166: Standing's employment term reads the firm's levels at its seat over the seat's levels (`te_pa_gen_seat_own_levels`, `te_pa_sn_seat_levels`). Add the term: +20 × the share over one half, held to 1 (so half the seat's levels or more reads the full +20), a named value, in the town's ceiling and its hover. Take it off § Later Work.

## Tests, docs

- `test_private_actors_favor.py`: both requests as the others are tested (conditions, price worked from the parsed values under each law, effect, term, early end, the AI's use, the ownership gate, no `is_ai` in a rule). `test_private_actors_strength.py` or the workforce tests: the ceiling term.
- Self-check `favor_invest_pull` (prefix `favor_`): a month after the first Invest Here, the named state reads the pull for one of the firm's building types. Fallback: the request is withdrawn (hidden behind one switch).
- System doc § Favor (the requests' table, F8's laws) and § The Workforce; § Later Work loses the three items. Play-test items 365 to 379. Player guide: the Favor subsection's table gains two rows.
- Ledger codes 245 to 254.

## Left to the builder

How the pull's refresh site takes a second source without doubling in a state that also holds the firm's concession; the state card's rows and their widths; where "no strikebreaking" is enforced (one trigger the strikebreaking verbs read, as Stand Down's mark is read by the stall test).
