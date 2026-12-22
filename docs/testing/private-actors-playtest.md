# Private Actors: play-test

Every company becomes a firm, behind the default-off rule `te_private_actors_rule`: a record on the company, a yearly
turn in a month of its own, eight goals scored from its markets, the laws and its workers, three currencies, a ledger
and two threshold notices. Spec: `docs/superpowers/specs/2026-11-28-actors-firms-design.md` (#2140); plan:
`docs/superpowers/plans/2026-11-28-private-actors.md`. How it is built: `docs/systems/mod_systems/private_actors.md`.

The list was cut down on 2026-12-18, after the owner's games with the rule on (Byzantium 2005 to 2062, the Ottomans
1836 to 2008): of about 1,400 items, what is left is what could fail without the player or the log showing it
(money moved between hidden pools, a secret that must not leak, what AI governments do) and what hours of play would
not reach (the rule switched off and on, a firm or a country gone in the middle of a process, a revolution's winner).
The items keep their old numbers, so the gaps are the items removed; git history has them.

## Self-checks

Each logs once a game in `debug.log` (`TE_SELF_CHECK OK|BROKEN <name>`, with its counts), with the rule on. The four
turn-time checks wait for 20 firms, so the first lines come within a few months of switching the rule on.

| Line | When | OK means | BROKEN means | Fallback |
| `firm_size` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, September 22, 1837: `readings=2 above_zero=2 main=0 top_share_per_mille=4.89 top_cap=5 early=1 world_factor=1.12`) (P4 of the play-test notes of 2026-12-04) | twelve months after the first firm's turn that reads its size (`te_pa_debug_size`, from `te_pa_size_read`), counting the turns of firms of 20 levels or more whose headquarters was found | a game whose first reading comes in its first years (`early=1`, the world factor under 1.3): the top share per mille lies from 2 to 5, the East India Company's band (2.1 to 3.8 in the July 1836 fixture), and `top_cap` should read 3 or 4 (2 before the cap was doubled on 2026-12-05; the verdict reads only the share, so the check was not re-armed). A later game: some firm read a profit above 0 (`above_zero`) and none read a quarter of the world's GDP or more (`top_share_per_mille` below 250): a headquarters' `weekly_profit` and its regional headquarters' add up to a profit of the right size. `main` 0 says the engine does not list the headquarters among its regional ones | `BROKEN firm_size scale`: an early game's top share outside 2 to 5 per mille, the profit read at about twice the panel's figure (above 5) or half or less (below 2); `above_zero=0`: `weekly_profit` at a headquarters reads nothing; a top share of 250 or more: a double count | size a firm by its owned levels' share of the world's levels instead, or hold the cap at 2 (`te_pa_cn_max_firm`) |
|---|---|---|---|---|
| `pa_rows_sort` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, January 30, 1836: `country=GBR`; OK in all 9 runs that read it, 5 fixtures since 2026-12-11) (the final polish of 2026-12-13) | the first monthly pulse after the change with two firms or more of different Market Power or Funds | the firms' roster is stored highest first after the sort (`te_pa_ov_rows_sort`, picking position 0 one at a time) | a row reads above the one before it: the stored order is not the order the list was filled in | sort on negated keys and walk them the same way; check the Demographics States table, which relies on the same fill |
| `pa_privatize_transfer` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 15, 1836: `level=5->5 firm_had=2 moved=1 gov=2 want_gov=2`; OK in all 3 runs that read it, 3 fixtures since 2026-12-11) (Directed Privatization, 2026-12-14) | the first transfer from a firm's Privatize to This Firm list | the building's level is the one before (`level=L->L`) and the government's levels read `want_gov` after (`gov` = `want_gov`): the two-call read of the firm's and the government's counts held, and the in-place write moved `moved` levels | the level moved, or the government kept another count: the two-call read or the in-place write went wrong | list only buildings the government owns whole, and write the firm's block as k (the case read in game in PR #2634) |
| `pa_works_place` (Build Works, 2026-12-14) | the first works that ends | the level rose by exactly one (`level=L->L+1`): the company block built a new site at 1, or the two-call read wrote the firm's count back as C + 1 | the level did not rise by one: the block or the read went wrong | place on new sites only, the case read in PR #2477 |
| `pa_works_hq_input` (Build Works, 2026-12-14; reworked 2026-12-19, #2760) | armed at a works' first monthly refresh under Free Market Construction, where the input goes on a headquarters that had none (until #2760 it could arm at a works already under way, whose input then stood in both readings), read at that firm's next refresh | the construction good's buy orders in the headquarters' market rose by half the headquarters' input or more (`buy_before`, `buy_after`, `want`) | a quiet month (a change smaller than half the input either way) with no rise: the building modifier missed its market. A fall larger than half the input is other buyers hiding it: a `TE_PA_INFO ... swamped` line, armed again at the next works, and after 5 such readings `INCONCLUSIVE`, no verdict | drop the purchase and the repayment (the owner, 2026-12-22: not critical). **BROKEN 2026-12-20 and 2026-12-22 (1847), and real** (#2843): the modifiers were `_add` ones, which the engine ignores outside a production method, and no headquarters in the 1900 save had a goods record. Repaired 2026-12-22 on a base line in `pm_te_pa_works`; the latch is now `te_pa_sc_wk_in_done_v2`, so an older game reads it again. To settle it from a save: a headquarters carrying `te_pa_wk_hq_input` has an `input_goods` entry for construction, and an idle one 0.01 |
| `firm_share` | after 20 firms' turns whose sector has two levels or more at home | some read a share above 0 and below 1 (`between`): the `company_owned_levels` ladder and the sector's levels both read | `zero` = all: the ladder matched nothing; `full` = all: `te_pa_g_sector_levels` reads too low | zero: a ladder of `company_employed_levels`; full: sum `b:<type>.level` over the owner's states for the sector |
| `firm_executive` (probe 7) | after the first 20 firms' turns | every firm had an executive (`executive` = `firms`), each held exactly one character ideology, and some held a personality trait | `executive` below `firms`: some company has none; `with_trait` 0: `has_trait` doesn't reach through `company.executive`; `one_ideology` below `executive`: `has_ideology` doesn't | none needed for a missing executive (its temperament is neutral, built); no traits: drop `TRAIT_TEMPERAMENT` and read the ideology alone; no ideology: drop `IDEOLOGY_TEMPERAMENT` |
| `firm_hq` (second pass § 6.4) | after 20 turns of firms whose type is known and whose sector has levels at home | some firm's own headquarters was found (`found` above 0): `is_building_type = building_<type key>` finds the company's headquarters building in the state the last turn found it in or in its home country (read in game on 1.15.2 for Kouppas), recorded as `te_pa_hq_state`. `hq_is_seat` counts the firms whose headquarters stands in their seat (the home state with most levels of their types, which stays the seat either way), `capital` those seated at the capital for want of one | `found=0`: `te_pa_gen_hq_find` found no headquarters (read `error.log` for "Invalid building type") | what the readings fall back on already: owned levels from the levels ladder, no headquarters' state shown; the seat does not depend on it |
| `power_parts` (second pass §§ 6.2, 7; re-armed 2026-12-04 for P1 of the 2026-12-03 play-test notes, Hold by type, its counter `te_pa_sc_pw2_n` so a save part-way through the first sample starts afresh) | after the turns of 20 firms whose headquarters was found and whose main output is not a local good | some headquarters owns levels of its types (`own_read` above 0, `num_building_assets_of_type`), no firm's levels that Hold counts pass its market's (`held_over=0`: each type's count in the market held to the market's and shared out), the country's sum of its firms' counts read back from a firm (`sum_low=0`: `owner.var:` reads; the reading starts at −1), every type shared out fell (`share_flat=0`: the share-out's arithmetic), and some relative export advantage read (`adv_read` above 0); `over_market` (the types whose count in the market passed the market's levels of them, held to them) and `shared` (the types shared out with the country's other firms) are for the record; the first firm's own, held and market levels, Reach's three parts and its raw advantage follow, to judge the advantage's span, now −0.10 to +0.30 (`te_pa_reach_adv_lo`, `_hi`), by | `own_read=0`: the asset count reads nothing; `held_over` above 0: a count held to the market came out above it; `sum_low` above 0: a firm did not read its country's sum; `share_flat` above 0: a count shared out did not fall; `adv_read=0`: the state goods read nothing | own levels: the levels ladder; held over or share flat: hold the ratio to 1 (`te_pa_hold_own_ratio`'s max), no share-out; sum low: stage the sum where the firm reads it through `scope:te_pa_home`; the advantage: drop the trade advantage from Reach (spec § 7 fact 1) |
| `hold_in_market` (issue #2289, 2026-12-04: the count in the market) | after the turns of 20 firms whose headquarters was found, that own levels of their types and whose market holds some | no firm's count in the market passes its worldwide count (`in_over=0`), no type's levels owned by the firm's country's investors (`"levels_owned_by_country"` in each state's building of the type, `b:<type>`) read fewer than its headquarters owns (`inv_short=0`), and some firm's count in the market read above 0 (`in_read` above 0); `outside` (firms whose count in the market fell half a level or more under the worldwide: levels outside the market seen) is for the record, with the first firm's owned, in-market and investors' levels | `in_over` above 0: the split's arithmetic failed; `inv_short` above 0: `levels_owned_by_country` does not count a headquarters' levels as its country's, or `b:` missed the building; `in_read=0`: the investors' read gave nothing | the worldwide count held to the market's levels, the first build of P1 (leave `te_pa_hw` at 0 in `te_pa_gen_hold_read`) |
| `type_power` (Market Power by building type, the owner, 2026-12-19) | after the turns of 20 firms whose Market Power was blended (some levels held in their market) | some building type's Hold x Reach read above 0 on the good it makes (`read` above 0: the import share, world share, trade advantage, local-good and tariff readers answer for a good other than the main output); `moved`, `fell` and `rose` (firms whose Market Power is 0.10 or more from the main output's reading) are for the record. The first 400 blended turns also log `TE_PA_INFO type_power` lines with both readings, to size the change | `read=0`: the swapped good's readers read nothing | the main output's Hold x Reach (leave `te_pa_blend` unset in `te_pa_read_power`) |
| `strength_bought` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T205322Z, March 7, 1836: `quarters=20 bought=2 unpaid=13 over=0 world_factor=1.00 first: budget=6 reserve=265 funds=5 price=82`; OK in all 5 runs that read it, 2 fixtures since 2026-12-11) (second pass § 6.3) | after the first 20 quarters of firms that hold a holding paid in Funds | some firm bought a point or part of one that quarter (`bought` above 0: `while = { count = te_pa_buy_points_quarter }` ran and it held Funds above the reserve; a point dearer than what is left of half the quarter's income is bought in part) and not every one went unpaid; `over` counts the firms with a holding above its ceiling (a save's from the first version), worn down 5 a year; the world factor and the first firm's budget, reserve, Funds and next price follow, to judge the calibration of `te_pa_strength_values.txt`'s header by | `bought=0`: no firm held Funds above its reserve of a year's upkeep, or the count read 0; `unpaid` equal to `quarters`: the upkeep outruns income | lower `te_pa_strength_base_upkeep` (or write the three steps as literals); lower `te_pa_strength_base_upkeep`; rescale both by the run's world factor at 1882 over `te_pa_strength_calib_factor_1882` |
| `offshore_debit` (late-era holdings, the Offshore Subsidiary, 2026-12-19) | at the first quarter in which a firm's Offshore Subsidiary shelters £1 or more and its home holds twice that and more in gold reserves (`te_pa_off_shelter`) | the home's gold reserves, read just before and just after the debit in the same effect, fell by the sum sheltered, within £1 (`fell` against `sum`) | `fell=0`: `add_treasury` did not land, or the reserves do not move inside the effect that changes them (compare the budget panel a week apart before reading it as broken); another `fell`: the staged sum is wrong | the sum as a `country_expenses_add` modifier for the quarter, from `te_pa_late_country_end` |
| `price_base` (#2747, 2026-12-18) | a new game's first price cache while the date is in 1836 (`te_pa_debug_price_base`, from `te_pa_price_cache`) | the world's population counted (`pop`) and the population-weighted median GDP per person (`median`) each lie within 0.8 to 1.25 of the constants the price level rests on, `te_pa_world_pop_1836` and `te_pa_median_gdppc_1836` (`pop_ratio`, `median_ratio`); a game started later never reads it | a ratio outside that band: a constant is off, so every actor's prices sit off by that ratio's share of their goods half (the median) or labour half (the population) | set each constant to the figure the line logs (`pop=`, `median=`) |
| `funds_retained` **OK 2026-11-29** (two harness runs on a copy of an 1882 save: a firm kept back £5,742 and the pool fell by £5,742) (second pass § 6.1, spec § 7 fact 6) | at the first quarter in which some firm keeps back £1 or more | the home investment pool, read just before and just after the debit in the same effect, fell by the sum kept back, within £1 (`fell` against `sum`; `before` and `after` follow) | `fell=0`: `add_investment_pool` did not land, or the pool's figure does not move inside the effect that changes it (compare the budget panel's pool a quarter apart before reading it as broken); another `fell`: the hit's cap at the pool or the staged sum is wrong | the debit moves to the firm's turn, once a year, from a yearly tally of what it kept back |
| `firm_revolution` (probe 8) | armed when revolutionaries win with the rule on and firms on either side (a `START` line); read at the winner's next monthly pulse | the winner holds companies and every one kept its record (`with_record` = `companies`; `kept_turns` counts those that had taken a turn before) | `with_record` below `companies`: records were lost; `companies=0`: the loser's companies did not pass to the winner | lost records: the pulse makes new ones for those companies (built); no companies: nothing to keep, firms start over as the winner founds companies |
| `firm_price_read` (Task 1) | after 20 firms' turns whose output is a traded good | some output reads a price off base (`off_base` above 0) | every output reads exactly its base price: `te_pa_gen_firm_price_<good>` fails through the owner | read the country-scope `te_pa_gen_price_<good>` in the owner's scope |
| `law_available` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 2, 1836: `open=6 untech=0 country=LUC`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) (Task 1) | the first monthly pulse with the rule on, in the first country with a covered law it could move to | `untech=0`: `law_is_available` reads a law's unlocking technology | `untech` above 0: it doesn't | the open-law triggers already carry the technology and `can_enact` lines; drop the `any_law` line and mirror the disallowing laws too |
| `ledger_size` (its own done flag, `te_pa_sc_lsize_done`, from 2026-12-18, #2736: it shared `firm_size`'s until then, so it never judged after `firm_size`) | the first "holds 40% of its sector" line (verb 11) | the entry's size equals the share it was saved from | the size didn't arrive: a saved scope value reads as nothing in `set_variable` | stage the size in a country variable for `te_pa_ledger_add`, as `un_ledger_log_add` stages its amount |
| `cartel_rents` (probe 2) **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, October 22, 1836: `type=348 want=-0.012 country=0.000>-0.012 seat_has=1 seat=0.000>-0.012 country=PRU`) | #2288, a building type's cut: armed in the country's refresh when a building type's cut is first applied there (a cut of 1% or more), read at the country's monthly pulse a month or more on | `country` falls by `want` (minus the cut in points x 0.01, from the variables the quarter summed, to 0.002): the type's modifier's multiplier, `var:te_pa_cc_<type>`, resolved against the country; and where `seat_has=1`, a building of the type in one of its states falls by it too: a country's `building_<type>_throughput_add` reaches the type's buildings | `country` off: the multiplier didn't resolve (the wrong ROOT) or the type isn't registered, or another line of the type's throughput moved the sum (a law, a technology: read the numbers); `seat` off with `country` right: the country line doesn't reach the buildings | a restricted production method switched in on the type's buildings (`activate_production_method`, in place of the throughput line; switched back when the cut ends) |
| `owners_read` **OK 2026-12-14** (the QA harness, fixture 964c815503e2_sda90a2cd, run 20261215T015245Z, January 5, 1836: `pops=1300 capitalists=800 aristocrats=0 occupancy=1.00 country=BEL`; OK in all 6 runs that read it, 3 fixtures since 2026-12-11) (pa7) | at the first firm's turn whose headquarters is at level 1 or more and half staffed or more | `pops` above 0: a pop's `workplace` compares equal to its headquarters' building, so the owners' kinds are read there (`capitalists` and `aristocrats` give the sizes found) | `pops` 0 at a staffed headquarters: `workplace` does not compare equal, and every firm's owners' group falls to its executive's (the split stays three ways in name, two in fact) | read `pop_employment_building = <its headquarters' building type>` in its state, generated per company type |
| `cartel_co_bonus` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 2, 1836: `read=0.072 low=-0.001 high=0.100 country=LUC`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) (pa7) | at the monthly pulse, in the first country whose answer is known in advance: outside the top ten of the ranking (prestige_ranking's part under 0.1 there), with neither power bloc principle group that carries the bonus (Internal Trade, Companies), neither technology (Mass Media, Biological Immortality), no entrepreneur ruler, none of the three other laws or the National Champion amendment and none of the six event modifiers that carry it; armed until one qualifies (in 1900, 231 of the 241 countries past tenth) | `low <= read < high`: `modifier:country_company_throughput_bonus_add` is `base_values`' 0.1, the antitrust law's term (−0.1 under Guilds and Chartered Monopolies, +0.1 under Antitrust Enforcement or Regulated Utilities, else 0, Freedom of Contract among them since the pa7 follow-up) and prestige_ranking's part, so the cut and the rents' ratio are sized by the bonus the companies give (`low` is 0.1 plus the law's term less 0.001, `high` 0.1 plus the law's term plus 0.1) | `read` under `low`: the read leaves a line out (the base, the rank or the law), and every cut and ratio comes out too small; over `high`: a line no test ruled out (the Devout's Work Ethic, the Infosys company or its campus method) or a law changed within the day: read the country's modifiers before trusting the cut | under: add `base_values`' 0.1 to `te_pa_co_bonus_value` by hand |
| `cartel_sector` (pa7 follow-up) | at a cartel's quarter, the first five cartels whose types have levels in the country and whose company owns any (`te_pa_owned_levels_ladder` at least 1) | the quarter found the headquarters of some (`hq` above 0) and its asset count of the firm's types, each held to the country's levels of it, read some levels (`read` above 0; since #2289's fix of 2026-12-18 the count of each type is taken times the part at home the firm's last turn kept, `te_pa_hf_<type>`, so a cartel whose levels all stand abroad reads none); `over` counts those past the company's levels at home (its ladder's rung x 1.25), for the record only, since a firm before its first turn with the split still counts levels abroad (#2289); the first firm's held, home and ladder figures and its share follow. **Read OK on 2026-12-02** (the owner's campaign, 1.15.3, launch 16:56, `main` at about `380a1d4f9`): `cartels=5 hq=5 read=5 over=0 first: held=18 home=18 ladder=19 share=1.00`, November 13, 2001 | `hq=0`: the quarter does not find the headquarters the turn does; `read=0`: `num_building_assets_of_type` reads nothing at the quarter | the firm's share of all the country's levels (`te_pa_levels / building_levels`) for the share, spread over its types by their levels |
| `charter_monopoly` | armed at the first monopoly charter granted (on a petition or from Grant a Charter), read at the owner's next monthly pulse | `held=1 any=1`: `add_company_monopoly = bt:<its main building type>` gave the company the engine's monopoly on that type, and both `company_has_building_type_monopoly` and `company_has_monopoly` read it | both 0: the effect gave nothing (or the reads fail); `held=0 any=1`: a monopoly, but not on that type, or the type read fails | the block form, `add_company_monopoly = { building_type = bt:<type> }`, in `gen_private_actors.py`'s `render_charter`; failing that, the charter rests on its lawful, permanent cartel alone (built) |
| `charter_grandfathered` (issue #2202) | inline in `te_pa_ch_monthly`'s walk of the grandfathered charters: armed on the first one whose month after the choice has come and whose window is clean (`te_pa_ch_sc_clean`: its main building type known, its country's laws that forbid monopolies those it grandfathered under, `te_pa_ch_laws`, and no other grandfathered firm there on the same main building type), its monopoly held or just granted again; read at each of that firm's monthly walks after, before the month's grant, a miss counted where the monopoly is gone; the verdict after 13 readings (`te_pa_ch_sc_months`). Disarmed, the readings void, where the window is spoilt (a law that forbids monopolies joins or replaces the other there, or another grandfathered firm there comes onto its building type) or the charter stops being grandfathered (its sunset dropped, its ten years out, the firm gone); a firm grandfathered later, or in another country, arms it again | `readings=13 missed=0`: a monopoly granted under such a law, after the engine's one strip at the law, was held at every monthly reading for 13 months with nothing else touching it: the engine does not strip it again in a year, a yearly strip included | `missed` above 0: the engine took it again at that many readings (the monthly grant puts it back, so the charter holds its monopoly for part of each month at best) | the grandfathered charter rests on its lawful, permanent cartel alone: drop the grant from `te_pa_ch_keep_all` and `te_pa_ch_monthly` |
| `petition_answered_early` (spec § 7 fact 5) | armed at the first petition answered from the tab's petition box (`te_pa_move_answer_now`, before its clear), with the month it was answered and the month it would have ended; read at that country's first monthly pulse after the old deadline | `ended=0 gap=1 open=0`: no end event fired after the answer, the gap began at the answer's month (`te_pa_move_last`), and no move is under way: an answer run from a scripted GUI leaves the frame sound | `ended=1`: an end came after the answer, so the scripted GUI's clear did not hold and the event at the old deadline fired too; `gap=0`: the gap did not begin at the answer; `open=1`: the move is under way again. A clear since that was not an end (the rule switched off and on) moves the gap's start and disarms the check, which then waits for the next early answer | the buttons set the answer and the event at the end applies it: they set a country variable for the shape, `te_pa_move_end` reads it in place of the event, and the box says the answer is given and lands at the end |
| `law_progress` (probe 10) | armed at the first firm's speed (`te_pa_do_speed`), just before its `add_law_progress`; read at the country's next monthly pulse | `same=1` with the phase the same or later, or `passed=1`: progress added from a pulse leaves the enactment sound; `with_setback=1` says a firm set the same law back within the year too (probe 10's second question). The checkpoint's bar itself has no script read: item 47 watches it | `same=1` with an earlier phase: the progress set the enactment back; `same=0 passed=0`: the enactment ended unpassed (broken, or a failure the engine rolled: read the law panel's history) | a timed `country_law_enactment_success_add` modifier in place of `add_law_progress`, as vanilla's strike events use |
| `momentum_from_pulse` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, August 19, 1837: `want=0.135 momentum=0.560>0.696 month=0.829 in_government=0 country=FRA`) (probe 9) | armed at the first campaign money that buys momentum (`te_pa_campaign_spend`, in a campaign); the party's momentum read just before, at once after, and at the country's next monthly pulse | `momentum` rose by half the amount or more at once: `add_momentum` from a pulse moves the party's momentum; `in_government` says whether it was a governing party (probe 9's "for any party") | no rise at once: if `month` rose by the amount, the effect waits for a tick and works (move the OK to the month's read); if not, it does nothing from a pulse | patronage everywhere: `te_pa_cm_momentum_form` = `always = no` |
| `wage_share` (Standing's wage term, the owner's, 2026-11-29). **BROKEN 2026-11-29** in the owner's game (October 1927) on a one-level building (`share=-0.199`: value added 24,721 a year under a profit of 29,658); the same game's 1936 save holds a share strictly between 0 and 1 for 181 of 183 firms, median 0.44, quartiles 0.30 and 0.61 (`pa_save_scan.py`), so the reading works and the fallback was not taken. The check now takes a sturdier building and runs once more in a game the first form judged (`te_pa_sc_wage2_done`). **OK 2026-11-29** on that form (a harness run on a copy of the 1936 save: a 22-level building, 99% staffed, value added 6.82M a year over a profit of 2.11M, `share=0.690`) | at a firm's turn, the first building of its types at its seat of five levels or more that the triggers say is four fifths staffed or more, profitable and earning (`level >= 5`, `occupancy >= 0.8`, `weekly_profit > 0`, `earnings > 0`) and not subsidized (`te_pa_wage_building`, the generated `te_pa_gen_wage_walk`) | the share (1 less `profit` over `value_added`, a year each, before the clamp) is strictly between 0 and 1: the engine's `earnings` (annual earnings per employee) is before wages, and `occupancy`, `earnings` and `weekly_profit` read as values in a building's scope the way `level` does. The line logs `level`, `occupancy`, `earnings`, `weekly_profit`, `jobs` (the type's base methods' jobs a level), `value_added` (earnings × level × occupancy × jobs), `profit` (weekly profit × 52) and `share`; judge by hand whether the share is plausible (the 1936 save's firms ran from a fifth to four fifths) | `occupancy=0.00`, `earnings=0.00` or `weekly_profit=0.00` (each read above 0 by its trigger): that read does not work as a value; `share` at or below 0: `earnings` is after wages (the profit is all the value added or more), or `jobs` is far below the building's staff (a building on a later method than the base one: compare its panel's employees with level × occupancy × jobs); `share=1.000`: the profit read 0; `share=-1.000`: the value added read 0 | the wage term reads 0 (`te_pa_sn_wage_value` returns 0, or `te_pa_wage_read` stops writing `te_pa_wage_share`) and the other three stand |
| `ai_keeps_enactment` (probe 13), retired 2026-11-29 | was armed when an AI government that took up a firm's petition for a law started enacting it from script; read three months later | `same=1` (still enacting it) or `passed=1`: an AI country keeps an enactment script started | **Found** in the overnight run of 2026-11-28: `TE_SELF_CHECK BROKEN ai_keeps_enactment now=1 same=0 passed=0 country=USA`. The enactment began at once and three months later the law was neither being enacted nor in force; checkpoints come about 100 days apart, so the AI cancelled it | **Applied** on the owner's word (2026-11-29), and the check retired, since nothing arms it: script starts no enactment for an AI government (`te_pa_pledge_start` and the generated `te_pa_gen_law_start` removed). The pledge is otherwise unchanged: the free speed and the kept line come if and when the AI enacts the law of its own accord, and the pledge breaks at the same deadline when it does not (item 69) |
| `tariff_from_script` **OK 2026-11-29** (the owner's game, April 1936: asked 3 from 0, held a month) (probe 14) | armed at the first pledged tariff (`te_pa_pt_take_tariff`), just after `set_import_tariff_level`; read at the country's next monthly pulse, before any pledge's re-assert | `month` at `want`, or beyond it the way the firm asked (`ask` 2 a higher tariff, 3 a lower one), which the pledge counts as kept: the tariff set from script took and held a month (`now` says whether it read at once; `ai` whose government it was). Until 2026-11-29 the check asked for `want` itself, so a government that moved further the firm's way read BROKEN | `now` off `want`: the set was refused (the 3-month cooldown, the trade policy or a treaty: read the market panel); `now` on and `month` short of it: the government or the trade policy moved it back. 2026-11-29 run (rules build 40b6b24fb, before `ask` was printed): `want=0 now=0 month=1 ai=1 country=RUS`, 1869. The same from GBR in September 1872 (2026-12-22). Since then that case, an AI government moving back a set that took, isn't BROKEN: it logs `TE_PA_INFO tariff_ai_moved` once a game and the check waits for the next pledged tariff, since the pledge sets the level again each month | the pledge is the player's to keep by hand (the event's tooltip says "set it to …" in place of setting it), and the monthly check reads the level and counts a lapse as a refusal (built) |
| `firm_research` (Task 7) | a research grant (`te_pa_gen_research_era_<N>`), read just before and just after it; a grant that crosses no threshold over progress already there, or completes the technology, concludes nothing and the check waits for the next | `scale=points`: a threshold of 10 or more holds after the grant and not before, or three quarters of the grant after and a quarter not before: `add_technology_progress` from a firm's turn lands at once, and `has_technology_progress`'s `progress >= Y` is in its points. `scale=share`: more of the thresholds below 10 hold after than before (`share_ladder` b->a, of 0.001, 0.01, 0.1, 0.5, 1) and none of 10 or more (`points_ladder`, of 10, 100, 1000, 10000): it lands, and Y is a share of the technology's cost | `landed=no`: nothing holds before or after, at 0.001 either: the grant did not land (`debug.log` or `error.log`: "You need to acquire the technology"), or its progress cannot be read in the effect that adds it, or the trigger's form does not load (`error.log` at startup); the technology panel's bar tells which. `threshold_ignored`: it holds at 1,000,000 before a grant | the firm's research as a timed `country_weekly_innovation_mult` modifier on the home country, sized to the grant, in place of `add_technology_progress`; a scale of share needs no fallback, only the check's reading |
| `state_throughput_reach` (probe 12) | armed in the state pulse just before a harsh company town's modifier is first applied in a state (the town at strength 10 or more, the state holding a building of the firm's main type); read at that state's next monthly pulse | `here` rose by `want` (the town's throughput at its strength, to 0.002), and where another of the owner's states holds the same building (`other_has=1`) `other` did not move: a state modifier's `building_<type>_throughput_add` reaches that state's buildings of the type and no others | `here` off by `want`: the state line doesn't reach the state's buildings, or the multiplier (`var:te_pa_st_town_mult`) didn't resolve against the state; `other` moved too: the line reaches the type's buildings elsewhere (or another modifier moved it that month: read the numbers) | the harsh town pays its firm Funds and gives no throughput: drop the throughput lines from `te_pa_town_harsh_<type>` (`gen_private_actors.py`) and add a quarter's Funds in `te_pa_town_quarter`. Task 8's relief lift at the seat rests on the same probe |
| `strike_read` (probe 15) | the first monthly pulse, with the rule on, of a country where vanilla's Strike entry is active (`has_journal_entry = je_strike`) | `timer` reads (`strike_timer_var`, the entry's progress, months toward the general strike at 60), with `path` (1 the government is breaking the strike, 2 negotiating, 0 neither yet) and `struck` (incorporated states carrying a strike modifier, `state_has_strike_modifier_trigger`) | `timer=none`: the entry is active and `strike_timer_var` is not set, so vanilla keeps its progress elsewhere and the firms' answers move nothing | `has_journal_entry` alone, which Labor Peace's +30 already reads; `te_pa_strike_harden` and `_ease` read the variable first, so nothing breaks |
| `relief_line_cost` (Task 8) | armed at the first relief line whose weekly cost is a pound or more, at the quarter, just before its modifier is applied (the owner's Energy and Industry Programs mirror read before); read at the owner's next monthly pulse | `after` is at least `before` plus 99% of `want`: `te_pa_relief_<type>`'s `country_expenses_add = 1` at the multiplier held in `var:te_pa_rm_<type>` reaches the budget, and its mirror reaches the Breakdown | `after` short: the multiplier didn't resolve against the owner, or `modifier:` doesn't read the script-only mirror (read the budget panel: a "<company> Relief Line" line under Government Expenses says which); another Energy and Industry program ending in the same month moves the sum too | the line as a monthly `add_treasury` of its cost from `te_pa_relief_firm_quarter`, outside the weekly budget, with an `OUTSIDE_THE_BUDGET` line in `gen_budget_breakdown.py` |
| `state_holds_company` (probe 3) | armed as the first concession opens (its slot's `te_pa_c<N>_firm` set to the company); read at the slot's next quarter, before the quarter writes it again. A second line, `state_holds_company_gone`, arms as the first firm with a concession is disbanded (the company copied to `te_pa_sc_shc_gone` on the state) and reads at the state's pulse a month later | `state_holds_company`: the state variable reads back as that company. `_gone`: `resolves=0`, the variable no longer enters a scope once the company is gone | `state_holds_company`: the slot was found only by its firm type's number and home (`te_pa_cn_slot_of`'s second branch), so a state variable doesn't hold a company scope. `_gone resolves=1`: a dissolved company still enters a scope (the clear at `on_company_disbanded` keeps the slots clean either way) | built: the type's number and the home country name the firm (a country establishes a company type once); the Abroad rows' and the map's names then need the firm found through the home's companies (`any_company` by `te_pa_g_type`) |
| `involvement_added` (probe 1) | armed at the first quarterly `add_involvement` in a region where the concession's home holds no interest tier (None); the adds of that concession summed; read after each add | the home's tier in the region rose (with `added`, what went in by then): Involvement added from a pulse stays long enough to move a tier | `added` reached 2,500 (vanilla's Texas entry's step from None) and the tier is still None: script-added Involvement doesn't stay, or `add_involvement`'s `value` takes no script value (the effect gets `scope:te_pa_cn_state.var:te_pa_cn_w_add`) | Involvement added once when a concession opens, a literal, and never taken back (probe 1's own); a literal ladder if only the script value fails |
| `colonization_rights_pact` (probe 5's answer) | armed at the first colonization rights Back on the frontier creates (the host, the trading post's state, the home, whether its law has colonial affairs); read at the home's monthly pulse a month later | `pact=1 truce=1`: the home holds vanilla's `colonization_rights` pact over the host and the two-way truce its requirement reads, so `create_diplomatic_pact` makes a pact vanilla marks unselectable (`colony` says whether a colony of the home grows in the state region yet) | `pact=0`: the engine refused the pact or its requirement cancelled it at once (`truce` says whether the truce held) | built and automatic: while the home holds no rights over the host, the trading post's colony growth twice over (`te_pa_cn_post_write`); else a play of the mod's own with the `colonization_rights` war goal |
| `cc_demand_play` (the 2026-12-13 pledges design § 12) Its predecessor `play_from_script` (a vanilla play pressed from script, retired by #2608) **read OK on 2026-12-13** in the owner's game (main at 1d382218d, 1952.12.8). | armed at the first Corporate Concessions demand pressed for a pledged firm (`te_pa_gp_press`); read at the home's next monthly pulse | the home leads a play the country asked is party to, or is at war with it: vanilla's `dp_default_treaty_article` started from script with the article goal added from play scope. Open the play and check that its primary demand is Corporate Concessions naming the firm, and whether the type's opening money transfer stayed beside it | no play of the home's against the country asked a month on: the type or the article goal with a `company` input refused it | a humiliation play, which counts as acting on the pledge (honored) but can't win the treaty |
| `involvement_taken_back` (probe 1, its negative half). **BROKEN 2026-11-29** (a harness run, a year on from a copy of the 1936 save: `tier_before=4`, not fallen a month later; which of the two readings it is, is #2171's to settle, with the bounds assertion `add_involvement` trips) | armed at the first Involvement of 2,500 or more taken back (since issue #2171 what is taken back is the faded tally, what could still remain of the concession's adds, so it seldom arms: the fix_inv lines below read the take-back instead) (Forbid's Comply or Stay quietly, Enforce the Order won, Compensate) where the home holds a tier in the region; read a month later | the home's tier in the region fell: a negative `add_involvement` takes Involvement back | the tier did not fall: it takes nothing back, or the home's other Involvement there holds the tier (look at the diplomatic lens's figure before and after) | take nothing back (spec § 16, probe 1); drop the add in `te_pa_pr_take_back` |
| `fix_inv_add` (issue #2171) | the first add of Involvement to a country at Pervasive (4) or Hegemonic (5) in the region (a concession's quarterly add, to its home or its protector, or Back's step) | always OK, with `tier`, `asked` and `added`: at 5 `added=0`, at 4 at most 1,000 | (no BROKEN form; the bounds assertion `add_involvement` tripped, `error.log`'s Involvement line, coming back is the failure) | hold every add at Pervasive or above to 0 (`te_pa_inv_room` 0 from tier 4) |
| `fix_inv_take` (issue #2171) | the first Involvement taken back (Forbid's Comply or Stay quietly, Enforce the Order won, Compensate) that shows something: the fade's tally above 0 or the home at Observant or above (the second review; most take-backs read 0 at None) | always OK, with `tier`, `built` (what the concession added in all: what the take-back took before the fix), `left` (what the fade at 20 a week leaves of it) and `taken` (that, held to the bottom of the home's tier less 100, the decay of the 30 days a risen tier is kept, so 0 at Observant and None): `built` above the top of `tier` (100 None, 1,000 Observant, 2,500 Engaged, 5,000 Influential, 9,000 Pervasive) means the old take-back would have passed 0, the issue's second case | (no BROKEN form; the assertion coming back is the failure) | take nothing back (spec § 16, probe 1's fallback) |
| `state_card_list` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 5, 1836: `state=Ecuador owner=ECU lines=1 read=1`; OK in all 9 runs that read it, 5 fixtures since 2026-12-11) (spec § 7 fact 4; the second pass, Task W3) | armed at the end of a country's quarterly `te_pa_cards_refresh` on the first state it gave the state card's lines, with their count and the month they were made (`te_pa_st_cards_q`); read at that country's first monthly pulse a month or more later | `lines` = `read`, one or more: the state's own variable list `te_pa_st_cards` still holds every line (a script container parented to the state, tag `te_pa_card`) a month on. Whether the state view draws them (`State.MakeScope.GetList`, as `gm_trophies_here` does) is the in-game item's, which no script can read | `read` below `lines`: the containers did not last on the state's list. A list rebuilt since (a click's refresh, the quarter), cleared (the rule off) or rebuilt by another owner disarms the check, which then arms at the next refresh | the card filters the owner's firm rows (`te_pa_rows`) by state, and a host's concessions by its Abroad rows (`te_pa_ab_here`), with no list on the state |
| `rights_treaty` (spec § 7 fact 2; the Concessions track, Task C5) | armed at the first investment rights treaty an AI government signs for a firm's pledge (`te_pa_rights_ai_treaty`, once its guard passed: the host, the home and the month) and read at once; if the article is not there yet, read again at the home's monthly pulse a month later. No line while the case says nothing: the home gone, or at the later read the host gone, the two at war or one the other's subject; the check then arms at the next such treaty | `article=1` (`months=0` when read at once): the host holds a `foreign_investment_rights` article with source the host and target the home, so `create_treaty` from a pulse makes an in-force investment rights treaty between two AI countries without the host's acceptance, and the pledge is kept at that month's read (line 162) | `article=0`: no such article at once nor a month on, the two at peace and neither the other's subject: the treaty was not made, was made as a draft, or waits on the host's acceptance; the AI's pledge then stands as a player's would, kept only by a basis made otherwise. A host that broke the treaty within its first month can still read here: check the host's treaties in the save before calling it | the spec's (§ 7 fact 2): an AI government's Grant weighed only where it already holds leverage or rank over the host, making the article directly; or no AI government grants this kind |
| `rights_overlord_basis` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, November 26, 1836: `via=1 own=0 code=2 host= overlord= home= state=Cuba Central`) (the third pass's rights track, R1) | after the legal basis is written for a candidate site (`te_pa_cn_site_weigh`) or a concession's quarter (`te_pa_cn_basis_read`): the first host that is a subject, not of the firm's home, not decentralized, whose top overlord holds a `foreign_investment_rights` article whose target is the home, found by a walk of the overlord's treaties apart from the trigger it checks. No line while no such host and article turn up | `via=1 code=2`: `te_pa_cn_rights_via_overlord` reads the overlord's grant (its `top_overlord ?=` scope and its `source_country = <host>.top_overlord` chain work), and the state's basis is 2, Investment Rights through its overlord; `own=` says whether the host had granted its own as well | `via=0`: the trigger missed the article the walk found (the scope or the chain failed); or `via=1` with another code (a basis read before it, or none) | basis 2 reads the host's own article only, the behavior before the third pass, so a subject's firms ask in vain (the owner's report of 2026-11-30); the overlord's grant then needs another reading, such as a walk of its treaties as the self-check's |
| `cn_privilege_cost` **OK 2026-11-29** (a harness run on a copy of a 1936 save: wanted 30.7, the budget line moved 0.0 to 30.7, 20 of 27 levels owned) (plan fact 7, with fact 5's reading; the Concessions track, Task C3) | armed at the first host refresh (`te_pa_cn_host_refresh`, the host's quarter) whose weekly sum of its foreign concessions' privilege is a pound or more and that does not hold Concession Subsidies yet, before the modifier is applied (the host's Energy and Industry Programs mirror read before); read at that host's next monthly pulse (`te_pa_ex_monthly`) | `after` is at least `before` plus 99% of `want`: `te_pa_cn_host_privileges`' `country_expenses_add = 1` at the multiplier held in `var:te_pa_cn_priv_wk` reaches the host's budget, and its mirror the Breakdown. `levels_read=yes`, `owned` of `of` (the slots under a basis for real investment priced so far, and the `levels` summed) above 0: `"levels_owned_by_country(scope:te_pa_home)"` reads as a value (fact 5). `levels_read=untested` (`owned=0`) tests nothing of fact 5, though OK still holds for the budget: look for the `TE_PA_INFO cn_privilege_cost_levels` line that follows when a slot first reads owned levels; none in a long game with many slots priced is a lead to check in a save, not proof, since the home's investors may own nothing there | `after` short: the multiplier didn't resolve against the host, or `modifier:` doesn't read the mirror (read the budget panel: a "Concession Subsidies" line under Government Expenses says which); another Energy and Industry program ending in the same month moves the sum too. A host whose concessions closed before the read disarms it for the next | the cost as a monthly `add_treasury` from the host's refresh, outside the weekly budget, with an `OUTSIDE_THE_BUDGET` line in `gen_budget_breakdown.py`; for fact 5, privilege at the base multiple everywhere (the owned-levels term 0) |
| `concession_draw` **OK 2026-11-29** (the same run: wanted 0.062, the state's sum moved 0.100 to 0.162) (plan facts 2 and 8; the Concessions track, Task C4) | armed in the state pulse at the first concession that draws (a legal basis, not kept quietly, strength 10 or more, of a firm type with a draw group) whose modifier was not on the month before (a new concession, a basis regained, a quiet one exposed), in a state with no other concession, before its modifier is applied: the state's construction efficiency of the type's first draw group (`before`, `te_pa_gen_cn_draw_read`) and the state's levels in that group (`levels`); read at that state's next monthly pulse, before the re-apply. A `TE_PA_INFO concession_draw_levels` line follows twelve months after arming | `after` is at least `before` plus 99% of `want` (the multiplier last applied times `concession_draw`): `te_pa_concession_<type>`'s `building_group_<group>_construction_efficiency_add`, at the multiplier held in `var:te_pa_st_cn_mult<N>`, reaches the state's sum and `modifier:` reads it in state scope; `after` minus `before` equal to `want` says nothing else moved it. The info line's `levels` then and a year on (whoever built them) are data for the owner on whether the draw brings investment, not a verdict | `after` short: the multiplier didn't resolve against the state, a state modifier's building group field doesn't reach the state's sum, or `modifier:` doesn't read it in state scope (the state's modifiers tooltip, "<company> Concession", says which); another source of that group's construction efficiency falling in the same month moves the sum too. A slot that stops drawing before the read disarms the check for the next | no draw: `concession_draw` 0 in `private_actors_config.py` and a rerun of `gen_private_actors.py`, which writes the concession modifiers with no line; the state card hides the figure at 0 |
| `cc_names_firm` (plan facts 3 and 4, spec § 7 fact 3; the Concessions track, Task C6; its own done flag, `te_pa_sc_ccn_done`, from 2026-12-18, #2736: it shared `law_camp_chance`'s until then and never armed) | the first monthly pulse (`te_pa_rights_monthly`, its end) of a country that is the target of an in-force Corporate Concessions article, found by the article's type and that party alone; it waits, with no line, while the named company is not a firm of that country with a record, or while no third country has a company to compare | `input=1 named=1 other=0`: the article's `input_company` resolves to a firm of the target, and the basis trigger itself (`te_pa_cn_b_cc`, the article's source as the host) holds for that firm and not for another country's company, so basis 4 licenses the named firm alone; and a firm was named at all, so the treaty window (or the AI) offered the target's companies (fact 3). Item 262 looks at the window itself | `input=0`: the company input read as nothing, or the company it named is gone (the diplomacy panel shows which); `named=0`: `input_company ?= <a company>` failed for the named firm; `other=1`: it held for a company the article does not name | the plan's: a scripted button on the host's Abroad section granting a named foreign firm the right, held in script and read as basis 4 |
| `law_tooltip` (the firms in the law tooltip, 2026-11-29). **OK 2026-11-29** (a harness run on a copy of a 1936 save: `number=11 want=11 for=0/0 against=5/5 shown=1`, a country enacting a covered law) | the first monthly pulse, with the rule on, of a country enacting a covered law on which some firm stands (`te_pa_debug_lawtip_read`, from `te_pa_debug_politics_monthly`) | `number` = `want`, above 0: the enacting law, a law scope (`currently_enacting_law`), saved as `scope:te_pa_tip_law` as the tooltip saves the hovered law, matches the law table through `scope:te_pa_tip_law.type = law_type:<law>`; `for` and `against` each equal the Politics section's live count (`te_pa_side_count_<side>`); `shown=1`. Whether the tooltip's `Law.MakeScope` arrives as a law at all, script cannot see: item 273 | `number=0`: a saved law's type does not compare to a law type that way; counts that differ: the generated ladder misses a law (a generator bug) | `number=0`: the block's first level alone, the law being enacted from the Politics section's stored figures, a side with no spender yet shown by its count alone: `FIRMS_ANY_LAW = False` in `gen_law_effects_gui.py`, then rerun it and `organize_loc.py` |
| `law_camp_chance` (the third pass's laws track, 2026-11-30; pa5) | the first reading of each of the first ten campaigns for a law in the game (`te_pa_debug_camp_chance`, from `te_pa_camp_read`) | `above` 1 or more, `outside=0`, and `advance` or `stall` not one value: the quoted `"enactment_chance_for_law(law_type:<law>)"` and `"stall_chance_for_law(law_type:<law>)"` store the chances as numbers (read so in game on 2026-11-30; a campaign's law does not pass yet, so many readings are low) | `above=0`, `outside` above 0, or every reading one value: the numbers are not the chances (a law in force, one the country cannot enact or one nobody in government backs reads only the country's `country_law_enactment_success_add`, 0 to 0.05 from the mod's spare-authority bonus, `legislative_efficiency`; 0.05 in 1836 Britain, where the readings of 2026-11-30 were taken); or, since pa5 with the pick's floor on, every reading at the floor although each law's pick read it above the floor that turn (`te_pa_gen_camp_chance` disagrees with `te_pa_gen_try_chance`). The 64-year AI run read on 2026-12-01 logged BROKEN with every advance reading at 0.05 or less and stall readings from 0 to 0.34: the numbers were read, and its firms were campaigning for laws nobody in government backed, which read 0 to 0.05 by their country's spare authority (most of the run's campaigns were for Combination Acts), a degenerate input the old verdict took for unread numbers. Since pa5 `above` counts readings above `te_pa_law_pick_floor`, no campaign begins for a law at the floor, and ten readings all at the floor with the floor off (`LAW_PICK_BY_CHANCE` False) log nothing and re-arm. No verdict rests on a reading of exactly 0.05: unbacked laws reading 0 where authority is short are at the floor too | the block-form ladder of comparisons (`enactment_chance_for_law = { target = law_type:<law> value > N }`, steps of 0.05) the laws track first built; for the pa5 disagreement, a generator fault: compare the two readers |
| `law_camp_chance_enacting` (the same) | the first five readings of a campaign while its country enacts another law | `above` 1 or more (above `te_pa_law_pick_floor`): an enactment under way does not hide another law's chance (read so in game on 2026-11-30). Since pa5 a campaign the pick no longer names ends before its reading, so the readings are of laws the pick read above the floor that turn and an OK is all but given; `law_pick_chance` is the check that would see an enactment hiding every chance | `above=0`: every reading during another enactment is the floor, so no law is ripe while one runs (since pa5, only where the campaign's reader disagrees with the pick's) | ripeness during an enactment from the firm's last readings taken outside one |
| `law_pick_chance` (pa5, 2026-12-01) | the first 20 firms whose law pick weighed a law past its cheap tests (its side above 0, open, allowed: `te_pa_g_law_cands`), at the turn (inline in `te_pa_debug_turn`); unarmed while `LAW_PICK_BY_CHANCE` is off | `named` 1 or more, `outside=0`, and the named laws' chances not one value: the pick reads each law's chance to advance (`te_pa_gen_try_chance`) and names a law with backing; `laws` and `at_floor` say how many laws the firms weighed and how many read at the floor | `named=0`: every law twenty firms favor read at the floor, which a working reading gives only where nobody in government backs any of them (each then reads its country's spare-authority bonus, 0 to 0.05, or less under a negative `country_law_enactment_success_add` such as an amendment's), so every firm would name no law, campaign for none and petition for none; `outside` above 0: not a chance of 0 to 1; or every named chance one value | `private_actors_config.LAW_PICK_BY_CHANCE = False` and a rerun of the generator: every chance reads 1, so none is at the floor and the pick is by side alone (the floor at 0 would not do it: a reading of 0 scores 0) |
| `law_pick_factor` (pa5, laws close in score drawn, 2026-12-01) | the first 20 firms' turns (inline in `te_pa_debug_turn`, after `law_pick_chance`), each reading `te_pa_law_pick_factor` twice in a row as the walk reads it (a value multiplied by it), its draw the factor less 1; unarmed while `te_pa_law_pick_spread` is 0 or `LAW_PICK_BY_CHANCE` is off, where the factor is 1 by design | every draw within plus or minus `te_pa_law_pick_spread` (0.05), the lowest below 0 and the highest above, and `same` below `firms`: vanilla's `fixed_range` with named bounds (a negative one among them; the mod's first in an effect) rolls within them, and afresh at each read, so each law of a pick gets its own factor | a draw outside the spread (a law more than a tenth behind could be named, and the keep rule's margin over the widest swing no longer holds); none below 0 or none above (the range reads 0, one bound, or a negative bound as 0: the draw does nothing or only lifts); `same` = `firms` (one roll serves several reads, so the laws of one pick share a factor and never change places) | `te_pa_law_pick_spread = 0` in `te_pa_campaign_values.txt`: the factor reads 1 with no range read, and the pick is #2214's exactly, equal scores still drawn |
| `law_camp_mv_modifier` (the third pass's laws track, 2026-11-30) | armed in `te_pa_gen_mvm_quarter` at a movement money modifier's first application in a country since its total was made anew, at a multiplier that moves the reading by 0.025 or more either way (`te_pa_sc_cmm_min_move`; since 2026-12-01 money for it arms it from a tenth of its full total, money against from a quarter); read at that country's next monthly pulse (`te_pa_debug_camp_mv_read`) | the capital's `modifier:state_pop_support_<type>_mult` moved by 0.25 (the modifier's value, the size for) times the multiplier as applied, within 0.01, either way: a country modifier's state line reaches the country's states | `after` = `before`: it does not reach them (a law enacted or the rule switched off and on in that month could also move it: read the multiplier against the state's pop attraction tooltip) | movement money becomes patronage for the interest group the movement most influences |
| `favor_cartel_eased` (the third pass's Favor, F3) | #2288: armed at the quarter, before the country's refresh, on the first eased cartel whose main building type holds a cut of 1% or more in its country; read at the owner's monthly pulse a month or more on, where no cartel cuts that type any more (another cartel still cutting it: disarmed for the next) | the country's sum of the type's throughput (`te_pa_gen_cartel_tp_country`) rose by the cut it held (`want`, to 0.002): the eased cartel's part left the type's cut, and the modifier taken off cuts nothing | the sum moved by less, or not at all: the modifier taken off still cuts, or another line of the type's throughput moved the sum the same month | Ease the Cartel halves the cartel's strength for its term |
| `favor_invest_pull` (pa4's Invest Here) | armed at the first Invest Here in a state with no concession slot and no other firm leaning there (before its mark); read at the owner's monthly pulse two months or more on, while the state is still the owner's, one firm's and slotless (a term ended or another source there disarms it, to arm again) | `read` = `want` (1000, a concession's pull at strength 50): the state pulse writes Invest Here's pull for the firm's type's first building group | `read` below `want` (0): the pulse did not add it (the hook in `te_pa_cn_state_monthly`, the staged type, or the dispatcher's T and V) | `te_pa_fv_inv_on` 0 (`te_pa_favor_values.txt`) withdraws the request: the state card's section and the AI's use hidden, a term in force runs out |
| `favor_invest_could` (pa4's Invest Here) | read where a state card's list is built, at the player's click (inline in `te_pa_fv_inv_list_open`): of the country's firms that hold one of their building types or its resource in the state (`te_pa_gen_fv_inv_holds`), how many `can_construct_building` reads true for (`te_pa_gen_fv_inv_could`); fewer than three holders with none true says nothing, and the next list counts again | `could` 1 or more: the trigger reads true from script, in the state-scope form vanilla uses (`common/script_values/india_values.txt`, `events/india_events/british_dictates.txt`); it does not rule out a true everywhere (item 366's landlocked state) | `could=0` with three or more holders: it reads false from script, and Invest Here lists no firm anywhere (or every holder there is at its resource's cap: read the state's buildings) | offer every firm that holds one of its building types or its resource in the state (`has_building`, `has_potential_resource`: `te_pa_gen_fv_inv_holds` in `te_pa_fv_inv_could`'s place) |
| `court_cartel_ministry` (pa5, 2026-12-01) | the first monthly pulse, with the rule on, of a country whose Ministry of Consumer Protection stands at 2 levels or more (inline in `te_pa_debug_monthly`) | `read` is 5 times `level`: the institution's `country_cartel_suit_chance_add`, on its own `modifier`, reaches the country's `modifier:` sum scaled by its level, which the suit's chance reads | `read` 0 (the line does not reach `modifier:`) or 5 whatever the level (not scaled); a level changed the day before may read BROKEN once, so read the logged level against the save | the term reads the level by the quoted `institution_investment_level` and multiplies by 5 (`te_pa_consumer_ministry_level`, the first build of 2026-12-01) |
| `court_labor_ministry` (pa5, 2026-12-01) | the first monthly pulse, with the rule on, of a country under Pro-Labor or Pro-Capital Ministry of Labor with the institution at 2 levels or more (inline in `te_pa_debug_monthly`) | `read` is 5 times `level` under Pro-Labor, -5 times under Pro-Capital: a law's `institution_modifier` line reaches the country's `modifier:` sum scaled by the level | anything else, as above | the term reads the law (`has_law`) and the level (`te_pa_labor_ministry_level`) and multiplies by 5 or -5, the first build |
| `ma_hooks_read` (the actor chassis S4, 2026-12-01) | after 20 movement actors' turns with a voice and support above 1% (`te_pa_debug_ma_turn`, from `te_pa_ma_turn`); only where something is hosted (the debug host's build, or S5's labor) | each read its dues above 0 (`dues` = `turns`), its support above 0 (`support` = `turns`), and some read a temperament axis that is not 0 (`axis` 1 or more); the first turn's dues and support follow. **Read OK on 2026-12-02** (the soak, run `20261202T072404Z`): `turns=20 dues=20 support=20 axis=11 first_dues=132 first_support=0.065`, January 10, 1836. **Read OK again on 2026-12-02** in the owner's campaign (1.15.3, launch 16:56, `main` at about `380a1d4f9`): `turns=20 dues=20 support=20 axis=19 first_dues=2812 first_support=0.250`, December 13, 2001 | `dues` below `turns`: the country's GDP or the dues' share reads 0 on a movement; `support` below `turns`: `political_movement_support` reads 0; `axis=0`: the voice's traits and ideology do not read through `te_pa_exec_now` | no dues: read the support through the movement's pops (S5); no axes: the group leader's voice alone, or a temperament by the movement's core ideology |
| `ma_mirror_round_trip` (the actor chassis S4) | armed at the first suspend, with the rule on, of a record holding Funds (its mirror written); read when its movement's type re-forms in that country a month or more later (`te_pa_ma_attach`) | the record came back whole: `fields` = `of` (every lasting field it held, and the arming's own mark), `funds` = `funds_was` above 0, `turns` = `turns_was`, and the stamp the suspend set (`te_pa_ma_sc_month`) moved by exactly the months it waited (`stamp` = `now`). It does not fire when the country's pulse falls in the month of the suspend (the gap is 0: Britain's in session `20261202T121959Z`); a later suspend arms it. **Read OK on 2026-12-02** (the soak): `fields=79 of=79 funds=54.47 funds_was=54.47 turns=2 turns_was=2 months=1 stamp=22048 now=22048`, Makran, May 6, 1837. **Read OK again on 2026-12-02** in the owner's campaign (1.15.3, launch 16:56, `main` at about `380a1d4f9`): `fields=84 of=84 funds=1552.46 funds_was=1552.46 turns=2 turns_was=2 months=1 stamp=24027 now=24027`, April 25, 2002 | `fields` below `of`: a field the mirror missed (a field added to the record but not to `MA_MIRROR_FIELDS`, or a mirror read the generator dropped); `funds` or `turns` off: the record changed while it waited, or the mirror held an older copy; `stamp` off: the shift misread the gap | a field lost: add it to `MA_MIRROR_FIELDS` and regenerate (the reach test's `RecordFieldTest` should have caught it); a stamp off: move the stamps by the mirror's month in `te_pa_gen_ma_mirror_read` itself |
| `ma_revolution` (the actor chassis S4) | the first restore, at the winner's next pulse, of a movement actor's record after revolutionaries won where the loser held a mirror of its type (`te_pa_gen_ma_cw_restore`, from `te_civil_war_on_won`); or, at the first revolutionaries' win whose loser does not resolve there, at once (`te_pa_repair_after_civil_war`, `loser=none`), under the same done mark, so no OK follows; either only where the host can hold anything (`te_pa_gen_ma_any_hosted`: the debug switch on, or `MA_HOSTED` naming a type) | the restored record's `te_pa_ma_born` is the nation's (`born` = `want`, the loser's mirrored month), not the war-time record's. **Read OK on 2026-12-02** (the soak): `born=22032 want=22032`, May 12, 1838, after Modena's peasant revolt won; and again on a 2005 game the same day (run `20261203T020753Z`): `born=24020 want=24020`, September 25, 2005 | `born` not `want`: the loser's mirror did not resolve at `on_civil_war_won`, or the winner's own value of the variable beat the copy; `loser=none`: the loser does not resolve at `on_civil_war_won`, so no mirror was copied and the winner's own records stand | copy the original's mirrors onto the uprising at `on_revolution_start` under a second prefix and restore from that |
| `org_joins_uprising` (A1a) | the first organization to join its movement's civil war (`te_pa_org_month`, at the monthly walk) | it joined within a month of its country first reading the war (`joined` at most `war_read` + 1); `link` says which link read it: 1 the movement's own `civil_war` (a revolution), 2 the country's civil war's `political_movement` (a secession). **Read OK on 2026-12-02** (the soak): `joined=22261 war_read=22261 link=1`, Portugal, February 24, 1855 | `war_read=0`: its country took no stamp, so the war was read only through the movement; `joined` later: the link reads late in the war | the country-side walk alone (`any_civil_war` with `political_movement`), or the movement's `civil_war` alone, whichever read |
| `org_war_reads_started` (A1a, the review of #2249) | each answer once a game: OK at a joined organization's first month after its join whose war still reads begun; BROKEN at the first defeat (`te_pa_org_uprising_lost`) of an organization whose movement a civil war below progress 1 still names (`te_pa_org_month`) | OK: a civil war that has begun keeps `civil_war_progress` 1 while it runs, so the join's test (`te_pa_org_in_uprising`, progress 1, since a civil war object exists while a revolution only brews) holds through the war. **Read OK on 2026-12-02** (the soak): Portugal, March 26, 1855 | BROKEN `link` 1 (the movement's own `civil_war`) or 2 (the country's civil war's `political_movement`): either the war's progress fell below 1 while it ran, a defeat mid-war, or a revolution brewed again at once after the defeat, which is right; the war's end in the log says which | stay joined while either link holds at any progress (`te_pa_org_cw_linked`), joining still only at progress 1 |
| `org_took_power` (A1a; armed only for a type in `ORG_BUILT` since the soak fixes of 2026-12-02) | the first organization restored on a revolution's winner (`te_pa_org_took_power_read`, at its movement's attach after the win), within a year of the win: only a type in `ORG_BUILT` reaches it; only where the host can hold anything | the restored record is Moderate (`stage=1`): the winner's type was read off `var:te_cw_type` (the civil-war layer's copy, kept on the uprising from the revolution's start) at `on_civil_war_won` and the mark reached the mirror | `stage` above 1: the mirror's stage was not the one the mark wrote. **Read BROKEN on 2026-12-02** (the soak), in the old form `type=none` at a peasant revolt (Modena, April 20, 1838): vanilla removes `civil_war_type_var` in `on_civil_war_won`'s own effect before the mod's hook, so no win was marked (Portugal's Union won in 1855 unmarked), and the once-a-game verdict was spent on a type with no organization. Fixed: the type is kept as `te_cw_type` from the start, a win with no type kept is a `TE_ORG cw_won` line and spends nothing, and `org_cw_type` reads the start. The OK is unread | set the stage at the attach from the mark |
| `org_cw_type` (the soak fixes, 2026-12-02) | the first revolution's start in the game (`te_pa_org_cw_start_read`, from the civil-war layer's `te_civil_war_on_revolution_type`), only where the host can hold anything; each start also logs a `TE_ORG cw_start` line, and each revolutionaries' win a `TE_ORG cw_won` line (`kept`, `built`, `vanilla_var`) | the type that rose was kept on the uprising (`te_cw_type`): `via=1` read as vanilla reads it (the country's revolution begun, its `political_movement.type`), `via=2` only from the copy of `civil_war_type_var`; `vanilla_var=1` says the engine ran `on_revolution_start`'s own effect before the mod's child on-action. **Read OK on 2026-12-02** (session F, `main` at `b6b3c17b8`): `via=1 vanilla_var=1 built=2 … date=February 2, 1900`, the type that rose kept on the uprising at its revolution's start, read as vanilla reads it (the first half of #2257's took-power fix seen in game). **Read OK again on 2026-12-02** in the owner's campaign (1.15.3, launch 16:56, `main` at about `380a1d4f9`): `via=1 vanilla_var=1 built=2`, July 15, 2003 | no type kept: neither read worked (`method` 2: no revolution begun in the country at its start; `vanilla_var` 2: vanilla's variable not written yet) | mark the type on the uprising at the organization's join (`te_pa_org_month`'s 366), from its movement's civil war |
| `org_ai_suppress` (A1b; re-armed on 2026-12-02, #2302, markers `te_pa_sc_org_supp2_*`) | the first pairing to suppress a movement (`te_pa_org_ai_pair`: an AI government's Restrained organization, not suppressed, where the speech law is not Protected Speech and 100 authority is free) arms it on that movement: a reference to it, its type's number (`te_pa_gen_mv_n`), its country, and `took`, whether it read suppressed at once after the call. Read at that country's next quarter (`te_pa_osa_selfcheck_suppress_read`, called from `te_pa_quarter` before the pairing runs again, whether or not the AI still governs). No verdict, a `NO_VERDICT … why=<n>` line and the next pairing arms it again, where the pairing would no longer hold it: the movement gone or re-formed (1), the pairing's mark gone, as after the rule off (2), frozen in its uprising (3), no longer Restrained (4), Protected Speech in force (5), the country no longer AI-governed (6), free authority below 0 (7); or the country never read it within two quarters, gone or the rule off that long (8) | the movement reads suppressed a quarter later: `set_suppression = yes` from script holds on a movement an AI government holds. **Read OK on 2026-12-02** (session F, `main` at `b6b3c17b8`, the first version): `country=Greece … date=September 8, 1900` (it printed the movement as `_name`, a saved scope's name in a `debug_log`; the line now prints its type's number, staged in a global) | the movement is not suppressed: the engine's own AI, or the engine, undid it (`took=1`), or the call never took (`took=0`; whether a suppression reads at once in the same effect is unread); the line prints `authority` (free) and `promoted`, whether vanilla now promotes it. **Read BROKEN on 2026-12-02** in the owner's campaign, the first version: `type=21 country=Sokoto … date=May 7, 2003`. The archived saves (`D:\vic3te-data\crash-2026-12-02-1741\`, read with `pa_save_scan.py --movements` and the movement records' `managed_status`) rule out a stale mark there: the only movement in the world holding the pairing's mark was Sokoto's Labor movement, the same movement object in all five saves (no disbanding), armed in February 2003, Restrained throughout, under Outlawed Dissent; and it was not suppressed in the saves of April 1, July 1 or October 1, 2003, each about two months after a quarter's pairing (February 7, May 7, August 7). Sokoto suppressed and promoted none of its movements in any of the five saves. So the reading looks genuine, but one OK and one BROKEN don't settle it; the first version also read any marked movement of the reading country, so it is re-armed on the movement it armed, with the exclusions and figures above, for a third reading. **Read BROKEN on 2026-12-14**, the re-armed check's first reading (the QA harness, fixture 9003171e3e66, run 20261214T193235Z): `type=11 country=Uruguay authority=156 took=1 promoted=1 … date=August 26, 1837`. The suppression read at once after the call (`took=1`), 156 authority was free, the movement was still Restrained and marked and the speech law allowed it; a quarter later it was not suppressed and vanilla was promoting it (`promoted=1`). So the call takes and the government's own vanilla AI replaces it within the quarter: two BROKEN of three readings, and this one with the stale-mark cases excluded. The fallback is the owner's call (#2717) | drop step 2 of the AI quarter (the pairing) and leave suppression to vanilla's AI |
| `org_strike_seat` (A2a; re-armed on 2026-12-02 as `te_pa_sc_org_strike_2` for a line whose figures read, #2300) | the first strike a Union calls whose firm can show it (`te_pa_orgv_selfcheck_strike`, at the strike: the firm's labor factor above 0, its Labor Peace pressure above 0 before the mark and below 100 after it, where the clamp would hide the term), read at once from the mark the strike just set on the firm's seat | the firm's Labor Peace rose by the strike's points (as the strike staged them, not read back through the seat) times its staff band and labor factor (`gap` within 0.01; the line prints `before`, `rise` and `expected`, staged in globals, and names the firm by its type's number, `type` (`te_pa_g_type`, `te_pa_gen_assess`'s branch order), and its country's tag): a firm's value reads its seat's state variable through `var:te_pa_seat` in the same effect. **Read OK on 2026-12-02** (the owner's campaign, May 4, 2002, `main` at about `380a1d4f9`). The verdict stands: the OK branch tests the figures in the effect, where the saved scopes are in place (`expected` above 0, `gap` within 0.01). The figures that line printed were wrong: `firm= rise=52.83 expected=0.00`, with `Value of wrong type in 'te_pa_orgv_sc_rise:0'` beside it, because its `ScriptValue` reads and `SCOPE.sCompany` saw no saved scope, so `rise` was the firm's Labor Peace after the mark, `expected` 0 and the firm blank. Re-armed with the figures staged. **The new line read OK on 2026-12-02** (harness run `20261203T020753Z`, a copy of the owner's 2005 game): `type=42 country=TUN before=75.15 rise=5.76 expected=5.76`, September 4, 2005, with the figures in place | the rise differs from the term: the firm's read of its seat's mark (`te_pa_p_labor_org_strike`) does not see it | the mark on the struck firm's own record (a company variable the strike sets, read by `te_pa_p_labor_org_strike` in place of the seat's), the state modifier kept on the seat |
| `org_assassin_exec` (A2b) | the first successful assassination in a game (`te_pa_orgv_assn_kill` arms it: the victim marked `te_pa_orgv_victim`, the firm and the month in globals), read at the next month's walk (`te_pa_orgv_selfcheck_assn_read`, from `te_pa_org_monthly`) | the firm has an executive and it is not the marked one: `kill_character` on a company's executive kills him and the engine names another (`TE_SELF_CHECK OK org_assassin_exec firm=…`) | BROKEN: the firm has no executive a month on, or still the marked one (the kill did not take, or no successor was named) | the Union's Assassinate dropped from its verb lists (`te_pa_orgv_act`); the firm gone by the reading clears the check unread |
| `org_regicide_succession` (B1) | the first head of state an organization kills in a game (`te_pa_orgv_regicide_attempt` calls `te_pa_orgv_selfcheck_regicide`: the victim marked `te_pa_orgv_victim`, the country and the month in globals), read at the next month's walk (`te_pa_orgv_selfcheck_regicide_read`, from `te_pa_org_monthly`) | the country has a ruler and he is not the marked one: `kill_character` on a head of state kills him and the engine's succession names another (`TE_SELF_CHECK OK org_regicide_succession country=…`) | BROKEN: a month on the country has no ruler, or still the marked one | the head of state dropped from the carriers' aims (`te_pa_orgv_regicide_open`: the heir alone, or neither); a country gone by the reading clears the check unread, and the next kill arms it again |
| `org_gov_stance` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, July 6, 1836: `sum=4 law=139`) (#2298) | the first AI government's answer to a Demand (`te_pa_org_pt_ai_answer` calls `te_pa_org_selfcheck_gov_stance`) where the trigger form, `te_pa_gen_od_gov_keeps`, finds a governing group above neutral on the law and none below; other answers are left out, since the sum could then rightly be 0 | the generated `te_pa_gen_od_gov_stance` (an `every_interest_group` a band, `law_stance` in its limit) reads `sum` 1 or more: the bands' limits read each governing group's stance on the law (`law` its number in `ORG_DEMAND_LAWS`) | `sum` 0 or less: the limits do not read `law_stance` on the group, and an AI answers a Demand on its posture alone | the former form, an `if` chain a band inside one iterator a law, which read right in game (five AI grants on the stance in the owner's 2003 autosave) at the cost of a load-time line a band |
| `org_slot_key` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T205322Z, March 4, 1836: `slot=1 type=40 people=1`; OK in all 5 runs that read it, 2 fixtures since 2026-12-11) (C, § 14) | the first slot taken in a game (`te_pa_org_slot_take`: the slot's type, `who` from the movement's own `culture` or `religion`, then the attach) | the attach found the slot again from the movement's own link: `culture ?= { this = prev.owner.var:te_pa_mai<n>_who }` (or `religion`) compares a stored culture or faith equal to the movement's (`slot`, `type` its `te_pa_gen_mv_n`, `people` 1 culture, 2 religion) | the find missed: the slot is let go and no record is made | one organization a slot type a country, its largest movement, keyed by type (§ 14's limit) |
| `org_two_slots` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T205322Z, March 12, 1836: `slot=2 type=37`; OK in all 5 runs that read it, 2 fixtures since 2026-12-11) (C, § 14) | OK at the first take whose record is its country's second of one slot type, the first in another slot; BROKEN at the first ranking that finds a movement with no record matching a slot a live record holds (`te_pa_org_selfcheck_slot_collide`) | two movements of one type in one country, each its own people, hold two slots (`slot`, `type`) | a recordless movement matched a slot another movement's live record holds: the stored people do not tell two movements apart (`matched`, the count; the match is dropped) | as `org_slot_key`'s |
| `org_slots_largest` (C, § 14) | armed by the first challenge that carries with no other unslotted movement past the target too (a queue of challengers would read BROKEN), read after the refill | the largest unslotted movement no longer beats the smallest slotted one by both margins (`smallest`, `largest_unslotted`; a waiting slot reads 0) | it still does: the ranking's `ordered_political_movement` by `te_pa_ma_support_value` did not take the largest | rank by support read afresh at the ranking into a variable, as the check itself reads it |
| `org_victims_by_standing` (B2, § 21.19 "Pairs") | the first deed in a game whose state holds 1,000 or more people below the victims' line and at least one pop at or above it (`te_pa_orgv_selfcheck_deed`, at the end of `te_pa_orgv_d_strike`), read within the deed's own effect: the victims and the spared before the kills (`v0`, `s0`) and after them (`v1`, `s1`) | the spared kept 99.9% or more of their number and the victims fell to 99.6% or less (`TE_SELF_CHECK OK org_victims_by_standing state=… victims=a->b spared=c->d`): culture and religion passed together to `kill_population_percent_in_state` act as AND, so only the victim pairs died | BROKEN: the spared fell by more than 0.1%, or the victims did not fall | pass the culture alone, and only for a culture with no pop at or above the line in the state (checked by `any_scope_pop` first), so no accepted pop can be hit; a smaller state reads no verdict and the next deed arms it. Read at once, not a week later as the design wrote: a pop's size moves within the effect, and a census a week on has moved for other reasons |
| `org_flight_abroad` (B2, § 4.3) | the first deed in a game whose victims with a destination number 1,000 or more (`mv`), read within the deed's effect after the moves | the victims fell by 2.5% or more of `mv` after the kills (`TE_SELF_CHECK OK org_flight_abroad … movable= fled= need=`): `move_partial_pop` moves a pop abroad | BROKEN: they fell by less | no flight, and D1 counts the deaths alone (the kin from the victims' cultures, no receiving country) |
| `favor_market_goods` (P2 of the 2026-12-03 play-test notes, Favor's export market) | the first promise of no tariffs (`no_tariffs`) whose beneficiary is a country with firms, at that country's monthly pulse (`te_pa_fv_mk_selfcheck`, once a game) | every such article reads exactly one good (`input_goods = g:<good>` tried for every good, the generated `te_pa_gen_fv_mk_goods_n`; `articles`, `one`), so a promise of no tariffs on a firm's output pays and one on another good does not | some article reads no good (`none`: the read fails, and the route never pays for a promise of no tariffs) or more than one (`many`: it reads true for goods the article does not name, and would pay for the wrong good) | count a promise of no tariffs as trade privileges are counted, where the granting country's market imports the firm's output (`te_pa_fv_mk_article`'s third term, and `te_pa_fv_mk_meet`'s) |
| `pa_ties_ranked` (playtest notes U1, 2026-12-04) | the first row sync of a firm the Politics section names as a group's largest patron (`te_pa_pv_f1`), giving half the group's patronage or more (`te_pa_pv_u1` 0.5) of a group whose multiplier is 0.1 or more, so its record is far above the floor a quarter's fade could take it under | `n` 1 or more: the Political Ties' `ordered_interest_group` reads the firm's records through `te_pa_gen_tie_pu` and `scope:te_pa_tie_firm` | `n` 0: the value reads nothing through the saved scope, and every firm's page says it gives no patronage | a generated `if` chain a group on the firm, writing each group's record onto the row and ranking there |
| `od_movement_ideology` (the follow-up of 2026-12-04, items 626 to 630) **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T183332Z, January 10, 1836, the first reading of the fixed check; OK in all 16 runs that read it since, 8 fixtures to 2026-12-16). The QA harness's BROKEN lines (13 saves, 2026-12-06 to 12-12) all came from builds before #2564 (2026-12-12 05:48 UTC): each still names `has_ideology`. | the first turn in a game of an organization whose type may hold more than one ideology (`te_pa_gen_od_ideology_several`: the cultural minority, the socialist, the fascist, the pro-slavery, absolutist, Carlist and Miguelist types) | `has_core_ideology` on the movement reads true for one of its type's ideologies and false for the labor ideology, which none of those types holds: `te_pa_gen_od_best` picks the Demand by the ideology the movement holds (until #2560 the read was `has_ideology`, which came back BROKEN in every 1836 game; vanilla reads a movement's ideology with `has_core_ideology`) | `case=none`: none of its type's ideologies reads true; `case=labor`: the labor ideology does. Either way `has_core_ideology` does not read a movement's ideology | built: the choice's last branch, the type's own ideology, so a cultural minority asks by its first pluralist ideology (the National Supremacy one) whatever its core; to drop the read, generate one branch a type |
| `org_local_modifier` **OK 2026-12-04** (a harness session on a copy of the owner's November 2029 save: a local asked for in Byzantium's capital through the button's own script; at the next state pulse `mult=0.10 radicals=-0.889>-0.895 support=0.395>0.419`) (holding requests step 4, an organization's locals) | armed in the state pulse at the first local in a game about to take its modifier (`te_pa_local_<type>`) where the state has none, its multiplier above 0 (`te_pa_lc_sc_one`), with the state's sums of `state_radicals_from_political_movements_mult` and `state_pop_support_<type>_mult` read before; read at that state's next pulse, before its refresh, while that copy still stands (a copy gone in between, or the local ended outside the pulse, `te_pa_lc_end`, lets the arm go, and the next local arms it again). The sums are a month apart: a law or technology that moves either sum that month, or the state changing owner, opens a gap, so a first miss logs `TE_SELF_CHECK RETRY` and the next local is read again; BROKEN needs two misses in a row (item 763) | each sum moved by its line times the multiplier, −0.1 and +0.2 (within 0.005; the line prints `mult`, and each sum before and after) | the sums did not move, or moved by other amounts: the engine does not read a script-applied state modifier's movement support or radicals lines | the movement's support through its country-wide money modifier (`te_pa_mvmoney_<type>`, scaled by the locals' strength), and no radicals line |
| `friction_flow_bounded` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, December 1, 1836: `state=Southern Columbia owner=ORG flow=13252 residual=36482 weighted_share=0.584`) (Cultural Friction's U1, its own rule, on by default: `cultural_friction.md`) | the first incorporated state whose people grew by net arrivals of more than 1% in a year and whose newcomers weigh 5% of its people or more, at its yearly walk a year after its first reading (from the first full year after loading) | the weighted flow is at most the state's own net arrivals (5% over, plus a thousandth of the people): the newcomers weigh at most 1 a head and are among the people. The line gives `flow`, `residual` and `weighted_share`; a negative flow in a growing state (its natives arriving while its newcomers settle in) is no failure | the walk's natural rate or the readings are off: the flow counts more newcomers than the state gained | the census's own net migration × the state's weighted share of non-primary people |
| `friction_support_read` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, September 30, 1837: `state=Northern Columbia read=0.829 want=0.829`) (Cultural Friction's U2) | the first state refresh with a country's friction (`te_fr_xe`) at 0.2 or more whose four modifiers' cultural-majority part moved by 0.05 or more since the last (a `START` line gives the figure wanted); the verdict a week later, through the owner (`te_fric.1`) | the state's `state_pop_support_movement_cultural_majority_mult` is the one before, less the last refresh's part, plus this one's, to 0.01: the engine sums the four modifiers' lines at their multipliers | the sum is off, or another line moved in the week (the line names both figures: read the state's modifiers) | a ladder of static modifiers at tenths, the census's pattern |
| `pv_movement_sum` (the privileges spec's U2) **Retired 2026-12-13**, the owner's call (it can never get a reading; whether Media Access and Rally add up is a reading by hand, a movement's support over the years, as item 874's). **BROKEN unread 2026-12-13** (the owner's game of 2026-12-13, main at 1d382218d, 1959.1.10: `own=0.000 media=1.50 rally=1.20 sum=0.270`). Not an answer to the question: the sibling's reading, `modifier:political_movement_pop_attraction_mult` in movement scope, came back of type `none` at each of the five quarters (`Value of wrong type … Got value of type 'none'` at te_pa_debug_effects.txt's `save_scope_value_as` and the values that read it, 60 lines), so `own` was always 0. A movement's modifiers can't be read this way, and a new game will spend five quarters and the same lines to say so again; whether the two modifiers add is for item 874's reading by hand. | the first organization's quarter at which its movement holds State Media Access's modifier and Rally's and none of the system's others that move its attraction, with a sibling movement of its country holding none (`te_pa_debug_pv_movement_sum`, from `te_pa_osa_quarter`, before the quarter refreshes either) | the movement's `political_movement_pop_attraction_mult` less the sibling's (`own`) is the sum of the two, 0.1 × (`media` + `rally`), within 0.005: two of the frame's modifiers on one movement add up | `own` is 0.1 × the larger rung alone: the engine keeps one copy of the key; `BROKEN ... unread` after five quarters that matched neither: the reading does not see a movement's own modifiers, so read a movement's growth in game instead (item 874) | hold each movement to one of the frame's modifiers at a time, the larger counting |
| `org_pan_religious_forms` (E, § 7.5) | the first pan-religious movement in a game, at its creation (`te_prm_selfcheck_forms`, from its `on_created`) | its faith is 10% or more of its country's pops (`home=1`) and of two other countries' or more (`abroad`, their count): the selection's walk over every country (`any_country = { count >= 2 … }` with the religion as `root`) reads as written | a movement formed for a faith below 10% of its country or of fewer than two other countries (`home=0` or `abroad` 0 or 1): the walk does not read the religion as `root` | tighten the creation trigger to the state religion's neighbors (the design's § 18 E) |
| `rb_ring_fill` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, January 9, 1836: `country=BRZ`; OK in all 15 runs that read it, 11 fixtures since 2026-12-11) (Phase 2 a) | the first refresh whose capital anchors bloc 1 (`te_rb_self_checks`) | the capital reads ring 0 and each land neighbour of the same owner ring 0 or 1: `any_neighbouring_state` gives the rings | BROKEN: a neighbour reads no ring, or a higher one | build the rings from the generated adjacency (`scripts/analysis/demographics_state_adjacency.json`) as a literal table |
| `rb_floor_counts` (2026-12-13) **Read OK 2026-12-13** (the owner's game, the launch of 17:01 with #2612 deployed, 1964.9.16: a Russian bloc under the floor counted a refresh, so the renamed check runs) | the first refresh at which a bloc is under the floor (4% of its country's weight, or one state) | the floor's counter moved (`te_rb_floor_check`; as `te_rb_floor` it shared the script value's name and never ran) | missing: no line in a game that shows a bloc "At risk of dissolving" for over a year means the effect still does not run | read `te_rb_floor_n` in the refresh's store instead and end the bloc there |
| `rb_no_orphans` (Phase 2 a) | the first refresh after 1840 that holds a bloc | every state with a slot names a live bloc of its owner, and every bloc holds a state | BROKEN: a state names a dead or empty slot (the prune or a conquest left it) | clear every state's slot at the start of each refresh (`te_rb_state_clear` on all), so the assignment starts clean |
| `rb_culture_key` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, January 9, 1836: `country=BRZ`; OK in all 15 runs that read it, 11 fixtures since 2026-12-11) (Phase 2 a) | the first refresh whose bloc 1 stored a culture | the stored culture has people in its anchor: `culture_percent_state` inside a culture walk reads the anchor's plurality | BROKEN: it reads none | drop the culture term (`cult_major` and `cult_minor` to 0 in `rb_weights.py`, then `gen_rb_weights.py`) |
| `rb_inputs_ready` (Phase 2, 2026-12-10) | the world's first country refresh of its blocs | OK always, with `waited=N`: the months the first refresh waited for the census's people and class counts (`te_rb_inputs_ready`). `waited` above 0 confirms the cause of the 1836 seats on ties | none: a wait is the guard working | if `waited` grows past a few months, the census walk is not running at the start; read `te_demog_events.1` |
| `rb_ig_share` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, January 9, 1836: `country=BRZ`; OK in all 15 runs that read it, 11 fixtures since 2026-12-11) (Phase 2 a2) | the first refresh that holds a bloc, after the politics store | the country's groups' national shares (`te_rb_s0`) sum to 0.5 or more: the value form of `ig_state_pol_strength_share` reads | BROKEN: under 0.5 (it reads nothing) | a ladder of the trigger form at 0.1 to 0.5 in `te_rb_politics_nat` and `te_rb_politics` |
| `rb_heritage_shares` (Phase 2, 2026-12-11) **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T183332Z, January 9, 1836, the first reading of the fixed check: `country=BRZ people=0.54 faith=0.99`; OK in all 9 runs that read it since, 5 fixtures). The QA harness's BROKEN lines (6 saves, 2026-12-06 to 12-12) all came from builds before #2564 (2026-12-12 05:48 UTC), which tested `te_rb_hr_rel`. | the first refresh whose bloc 1 holds people, a culture and a faith, after the politics store (a bloc may have no faith; until #2560 the check tested a variable no script sets, `te_rb_hr_rel`, and read BROKEN in every game) | the culture and the bloc's faith read a share of the bloc's people above 0 (`people=`, `faith=`): the quoted values `culture_percent_state(scope)` and `religion_percent_state(scope)`, and a pop's `religion` link, read as built | BROKEN: a share reads 0 (`people=` or `faith=` at 0.00 on the line) | a ladder of the triggers at 0.1 to 0.9 in `te_rb_pol_heritage` and `te_rb_profile_religion`, as `te_rb_culture_at` does for the culture |
| `rb_religion_key` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, January 9, 1836: `country=BRZ`; OK in all 15 runs that read it, 11 fixtures since 2026-12-11) (Phase 2, 2026-12-11) | the first refresh whose bloc 1 holds a faith | a state of bloc 1 reads the stored faith at `rel_minor_share` or more through `religion_percent_state` with a scope target, the form the heritage term uses | BROKEN: none does, though the faith was picked at that share of the bloc | `rel_major` and `rel_minor` to 0 in `rb_weights.py`, then `gen_rb_weights.py` (faith out of heritage; the label stays) |
| `rb_kin_traits` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, January 9, 1836: `country=BRZ`; OK in all 15 runs that read it, 11 fixtures since 2026-12-11) (Phase 2, 2026-12-11) | the first refresh whose bloc 1 holds a culture and a faith | bloc 1's culture shares its own heritage and language traits, its faith its own heritage trait (`shares_*_with_culture` and `_with_religion` with a scope target), and the country's faith list (`te_rb_rel_list`) holds its faith | BROKEN: one reads false | the `kin_*` weights to 0 in `rb_weights.py`, then `gen_rb_weights.py` (exact matches only) |
| `crim_ban_read` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, June 23, 1836: `country=CHI banned=1`) (Phase 3 step 1, 2026-12-11) | the first network refresh in a country banning opium (`te_crim_self_checks`) | the generated count `te_crim_banned_n` reads 1 or more (`banned=`): `is_banning_goods = g:<good>` reads inside a script value's `if` | BROKEN: the country bans opium but the count reads none, so the ban term never counts | read the bans through a scripted trigger ladder in the effect, storing the count as a variable |
| `crim_terms` (Phase 3 step 1, 2026-12-11) | the first refresh of a country whose urban share reads above 0 | OK always: logs every Opportunity and Enforcement term with the net; for tuning, set against the 1836 expectations below | none: a reading, not a test | retune `te_crim_values.txt` |

## An observer run (Task 11a)

The AI telemetry probe (`docs/testing/ai-probe-runbook.md`, version 7) reads the firms in an unattended run. Set
Private Actors to Enabled in the lobby before the run (the harness plays under the rules last applied there), then
run the short check before the long run, as the runbook says:

```bash
python3 scripts/analysis/ai_probe_report.py check <run folder>/fixture_debug.log
python3 scripts/analysis/ai_probe_report.py report <run folder>/fixture_debug.log --md <where>.md
```

- **`check`**: "Private Actors (version 7): rule te_private_actors_enabled" with Z1 and Z2 in every snapshot; the
  goals and no goal add up to the firms in every snapshot, and the three conditions too (a shortfall is a code the
  probe does not read). No line saying "a code gen_ai_probe.PA_LEDGER lacks": Tasks 9 and 10's codes (120 to 159)
  count there until their tiers are added. No "CAP BROKEN": two declarations of one country within a year mean the
  cap of § 4.6 failed.
- **Section 6, goals by kind** (the 20 largest economies' firms first): does any goal never win (under 1% of a
  decade's firms) or always win (over 60%)? This is the plan's Review Focus 1 and the owner's phase-7 question.
  Security Abroad has nothing to score until Task 9's concessions. In the first decade No goal is high: the firms
  awaiting their first turn (the next column).
- **6a, ledger lines a firm-year by tier**: routine moves common, declared ones rare (§ 4.6). Opportunistic counts
  foundations, presses and laboratories founded; campaign money on a firm's side of the law being enacted counts as
  routine (it shares the goal's codes).
- **6b, declared moves a country-decade** against the owner's budget (about one in two or three years: three to five
  a decade, more than five is over it), the answers by kind, the share the posture's default decided, and the
  state's actions. Judge whether the world is busy without being noisy, and which kinds of move crowd out the rest.

## The owned-build question (answered 2026-12-08)

Can `create_building` give a firm's own headquarters the level it creates? A firm that builds from its Funds where
it holds a concession or another holding (`private_actors.md` § Later Work) rests on the answer. A console probe
(PR #2477, `event te_debug_pa_build.1`) and two controls answered it in game on 1.15.3, and the probe was then
removed; its code is in git history (commit `040f0a02d`).

**The answer: yes, with the `company` ownership block and no `level`, on a new site.** The probe asked with the wrong
block. Vanilla's history writes a firm's ownership as `company = { type = company_john_cockerill country = c:BEL
levels = N }`, the company type with no region; the probe wrote `building = { type = building_company_john_cockerill
… }`, the block for a manor house or a financial district. On a fresh 1836 game as Belgium the probe read verdict 4
(nothing) in all eight tries, with the headquarters at 2 levels throughout; form 1 (no region) logged `Invalid state
in  for Belgium for building ownership`, form 2 (a literal region) nothing, and a `gov_share` of -1→0 showed that a
level-0 building had been created. Two controls on the same game (the harness's `--setup`, each read at once and
again six or seven days on, the two alike) tried the blocks, for a steel mill held by John Cockerill's headquarters
in Wallonia (2 levels):

| Block | Where | Result |
|---|---|---|
| `company = { type = company_john_cockerill country = c:BEL levels = 1 }`, no `level` | new site at home | level 1, privately held, headquarters 2→3 |
| the same | new site abroad (Kentucky) | level 1, Belgium's investors hold it, headquarters 3→4 |
| the same | the level-2 mill in Wallonia | level 1, headquarters 4→3: the block sets the headquarters' count to 1 (§ In-place transfer) |
| the same with `level = 1` | new site at home | level 1, all the government's, headquarters unchanged |
| `building = { type = building_manor_house country = c:BEL levels = 1 region = STATE_FLANDERS }`, a wheat farm | new site at home | level 1, privately held, the manor house's wheat levels 4→5 |
| `building = { type = building_company_john_cockerill … }`, no `level` (the probe's forms 1 and 2) | new site at home or abroad | a level-0 building; form 1 also logs the error |
| the same with `level = 1` or `3` | new site; the level-2 mill | the levels exist, all the government's (level 5 on the mill), headquarters unchanged |

So **a firm's Funds can buy levels it owns**, on a new site at home or in a foreign state, with the `company` block
and no `level`. On an existing building the block sets the firm's count of its levels (§ In-place transfer), and never with `level =`, which drops the
ownership. Not tried: more than one level at a time, a firm other than John Cockerill, and a foreign state whose laws
bar the firm. The answer is also in `scripting_best_practices.md` § "Building Lifecycle Effect Gotchas".

## In-place transfer (answered 2026-12-14)

Can the same block hand a building that stands to a firm without tearing it down, for a "privatize" button on a
government building or a firm's buyout of another owner's levels? Three harness sessions on 1.15.3 answered it (fresh
1836 games as Belgium under the owner's last lobby rules; run folders `/mnt/d/vic3_qa_backups/runs/20261214T183332Z`,
`20261214T184025Z` and, for the queued level and the caps below, `20261214T193235Z`). A prep made a government-owned level-2 steel mill (Bessemer) and tooling workshop in
Flanders, and 60 days passed so that they hired. Each case read the building and the owners' headquarters, ran
`create_building = { building = <type> add_ownership = { … } }` (no `level`), and read again in the same effect and a
week on; the week changed nothing but occupancy drifting.

**The rule: each block sets its owner's count of levels in the building, and the level follows.** The buyer's block
alone adds levels; the seller's block at `levels = 0` beside it, buyer first, moves them in place. The occupancy, the
production methods, the cash reserves and a queued level stay through either.

| Case | Block | Before | After |
|---|---|---|---|
| Cockerill's own mill | Cockerill 2 | L2, 1 queued | unchanged |
| the same | Cockerill 3 | L2, 1 queued | L3, 1 queued, headquarters +1 |
| the government's mill | Cockerill 2 | L2 government | L4, half each, headquarters 2→4 |
| the government's workshop, 1 queued | Cockerill 2 | L2, 1 queued | L4, 1 queued |
| the government's paper mill (not a Cockerill type) | Cockerill 2 | L2 government | L4, half each, no error |
| the financial district's iron mine | Cockerill 6 | L6, district 6 | L12, district 6 |
| Krupp's mill (Westphalia) | Cockerill 2 | L2, Krupp 2 | L4, Krupp 2 |
| the financial district's coal mine | Cockerill 2 | L5, district 5 | L7, district 5 |
| the government's paper mill | Cockerill 2, government 0 | L2 government, occupancy 1.000 | **L2 all Cockerill's, occupancy 1.000, method kept** |
| the government's mill | Cockerill 2, then (a second call) government 0 | L2 government | L4, then L2 all Cockerill's, occupancy back to 0.143 |
| the government's workshop | Cockerill 1, government 1 | L2 government | L2, half each |
| the financial district's iron mine | Cockerill 6, district 0 | L6, district 6 | **L6, district 0, headquarters 0→6, occupancy 1.000** |
| Krupp's mill | Cockerill 2, Krupp 0 | L2, Krupp 2 | **L2, Krupp 0, Belgium's 2**; Krupp disbanded within ten days |
| the financial district's coal mine | Cockerill 2, district 3 | L5, district 5 | L5, district 3, Cockerill 2 |
| Cockerill's own workshop | Cockerill 0 | L3 | a level-0 building |
| a new site, Brandenburg | Krupp 1 (literal) | none | L1, Krupp's headquarters 2→3 |
| a new site, Pomerania | `type = scope:<Krupp>` | none | level 0; `Cannot find company of Type  (-1)` |
| a new site, Posen | `levels = var:qa_lv` (1) | none | level 0, no error |

**A government level queued (third session).** The prep queued one government level on the paper mill and on a
level-4 government tooling workshop made for it, and 60 days passed.

| Case | Block | Before | After |
|---|---|---|---|
| the government's paper mill, 1 queued | Cockerill 2, government 0 | L2 government, 1 queued, occupancy 1.000 | L2 all Cockerill's, 1 queued, occupancy 1.000, method and cash reserves kept |
| the government's workshop, 1 queued | Cockerill 1, government 3 | L4 government, 1 queued, occupancy 0.700 | L4, a quarter Cockerill's, 1 queued, occupancy 0.700, method kept |

The queue was not cancelled. A player's government buys no construction until its purchase target is set (it
starts at 0), so the two levels waited a year; with the target set to 60 both were done by 26 October 1837, and each
was the government's: the paper mill L3 with the government 1 of 3, the workshop L5 with the government 4 of 5. The
workshop's staff kept filling (0.700 at the transfer, 0.950 six weeks on).

**Level caps (third session).** `can_queue_building_levels = 1` read no at each cap below and yes under one (the
paper mill; the highway at L1 in the session's first run), so a script can see a cap. The block cannot:

| Case | Cap | Block | After |
|---|---|---|---|
| Wallonia's logging camp, at 17 (government 14, 3 private) | resource, 17 | Cockerill 1 | L18; 18 two years on |
| a new lead mine, Wallonia | resource, 30 | government 33 (in the prep) | L33; 33 two years on |
| Flanders' wheat farm, raised to 59 by `level = arable_land`, no land free | arable land | Cockerill 1 | L60 for a year; 57 from June 1837 |
| Flanders' highway, L2 | `has_max_level`, 2 (Paved Roads and Modern Automotive Technology) | Cockerill 1 | L3; 3 two years on |

No case logged an error line. The wheat farm's fall took 3 levels from its other private owners and its self-owned
levels, none from the government or Cockerill, and left land free: most likely vanilla's downsizing of empty privately
held levels (`AUTO_DOWNSIZE_BUILDING_*`, six months' wait; occupancy was 0.72), not the cap, which would have taken
one. In the session's first run, the government's block of 17 on the logging camp, beside its 3 private levels, made
it L20: a country block passes a cap too. The highway is an `ownership_type = self` building; a plain `create_building`
with `level = 2` gave it to the government, and the firm's block entered it all the same.

What a design must allow for:

- **A full privatization is one call** with the firm's block at the building's level and the government's at 0; a
  partial one gives the government the rest. The count is a literal, as the company type is: a button needs a
  dispatch generated over company types and level counts, with a cap and a greyed button above it.
- **Krupp was dissolved.** A seller company left under `COMPANY_MINIMUM_LEVELS_PER_HQ` (5) is disbanded, its
  headquarters with it (Krupp held 2 steel + 2 arms + 1 artillery levels; taking the steel left 3). A buyout must
  leave the seller 5 levels or more, or mean to end it.
- **Never zero the only owner**: that leaves a level-0 building, which the ownership triggers refuse.
- **The firm's type list is not checked**, so a script must decide which firms may receive which buildings.
- **Who gained and lost is readable at once**: `level`, the fractions and each headquarters'
  `num_building_assets_of_type` change inside the effect that ran the call.
- Vanilla prices its own privatization at `PRIVATIZATION_PER_LEVEL_COST` (250) a construction point a level, with
  `MIN_FAKE_CONSTRUCTION_COST` (100) as the floor (defines); how the engine applies it was not read.
- **Converting a level someone else holds takes their block too.** The firm's block alone on a level-1 building the
  private queue built would make it level 2, the first level still its builder's. A script that hands such a level
  to a firm has to know which owner the engine gave it and write that owner's block at 0.
- **A government level queued at the transfer is the government's when it is done**, whatever the transfer gave
  the firm. A full privatization waits for the queue to empty, or runs the transfer again once
  `level_after_queued_constructions` is back to `level`; a button can grey while a government level is queued.
- **The block passes every level cap and nothing takes the level back.** An in-place transfer keeps the level, so it
  meets no cap; a buyout or a firm's build that adds levels has to check `can_queue_building_levels = 1` itself.
- Not tried: the seller's block before the buyer's; laws that forbid private ownership or bar the firm; a seller that
  is a manor house.

## Reading an owner's count in two calls (answered 2026-12-14)

Directed Privatization needs the firm's and the government's count of levels in one building, and the engine reads
neither directly (`country_ownership_fraction` is a fraction of all owners, and a company's count in one building has
no trigger). Since each `create_building` block **sets** its owner's count and the level follows (§ In-place
transfer), a call that sets the owner to 1 reveals its count: with L0 the level before and L1 after, the count was
`C = L0 - L1 + 1`, read in the same effect. A second call puts it back (C + 1 for the grow variant `C = 2*L0 - L1`).
Setups: `docs/testing/probes/pa_two_call/` (`make_setups.py` writes them; prep, read, shrink and grow).

One harness session on 1.15.3 (fresh 1836 Belgium; run folder `D:\vic3_qa_backups\runs\20261214T205322Z`, fixture
`te_qa_fixture_9003171e3e66`) read Wallonia's steel mill (government 3, Cockerill 2, Bessemer) and a Flanders tooling
workshop (government 3, then Cockerill 2). Both the shrink read and the grow read gave the right counts, the restoring
calls (C + 1, G - 1) brought back the level, occupancy, cash and production method, and no error was logged. Directed
Privatization therefore lists any building where the government owns a level and the firm's count stays under
`te_pa_pz_f_max` (100), not only buildings the government owns whole.

## In the game

20. **Spending.** A firm's foundation founding and upkeep, and a buyer's payment, take the same sum from the country's
    investment pool as from `te_pa_funds` (read `investment_pool` before and after a quarter with one foundation), and
    never more than the pool holds. Nothing else lowers `te_pa_funds` but the cap.
41. **AI actions.** Over a decade some AI governments sue, levy, audit or open inquiries into firms holding 40% of their
    sector whose good sells well above its base price, at most one a quarter, never against a Favored firm. Say whether
    they act too often or never.
43. **A disbanded petitioner.** Disband a firm with a petition under way: the move lapses, the alert goes, and the next
    petition waits 12 months.
69. **An AI government's pledge.** Over a decade, find an AI country that took up a law petition ("has its petition
    taken up: the government pledges …" with a reason). Since 2026-11-29 script starts nothing, and an AI government
    takes up a law only while its governing groups' stance on it is above 0: one whose groups don't favor the law
    stands aside "(the governing groups' stance on what it asks)", even for a Favored firm. Count how many law
    pledges end kept ("… keep its pledge on <law>") and how many broken ("… break its pledge to enact <law>"): the
    first run's two were a Favored firm's default and neither was kept, so say whether more are kept now, and whether
    AI governments still take up enough laws to be worth a firm's asking. An AI tariff pledge stays put for five
    years: the monthly check sets it again if the AI moves it.

### The workforce (Task 6)

97. **The Strike entry (probe 15).** In a country where vanilla's Strike entry is active, read `strike_read`. With the
    timer readable, a firm's strikebreaking moves the entry's bar 3 months toward the general strike and its welfare 3
    months back (`strike_timer_var` before and after the turn); no second strike entry or strike modifier appears. In
    a general strike already under way (the bar full and the timer past 60, its status the general strike), a
    strikebreaking takes the timer 3 further and never back to 60, and welfare takes exactly 3 off. Open (unread
    offline: vanilla's strike events are not in the snapshot): do strike.3 and strike.5-9 read the timer past 60? Note
    `strike_timer_var` before and after a firm's turn in such a strike and whether the events that follow change; if a
    timer past 60 does something they don't expect, hold the harden at the timer as it stands once it reaches 60.

### Relief (Task 8)

107. **The money reaches the firm.** Each quarter the firm's Funds and the investment pool both rise by what the
    treasury paid since the last quarter (read `te_pa_funds`, `te_pa_rl_paid` and the pool's figure); the accrual a
    payment lands for holds it above the claim's cap (`te_pa_rl_cap_raise` on the firm, the payments since the last
    quarter, a panic's two years included), so a firm at its cap still shows the payment in its Funds; at the accrual
    after, what it holds past its cap shrinks to it, and the pool keeps the rest. The firm stops retrenching at the
    Rescue.
109. **The failing count.** At the Rescue the firm's `te_company_months_failing` goes, and while the line runs it
    stays unset even though the firm fails the monthly test, so an AI country never drops it (`ai.md`). It counts again
    from the month the line ends.

### Abroad (Task 9)

133. **The map.** The Map Room's Economy group shows Concessions while the rule is on: our firms' concessions blue,
    foreign ones in our states vermilion, other countries' violet, and at home our states with a firm's seat, town,
    laboratory or foundation green; the hover names the firm, its country, its strength and Trouble. Seats and
    laboratories drop off the map within about a hundred days of moving. *Seen in part, reported by the owner
    2026-12-07*: our firms' concessions blue, so the test against the stored viewer
    (`var:te_pa_c<N>_home ?= scope:…`) holds in a paint. The other colors, the hover and the marks' timing are
    unreported.
134. **A firm dissolved, a state taken.** A disbanded firm's concessions end at once (the state's modifier goes at the
    next month); a concession whose state its home annexes ends at its next quarter ("no longer keeps its concession").

### Pulled abroad (Task 10)

142. **Stay quietly.** A firm with Boldness 30 or more may keep the concession open at half strength in secret from us:
    from the firm's next quarter nothing of ours names it, as if it had complied: no line in our ledger, no concession
    on the firm's row, no blue on the Concessions map, nothing in our Abroad section, no "<company> Concession"
    modifier left on the host's state, and our Involvement in the region doesn't creep back. The host's Abroad section lists it as "A foreign firm", and its lines there read "Author
    unknown". The firm bribes, hires men and petitions for it no more, and no rival contests it. The host may still
    expel it: no notice to us, no relations lost. Exposed at the firm's yearly roll: relations with the host −10, our
    ledger shows the line "keeps its concession in <state> open against its government's orders" (its hover dated
    from the Forbid) and "is exposed … and gives it up", and the concession closes.

### Review A's fixes (the chassis, the trust, the frame, the state's actions)

160. **A mod update.** To imitate one with the console: set a country's `te_pa_gen_ver` to 1 while one of its firms
    petitions for a law or a tariff; at its next monthly pulse the move lapses ("sees its petition lapse unanswered
    after an update to the game"), its pledges drop and the ledger's goods and laws read "a good", "a law". Set a
    state's `te_pa_st_gen_ver` to 1 where a foundation, a company town or a concession stands: at its next pulse the
    modifiers come off and go straight back under the same firm's name (read the state's modifiers before and after).

### Second pass: Funds are the firm's own money (Task R3)

167. **Kept back from the pool.** With the console, read a firm's `te_pa_funds`, its `te_pa_ret_q` and its home's
    investment pool (the budget panel) before and after a quarter: the pool falls by the sum of every firm's
    `te_pa_ret_q` (besides the engine's own weekly flows), and each firm's Funds rise by its own. A firm at its cap
    (`te_pa_funds_fill` 1) keeps back nothing and the pool keeps it; under Command Economy or Cooperative Ownership,
    or with an empty pool, nobody keeps back anything.
170. **The Levy on Rents.** A levied cartel's firm: each quarter its Funds fall by half its `te_pa_rent_q` and the
    treasury rises by the same sum; the pool does not move for it.
172. **A firm wound up.** When a firm with Funds is disbanded, its home's pool rises by what it held.

### Second pass: scales, the ledger and the row's figures (Task R4)

174. **The year's figures add up.** At a firm's turn read, with the console, the year just ended: its Funds income
    (`te_pa_inc_<src>_y`) less its spending (`te_pa_out_<use>_y`, `secret` included) is its Funds' change over the
    year; its Connections' `te_pa_conn_in_y` less `_out_y` and `_spent_y` (and the firm-only `_secret_y`), plus
    `_ev_y`, is its Connections' change; `te_pa_stand_ev_y` is what events did to its Standing, the drift toward
    `te_pa_stand_anchor_now` apart. On the row, Boldness's nine terms (`te_pa_r_bd_<term>`) add up to
    `te_pa_r_ladder_bold` wherever it is between 0 and 100. A firm that spends in secret shows a gap between its row's
    income less spending and its Funds' change: say whether that gap gives a secret away.
175. **A secret cartel shows nothing on its row.** Under Antitrust Enforcement, a firm with a secret cartel: its row's
    cartel strength, ceiling, price, upkeep and state read 0; its rents count as retained earnings
    (`te_pa_r_inc_rent` 0); the cartel's upkeep and points are in no spending figure; and Standing's anchor
    (`te_pa_r_stand_anchor`) is not lowered by it. Once the cartel is exposed, all of them show from its next row sync,
    and its anchor falls by a fifth of its strength.

### Second pass: a pledge kept while the rule is off (the owner, 2026-11-29)

213. **A pledge survives a rule-off.** With a law pledge a few months old, note its months left on the firm's row and
    its `te_pa_pl_until`, switch the rule off for a year or two (past the deadline), then on. At the first month back
    the pledge is still there, `te_pa_pl_until` is later by the months off (`te_pa_off_month` and `te_pa_off_gap` are
    gone from the country), the row shows the same months left as at the switch, and no "breaks its pledge" line
    (54, 55) is written that month. Off and on in the same month moves nothing. A tariff pledge's re-assert and a
    law pledge's yearly free speed wait the same months they had left.

### Second pass: the cartel suit's odds and pressing the court (the owner, 2026-11-29)

229. **The rule off, and the cartel lost mid-case.** Switch the rule off mid-case with Pressure on: the modifier goes;
    switch it on: it is back within a month, the months to the verdict are what they were when the rule went off, and
    the tally carries on. Grant the cartel a charter mid-case with Heavy Pressure on: within a month the cost is gone.
231. **An AI government presses.** In an observer or probe run, an AI government with a suit running carries Pressure
    on the Courts at a level its free authority affords, and drops it when in deficit.
### Second pass: concessions (the Concessions track, Tasks C1 to C7)

A concession now stands on a legal basis its home holds in the host, read each quarter. For each quarter its upkeep
is paid, its host pays it a subsidy through a budget line (a trading post earns frontier trade instead); it draws
investment to its state by construction efficiency, and it decays once its basis goes. A firm can petition for
investment rights, and Corporate Concessions licenses one firm. These items replace item 120's yields: a concession
no longer speeds its firm's Funds or raises throughput. Every figure is a first guess; § Self-checks has the track's
four lines.

252. **A regional headquarters abroad.** A firm with a regional headquarters in another country's state where its
    home holds a basis, seeking Cheaper Inputs or Dominance with Funds to spare (the console can set its
    `te_pa_funds`): its next concession opens in that state, even where a state elsewhere would cost less, and no
    state keeps a `te_pa_cn_rhq_of` after its search. No self-check reads `every_scope_regional_hqs`' `state` link
    (plan P10), so this is the only check of it.
257. **A quiet concession seen by its host.** A concession its firm keeps quietly (item 142): on the host's Abroad
    section and state card it reads "A Foreign Firm", "Basis: Undisclosed" and its subsidy's cost a week, with no
    Construction figure and neither the firm nor its home named, and the host's Concession Subsidies include it.
    On its firm's own page no concession row shows it, and a year on its subsidy is in the Funds section's
    Earnings line, not Concessions.
263. **The rule off with subsidies on a budget.** Switch the rule off while a host pays Concession Subsidies:
    within a month the line is gone from its budget and from the Budget Breakdown's Energy and Industry Programs
    row. Switch it on again: the line returns at the host's first quarter after each concession's firm has had its
    own. A firm holding a pledge of investment rights at the switch keeps it, its `te_pa_rp_until` later by the
    months off.
269. **Corporate Concessions ends with its firm.** With an article in force, disband its named firm (the console)
    or let it pass to another country: at the next update the article breaks, and the receiving country's
    upkeep for it stops. With the rule off, an article whose firm still stands stays in force. In the treaty
    window, a draft with two Corporate Concessions articles to an AI receiving country: its acceptance rises little
    for the second.
### The third pass: the campaign for a law (2026-11-30)

A firm campaigns for a law until it would probably pass and would not stir unrest, and only then petitions; a country
hears one petition for a law every five years; a Labor Peace firm leaves out a law a movement opposes; a campaign's
money backs a movement or works against one (private_actors.md § Politics at Home, "The campaign for a law", and §
The Workforce). Play a country with several firms in the twentieth century under a law that lets firms spend on
politics (a 1900 United States or Germany), the rule on, for ten years or more; a technocracy too, for the movement
money without elections; and one country under Command Economy for item 307.

305. **Secret movement money.** Under Donation Limits or Publicly Funded Elections, part of the money goes in secret:
    the secret line names no firm. When the firm is exposed, the movement's row falls by what its secret money bought,
    and its secret lines now name it. Under Publicly Funded Elections every campaigning firm's page reads the same on
    money, bold executive or cautious.
306. **The rule off and on.** Switch the rule off: the movement money modifiers go, the Politics rows go. Switch it
    back on: they return at the next quarter, and a campaigning firm's page gives the months of the country's wait it
    had left.
309. **The self-checks.** Read `debug.log` for `TE_SELF_CHECK OK|BROKEN law_camp_chance` (after ten campaigns
    begin), `law_camp_chance_enacting` (after five campaign readings while the country enacts another law) and
    `law_camp_mv_modifier` (a month after the first movement money modifier); § Self-checks gives what each means and
    the fallback. Read in game on 2026-11-30 (1836 Britain, Census Voting being enacted): Free Trade still read 0.24 to
    advance and 0.35 to stall, Right to Associate 0.30 and 0.19, so the enacting line should read OK.

### The third pass: Favor (items 310 to 329)

327. **An AI government.** In an observer run, read the ledgers of AI countries: lines "backs X at its government's
    request ... (the largest firm against the law being enacted)", "eases its cartel ... (its good costs a fifth or more
    over its base price)", "gives patronage ... (an election campaign)", no more than one a quarter a country, none
    soliciting secret money below 50 legitimacy. Ease lines do appear (the line was 20 on a fraction's scale until the
    review: the AI never eased). Two watch items for the owner's judgment (the review's, 2026-11-30): an AI government
    whose executive's group governs can afford Back the Groups in Government at 15 in nearly every campaign, a steady
    boost to incumbents (count the 202 lines a campaign and whether the governing party wins more often than in a run
    without the system); and its Stand Down or Back This Law at 10 to 20 will often take the largest opposing firm out
    of each AI enactment (count the 200 and 203 lines against the enactments, and whether stalls by large firms fall
    away).
328. **The rule off and on.** Switch the rule off with a cartel eased and a scandal running: the scandal's modifier
    goes; Favor and the ease stay; switched back on, the ease's months left are where they were and the scandal is
    back at the next month for the months it had left. A revolution's winner takes the scandal at its next month too.

### pa4: Invest Here, Keep the Peace and the company town's employment term (items 365 to 379)

Design: `docs/superpowers/specs/2026-11-30-pa-favor-requests-design.md`; how it is built: `private_actors.md` § Favor
and § The State Card.

370. **Invest Here's ends.** Ten years on, a line "no longer leans its investment to <state>: the ten years are out" and
    the card's line goes. Give the state away (a peace deal, a release): the line says the state left the country, at
    the firm's next quarter, and the lean stopped at the state's next monthly pulse. Enact Command Economy: "keep no
    money of their own". No Favor comes back. Ask again at once: the full price again.
373. **No strike broken.** For the five years the firm's turn breaks no strike, open or secret (no line 61 from it),
    and, while it seeks Labor Peace, pays welfare instead where its Funds allow; it founds no harsh company town and
    turns no mild one harsh; a harsh town it held stands (Break the Town still works on it). A secret strikebreaking
    from before the term exposed during it founds, hardens and grows no town (no line 65 or 66, the town's strength
    unchanged), and a harsh town's welfare turns toward mild are kept. Five years on, line 250, and strikebreaking may
    come back.
375. **An AI government.** In an observer run, read the AI ledgers: "leans its investment to <its capital> ... (the
    firm with the most Favor, for the capital, a year after any other request)", rare: at most one a year a country,
    only from a firm at 45 Favor or more (60 before 2026-12-01); and "keeps the peace at its works ... (the largest employer in a state in
    turmoil)" in a quarter with no Send Troops, Arbitrate or Break the Town line from that government. Note how often
    each appears. No troops are sent to a firm keeping the peace, in any quarter of its five years (an Industrialist
    government arbitrates it instead, if anything), and a Trade Unions government asks no firm whose harsh town it
    means to break. Watch the capitals too: an AI government leans one firm a year at most to its capital, each for ten
    years, so up to ten firms can lean there at once, and two of one type add their pulls. Count the firms leaning to
    each large AI's capital at 1900 and 1950, and if several of one type stack there, compare the capital's private
    construction with its other states'.
378. **A firm gone.** Dissolve a firm with a line on an open list: the line shows nothing and logs nothing; a firm
    leaning to a state that is dissolved: the state's lean goes at its next pulse.

### Top-bar alert clicks (issue #2179, 2026-11-30)

A click on a Private Actors alert opens the mod's own window, through invisible buttons laid over the alert's picture
by a redefined `alert_icon` (`gui/00_te_alert_clicks.gui`; private_actors.md § Declared Moves, "Alerts";
`gui_modding_guide.md` gotcha #55). Play with the rule on. A firm's petition raises the first two alerts in its own
time; to raise them at once, after 1 February 1836 (the first monthly pulse makes the firms' records), set on the
played country `te_pa_move_firm` to one of its firms, `te_pa_move_kind` 1, `te_pa_move_months` 6 and
`te_pa_move_hand` 1 for "A Firm's Petition" (yellow), then `te_pa_move_months` 1 and `te_pa_move_hand` 0 for "A
Petition Falls Due" (red); and `te_pa_fm_months` 6, `te_pa_fm_kind` 5, `te_pa_fm_firm` that firm, `te_pa_fm_home`
the country and `te_pa_fm_state` its capital for "A Move Abroad". GUI writes nothing to `debug.log`, so there is no
self-check: these items are the check. Items 330 and 331 were seen on 2026-11-30 (vanilla 1.15.2, Great Britain,
8 February 1836, QA harness run 20261130T223032Z, the branch's file loaded from a variant folder and the alerts
raised by those variables), so the redefinition wins, the names compare equal and the buttons take the click.

334. **Another language, and the Community Mod Framework.** In German (its translation memory gives the alerts'
    names their own words): the three clicks lead where items 330 and 331 say, since both sides of the comparison
    print the same key in the player's language. With the Community Mod Framework enabled (Workshop 3385002128),
    which redefines `topfrontend` and instances `alert_icon` unchanged: the same three clicks, and its own
    `com_alert_action` hook unaffected for other alerts.

### Rivals: pressure on a rival's holding (issue #2160, items 350 to 364)

Built on the offline gate alone (no self-check: nothing here rests on an unverified engine fact). Console to set a
case up: a firm's goal, Boldness and Funds are company variables (`te_pa_goal`, `te_pa_funds`); the turn is
`te_pa_turn` from the firm's yearly pulse.

356. **A secret cartel undercut.** Against a cartel you don't know of, the line reads "Author unknown undercuts a
    cartel in <good> whose firm is not known", with no sum; the attacker's Rivals spending doesn't rise (it is
    secret), and no card or Watch line shows the cartel's pressure. Once that cartel is exposed, its card shows "Under
    pressure, author unknown".

### Three fixes: the rule back on, Involvement's bounds, a cartel's side (issues #2168, #2171, #2188; 2026-11-30)

380. **Every wait resumes** (#2168; private_actors.md § The Rule). With a firm that stalled a law this year, a firm
    whose relief line is running, a firm with a laboratory, a protector's countdown on a pledged concession and a
    concession or a company town abroad, note on each the wait's stamp (`te_pa_stall_month`, `te_pa_rl_until`,
    `te_pa_lab_again`, `te_pa_pr_pb_until`; on the host state `te_pa_c1_q`, `te_pa_st_town_q`) and the holding's
    strength on the state card. Switch the rule off for a year, then on. At the first month back each stamp is later
    by the months off; `te_pa_off_month_world` and `te_pa_off_gap_world` are gone from the globals; no holding on the
    state card has lost strength between the return and the first quarter back (before the fix: about 15 points over
    the three pulses); the firm that stalled can't stall again before its year is up, counting only the months on.
381. **The order of the pulses.** In the month the rule comes back, a state's pulse may come before its firms'
    country's. Whichever runs first, the state stamps move once (`te_pa_resume_world`): a slot's `te_pa_c<N>_q` read
    before and after the first monthly pulse back differs by the months off, not twice that.
### pa5: who is a rival (items 390 to 394)

A competitor is now any firm of the country whose type shares a building type with the attacker's that one of the two
works and the other works or may extend into (private_actors.md § Rivals, "Who is a rival"), and Press War is open to a
firm seeking Dominance or A Protected Market against a competitor's press. No self-check: the test reads a firm's
`te_pa_g_type` by number, as Invest Here does. The first long run laid no pressure before 1900; these items check that
it now happens, and not too often.

394. **How often.** In an observer run to 1900 or later, count lines 230 to 234 by decade in the probe's routine tier
    (`ai_probe_report.py`): the aim is a few a decade across the large economies by the 1880s and 1890s, more as
    countries gain firms, where the run of 2026-12-01 had none. Note any pair that presses each other every year for
    more than a decade, and whether their holdings stay worn down to the floor of 10.

### A law that forbids monopolies: the charters end, or stand ten years (issue #2202, items 406 to 415)

Read in game on 2026-12-01 before the build (QA session `20261201T171217Z`, Britain on the 1900 fixture, build
`ebf1472e7`; it answers item 384's last question): under Interventionism Britain's three chartered firms each held the
engine's monopoly. Right after `activate_law = law_type:law_laissez_faire` they still did; 8 days later no company in
Britain held one. `te_pa_gen_charter_grant` (`add_company_monopoly`) on each, still under Laissez-Faire, gave all three
back, and they held 8 and 38 days later (a monthly tick included). `remove_monopoly = bt:building_fishing_wharf`
(country scope; the Hudson's Bay Company's chartered type) took that one away at once. `te_pa_charter` was untouched
throughout. Unread: whether the engine strips again later (a year on, on a reload, when one forbidding law replaces
the other); `charter_grandfathered` and item 410 read it.

410. **The monopoly holds.** In 409's game, the Company panel shows each firm's monopoly a month after the choice and
    each month after (the monthly grant restores one the engine strips; note any month it is missing). `debug.log` holds
    `TE_SELF_CHECK OK|BROKEN charter_grandfathered` about 14 months after the choice (`readings=13`, and `missed`).
    Then save, reload and read the Company panel at once and after a month; then enact Antitrust Enforcement beside
    Laissez-Faire and read it again after a month (enacted inside those 14 months, it voids the self-check's window
    instead: no line until a later grandfathering, there or elsewhere, has run its 13 readings).
415. **The rule off and on.** With a grandfathered charter and the legitimacy cost running, switch the rule off: the
    modifier leaves All Modifiers at the next pulse. Switch it on a year later: it is back at the first pulse,
    `te_pa_ch_until` and the country's `te_pa_ch_legit_until` are later by the months off, and the chip's years left
    are what they were at the switch.

### Organizations A1b: the state's actions, the requests, the stage events and the AI's handling (items 460 to 467; 2026-12-02)

Slice A1b of the organizations design (private_actors.md § Organizations): the state's actions against an organization,
the requests, Rally, political violence, the posture's buttons, the two stage events, the alerts and an AI government's
quarter. As for A1a, every reading needs **the debug host's build** (§ pa6 S4 says how to make it and put `main` back),
on `main` with A1b merged. The setups are the builder's (`/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/`, outside the repository, written by `make_setups.py`
beside them), each given at `start`; each acts on the played country's labor organization and logs `TE_A1B` lines, a 0
printed as a literal and codes 1 yes / 2 no.

The cases are the soak's (item 454): its 1900 save, `te_qa_fixture_d5105e6304fc_d19000101`, holds 40 Unions (16
Moderate, 19 Militant, 5 Underground, none Armed). **Session 1, as Britain**, whose Union is Militant (stage 2) at
militancy 36.6, with the posture its AI left (Restrained, −1) and repression 5, serves items 460 to 464, the first event
of 465 and 467: `python3 -m game_qa start --as GBR --save te_qa_fixture_d5105e6304fc_d19000101 --setup pa7a1b_read=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_read.txt --setup pa7a1b_protected=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_protected.txt --setup pa7a1b_outlawed=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_outlawed.txt --setup pa7a1b_ban=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_ban.txt --setup pa7a1b_armed=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_armed.txt --setup pa7a1b_prosecute=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_prosecute.txt --setup pa7a1b_verdict=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_verdict.txt --setup pa7a1b_em_on=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_em_on.txt --setup pa7a1b_em_off=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_em_off.txt --setup pa7a1b_country=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_country.txt --setup pa7a1b_arms=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_arms.txt --setup pa7a1b_breach=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_breach.txt --setup pa7a1b_breach_sweep=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_breach_sweep.txt --setup pa7a1b_free_auth=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_free_auth.txt --setup pa7a1b_favor=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_favor.txt --setup pa7a1b_ev1=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_ev1.txt --setup pa7a1b_ev2=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_ev2.txt --setup pa7a1b_ai=/home/jakef/src/.vic3te-wave/scratch/pa7/a1b/setups/pa7a1b_ai.txt`, `enter-game`,
`advance 31`. **Session 2, as Denmark** (`--as DEN`, the same save and setups), whose Union is Underground (stage 3) with
a network of 5 to 7.5 and no open body, serves the rest of 465: the second event from a real Underground, the yellow
alert, and Offer Terms. Chile (`CHL`) and Malaya (`MYS`) are Underground too, should Denmark's Union have moved by the
session's first month. Britain's posture is not the default, so session 1's exposure includes the Restrained term (+10)
until a posture is set by hand.

The order session 1 can take in one game (corrected from the sessions of 2026-12-02): 460; 462 (an acquittal leaves the
organization immune from Prosecute for five years); 461, with 467 read after its first ban; `run-setup
pa7a1b_free_auth` and `advance 1` (Britain had 58 authority free, and 463 needs 150 and 464's Sweep 100); 463; 464,
whose breach is then the Sweep. 465's first event needs the Union at stage 2, which items 461 to 464 leave behind: it
takes a fresh session as Britain (on 2026-12-02 session E ran both events there, `pa7a1b_ev2` raising the Union from
the Underground `pa7a1b_ev1` left to Armed).

### Organizations A2a: the Union's turn, its Drive, Strike and Boycott, and the firms' hooks (items 474 to 481; 2026-12-02)

Slice A2a of the organizations design (private_actors.md § Organizations, "The Union's turn"): the Union chooses an aim
each year and takes one verb, Drive, Strike and Boycott press the country's firms, the firms' Workforce chain reaches
back into the Union through one hook a site, the rivals' pressure reaches an organization's holdings, and the lockout's
size discount fades with the years shut out. As for A1a and A1b, every reading needs **the debug host's build** (§ pa6
S4 says how to make it and put `main` back), on `main` with A2a merged. The setups are the builder's
(`/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/`, outside the repository, written by `make_setups.py` beside
them), each given at `start`; each acts on the played country's labor organization and logs `TE_A2A` lines, a 0 printed
as a literal and codes 1 yes / 2 no. A setup that calls a verb calls its effect directly, the price paid from Funds
`pa7a2a_open` planted; the verb's own test (`can_<verb>`) is logged beside it, so a verb the turn would not take shows 2.

**Session 1, as Britain**, on the soak's 1900 save (`te_qa_fixture_d5105e6304fc_d19000101`; its Union Militant at
about 36): `python3 -m game_qa start --as GBR --save te_qa_fixture_d5105e6304fc_d19000101 --setup pa7a2a_read=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_read.txt --setup pa7a2a_open=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_open.txt --setup pa7a2a_harsh=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_harsh.txt --setup pa7a2a_drive=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_drive.txt --setup pa7a2a_strike=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_strike.txt --setup pa7a2a_strike_after=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_strike_after.txt --setup pa7a2a_boycott=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_boycott.txt --setup pa7a2a_turn=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_turn.txt --setup pa7a2a_hooks=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_hooks.txt --setup pa7a2a_under=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_under.txt --setup pa7a2a_shut=/home/jakef/src/.vic3te-wave/scratch/pa7/a2a/setups/pa7a2a_shut.txt`, then `advance 1`.
The order in one game: 474 (`pa7a2a_read`, `pa7a2a_open`, `pa7a2a_turn`); `pa7a2a_harsh` (plants a harsh company town
where Britain has none, `planted=1`); 475; 476, then `advance 31` and its second half; 477; 479; 480; 478 last (it
takes the Union Underground). 481 takes a second session (six months of a strike). The page in the full-screen layout:
`view set:com_open_window=te_systems_window then set:te_systems_window_tab=private_actors then
set:te_systems_window_wide=yes`, the labor row's arrow; the firm's page from its own row.

478. **Underground, the Drive is secret and its author unknown.** `run-setup pa7a2a_under` (last: it leaves the Union
    Underground): `stage=3`, `reach` the network's (40 ÷ 50 = 0.8), `can_drive=1`, `town_p_after` 8 higher, `by_org=1`,
    `known=2`; the ledger shows no line until the network is exposed (line 401 is written unknown), and the town's card
    reads "Under pressure, author unknown". Where the session can expose the network (Open an Inquiry, then the turn's
    roll), the line appears, the card names the Union, and its hover reads as in 475. Before the exposure the card's
    hover opens "Pressure, Author Unknown" and names no firm (A2a's review). Where `pa7a2a_strike` runs after
    `pa7a2a_under` instead, the struck state's hover lists "Strike" with "A secret strike committee has called out the
    workers of a company seated in this state" (`te_pa_org_strike_secret`), and after an exposure, at the next month,
    the description that names the labor movement's organization (`te_pa_org_strike`). The owner looks at both.
481. **A strike's modifier ends with its mark.** A second session (the same start, `run-setup pa7a2a_open`, `run-setup
    pa7a2a_harsh`, `run-setup pa7a2a_strike`), then `advance 200`: `run-setup pa7a2a_strike_after` reads
    `mark=2` or `modifier=2` once the six months have run (the state pulse removes the modifier and the mark's
    variables in the month the mark ends), `seat_term=0` and the firm's Labor Peace back by the term. With the rule
    switched off mid-strike, the next month the state has no `te_pa_org_strike` (the teardown removes it from every
    state on the list), and switched back on, the mark's months left resume (`te_pa_orgv_state_resume`). A third
    variation (A2a's review): mid-strike, give the struck state to another country in the console
    (`effect s:<state region>.region_state:<the country's tag> = { set_state_owner = c:<another tag> }`); at the next month the state has neither strike modifier and
    no `te_pa_st_strike_*` variable, and at the Union's next quarter `strike_at=2` and it may strike again.

### pa7 follow-up: what the firms take from the investment pool, and Freedom of Contract (items 499 to 505; 2026-12-02)

The owner's words of 2026-12-02: "The investment pool is a critical aspect of economic growth, so the downside of
reducing investment is something players will care about", the country's total in the Funds concept ("good idea")
and "Maybe also in the firms summary box, in the left column of the full screen Private Actors page", the Funds
hover's "capacity", and "We can probably remove or reduce the debuff for Freedom of Contract. We can leave it for
Guilds, though." On the soak's 1900 save as Britain, in the full-screen layout (`view
set:te_systems_window_wide=yes`): `python3 -m game_qa start --as GBR --save te_qa_fixture_d5105e6304fc_d19000101
--capture --setup pa7kb_read=/home/jakef/src/.vic3te-wave/scratch/pa7/cartel2/pa7kb_read.txt --setup
pa7cut_read=/home/jakef/src/.vic3te-wave/scratch/pa7/cartel2/pa7cut_read.txt`, then `enter-game` paused. The
save was made before this change: the figures read 0 (and the hovers say nothing was kept back) until the first
quarter after it. Advance past the next quarter, then `run-setup pa7kb_read`: one `TE_KB firm=` line for each firm
that kept back anything last quarter or holds a cartel, then the `TE_KB country=` line. The figures are each
firm's Investment Reduction (what it keeps back of its dividends, which leaves the investment pool) and the country's
total.

500. **The pool's income is the budget's.** Open the budget panel's investment pool: its weekly income before
    expenses is `gross_weekly` (vanilla's trigger text calls the read "Weekly income to Investment Pool before
    expenses"). If the panel's figure is a month's, `kb_share` and every share below are 4.3 times too small: report
    it.

### Organizations A2b: the petitions, the law pledge, the talks, Call Off the Strike, Sabotage and Assassinate (items 506 to 520; 2026-12-02)

Slice A2b of the organizations design (private_actors.md § Organizations, "The petitions" to "The Union's armed
verbs", and the shared requests and secret campaign money after them). With A2b merged the labor movement is hosted on
`main` (`MA_HOSTED`), so these sessions run on a plain build; the debug host's build is needed only for another type. The
setups are the builder's (`/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/`, outside the repository, written by `make_setups.py` beside them), each given at
`start`; each acts on the played country's labor organization and logs `TE_A2B` lines, a 0 printed as a literal and
codes 1 yes / 2 no. A setup that calls a verb logs its test (`can_<verb>`) first and calls the effect only where the
test passes, so a second run does not act where the game would not (the review, 2026-12-02). Pages and buttons are read
from the row's arrow in the full-screen layout (in the narrow one the arrow sits under the console).

**Session 1, as Britain**, on the soak's 1900 save (`te_qa_fixture_d5105e6304fc_d19000101`): `python3 -m game_qa start
--as GBR --save te_qa_fixture_d5105e6304fc_d19000101 --setup pa7a2b_read=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_read.txt --setup pa7a2b_open=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_open.txt --setup pa7a2b_demand=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_demand.txt --setup pa7a2b_recog=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_recog.txt --setup pa7a2b_due=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_due.txt --setup pa7a2b_pl_due=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_pl_due.txt --setup pa7a2b_talks=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_talks.txt --setup pa7a2b_strike=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_strike.txt --setup pa7a2b_armed=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_armed.txt --setup pa7a2b_sabotage=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_sabotage.txt --setup pa7a2b_assn=/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/pa7a2b_assn.txt`, then `advance 1`. The order in one game: 506
(`pa7a2b_open`, `pa7a2b_demand`), 507 (`pa7a2b_due`, `advance 31`), 508 (`pa7a2b_pl_due`, `advance 31`), 509
(`pa7a2b_open`, `pa7a2b_recog`), 511 (`pa7a2b_open` then `pa7a2b_strike`), then 510 (`pa7a2b_talks`), 512 to 514
last (`pa7a2b_armed` takes the Union to Armed). 515 takes a second session or the rule's switch at the end of the first.

514. **An AI government's answers.** An observer run on a plain build to 1910: the probe's Z6 line counts
    `n_org_petition`, `n_org_pt_granted`, `n_org_talks`, `n_org_calloff`, `n_org_sabotage`, `n_org_assn` and their
    unknown-author lines `n_org_sabotage_s`, `n_org_assn_s` (most attacks, the wing being secret), and
    `n_org_assn_failed` by country;
    petitions granted are few where the governing groups oppose the law, and no AI government pledges a law its
    governing groups are against (Recent of a few AI countries).
515. **The rule off with a petition or talks running.** Run `pa7a2b_open` and `pa7a2b_demand` again (session 1 ends
    with no petition running), then switch Private Actors off and `advance 31`: no alert, no event, `move_org=2` (the
    petition goes as a firm's does; the review's fix); on again, nothing comes back of the old petition, and the slot
    reopens 12 months of the rule's running after the switch (the gap's stamp waits with the rest). A pledge or talks running when the rule goes off
    wait: `run-setup pa7a2b_read` before and after a year off gives `pl_until` moved on by the months off, as the
    record's other stamps.
516. **Secret campaign money.** A Militant Union campaigns only at a request (its own Campaign is Moderate's alone):
    under Publicly Funded Elections, or Donation Limits with the year's open room used, click Back the Groups in
    Government. Recent shows the open part, if any, and a line with its author unknown, naming its group alone
    ("<unknown> gives £N in patronage to the <group>"); the Politics
    box's hover for that group shows the secret part under "Given in secret, or by firms since gone", and the lines still
    add up to 100%. `run-setup pa7a2b_read` shows `cm_secret` the pounds at risk; at its yearly turn the exposure chance
    on its page is rolled: exposed, Recent "is exposed as the author of £N in secret campaign money", the old line names
    the Union, what the money bought stays, and `cm_secret` is gone. A Moderate Union under Publicly Funded Elections
    gives nothing (Campaign is not taken, and its request buttons are greyed).

### #2288: the cut a building type's (items 527 to 532; 2026-12-02)

The coordinator's rule of 2026-12-02 on the owner's test ("the total cartel effect of multiple firms is always strictly
less than (or maybe less than or equal) to the effect of a single firm formed from them combined"): the cut is one
country modifier a building type, "Cartels in <building>", at the company bonus times the share of the type's levels
the country's cartel firms own, each in proportion to its strength, never more than the bonus; the rents stay one
modifier a firm type under the company's name. Same save and setups as items 521 to 526, the reader regenerated with a
line a type (`make_cut_read.py` writes `pa7cut_read.txt` under `cartel2/`).

530. **A cartel that ends between quarters.** End one (a suit won, a law that bans it), then `run-setup pa7cut_read` at
    the first of the next month and the month after: by the second its types' lines are gone or lower (the month's
    rebuild, `te_pa_cut_rebuild`), not left until the next quarter; its rents modifier goes at once. The last cartel's
    end leaves no "Cartels in" modifier.
531. **The rule off and on.** Switch the Private Actors rule off: by the next month no "Cartels in" or "Cartel Rents"
    modifier is left and `pa7cut_read` logs no type. Switch it on: they come back at the next quarter.

### Organizations B1: the Vanguard or paramilitary, Street Fight, the attacks, the regicide and the March (items 537 to 548; 2026-12-03)

Slice B1 of the organizations design (private_actors.md § Organizations, "The Vanguard or paramilitary"). The
sixteen types are hosted on `main`, so a plain build serves. No setups were written with the slice: an observer run
reads the AI's side, and for a player's the stage and holdings are set from the console as A2b's setups did
(`te_pa_stage`, `te_pa_arm`, `te_pa_cell`, `te_pa_mil` on the organization; the setups' pattern is in
`/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/`, outside the repository). Countries that host them early: a
socialist or anarchist movement over 3% in France or Italy by the 1880s, a reactionary or legitimist one in France or
Spain at the start, the pro-slavery one in the United States or Brazil.

540. **Expropriate.** A Vanguard flavor at Underground: "robs the treasury of £N", the treasury lower and its Funds
    higher by twice a year's dues (less where its Funds near their cap); a notice names it, or no author while its
    network is unexposed.
547. **An AI government's side.** An observer run on a plain build to 1920: the probe's Z7 line counts
    `n_org_fight`, `_expropriate`, `_attack`, `_infra`, `_lead`, `_voice`, their unknown-author `_s` lines, the failed
    attempts, `_regicide`, `_heir`, `_regicide_failed`, `_heir_failed` and the March's three answers, by country. Most
    attacks read with the author unknown; a regicide is rare (a few in a run, if any).
548. **The rule off.** Switch Private Actors off with a state marked and a March's or the revulsion's modifier
    running, `advance 31`: the state marks, `te_pa_org_march`, `te_pa_org_revulsion`, the March's answers' modifiers and
    the regicide's shock are gone; on again, nothing returns but the waits, moved on by the months off.

### Organizations C: the National organization, the identity slots and the names (items 550 to 567; 2026-12-03)

Slice C of the organizations design (private_actors.md § Organizations, "The identity slots" and "The National
organization"). The eleven National types are hosted on `main`, so a plain build serves; for a player's side set the
stage and holdings from the console as for B1 (`te_pa_stage`, `te_pa_arm`, `te_pa_cell`, `te_pa_mil`). Countries that
host them early: Austria, the Ottoman Empire and Russia (cultural and religious minorities at the start), the United
States and Brazil (a slave revolt), British India (the Hindu and Muslim nationalists later), the German and Italian
states before unification (the pan-national types), Russia's Cossacks. The design's first task for the slice, counting
movements a country on the 1900 and 1936 fixtures to confirm that four slots suffice, needs the game and is item 554's.

557. **A revolution won by a slot type.** Its organization comes back in power where it is the only slot of the
    winning type. With two slots of that type, neither is set in power: a revolution names a type, not a people. Say
    whether that is acceptable.
558. **A secession won by a minority.** The new country starts with no slots, and its own movements rank afresh at its
    first quarter.
564. **An AI government's side.** An observer run on a plain build to 1920: the probe's Z8 line counts the National
    verbs (`n_org_disobey` to `n_org_parallel_swept`) and Z4 the displacements (`slot_lost`, ledger 369), by country.
565. **The rule off.** Switch Private Actors off with a Tax Refusal, a Parallel Administration and a concession's mark
    running, `advance 31`: the state modifiers are gone; slots, records and mirrors stay. On again, nothing returns
    but the waits and the concession marks, moved on by the months off.

### Organizations B2: the attack on civilians, Protect and the cultural majority's organization (items 568 to 583; 2026-12-03)

Slice B2 of the organizations design (private_actors.md § Organizations, "The attack on civilians"). The cultural
majority's type is hosted on `main`, so a plain build serves; for a player's side set the stage and holdings from the
console as for B1 (`te_pa_stage`, `te_pa_arm` on the organization). The deed needs a state where pops below acceptance
40 (Violent Hostility, Cultural Erasure) are at least 5% of the people: a country whose laws hold a large minority there
(read each pop's acceptance in the state's pop list; a country that has turned to an ethnostate is the surest). Enslaved
victims die but do not flee. Every figure is a first guess, so note where one feels wrong.

580. **The author gone.** Disband or ban the organization out of existence inside the six months without acting against
    the attack: the verdict still lands, and `te_pa_org.4` still names it.
581. **An AI government's side.** An observer run on a plain build to 1920: the probe's Z9 line counts the attacks
    (`n_org_deed`), the Protects and the two verdicts (`_deed_let`, `_deed_answered`), by country. Most AI governments
    answer (Prosecute, else Ban, else Protect); one whose governing groups include the organization's looks away.
582. **The rule off.** Switch Private Actors off with an attack's six months and a Protect running, `advance 31`: the
    unrest, the patron's blame, the groups' approval and the guard's authority are gone. On again: the six months and
    the guard's two years resume where they stood, moved on by the months off.

### The play-test notes of 2026-12-03: P6's second step and U1, the orders' exemption and Political Ties (items 637 to 648; 2026-12-04)

The per-actor override of the standing orders (the plan's decision P-f: Follow / Exempt, read by both orders) and a
firm's Political Ties (display only). A plain build serves: a country with an Electoral Finance law that allows open
money, several firms (one with a cartel the law forbids), and an organization; set postures and orders from the tab
and the pages, and let a few months pass.

647. **Secret money stays hidden.** Under Donation Limits, a bold firm that gives in secret: its secret part adds to no
     line on its page (the group's whole figure rises; the firm's part does not), and a wager placed by a spend made
     all in secret shows no "Its Wager" line. After an open spend, "Its Wager" names the group, and its hover gives
     when it is settled and the Connections at stake; it goes when the wager is settled.

### The play-test notes of 2026-12-03: P3, holdings on request (items 675 to 694; 2026-12-04)

The owner's notes P3: the government spends Favor to have a firm found a mild company town, a foundation or a
laboratory in one of its states, or open a concession in a foreign state where our home holds a legal basis for it,
priced by how far the state is from the firm's own choice (`docs/systems/mod_systems/private_actors.md` § Favor,
"Holdings on request", and § The State Card, "Ask a Firm"; design `docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md`
§ 3). A plain build serves: a country with a dozen firms and some Favor (the console's Favor or a save where firms
hold 20 or more), one firm with a company town at its works, one with a foundation, one seeking A Technical Lead, and a
concession abroad under investment rights.

688. **An AI government asks.** In an observer run or a long AI game with the rule on, find a ledger line 464 ("endows a
     foundation ... at its government's request", reason "a foundation for the least literate state") or 463 ("founds a
     company town ...", reason "a mild company town for the state in the deepest turmoil"). Note how often, against
     Invest Here's 245. An AI government asks at most one request a quarter and no holding request within a year of
     its last. It asks only a firm with none of that kind (step 3: under its cap of the kind by size), so no AI line
     reads a move (467, 468); a town only of a firm
     with Paternalism 0 or more or one barred from breaking strikes (law, court, Keep the Peace).

### Holding requests step 3: several of a kind (items 715 to 735; 2026-12-04)

Build: `pn-pa-holdings3` (`te_pa_rec_effects.txt`, `te_pa_rec_values.txt`, `te_pa_rec_triggers.txt`;
`private_actors.md` § Strength, "Several of a kind"). A firm holds up to its cap of company towns, foundations and
laboratories by size: ceil(100 × its share of the world's GDP) laboratories and ceil(300 × it) of each of the others, at
least one. Each of n of a kind costs × (1 + 0.5 (n − 1)) in points and upkeep. A late-game save with a giant firm serves
best (the owner's 2020 save: SAP may hold 7 laboratories and 19 of each other kind); a 1836 start shows the caps at 1.

732. **Records over a save, a load and a change of owner.** Save with a firm holding two towns, load: both rows and
     both state-card lines stand, and the next quarter steps both. Then let a state holding one of its records change
     hands (a war or a release), or the country lose a revolution: the record ends with its state or stays, the
     firm's card lists what stands, and within a quarter the new owner's tab lists the records of its firms. In
     `debug.log`, `TE_PA_REC_UNDETACHED` should never appear (it marks a founding that skipped setting the loaded
     record aside).
733. **One laboratory of several ends.** A firm with two laboratories, one of them ending (robbed to 0 by exposed
     thefts, which take from the strongest, or decayed unpaid): the country's laboratory modifier for its company type
     stays (the Modifiers tooltip), and at the next quarter it reads the one left; when the last ends, the modifier
     goes.

### Holding requests steps 4 and 5: an organization's locals (items 737 to 763; 2026-12-04)

Build: `pn-pa-locals` (`te_pa_lc_effects.txt`, `te_pa_lc_values.txt`, `te_pa_lc_triggers.txt`; `private_actors.md`
§ Organizations, "Locals"). A Union holds up to 1 + its movement's support ÷ 5% locals (at most 6), each a state
modifier `te_pa_local_<type>` (radicals from political movements −10%, the movement's support +20% at strength 100).
A save past 1880 with a Moderate Union of some size serves best. The surfaces (stage e): the state card's Open a Local
Here line under Ask a Firm, its kind-9 line, the Union page's Locals card and the Map Room's mark (items 745 to 756), then what only the game can show of the engine facts the build rests on (items 757 to 763).

741. **A lost state, an uprising.** A state ceded in a peace loses its local and the modifier at the next month (no
     ledger line: no organization is in scope at the state pulse). The Union's page counts one fewer by our next
     monthly pulse, which checks that a state keeps its variables across a change of owner: if N falls only at the
     next quarter, the engine made the state anew, the local ended unseen, and the quarter's prune cleared the index.
     A state the labor uprising holds keeps its local while the Union stays open, its modifier off while held; if the
     Union goes Armed to join the uprising, every local ends at once, those in held states too. A local in a held
     state that survives the war comes back with its modifier at the first quarter after the state returns.
759. **A civil war holding locals.** A labor uprising that takes states with our locals while the Union stays out of it:
     after the war, each held state's local is ours again with its modifier at the first quarter back; if the uprising
     won, the new government's Union holds them.

### The owner's answer of 2026-12-05: locals go over to the cells at the fall (items 764 to 768; 2026-12-05)

Build: `pn-lc-cells` (`te_pa_lc_fall_one` in `te_pa_lc_effects.txt`, `te_pa_lc_fall_cell_chance` and
`te_pa_lc_fall_cell_share` in `te_pa_lc_values.txt`; `private_actors.md` § Organizations, "Locals", "The fall's
cells"). The owner: "fine, but perhaps locals should have a chance of spawning the cells or whatever they are called
here". Each local that ends in a fall rolls once at 50 in 100; one that goes over adds a quarter of its strength to the
Union's secret cells, past their ceiling up to 100 (the owner's choice of 2026-12-05: "they are already organized when
they go underground, but the police then break them up if they can"), and the cells then wear down to the ceiling at
5 a year. The cells are hidden, so read their strength in a save before and after
(`scripts/analysis/pa_save_scan.py <save> --movements-csv OUT`, the column `te_pa_cell`) or with them exposed.

765. **What the cells gain.** In the same fall, the cells' strength after it is the larger of 5, the cells before and
     half the open body, plus a quarter of the strength of each local that wrote 474, at most 100, past the cells'
     ceiling where it comes to that (the Secret cells hover's ceiling at Underground). A year later, cells that stood
     above the ceiling are 5 lower (or at the ceiling), and no point was bought for them in that year.

### Byzantium feedback F7: Cultural Friction (items 794 to 805; 2026-12-07)

A yearly figure of the primary cultures' backlash against arrivals, weighted by how unlike them the newcomers are
(`docs/systems/mod_systems/cultural_friction.md`; the design, `docs/superpowers/specs/2026-12-07-pa-extremism-draws-design.md`).
Its own rule, Cultural Friction, on by default. All four packages are built: the measure, the four state modifiers,
the organizations' friction term and the nativist event's second path. The sizes are the design's starting values:
read the figures before judging what they move. Nothing appears in the first year after loading, and the first
flow comes a year after a state's first reading.

794. **The log line.** In an observer run, each great power logs `TE_FRICTION tag=… f= B= s= acc= X= gap= m= Xe=` once
     a year. Tabulate them with `python3 scripts/analysis/cultural_friction_model.py log <debug.log>`. Say whether the
     countries known for immigration (the United States, Argentina, Brazil) read above the rest from the 1850s, and
     whether any country sits at the cap of 3 for decades.
804. **A conquest.** A state just conquered or released counts no arrivals for its first year under its new owner:
     annexation is not immigration. A formation that makes the newcomers a primary culture logs a
     `TE_INFO friction_guard` line for each state where it moved more than a quarter of the people, and counts nothing
     there that year.
805. **The rule off.** Switched off in a running game, each country's figures and each state's four modifiers go at
     their next yearly pulse, and the organizations' term reads 0; switched back on, the readings start again and the
     first figures come a year later.

### Privileges and liabilities, package 1: the frame, the folded four and National Champion (items 810 to 829; 2026-12-07)

F2 of the Byzantium play-test feedback, built from `docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's
first package (`private_actors.md` § Privileges and Liabilities). A grant is a privilege or a liability on one actor,
stamped with its month; the frame reads the Charter, the Levy, Recognize and the ban, and adds National Champion, which
takes over the Favored posture's legal cartel under Dirigiste Policy and its immunity under National Champion
Exemption. Every figure is a first guess.

821. **The levy at the cap.** A cartel firm at its Funds cap still pays the levy each quarter, the treasury receiving
     what its Funds lost (the ledger and the budget's income agree).
826. **The rule off and on.** Switch the Private Actors rule off: at the next month the four country modifiers and the
     groups' resentment go. Back on two years later, the champions are still named, their years moved on by the two
     years off, and the modifiers come back at the month.
827. **A revolution.** A revolution's winner keeps the champions its companies carried over, and the modifiers come
     back at its first month.

### Privileges and liabilities, package 2: Council Seat, Patronage Appointments and Guaranteed Procurement (items 830 to 845; 2026-12-07)

`docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's second package (`private_actors.md` § Privileges and
Liabilities): a council seat for a firm, its organizations' twin, patronage appointments, and a firm's guaranteed
procurement contract, which the treasury pays each week and the firm's Funds receive each quarter. Every figure is a
first guess.

834. **The contract's payments.** Grant a Contract to a firm with 2% of the country's building levels: the budget's
     Privileges line rises by about GDP × 0.002 ÷ 52 a week (a tenth of its share; the 0.25% cap binds from 2.5%); at the next
     quarter the firm's Funds hover shows a State Payments line of what the treasury paid since the grant, and its
     Funds cap rises by as much.
836. **Cancelling.** Cancel the Contract mid-quarter: the firm receives what the treasury paid since the last quarter at
     once, then pays 3 Grievance, 30 Favor and 3 approval with its executive's group (the button's hover); the weekly
     expense stops at the next month.
844. **The AI.** In an unattended run, an AI government with no champion to name gives a Favored firm whose group governs
     a seat; at war, a Favored arms or shipbuilding firm a contract; and a Favored, Militant organization whose group
     governs patronage. One grant a quarter, none taking one actor's privileges past 3 in weight (until 2026-12-08:
     none to an actor that already held a privilege), none again to the same one within ten years.

### Privileges and liabilities, package 3: Special Oversight and Golden Share (items 846 to 861; 2026-12-07)

`docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's third package (`private_actors.md` § Privileges and
Liabilities): the negotiated mode and its conversion event (te_pa.480), Special Oversight on a firm and on an
organization (covert under the liberal rights laws), and Golden Share. Every figure is a first guess.

861. **Teardown.** Switch the rule off with a scandal standing: the modifier goes, and any pending ask is dropped.

### Privileges and liabilities, package 4: Compulsory IP Licensing and the media pair (items 862 to 875; 2026-12-08)

`docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's fourth package (`private_actors.md` § Privileges and
Liabilities): Compulsory IP Licensing on a firm with a laboratory, State Media Access and Targeted Throttling on an
organization (Throttling covert under the speech and assembly laws). Every figure is a first guess.

873. **Off and on.** Switch the rule off with media access standing: the modifier leaves the movement; on again, the
     next quarter puts it back at the rung the country's technology gives.
874. **U1: Throttling slows a movement.** A throttled movement's support, over the years after the throttling, against
     its trend before it: it should grow more slowly, as a Rally's speeds it. If it does not, Throttling works through
     the organization alone (its ceiling and its dues).

### The grant picker: tiles on the card and a popup on each (items 913 to 932; 2026-12-08)

`docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md`. The Privileges and Liabilities card's lines and buttons
gave way to a grid of tiles; a tile opens a popup with what the grant does under our laws, and its buttons. The icons
were checked as vanilla placeholders and painted afterwards (`docs/systems/private_actors_gui_icons.md` § The grant
picker; item 932).

916. **Another country's firm.** Open a foreign firm's page (the arrow beside its name elsewhere): the tiles show what it
     holds, can't be clicked, and an unheld one says Not in force. A covert oversight or throttling on a foreign
     organization doesn't show as held.

### The four firm liabilities (items 966 to 975; 2026-12-08)

970. **No strikebreaking.** Under the decree the firm breaks no strike, open or secret, and the Industrialists'
     approval falls while it is imposed (not while it is agreed).

### A movement's patronage by group (items 976 to 981; 2026-12-09)

The owner, 2026-12-08: "Movements should probably get a political ties and patronage section to match firms". Each
organization now keeps what its open money gave each group, as a firm does, and its page's Its Patronage shows up to
three groups with figures (`private_actors.md` § The Window, "Political Ties"). A plain build serves: a country whose
Electoral Finance law allows open money, a Union past Moderate with Funds, and a firm that patronizes the same group;
let a few quarters pass outside an election. Nothing here has been seen in game.

979. **Secret money stays hidden.** A Militant organization under Donation Limits gives in secret: the group's whole
     figure rises, the organization's part does not, and the Politics section still counts it under "Given in secret".
980. **Disbanding and re-forming.** Let the organization's movement disband, then re-form: the new page reads "Its open
     money gives no patronage now" until it spends again, while the group's whole figure keeps its earlier patronage,
     fading. The same after a displacement from an identity slot, and after an uprising of the movement wins.

### The pan-religious movement and the Faith organization (items 1024 to 1033; 2026-12-09)

Organizations slice E (`private_actors.md` § Organizations, "The Faith flavor"; `social_movements.md` § The Mod's
Political Movements). The movement needs Pan-Nationalism and a faith of 10% at home and in two other countries: on the
1836 fixture, research Pan-Nationalism with the console in a country with a large Catholic, Sunni or Protestant share
(Austria, the Ottoman Empire, Prussia).

1032. **The rising.** Where the faith is the state religion, its movement's civil war is a revolution; where it is
      not, a secession of the states where it is 10% or more. Its organization joins it as any National
      organization's does, and it never kills civilians.

### Actionable Secrecy: Unlocated holdings and the sole suspect (items 1034 to 1041; 2026-12-09)

Phase 0 of `docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md` (`private_actors.md`
§ Organizations, "Actionable Secrecy"). An organization's network and armed wing are always shown; they are Unlocated
until exposed. On the 1836 fixture, push a revolutionary-left movement's organization Underground and then Armed with
the console (its militancy), with a second organization of the same holding kind and without one.

1037. **The sole suspect, in the ledger.** With no other organization holding an Unlocated network, a secret Strike or
      Drive line reads "Author unknown: a movement …. The government's intelligence officers suspect the <name>."
      With a second Underground organization holding one, the same act reads "Author unknown" alone. A second
      organization at Moderate with a network left over does not hide the suspect; an Armed one whose wing was
      convicted to 0 does hide an Attack's.
1042. **Acts and Campaigns on the Funds.** An organization's page, Funds opened, lists Campaigns and Acts under Points
      Bought and Upkeep. A Militant
      Union that ran a Drive shows its price there after its next turn; an Underground one with its network Unlocated
      shows 0 for the same Drive (its line has no author), and after its network is exposed its next Drive shows. A
      failed attempt on an executive shows its price; a successful one with the wing Unlocated does not. Its Funds still
      fall by the secret money: the page does not explain that drop, by design. Campaigns, between Upkeep and Acts,
      shows the open part of its campaign money: a Moderate organization's Back This Law shows its price there after its
      next turn.

### Phase 2 (b): Regional Diversity, the drag and the relief (items 1063 to 1068; 2026-12-10)

Slice (b) (`private_actors.md` § Regional Blocs, "Regional Diversity, the drag and the relief"): the first slice with
effects. The plan's soak (an 1836 observer run to 1936, the owner's go-ahead first) is still to run; the sizes are
first guesses until then.

1068. **The rule off.** Private Actors switched off: the three modifiers go within a month, and come back a month
      after it is switched on.

### Phase 2 (c2): verbs and the state's actions (items 1075 to 1080; 2026-12-10)

Slice (c2) (`private_actors.md` § Regional Blocs, "Verbs and the state's actions"). Sizes are first guesses until the
soak.

1080. **The AI.** In an observer run, AI governments enforce against Non-Compliance when they have the authority and
      offer compacts to blocs of Leverage 60; no AI country's authority goes negative over a century.

### Actor modifiers off the state's modifier icons (items 1141 to 1146; 2026-12-11)

The owner, 2026-12-11: the regional blocs' and the private actors' state modifiers are shown in the state's panels, so
the state's modifier icons should leave them out. Both icon rows in `states_panel.gui` now hide an organization's local
and the firms' holdings the state card lists (a foundation, a company town, a concession, a trading post, the relief
works) and the bloc and Regional Diversity modifiers, which a new Regional Bloc tile on the Overview lists
(`test_hidden_state_modifiers.py`). A firm holding is matched by the one name its state's type variable picks,
`Localize(Concatenate('te_pa_mn_<family>_', ToString_int32(...)))`: `ToString_int32` is new to the mod, and if it
doesn't render the number the holding simply stays among the icons (no log line expected).

1146. **German.** In German the same holdings leave the icons (the alias keys resolve to the translated names).

### Phase 3 step 1: Criminal Networks form and show (items 1147 to 1152; 2026-12-11)

Plan `docs/superpowers/plans/2026-12-11-pa-criminal-networks.md` step 1 (`private_actors.md` § Criminal Networks): a
network forms from Opportunity against Enforcement and shows, with no effects yet. Sizes are first guesses until an
observer run.

1147. **Who has one by 1840.** An observer run from 1836 to 1840. Expected: closed or high-tariff countries with weak
      policing and real cities (the Canton System, Sakoku, Mercantilism) form one, most as Smuggling Rings; countries
      under Free Trade with Dedicated Police do not; most of the world holds none. Report the countries that hold one
      in 1840 with their kind, and the `crim_terms` line.

### The global warming hooks (items 1153 and 1154; 2026-12-11)

1154. **The AI's climate will reads the actors.** `event te_debug_gw.1` option l, then read `te_pa_ps_ai_<policy>` on an AI
      country with fossil firms and an Environmental organization: Carbon Tax's sum is below 0 where the fossil firms
      outweigh the organization, every sum lies in −1..1, and the variables are gone after the rule is switched off.

### Phase 3 step 2: the network's holdings, Heat and stage (items 1159 to 1165; 2026-12-11)

Plan step 2 (`private_actors.md` § Criminal Networks, "Holdings", "Effects", "Stage, Heat and aim"). Sizes are first
guesses until an observer run.

1165. **Rule off.** Switch the Private Actors rule off: within a month the three state modifiers and Unexplained
      Leakage are gone.

### A regional bloc's directives (items 1171 to 1175; 2026-12-11)

1175. **The AI uses it.** Observer run to 1860 with the rule on: some AI countries' blocs hold directives (their bloc
      pages, and "Regional Bloc Directives" in their Authority breakdown), mostly Garrisons during Non-Compliance and
      Patronage on aggrieved blocs, and they end once the reason is gone (no Garrison outlives its Non-Compliance by
      more than a quarter).

### Phase 3 step 3a: the state against a network (items 1176 to 1181; 2026-12-11)

1180. **The AI.** In an observer run to 1880, AI governments open task forces and prosecute; report how many of each
      the ledgers show, and whether any network is raided over and over.

### The colonial hooks, step 3a: the neocolonial exit (items 1209 to 1211; 2026-12-12)

1209. **A release under Neocolonialism.** With Private Actors on, as an empire under Neocolonialism with a firm
      headquartered in a colony, release that colony from the Colonial Empire panel. The new country signs a
      neocolonial treaty with you (investment rights and trade privileges, 25 years); your ledger and the new
      country's read "keeps its property in <state> as a concession when the colony goes free", and the Abroad
      section shows the concession at strength 30 with basis Investment rights.

### Phase 3 step 4c1: a Criminal Network's stall and Entitled's demand (items 1219 to 1222; 2026-12-12)

1219. **The stall.** With a network holding 15 or more Bought Officials, start enacting Dedicated Police (from Local
      Police): within a quarter the enactment takes a setback, and the network's Bought Officials fall by 5. While its
      officials are unknown the ledger shows no line; once known, the line reads "stalls <law> through officials it has
      bought". No second setback from it within a year.

### The colonial hooks, step 3b: the war of independence (items 1227 to 1230; 2026-12-12)

1230. **The end.** Win the war: the organization is driven underground (line 447). Lose it, or let the talks end
      it: the organization stands down to Moderate with no armed wing and Grievance 0 (line 448).

### The cross-system plan, covert step: the Domestic Investigation (items 1231 to 1235; 2026-12-12)

1235. **AI.** In an observer run, an AI country with an Armed or Underground organization, or an Organized criminal
      network, shows an investigation on it (the country's `te_pa_di_p1` list) within a quarter.

### The cross-system plan, foreign backing PR 1: Fund a Foreign Organization (items 1254 to 1259; 2026-12-12)

1259. **The AI.** In an observer game with both rules on, an AI at war with or rivaling a country that holds an
      aligned organization launches the operation now and then; the target's organization shows the unexplained income.

### The cross-system plan, foreign backing PR 3: the hegemon's open backing and Bar Foreign Funding (items 1266 to 1271; 2026-12-12)

1270. **Rule off and on.** Switch Private Actors off and on: the backlash modifier is gone, and the bar has as many
      years left as before.
1271. **The AI.** In an observer game, the leading cultural power with a surplus begins the programme, and ends it
      once it loses first place.

### The protection pledge and pledge entries for every promise (items 1348 to 1362; 2026-12-13)

Back in a country now pledges the firm a Corporate Concessions treaty within five years; the article protects its
concessions; investment-rights and protection pledges get journal entries like the law pledge
(`docs/superpowers/specs/2026-12-13-pa-pledges-abroad-design.md`; private_actors.md § Pulled Abroad, "The protection
pledge", and § Politics at Home, "The pledge's journal entry").

1351. **The grantor without Corporate Charters.** Propose the article to a country that has not researched Corporate
      Charters (we have it). Say whether the treaty screen offers and ratifies it. If it doesn't, Back must also be
      greyed where the grantor lacks it (spec § 12's fallback): file it.
1357. **Lapsed.** With a pledge in its treaty clock, the state changes hands (a war or a release): the entry ends
      without an outcome, line 137, no cost.
1361. **AI homes.** In a long game, AI governments back protection petitions only with Corporate Charters and where they
      can sign or would press; an AI home with an AI host signs the article from script (line 135 follows a month later).

### The protection pledge's follow-ups (items 1363 to 1366; 2026-12-13)

1365. **The taker annexed.** Move against the taker (phase 3) and annex it in that war: the pledge ends Honored (136
      in our ledger only), not lapsed. A taker annexed by a third country before we move still lapses (137).

### Directed Privatization (items 1367 to 1372; 2026-12-14)

1372. **The cap and the treasury's limit.** A building with 100 or more levels in domestic private hands is not
      offered. With the treasury at its gold reserve limit, the preview shows the investment pool's part, and the pool
      rises by it after Confirm.

### Build Works (items 1373 to 1379; 2026-12-14)

1373. **A works begins.** With a Dominance firm holding Funds above its upkeep and the pool full, wait for its turn: ledger
      line 263 names the building, the state, the cost and the months; its Funds fell by a tenth of the cost and the pool
      by nine tenths (no more than half the pool); its page shows "Works under way" with the months left.
1377. **A stop.** Let the works' state change hands (release it, or lose it in a war): line 265 with the sum back, the
      Funds and the pool up by the unspent share, the headquarters' modifiers gone.

### Entitlement counts size (items 1384 to 1386; 2026-12-16)

The owner, 2026-12-16: a weak firm and one that dominates the economy should not act equally entitled. The Entitled line
now reads Entitlement, Entrenchment times the actor's size (`te_pa_pv_entitle_value`; size `te_pa_pv_size_factor_value`,
a firm's share of the country's building levels over 2%, an organization's support over 10%, held to 0.5-2).

1386. **The AI.** In an AI country after a few decades, no firm or organization shows the Entitled line, and its largest
      firms hold at most one weight-1 privilege each (the AI's cap is 3 divided by size).

### Who resents a grant, named (items 1391 to 1394; 2026-12-17)

The owner, 2026-12-17: the popup's Resented by row should name the groups, not describe them. Where the resenters are
found live (an organization's Demand's opponents in government; the groups hostile to business), the row lists each
group by name through `te_pa_resent_<dem|biz>_<ig|any>_sgui`, read-only scripted GUIs never executed. Not yet seen in
game: an `IsShown` with an interest group added as a saved scope (`InterestGroup.MakeScope`), and a trigger's `$MV$`
given as `te_pa_row.var:te_pa_r_firm`.

1391. **An organization's privilege.** Core Public Funding for an organization whose Demand some governing group
      opposes: Resented by lists each such governing group, one a line, and its hover says the rule. A group out of
      government that opposes it is not listed.
1393. **A firm's privilege.** Council Seat: the row lists the Trade Unions and any group led by a socialist leader.

## Privatizing more than 50 levels a building (2026-12-17)

1395. **Over 50 at once.** Pick a building where our government owns more than 50 levels and choose Grant: the amount
      opens at all of them, Shift-click moves it by 10, Alt-click by 100, Ctrl-click to 1 and back to the most.
      Confirm: the building keeps its level, the firm holds the levels the preview named, and the ledger line agrees.

## The organization and its movement (items 1401 to 1405; 2026-12-17)

1401. **Mobilization lifts a quiet movement.** A Moderate organization with an open body near 50 whose movement sits under
      10% activism: after its next quarter its movement panel's activism breakdown lists Organized Mobilization, and over
      the following months activism climbs to about 15% and settles there, not far past it (the term overshoots for a
      quarter or two, then shrinks). The organization's page shows the activism with "from its organizing".
1403. **Armed pushes toward 80%.** An Armed organization at high militancy: its movement's activism settles near 0.4 +
      0.4 × militancy / 100 and no restraint shows; at militancy 100 it does not reach a civil war by itself.

## The GUI pass: the setting in force, and the screenshots' finds (2026-12-18)

Seen in game on 2026-12-18 (the 1998 Ottoman save): items 1 to 7, and the Privatize popup's rows. The mark was
first a child of its disabled button and came out gray and striped, so it is now a stand-in button that shows in
the real one's place (`te_pa_current_mark`). Still to see: item 8, the works line in a firm's Recent (it needs a
firm to start new works: "begins works on a level of Nuclear Plant", a real cost and months), and the same
pressed look on the charts' 1 / 5 / 20 year buttons and the Grand Monuments Full / Short / Collapsed buttons
(the view in use pressed, none gray).

8. **The popup.** National Champion on a firm whose resting Favor is at its cap: no "Resting Favor 44 → 44" row.
10. **The works line.** A firm that begins works after this build: its Recent line names the building, the money and
    the months, not "a building type ... £0.00K over 0 months". Lines written before stay as they were.
11. **Zero halves.** "Policies: +0.20 Grievance a year" where no Favor is earned; "Campaign Money: £1.87B in all"
    while it backs no side of a law being enacted.
12. **Privatize.** The popup's rows end short of the scrollbar and "£1.25M a level" is whole.

## The cartel's share counts levels at home (issue #2289; item 1407; 2026-12-18)

A cartel's share of its sector, and its part of the country's cut on each building type, count the levels the firm
owns in its home country: the headquarters' worldwide count of each type times the part of its country's investors'
levels of the type that stands at home, which the firm's yearly turn keeps (`private_actors.md` § Several firms in one
sector). One item only, since a share that reads wrong shows in no log and looks plausible on the page.

1407. **A firm with levels abroad.** On a late save with a cartel whose firm owns levels abroad, after the firm's
      yearly turn and its cartel's next quarter, the cartel's share on the firm's page reads below 1.00 where the firm
      owns fewer levels at home than the country has (the 1900 soak save's Cuban plantation firm: about 0.59, 1.00
      before), and the throughput cut on its types falls to match.

## A firm's own lists (issue #2383; 2026-12-18)

A firm's quarter and page now read lists the firm keeps, where they read the world's or its country's. One check,
the one that would fail with nothing on screen or in the log (a card with no rows is plain to see, and is not listed):

1. **A concession its firm's list missed would stop being stepped.** On a save a year or more into this build, open
   the Abroad section's list of concessions abroad and take three, one of them opened since the build: each one's
   `te_pa_c<N>_q` on its state (the month its firm last wrote it) is within the last three months. One that is older
   while its firm still stands is missing from its firm's `te_pa_cn_states`.

## The Offshore Subsidiary (late-era holdings; 2026-12-19)

The design's two play-test items for the late-era holdings: what a secret holding must not show, and a fade that only
a late save reaches.

1408. **A secret subsidiary shows nowhere.** On a late save with Globalization researched, console-set a firm's
      `te_pa_off` to 30 and `te_pa_off_known` to 0, then run a quarter. Its page shows no Offshore Subsidiary card, the
      tab's late-holdings chip is absent unless it holds another late holding (and its hover has no subsidiary line),
      the ledger shows no line about it, and the Firms' Account shows no tax-lost line. Set `te_pa_off_known` to 1 (or
      wait for an exposure) and sync: the card, the chip line and the ledger's founding line appear.

