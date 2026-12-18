# Private Actors: play-test

Every company becomes a firm, behind the default-off rule `te_private_actors_rule`: a record on the company, a yearly
turn in a month of its own, eight goals scored from its markets, the laws and its workers, three currencies, a ledger
and two threshold notices. Spec: `docs/superpowers/specs/2026-11-28-actors-firms-design.md` (#2140); plan:
`docs/superpowers/plans/2026-11-28-private-actors.md`. How it is built: `docs/systems/mod_systems/private_actors.md`.
Nothing in it has been seen in a game. This list starts with the chassis (the plan's Tasks 1 and 2); each later task
adds its lines.

The chassis has no verbs: a firm only assesses, scores and chooses, so what can be judged in phase 1 is whether
its goal and reason are believable. Task 3 adds the Private Actors tab of the Timeline Extended window (items 11 to
18), the posture buttons and the ledger's display. Task 4a adds the first verbs, the trust and the foundation (items 19
to 30, and the `cartel_rents` self-check). Task 4b adds declared moves, the trust's two petitions, the state's actions
and the top-bar alerts (items 31 to 44, and the `charter_monopoly` self-check). Task 5a adds politics at home: sides on
the law being enacted, stall and speed, campaign money and patronage, the press and the Politics section (items 45 to
58, and the `law_progress` and `momentum_from_pulse` self-checks). Task 5b adds tariffs read per good, the petition for
a law or a tariff with its sides, and the government's pledge (items 59 to 72, and the `ai_keeps_enactment`, retired
2026-11-29, and `tariff_from_script` self-checks). Task 7 adds technology: research, the laboratory and espionage (items 73 to
82, and the `firm_research` self-check). Task 6 adds the workforce: welfare and strikebreaking, the company town, the
state's labor actions, the petition for a labor law and the tie to vanilla's Strike entry (items 83 to 100, and the
`state_throughput_reach` and `strike_read` self-checks). Task 8 adds relief: retrenchment, the petition for relief, the
relief line, Rescue, Stand aside and Let it fail, and the Boldness swing (items 101 to 116, and the `relief_line_cost`
self-check; the lift at the seat rests on Task 6's `state_throughput_reach`). Task 9 adds concessions abroad: the
concession, rivalry, Trouble, bribes and hired force, the host's Expel, the Abroad section and the Map Room's
Concessions map (items 117 to 134, and the `state_holds_company` and `involvement_added` self-checks). The fixes
after review A (the chassis, the trust, the frame and the state's actions) add items 150 to 160.
The second pass's rules track adds Market Power and the real headquarters
(the `power_parts` self-check, and `firm_hq` rewritten), strength bought, kept and capped (items 161 to 166, and the
`strength_bought` self-check), Funds as the firm's own money (items 167 to 172, and the `funds_retained` self-check),
the scales and the row's figures (items 173 to 175) and two fixes from the smoke run (items 176 and 177, and
`firm_research` rewritten). Its window track adds the petition box and the one-line row (items 178 to 182, and the
`petition_answered_early` self-check), the Private Actors window (items 183 to 192) and the state card (items 193 to
200, and the `state_card_list` self-check); the polish after the first look in game adds items 201 to 205, and the
goals as concepts items 206 to 208. The owner's additions of 2026-11-29 add the four sources of Standing (items 209 to
212, and the `wage_share` self-check), a pledge kept while the rule is off (item 213) and the firm's page's
Standing breakdown (item 214), the roster's two views (item 215), the goal's chance, the refusals' cost and Reach's
readings (items 216 to 220), Grievance's fade (item 221), trade policies as laws a firm asks for and the draw among
equally favored laws (items 222 and 223), the cartel suit's odds and the pressure on the court (items 224 to 231), the system's terms as
concepts (item 232), and what the two reviews of the branch changed (items 233 to 240). The concessions track adds the
legal bases, subsidies and the host's Concession Subsidies, frontier trade, the draw of investment, the petition for
investment rights and Corporate Concessions (items 250 to 264, and the `rights_treaty`, `cn_privilege_cost`,
`concession_draw` and `cc_names_firm` self-checks); the review's fixes to it add items 265 to 271, and its two
terms as concepts item 272. The firms in the law tooltip add items 273 to 276, and the `law_tooltip` self-check.
The owner's notes of 2026-11-30 add a petition abroad that says where (item 277) and the Move Abroad alert kept to
the parties (item 278). The third pass's Favor track adds Favor, its earns and the four requests (items 310 to 329, and
the `favor_cartel_eased` self-check). pa4 adds two more requests, Invest Here and Keep the Peace, and the company town's
employment term (items 365 to 379, and the `favor_invest_pull` and `favor_invest_could` self-checks).

The third pass's rights track (2026-11-30) adds investment rights granted by an overlord, asks within reach and what
would meet a petition (items 287 to 294, and the `rights_overlord_basis` self-check). The third pass's laws track adds
the campaign for a law, its movement money and the rule once private ownership has ended (items 295 to 309, and the
`law_camp_chance`, `law_camp_chance_enacting` and `law_camp_mv_modifier` self-checks). Three fixes (issues #2168,
#2171 and #2188) add items 380 to 385 and the `fix_inv_add` and `fix_inv_take` self-checks.
pa5's numbers track (2026-12-01) adds items 386 to 389: Favor's earn table raised, movement money weaker against a
movement than for it, and the movements probe off.

pa5 adds which law a firm asks for, weighed by its chance and skipping a law with no backing (items 398 to 405, and
the `law_pick_chance` self-check). A law that forbids monopolies ending or grandfathering the charters (issue #2202)
adds items 406 to 415 and the `charter_grandfathered` self-check. pa5's draw among laws close in score adds items
416 to 419 and the `law_pick_factor` self-check.

The later sections each name their own self-checks, if any. The QoL pass adds items 279 to 286, the top-bar alert
clicks items 330 to 341, and the pressure on a rival's holding and who is a rival items 350 to 364 and 390 to 394.
pa5's ministries on a case and the laws that weigh on Connections and favors add items 420 to 431, and pa6's movement
actors items 432 to 453. The organizations add items 454 to 467 (A1), 474 to 481 and 506 to 520 (A2), 537 to 548
(B1), 550 to 567 (C) and 568 to 583 (B2), three fixes to them items 533 to 536, and what the sessions of 2026-12-02
saw items 468 to 473. pa7 adds items 459, 482 to 505 and 521 to 532: a movement's widgets, the firm's page, patronage,
what the firms take from the investment pool and the cartel's cut. A Move Abroad's alert is item 549. The play-test
notes of 2026-12-03 and 2026-12-04 add items 584 to 674, among them the law tooltip's Firms block in vanilla's style
and the Enact button's summary (items 669 to 674), whose wording items 273 to 276 now quote.

## Self-checks

Each logs once a game in `debug.log` (`TE_SELF_CHECK OK|BROKEN <name>`, with its counts), with the rule on. The four
turn-time checks wait for 20 firms, so the first lines come within a few months of switching the rule on.

| Line | When | OK means | BROKEN means | Fallback |
| `firm_size` (P4 of the play-test notes of 2026-12-04) | twelve months after the first firm's turn that reads its size (`te_pa_debug_size`, from `te_pa_size_read`), counting the turns of firms of 20 levels or more whose headquarters was found | a game whose first reading comes in its first years (`early=1`, the world factor under 1.3): the top share per mille lies from 2 to 5, the East India Company's band (2.1 to 3.8 in the July 1836 fixture), and `top_cap` should read 3 or 4 (2 before the cap was doubled on 2026-12-05; the verdict reads only the share, so the check was not re-armed). A later game: some firm read a profit above 0 (`above_zero`) and none read a quarter of the world's GDP or more (`top_share_per_mille` below 250): a headquarters' `weekly_profit` and its regional headquarters' add up to a profit of the right size. `main` 0 says the engine does not list the headquarters among its regional ones | `BROKEN firm_size scale`: an early game's top share outside 2 to 5 per mille, the profit read at about twice the panel's figure (above 5) or half or less (below 2); `above_zero=0`: `weekly_profit` at a headquarters reads nothing; a top share of 250 or more: a double count | size a firm by its owned levels' share of the world's levels instead, or hold the cap at 2 (`te_pa_cn_max_firm`) |
|---|---|---|---|---|
| `pa_rows_sort` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, January 30, 1836: `country=GBR`; OK in all 9 runs that read it, 5 fixtures since 2026-12-11) (the final polish of 2026-12-13) | the first monthly pulse after the change with two firms or more of different Market Power or Funds | the firms' roster is stored highest first after the sort (`te_pa_ov_rows_sort`, picking position 0 one at a time) | a row reads above the one before it: the stored order is not the order the list was filled in | sort on negated keys and walk them the same way; check the Demographics States table, which relies on the same fill |
| `pa_privatize_transfer` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z, February 15, 1836: `level=5->5 firm_had=2 moved=1 gov=2 want_gov=2`; OK in all 3 runs that read it, 3 fixtures since 2026-12-11) (Directed Privatization, 2026-12-14) | the first transfer from a firm's Privatize to This Firm list | the building's level is the one before (`level=L->L`) and the government's levels read `want_gov` after (`gov` = `want_gov`): the two-call read of the firm's and the government's counts held, and the in-place write moved `moved` levels | the level moved, or the government kept another count: the two-call read or the in-place write went wrong | list only buildings the government owns whole, and write the firm's block as k (the case read in game in PR #2634) |
| `pa_works_place` (Build Works, 2026-12-14) | the first works that ends | the level rose by exactly one (`level=L->L+1`): the company block built a new site at 1, or the two-call read wrote the firm's count back as C + 1 | the level did not rise by one: the block or the read went wrong | place on new sites only, the case read in PR #2477 |
| `pa_works_hq_input` (Build Works, 2026-12-14) | armed at the first monthly refresh of a works under Free Market Construction, read at that firm's next | the construction good's buy orders in the headquarters' market rose by half the headquarters' input or more (`buy_before`, `buy_after`, `want`) | they did not: the building modifier missed its market, or other buyers fell (read the numbers before judging) | a timed country modifier of construction demand on the home, as the brief names |
| `firm_share` | after 20 firms' turns whose sector has two levels or more at home | some read a share above 0 and below 1 (`between`): the `company_owned_levels` ladder and the sector's levels both read | `zero` = all: the ladder matched nothing; `full` = all: `te_pa_g_sector_levels` reads too low | zero: a ladder of `company_employed_levels`; full: sum `b:<type>.level` over the owner's states for the sector |
| `firm_executive` (probe 7) | after the first 20 firms' turns | every firm had an executive (`executive` = `firms`), each held exactly one character ideology, and some held a personality trait | `executive` below `firms`: some company has none; `with_trait` 0: `has_trait` doesn't reach through `company.executive`; `one_ideology` below `executive`: `has_ideology` doesn't | none needed for a missing executive (its temperament is neutral, built); no traits: drop `TRAIT_TEMPERAMENT` and read the ideology alone; no ideology: drop `IDEOLOGY_TEMPERAMENT` |
| `firm_hq` (second pass § 6.4) | after 20 turns of firms whose type is known and whose sector has levels at home | some firm's own headquarters was found (`found` above 0): `is_building_type = building_<type key>` finds the company's headquarters building in the state the last turn found it in or in its home country (read in game on 1.15.2 for Kouppas), recorded as `te_pa_hq_state`. `hq_is_seat` counts the firms whose headquarters stands in their seat (the home state with most levels of their types, which stays the seat either way), `capital` those seated at the capital for want of one | `found=0`: `te_pa_gen_hq_find` found no headquarters (read `error.log` for "Invalid building type") | what the readings fall back on already: owned levels from the levels ladder, no headquarters' state shown; the seat does not depend on it |
| `power_parts` (second pass §§ 6.2, 7; re-armed 2026-12-04 for P1 of the 2026-12-03 play-test notes, Hold by type, its counter `te_pa_sc_pw2_n` so a save part-way through the first sample starts afresh) | after the turns of 20 firms whose headquarters was found and whose main output is not a local good | some headquarters owns levels of its types (`own_read` above 0, `num_building_assets_of_type`), no firm's levels that Hold counts pass its market's (`held_over=0`: each type's count in the market held to the market's and shared out), the country's sum of its firms' counts read back from a firm (`sum_low=0`: `owner.var:` reads; the reading starts at −1), every type shared out fell (`share_flat=0`: the share-out's arithmetic), and some relative export advantage read (`adv_read` above 0); `over_market` (the types whose count in the market passed the market's levels of them, held to them) and `shared` (the types shared out with the country's other firms) are for the record; the first firm's own, held and market levels, Reach's three parts and its raw advantage follow, to judge the advantage's span, now −0.10 to +0.30 (`te_pa_reach_adv_lo`, `_hi`), by | `own_read=0`: the asset count reads nothing; `held_over` above 0: a count held to the market came out above it; `sum_low` above 0: a firm did not read its country's sum; `share_flat` above 0: a count shared out did not fall; `adv_read=0`: the state goods read nothing | own levels: the levels ladder; held over or share flat: hold the ratio to 1 (`te_pa_hold_own_ratio`'s max), no share-out; sum low: stage the sum where the firm reads it through `scope:te_pa_home`; the advantage: drop the trade advantage from Reach (spec § 7 fact 1) |
| `hold_in_market` (issue #2289, 2026-12-04: the count in the market) | after the turns of 20 firms whose headquarters was found, that own levels of their types and whose market holds some | no firm's count in the market passes its worldwide count (`in_over=0`), no type's levels owned by the firm's country's investors (`"levels_owned_by_country"` in each state's building of the type, `b:<type>`) read fewer than its headquarters owns (`inv_short=0`), and some firm's count in the market read above 0 (`in_read` above 0); `outside` (firms whose count in the market fell half a level or more under the worldwide: levels outside the market seen) is for the record, with the first firm's owned, in-market and investors' levels | `in_over` above 0: the split's arithmetic failed; `inv_short` above 0: `levels_owned_by_country` does not count a headquarters' levels as its country's, or `b:` missed the building; `in_read=0`: the investors' read gave nothing | the worldwide count held to the market's levels, the first build of P1 (leave `te_pa_hw` at 0 in `te_pa_gen_hold_read`) |
| `strength_bought` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T205322Z, March 7, 1836: `quarters=20 bought=2 unpaid=13 over=0 world_factor=1.00 first: budget=6 reserve=265 funds=5 price=82`; OK in all 5 runs that read it, 2 fixtures since 2026-12-11) (second pass § 6.3) | after the first 20 quarters of firms that hold a holding paid in Funds | some firm bought a point or part of one that quarter (`bought` above 0: `while = { count = te_pa_buy_points_quarter }` ran and it held Funds above the reserve; a point dearer than what is left of half the quarter's income is bought in part) and not every one went unpaid; `over` counts the firms with a holding above its ceiling (a save's from the first version), worn down 5 a year; the world factor and the first firm's budget, reserve, Funds and next price follow, to judge the calibration of `te_pa_strength_values.txt`'s header by | `bought=0`: no firm held Funds above its reserve of a year's upkeep, or the count read 0; `unpaid` equal to `quarters`: the upkeep outruns income | lower `te_pa_strength_base_upkeep` (or write the three steps as literals); lower `te_pa_strength_base_upkeep`; rescale both by the run's world factor at 1882 over `te_pa_strength_calib_factor_1882` |
| `funds_retained` **OK 2026-11-29** (two harness runs on a copy of an 1882 save: a firm kept back £5,742 and the pool fell by £5,742) (second pass § 6.1, spec § 7 fact 6) | at the first quarter in which some firm keeps back £1 or more | the home investment pool, read just before and just after the debit in the same effect, fell by the sum kept back, within £1 (`fell` against `sum`; `before` and `after` follow) | `fell=0`: `add_investment_pool` did not land, or the pool's figure does not move inside the effect that changes it (compare the budget panel's pool a quarter apart before reading it as broken); another `fell`: the hit's cap at the pool or the staged sum is wrong | the debit moves to the firm's turn, once a year, from a yearly tally of what it kept back |
| `firm_revolution` (probe 8) | armed when revolutionaries win with the rule on and firms on either side (a `START` line); read at the winner's next monthly pulse | the winner holds companies and every one kept its record (`with_record` = `companies`; `kept_turns` counts those that had taken a turn before) | `with_record` below `companies`: records were lost; `companies=0`: the loser's companies did not pass to the winner | lost records: the pulse makes new ones for those companies (built); no companies: nothing to keep, firms start over as the winner founds companies |
| `firm_price_read` (Task 1) | after 20 firms' turns whose output is a traded good | some output reads a price off base (`off_base` above 0) | every output reads exactly its base price: `te_pa_gen_firm_price_<good>` fails through the owner | read the country-scope `te_pa_gen_price_<good>` in the owner's scope |
| `law_available` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 2, 1836: `open=6 untech=0 country=LUC`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) (Task 1) | the first monthly pulse with the rule on, in the first country with a covered law it could move to | `untech=0`: `law_is_available` reads a law's unlocking technology | `untech` above 0: it doesn't | the open-law triggers already carry the technology and `can_enact` lines; drop the `any_law` line and mirror the disallowing laws too |
| `ledger_size` | the first "holds 40% of its sector" line (verb 11) | the entry's size equals the share it was saved from | the size didn't arrive: a saved scope value reads as nothing in `set_variable` | stage the size in a country variable for `te_pa_ledger_add`, as `un_ledger_log_add` stages its amount |
| `cartel_rents` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, October 22, 1836: `type=348 want=-0.012 country=0.000>-0.012 seat_has=1 seat=0.000>-0.012 country=PRU`) (probe 2) | #2288, a building type's cut: armed in the country's refresh when a building type's cut is first applied there (a cut of 1% or more), read at the country's monthly pulse a month or more on | `country` falls by `want` (minus the cut in points x 0.01, from the variables the quarter summed, to 0.002): the type's modifier's multiplier, `var:te_pa_cc_<type>`, resolved against the country; and where `seat_has=1`, a building of the type in one of its states falls by it too: a country's `building_<type>_throughput_add` reaches the type's buildings | `country` off: the multiplier didn't resolve (the wrong ROOT) or the type isn't registered, or another line of the type's throughput moved the sum (a law, a technology: read the numbers); `seat` off with `country` right: the country line doesn't reach the buildings | a restricted production method switched in on the type's buildings (`activate_production_method`, in place of the throughput line; switched back when the cut ends) |
| `owners_read` **OK 2026-12-14** (the QA harness, fixture 964c815503e2_sda90a2cd, run 20261215T015245Z, January 5, 1836: `pops=1300 capitalists=800 aristocrats=0 occupancy=1.00 country=BEL`; OK in all 6 runs that read it, 3 fixtures since 2026-12-11) (pa7) | at the first firm's turn whose headquarters is at level 1 or more and half staffed or more | `pops` above 0: a pop's `workplace` compares equal to its headquarters' building, so the owners' kinds are read there (`capitalists` and `aristocrats` give the sizes found) | `pops` 0 at a staffed headquarters: `workplace` does not compare equal, and every firm's owners' group falls to its executive's (the split stays three ways in name, two in fact) | read `pop_employment_building = <its headquarters' building type>` in its state, generated per company type |
| `cartel_co_bonus` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 2, 1836: `read=0.072 low=-0.001 high=0.100 country=LUC`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) (pa7) | at the monthly pulse, in the first country whose answer is known in advance: outside the top ten of the ranking (prestige_ranking's part under 0.1 there), with neither power bloc principle group that carries the bonus (Internal Trade, Companies), neither technology (Mass Media, Biological Immortality), no entrepreneur ruler, none of the three other laws or the National Champion amendment and none of the six event modifiers that carry it; armed until one qualifies (in 1900, 231 of the 241 countries past tenth) | `low <= read < high`: `modifier:country_company_throughput_bonus_add` is `base_values`' 0.1, the antitrust law's term (−0.1 under Guilds and Chartered Monopolies, +0.1 under Antitrust Enforcement or Regulated Utilities, else 0, Freedom of Contract among them since the pa7 follow-up) and prestige_ranking's part, so the cut and the rents' ratio are sized by the bonus the companies give (`low` is 0.1 plus the law's term less 0.001, `high` 0.1 plus the law's term plus 0.1) | `read` under `low`: the read leaves a line out (the base, the rank or the law), and every cut and ratio comes out too small; over `high`: a line no test ruled out (the Devout's Work Ethic, the Infosys company or its campus method) or a law changed within the day: read the country's modifiers before trusting the cut | under: add `base_values`' 0.1 to `te_pa_co_bonus_value` by hand |
| `cartel_sector` (pa7 follow-up) | at a cartel's quarter, the first five cartels whose types have levels in the country and whose company owns any (`te_pa_owned_levels_ladder` at least 1) | the quarter found the headquarters of some (`hq` above 0) and its asset count of the firm's types, each held to the country's levels of it, read some levels (`read` above 0); `over` counts those past the company's levels at home (its ladder's rung x 1.25), for the record only, since levels abroad pass it by right (#2289); the first firm's held, home and ladder figures and its share follow. **Read OK on 2026-12-02** (the owner's campaign, 1.15.3, launch 16:56, `main` at about `380a1d4f9`): `cartels=5 hq=5 read=5 over=0 first: held=18 home=18 ladder=19 share=1.00`, November 13, 2001 | `hq=0`: the quarter does not find the headquarters the turn does; `read=0`: `num_building_assets_of_type` reads nothing at the quarter | the firm's share of all the country's levels (`te_pa_levels / building_levels`) for the share, spread over its types by their levels |
| `charter_monopoly` | armed at the first monopoly charter granted (on a petition or from Grant a Charter), read at the owner's next monthly pulse | `held=1 any=1`: `add_company_monopoly = bt:<its main building type>` gave the company the engine's monopoly on that type, and both `company_has_building_type_monopoly` and `company_has_monopoly` read it | both 0: the effect gave nothing (or the reads fail); `held=0 any=1`: a monopoly, but not on that type, or the type read fails | the block form, `add_company_monopoly = { building_type = bt:<type> }`, in `gen_private_actors.py`'s `render_charter`; failing that, the charter rests on its lawful, permanent cartel alone (built) |
| `charter_grandfathered` (issue #2202) | inline in `te_pa_ch_monthly`'s walk of the grandfathered charters: armed on the first one whose month after the choice has come and whose window is clean (`te_pa_ch_sc_clean`: its main building type known, its country's laws that forbid monopolies those it grandfathered under, `te_pa_ch_laws`, and no other grandfathered firm there on the same main building type), its monopoly held or just granted again; read at each of that firm's monthly walks after, before the month's grant, a miss counted where the monopoly is gone; the verdict after 13 readings (`te_pa_ch_sc_months`). Disarmed, the readings void, where the window is spoilt (a law that forbids monopolies joins or replaces the other there, or another grandfathered firm there comes onto its building type) or the charter stops being grandfathered (its sunset dropped, its ten years out, the firm gone); a firm grandfathered later, or in another country, arms it again | `readings=13 missed=0`: a monopoly granted under such a law, after the engine's one strip at the law, was held at every monthly reading for 13 months with nothing else touching it: the engine does not strip it again in a year, a yearly strip included | `missed` above 0: the engine took it again at that many readings (the monthly grant puts it back, so the charter holds its monopoly for part of each month at best) | the grandfathered charter rests on its lawful, permanent cartel alone: drop the grant from `te_pa_ch_keep_all` and `te_pa_ch_monthly` |
| `petition_answered_early` (spec § 7 fact 5) | armed at the first petition answered from the tab's petition box (`te_pa_move_answer_now`, before its clear), with the month it was answered and the month it would have ended; read at that country's first monthly pulse after the old deadline | `ended=0 gap=1 open=0`: no end event fired after the answer, the gap began at the answer's month (`te_pa_move_last`), and no move is under way: an answer run from a scripted GUI leaves the frame sound | `ended=1`: an end came after the answer, so the scripted GUI's clear did not hold and the event at the old deadline fired too; `gap=0`: the gap did not begin at the answer; `open=1`: the move is under way again. A clear since that was not an end (the rule switched off and on) moves the gap's start and disarms the check, which then waits for the next early answer | the buttons set the answer and the event at the end applies it: they set a country variable for the shape, `te_pa_move_end` reads it in place of the event, and the box says the answer is given and lands at the end |
| `law_progress` (probe 10) | armed at the first firm's speed (`te_pa_do_speed`), just before its `add_law_progress`; read at the country's next monthly pulse | `same=1` with the phase the same or later, or `passed=1`: progress added from a pulse leaves the enactment sound; `with_setback=1` says a firm set the same law back within the year too (probe 10's second question). The checkpoint's bar itself has no script read: item 47 watches it | `same=1` with an earlier phase: the progress set the enactment back; `same=0 passed=0`: the enactment ended unpassed (broken, or a failure the engine rolled: read the law panel's history) | a timed `country_law_enactment_success_add` modifier in place of `add_law_progress`, as vanilla's strike events use |
| `momentum_from_pulse` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, August 19, 1837: `want=0.135 momentum=0.560>0.696 month=0.829 in_government=0 country=FRA`) (probe 9) | armed at the first campaign money that buys momentum (`te_pa_campaign_spend`, in a campaign); the party's momentum read just before, at once after, and at the country's next monthly pulse | `momentum` rose by half the amount or more at once: `add_momentum` from a pulse moves the party's momentum; `in_government` says whether it was a governing party (probe 9's "for any party") | no rise at once: if `month` rose by the amount, the effect waits for a tick and works (move the OK to the month's read); if not, it does nothing from a pulse | patronage everywhere: `te_pa_cm_momentum_form` = `always = no` |
| `wage_share` (Standing's wage term, the owner's, 2026-11-29). **BROKEN 2026-11-29** in the owner's game (October 1927) on a one-level building (`share=-0.199`: value added 24,721 a year under a profit of 29,658); the same game's 1936 save holds a share strictly between 0 and 1 for 181 of 183 firms, median 0.44, quartiles 0.30 and 0.61 (`pa_save_scan.py`), so the reading works and the fallback was not taken. The check now takes a sturdier building and runs once more in a game the first form judged (`te_pa_sc_wage2_done`). **OK 2026-11-29** on that form (a harness run on a copy of the 1936 save: a 22-level building, 99% staffed, value added 6.82M a year over a profit of 2.11M, `share=0.690`) | at a firm's turn, the first building of its types at its seat of five levels or more that the triggers say is four fifths staffed or more, profitable and earning (`level >= 5`, `occupancy >= 0.8`, `weekly_profit > 0`, `earnings > 0`) and not subsidized (`te_pa_wage_building`, the generated `te_pa_gen_wage_walk`) | the share (1 less `profit` over `value_added`, a year each, before the clamp) is strictly between 0 and 1: the engine's `earnings` (annual earnings per employee) is before wages, and `occupancy`, `earnings` and `weekly_profit` read as values in a building's scope the way `level` does. The line logs `level`, `occupancy`, `earnings`, `weekly_profit`, `jobs` (the type's base methods' jobs a level), `value_added` (earnings × level × occupancy × jobs), `profit` (weekly profit × 52) and `share`; judge by hand whether the share is plausible (the 1936 save's firms ran from a fifth to four fifths) | `occupancy=0.00`, `earnings=0.00` or `weekly_profit=0.00` (each read above 0 by its trigger): that read does not work as a value; `share` at or below 0: `earnings` is after wages (the profit is all the value added or more), or `jobs` is far below the building's staff (a building on a later method than the base one: compare its panel's employees with level × occupancy × jobs); `share=1.000`: the profit read 0; `share=-1.000`: the value added read 0 | the wage term reads 0 (`te_pa_sn_wage_value` returns 0, or `te_pa_wage_read` stops writing `te_pa_wage_share`) and the other three stand |
| `ai_keeps_enactment` (probe 13), retired 2026-11-29 | was armed when an AI government that took up a firm's petition for a law started enacting it from script; read three months later | `same=1` (still enacting it) or `passed=1`: an AI country keeps an enactment script started | **Found** in the overnight run of 2026-11-28: `TE_SELF_CHECK BROKEN ai_keeps_enactment now=1 same=0 passed=0 country=USA`. The enactment began at once and three months later the law was neither being enacted nor in force; checkpoints come about 100 days apart, so the AI cancelled it | **Applied** on the owner's word (2026-11-29), and the check retired, since nothing arms it: script starts no enactment for an AI government (`te_pa_pledge_start` and the generated `te_pa_gen_law_start` removed). The pledge is otherwise unchanged: the free speed and the kept line come if and when the AI enacts the law of its own accord, and the pledge breaks at the same deadline when it does not (item 69) |
| `tariff_from_script` **OK 2026-11-29** (the owner's game, April 1936: asked 3 from 0, held a month) (probe 14) | armed at the first pledged tariff (`te_pa_pt_take_tariff`), just after `set_import_tariff_level`; read at the country's next monthly pulse, before any pledge's re-assert | `month` at `want`, or beyond it the way the firm asked (`ask` 2 a higher tariff, 3 a lower one), which the pledge counts as kept: the tariff set from script took and held a month (`now` says whether it read at once; `ai` whose government it was). Until 2026-11-29 the check asked for `want` itself, so a government that moved further the firm's way read BROKEN | `now` off `want`: the set was refused (the 3-month cooldown, the trade policy or a treaty: read the market panel); `now` on and `month` short of it: the government or the trade policy moved it back. 2026-11-29 run (rules build 40b6b24fb, before `ask` was printed): `want=0 now=0 month=1 ai=1 country=RUS`, 1869 | the pledge is the player's to keep by hand (the event's tooltip says "set it to …" in place of setting it), and the monthly check reads the level and counts a lapse as a refusal (built) |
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
| `cc_names_firm` (plan facts 3 and 4, spec § 7 fact 3; the Concessions track, Task C6) | the first monthly pulse (`te_pa_rights_monthly`, its end) of a country that is the target of an in-force Corporate Concessions article, found by the article's type and that party alone; it waits, with no line, while the named company is not a firm of that country with a record, or while no third country has a company to compare | `input=1 named=1 other=0`: the article's `input_company` resolves to a firm of the target, and the basis trigger itself (`te_pa_cn_b_cc`, the article's source as the host) holds for that firm and not for another country's company, so basis 4 licenses the named firm alone; and a firm was named at all, so the treaty window (or the AI) offered the target's companies (fact 3). Item 262 looks at the window itself | `input=0`: the company input read as nothing, or the company it named is gone (the diplomacy panel shows which); `named=0`: `input_company ?= <a company>` failed for the named firm; `other=1`: it held for a company the article does not name | the plan's: a scripted button on the host's Abroad section granting a named foreign firm the right, held in script and read as basis 4 |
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

1. **Records and turns.** Start a game with Private Actors Enabled and play six months. With the console, read
   `te_pa_init` and `te_pa_turn_in` on a few companies of several countries: every company has a record, and the
   months to its turn run from 1 to 12, not all the same. After a year every firm has `te_pa_turns` 1.
2. **The owner's phase-1 judgment: are the goals and reasons believable?** For real countries in 1836, 1900 and 1950
   (Britain, France, Prussia or Germany, the United States, Japan, Russia), read each firm's goal and reason after its
   first turn (`te_pa_goal`, `te_pa_reason`, `te_pa_reason_val`, and the eight `te_pa_p_<g>` and `te_pa_s_<g>`; the
   Private Actors tab once Task 3 builds it, its ledger at once). Say which look wrong: a textile firm seeking Cheaper
   Inputs while its cotton sits at base, a firm under Command Economy seeking Dominance, a failing firm not seeking
   Survival, every firm of a country holding one goal, or a goal that never appears. The weights' and pressures'
   numbers are first guesses in `te_pa_goals_values.txt`.
3. **Goals change.** Over ten years a firm's goal should change now and then (a price swing, a law being enacted, a
   slump), and not every year (the +15 for the goal held). A firm whose goal changes at every turn, or none in ten
   years across a whole country, means the scale is off.
4. **Survival.** A firm under prosperity 25 and falling shows Condition Failing and its Survival pressure above 80
   (`te_pa_p_survival`); one that is prosperous shows Survival 0.
5. **Currencies.** After a year, Funds are a small fraction of the investment pool's yearly income summed over the
   country's firms (a tenth of their share of it), none under Command Economy; Connections sit between 20 and 30 for
   a new firm, higher with the executive's group in government; Standing drifts to 50. Nothing leaves the pool.
6. **Notices.** A player's firm that starts failing, or reaches 40% of its sector, posts one notice naming it, and
   not again until it recovers and crosses back. None at the game's start.
7. **The ledger.** `te_pa_ledger` on the player's country holds at most 20 entries, the oldest evicted; after a year
   it holds the firms' first goals with their reasons.
8. **AI posture.** In an AI country, a firm whose executive's interest group is in government reads `te_pa_posture`
   1, one whose group is marginalized -1.
9. **The seat.** `te_pa_seat` is a state with the firm's buildings, kept for years; a firm with no buildings at home
   sits at the capital.
10. **Performance.** With the rule on, a late game's monthly tick should not slow noticeably (a few hundred firms, one
    turn each a year spread over the months).
11. **The tab and the rule.** With the rule on, the Private Actors tab is the sixth on the window's second strip, after
    Global Warming, and opens; the strip's six names wrap to two lines at most and none ends in "...". With the rule off
    (a new game on the default, or the rule switched off mid-game, after the month's pulse) the tab leaves the strip and
    the other five keep their places. Full screen, the overview, the roster and the ledger take a column each.
12. **The rows show every firm.** The roster lists one row a firm, as many as the country's companies (the Grand
    Monument naming placeholder aside); the overview's Firms box counts the same. Each row's icon is its company's, its
    hover vanilla's company tooltip, a click opens the company; the name wraps at most to two lines. **Not seen in
    game: the GUI's company reads through `ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany`** (the icon, the
    name, `FancyTooltip_Company` inside a datamodel row, gotcha #24) **and the ledger's
    `Var('te_pa_l_actor').GetCompany.IsValid`.** If the icon or name is blank, or `debug.log` logs "Failed to fetch"
    or a context error for a row each frame, the fallback is a loc name read through the row
    (`[ScriptContainer.MakeScope.Var('te_pa_r_firm').GetCompany.GetNameNoFormatting]` in a key, as the Grand
    Monuments' naming reads a company) and a plain hover key in place of the company tooltip.
13. **The row's figures.** Executive and Goal match the console's `te_pa_exec` and `te_pa_goal`; Why reads a sentence
    (a good or a law by name, not "a good"); the three bars move with `te_pa_funds` (against its cap), `te_pa_conn` and
    `te_pa_stand` at the next quarter; a holding chip shows only once its strength is above 0 (none can be yet); the
    condition arrow is up, flat or down as the console's `te_pa_cond`.
14. **The posture buttons change the row.** On your own firm, Favor, Tolerate and Restrain: the one in force is grayed
    with "It is not … already" crossed in its hover, and the hover names what the posture does; a click changes the
    row's Posture at once (the row is copied again), adds a ledger line ("… is now Favored by the state"), and
    `te_pa_posture` on the company reads 1, 0 or -1. A posture set stays: an AI's re-derivation never touches a
    player's firms. If a click does nothing, the row's container did not arrive as `scope:te_pa_row` (the button's
    hover then crosses "It is one of our firms"): pass the firm's company type instead, as a number, and find the row
    by it.
15. **Show Details.** Show Details opens one firm's detail, and only that firm's (a key named for the company); Hide
    Details closes it; another firm's stays as it was. The goals table's held goal is ticked and its score the highest
    (with the +15); Law Being Enacted names the law and a stance while the country enacts a law the table covers, and
    None otherwise; Seat names a state. A renamed company's detail closes (the key is its name): expected.
16. **National Info shows another country's firms.** Open an AI country's National Info: its Private Actors tab (the
    last strip, three tabs) shows its overview, firms and ledger, with no posture buttons; each firm's Posture is the AI's
    (Favored for a firm whose executive's group governs). An observer sees no posture buttons and no "?".
17. **The ledger opens collapsed, newest first.** The Ledger section starts collapsed; opened, its lines run newest
    first, each "<firm> <what it did>" and its hover "Recorded N months ago". After the ledger has passed 20 lines (a
    few years of a large country) the order still holds (`te_pa_ledger_view`). A dissolved firm's lines read "A
    dissolved firm …" and log nothing. Secret moves ("Author unknown: a firm …") come with Task 4.
18. **The overview.** Prospering, Steady and Failing add up to Firms; Condition's arrow points up while more firms
    prosper than fail, down while more fail, and level when as many do each; Market Power names the firm with the
    most Market Power and its figure ("Highest: N", the figure its page's headline gives; "None" until a firm has had
    a turn on the second pass's build), its name shrinking rather than ending in "..." when long; Common Goal names
    the goal most firms hold. They follow the month's pulse, so a turn's change shows on the 1st.
19. **Verbs.** With the rule on for five years in a large 1900 country (Britain, Germany, the United States), the ledger
    shows trust lines (verbs 20 to 29). A firm seeking Dominance below half its sector queues a level of its main
    building type at its seat once a year (`te_pa_expands` counts them; the construction queue shows the private level):
    check the level is queued in the seat and paid by the investment pool, and whose company owns it once built (the
    engine's; unread).
20. **Spending.** A firm's foundation founding and upkeep, and a buyer's payment, take the same sum from the country's
    investment pool as from `te_pa_funds` (read `investment_pool` before and after a quarter with one foundation), and
    never more than the pool holds. Nothing else lowers `te_pa_funds` but the cap.
21. **A cartel forms.** Under Freedom of Contract, a firm at 50% of its sector seeking Dominance or A Protected Market
    forms an open cartel at its turn: a ledger line "<firm> forms a cartel in <good>", a Cartel chip on its row after
    the next quarter, and "<company> Cartel" in the country's modifiers with each of its building types' throughput at
    minus 1% at strength 5. Its strength grows 15 a year (10 under other laws), never past its share × 100. Its output's
    price in the market rises over the following months: say whether it moves enough to notice.
22. **A secret cartel.** Under Antitrust Enforcement, the same firm forms its cartel in secret: the ledger reads
    "Author unknown: a firm forms a cartel in <good>", the firm's row shows no chip and its detail no line, and the
    country's modifiers show "Restricted Supply (author unknown)" with the same throughput lines. Nothing anywhere on the
    tab names the firm until it is exposed.
23. **Regulated Utilities.** A cartel outside infrastructure and power stops at 40 (rising toward 80 with a captured
    regulator); a power or railway firm's cartel is secret.
24. **Exposure.** Over a decade some secret cartels are exposed (more under Protected Speech with police and Home
    Affairs funded, fewer under Outlawed Dissent): the ledger line "<firm> is exposed as the author of a cartel in
    <good>", its earlier secret lines now name it, its Standing falls 15 and its foundation 20, and at the next quarter
    its modifier takes its name. A captured regulator makes exposure rarer in proportion to its strength.
25. **The regulator.** Under a law with one, a cartel firm captures the regulator ("Author unknown: a firm captures the
    regulator"), paying 10 Connections a year; its Connections fall accordingly. Under Contracted Administration or the
    Spoils System it grows half again as fast. With the cartel gone it decays.
26. **Stalling.** While the country enacts Antitrust Enforcement with an open cartel in force, the cartel's firm spends
    20 Connections for one setback ("<firm> stalls Antitrust Enforcement with a setback"), at most once a year; the
    enactment's setbacks rise by one and the law never fails from the stall alone (the guard stops one short).
27. **Buyers.** A firm seeking Cheaper Inputs whose input a secret cartel makes pays to expose it ("<firm> pays to
    expose a cartel in <good>"), and that cartel's exposure comes sooner.
28. **The foundation.** A firm with Standing under 60 (more for a paternal executive) and funds to spare endows a
    foundation at its seat ("<firm> endows a foundation in <state>"); a Favored firm's goes to the home state with the
    lowest literacy. The state shows "<company> Foundation" with education access and lower mortality growing with its
    strength (+10% and −5% at 100), and the firm's Standing climbs toward the foundation's strength. A firm that runs out
    of funds sees it decay; a dissolved firm's foundation decays by itself over the following years. **Not seen in
    game: `literacy_rate` as a state's `order_by` value** (vanilla uses it in script values); if a Favored firm's
    foundation lands in a highly literate state, read it.
29. **The holdings' hovers.** The Cartel chip's hover gives its strength, whether it is legal under the law in force,
    the throughput cut and the faster Funds; the Foundation's names its state and its yield; the Captured Regulator's
    shows only after an exposure.
30. **Rules off with holdings.** As the rules-off list's Private Actors section says: every Cartel and Restricted Supply
    modifier leaves the country and every Foundation modifier its state within a month; switching back on, the cartels'
    return at the next quarter and the foundations' at the next month.
31. **A charter petition from a strong cartel.** Under Guilds and Chartered Monopolies, take a firm of yours whose
    cartel has reached 80 (the console can set `te_pa_cartel` to 85 on one seeking Dominance, with `te_pa_cartel_proven`
    1). At its next turn the ledger reads "<firm> petitions the government for a monopoly charter in <good>", a
    notification says so, the firm's row reads "Petition: a monopoly charter, 6 months to the answer", and a yellow alert
    sits on the top bar. Each month the row's months fall by one. A Favored firm with any known cartel petitions under
    any law. A firm with a secret cartel never does.
32. **The alerts' colors.** With the firm still on the posture it started with (Tolerated, never touched), the alert
    turns red at 2 months left ("A Petition Falls Due", naming the posture's answer). Set any posture with the row's
    buttons and it goes back to yellow at once (`te_pa_move_hand` 1), and stays yellow to the end. Both are gone the
    month the event fires. Hover each: the name, the months left and the default read right; a click opens the
    companies panel.
33. **The end event.** At 0 months `te_pa.1` ("A Monopoly by Charter") opens at once, with the boardroom picture, the
    firm named, and four options. Hover each: Grant shows the charter and the Petty Bourgeoisie's −2 approval; Stand
    aside and Refuse the five years' wait; Refuse also Grievance +1; the fourth says the posture answers. Let one event
    lapse instead (wait out its timer): the posture's answer applies (Tolerated: stand aside).
34. **A charter granted.** After Grant: the ledger reads "<firm> is granted a monopoly charter in <good>", the cartel
    chip's hover says it holds a charter, the company's panel shows a monopoly on its main building type (or read the
    `charter_monopoly` line), its Connections are 15 higher, and the cartel no longer ends when its share falls (set
    `te_pa_share` to 0.3 and watch a quarter: it stays, at strength 5 or more). Under Antitrust Enforcement a chartered
    cartel is lawful: Bring Suit is grayed.
35. **The gap.** No second petition is declared while one runs, nor within 12 months of its end (`te_pa_move_last`);
    two firms that would petition in one month declare one move, the higher goal score's, and the other petitions at a
    later turn. A firm refused or left unanswered asks again only after five years.
36. **The buyers' petition.** Under Antitrust Enforcement, with a known (exposed) cartel and a firm of yours seeking
    Cheaper Inputs at score 60 or more with 30 Connections that buys the cartel's good: the buyer petitions ("<buyer>
    petitions the government to sue <firm> over its cartel in <good>"), and `te_pa.2` ends it. Taking it up opens the
    case at once with no approval cost (no "State Action Against Its Firm" on the cartel firm's executive's group).
37. **A suit won and a suit lost.** Bring Suit on a known illegal cartel: the row reads "In court: 12 months to the
    verdict", counting down monthly; the ledger gives the state's chance. Set Judicial Independence high
    (`te_judicial_independence` 90) for one case and low (10) with the firm's Connections at 80 for another: the first is
    usually won ("loses its case, and the court breaks its cartel"; the cartel's modifier leaves at once and no new
    cartel forms for ten years, `te_pa_cartel_barred_until`), the second usually lost ("wins its case", Bring Suit grayed
    for ten years). `te_pa.3` reports each with the courtroom video. Under National Champion Exemption a Favored firm's
    cartel can't be sued.
38. **The other actions.** Inquiry: a year's +30 on the firm's exposure chance (`te_pa_expose_chance_value` reads 30
    higher), the button grayed while it runs. Audit the Regulator on a firm with a captured regulator: usually "found
    and broken" (the regulator gone, the firm's Standing −15); a miss cuts it by 20 silently; on a clean firm "nothing is
    found". Levy on Rents on an open cartel: each quarter the treasury gains what the investment pool loses, half the
    cartel's share of the firm's accrual (read both before and after a quarter), Grievance +1 once; Lift the Levy ends
    it. Grant a Charter as item 34, unasked.
39. **The costs.** On a firm with Standing 80, Bring Suit gives its executive's group about −3 approval for five years
    and radicals in its seat; on one at Standing 20 no approval is lost and its seat gains loyalists. Inquiry and Audit
    cost half. Hover each button: grayed ones list the reason, active ones what it does and costs.
40. **An AI country's answer, with its reason.** In an AI country, find a petition's end in its ledger (National Info,
    the Private Actors tab): the line reads granted, left unanswered or refused, with its reason in parentheses ("its
    posture's default", "the price of the cartel's good", "the government's stance on antitrust", "the Standing of the
    cartel's firm"). Check a few against the country's posture and its governing groups' stances: say whether they read
    as understandable.
41. **AI actions.** Over a decade some AI governments sue, levy, audit or open inquiries into firms holding 40% of their
    sector whose good sells well above its base price, at most one a quarter, never against a Favored firm. Say whether
    they act too often or never.
42. **Too Large to Break.** Under Antitrust Enforcement with a known cartel and the rule on, `amendment_petition_events.4`
    can fire in good times too, and names the firm with the largest known cartel. With the rule off it fires only in
    hard times, as before.
43. **A disbanded petitioner.** Disband a firm with a petition under way: the move lapses, the alert goes, and the next
    petition waits 12 months.
44. **Rules off with a petition.** As the rules-off list's Private Actors section says: the move and the alerts go,
    and every "State Action Against Its Firm" and "Resents a Monopoly Charter" leaves its interest group.
45. **Sides on a law.** In a 1900 country with several firms, enact a covered law that splits them (Antitrust
    Enforcement, a labor law, Command Economy). Within a quarter the Politics section reads "Enacting: <law>", with
    "For" and "Against" each giving what its firms have put in and how many stand there; as firms take their turns
    (A Friendly Law every year, others at weight 2 only) the sums rise and the three largest show under each side.
    When the enactment ends, every firm that spent on the winning side gains 5 Connections and every one on the losing
    side loses 5 (read `te_pa_conn` before and after), the ledger has "<firm> led the winning side on <law>" and its
    losing twin, and the section reads "No law the firms take sides on is being enacted." The settlement happens once:
    the Connections move once, not again at the next quarter. A side's sums, its three largest and the settlement's
    lines count only money given openly: a firm that gave in secret (item 51) is in none of them, nor in its row's
    "Campaign Money", until its money is exposed (item 52).
46. **Stall, widened.** A firm seeking A Friendly Law and against the law being enacted spends 20 Connections for a
    setback ("<firm> stalls <law> with a setback"), at most once a year; a second firm against it does not stall the same
    law within the year. The law never fails from the stall alone.
47. **Speed.** A firm for the law being enacted spends 20 Connections ("<firm> speeds <law> toward its next
    checkpoint"): **watch the law panel's progress bar jump by about ten points of the checkpoint** (probe 10; the
    `law_progress` line says whether the enactment stayed sound). One speed a year a law from all firms together.
48. **Campaign money in a campaign.** In a country with elections, during a campaign, a firm with a law at stake gives
    money to a party ("<firm> gives <amount> to the campaign of the party of the <group>"): **the party's momentum
    rises** (the `momentum_from_pulse` line), and the party is the one whose groups stand best on the firm's law (read
    their stances in the law's tooltip). Say whether the party chosen is believable. The Politics section lists the
    money under the party's largest group.
49. **The threshold.** When the firms together have bought one party more momentum than a medium election event
    (0.2), a player gets one notification naming the party, once a campaign.
50. **Patronage outside a campaign.** Outside a campaign, or in a country without elections, the money is patronage
    ("<firm> gives <amount> in patronage to the <group>"): at the next quarter the country's modifiers show "Patronage
    from Firms: <group>" with the group's political strength raised, at most 20%; the Nation tab lists it under
    Governance. With no more money it fades over about three years and goes. Say whether the political strength moves
    enough to see in the politics panel.
51. **The Electoral Finance laws.** Under Unregulated Donations all money is open. Under Donation Limits a large
    firm's money past 1% of the country's yearly investment-pool income in a year (its goal's campaign, its side spend
    and its backing together, counted from its last turn: `te_pa_cm_open_year`) goes in secret ("Author unknown: a
    firm gives …") if its executive is bold, and the Politics section shows "Secret money: <sum>, author unknown". Under
    Publicly Funded Elections only bold firms spend, all in secret, at half effect: no firm's name, row or side sum
    shows any of it. Under No Campaign Finance Laws it is patronage only.
52. **Secret money exposed.** Over a decade some secret money is exposed ("<firm> is exposed as the author of …"): its
    earlier secret lines get its name, its row's "Campaign Money" and its side's sum and ranking take the secret part
    in, it loses 10 Standing (15 and 10 Connections under Publicly Funded Elections), its foundation loses 20, and the
    patronage of each group its secret money went to falls at the next quarter (a firm that switched groups between
    years: both fall). An Inquiry makes it likelier.
53. **The wager.** After an election, a month on, the firms that backed a party now in government gain 10
    Connections and the others lose 5; a firm that patronized a group out of government gains 10 when the group
    enters government. The Politics rows' hover says which groups are in government.
54. **The press.** A firm with a secret holding or a law at stake, and a year's funds to spare, founds a press ("<firm>
    founds a press"): a Press chip on its row, whose hover gives the exposure cut, the push on rivals and the campaign
    money's lift. Its strength grows 8 a year. Two firms on opposite sides of the law being enacted, each with a press,
    roughly cancel out (read `te_pa_expose_chance_value` on each).
55. **The press under the speech laws.** Under Outlawed Dissent no press is founded and an existing one closes at the
    next quarter. Under Censorship a Restrained firm founds none, and Close the Press on its press costs nothing (the
    hover says so); on another's it costs approval by Standing. Under Right of Assembly or Protected Speech the button
    is grayed ("… or we have won a suit against the firm in the last ten years") until a suit against the firm is won.
    An AI government under Censorship closes a Restrained firm's press now and then.
56. **A press discredited.** When a firm with a press is exposed (a cartel, a regulator, secret money), its press
    loses 30 strength ("<firm> sees its press discredited …") and the exposure costs it half the Standing.
57. **Resource Transition.** In a country enacting the Fossil Expansion Moratorium or the Managed Fossil Phaseout, the
    coal and oil firms stand against it in the Politics section; those that take A Friendly Law as their goal (the law
    raises its pressure) stall it and put money against it, and against the phaseout the others put in half.
58. **Rules off with politics.** As the rules-off list's Private Actors section says: every "Patronage from Firms"
    modifier leaves the country within a month, and the Politics section's rows go; switched back on, the modifiers
    return at the next quarter from the totals kept. Switched off during an election campaign and on again a year
    later, the next campaign's party rows start from nothing, its notice can post, and no firm's wager on the old
    campaign is settled against it.
59. **Tariffs read.** In a protectionist country, read `te_pa_g_in1_tariff` and `te_pa_g_out_tariff` on a few firms
    after their turns: each matches the import tariff level on the good in the market panel (Low Tariffs 1, High 2,
    Maximum 3, subventions negative; 0 where the good has no level in the capital). Under Free Trade the levels may
    read 1 but the goals count them as 0 (the hover of Cheaper Inputs and A Protected Market shows no tariff term).
60. **The tariff terms.** A firm whose main input the market imports at High Tariffs reads Cheaper Inputs 20 above its
    price term; a firm whose output the market imports with no tariff reads A Protected Market 15 above its price term,
    and A Friendly Law at least 10. Say whether tariffs now pull too many firms toward these two goals.
61. **A petition for a tariff on its output.** A firm with A Protected Market at 70 or more and 40 Connections, its
    output imported under a protective policy, petitions ("<firm> petitions the government to raise the import tariff
    on <good> to <level>"): the row reads "Petition: <level> on imports of <good>", the alert and the notice show, and
    the Politics section has "The Petition" with the ask and the months left.
62. **A lower tariff on its input.** A firm with Cheaper Inputs at 70 or more whose input carries a tariff petitions to
    lower it one level; under the Tax Code's customs option no firm asks for a tariff (and a pledge running when the
    option is on lapses: "… lapse: the government no longer sets that tariff").
63. **The buyers' antitrust petition.** Under Freedom of Contract or Guilds, a firm whose input a known cartel makes
    petitions for Antitrust Enforcement ("… so that a cartel selling to it could be sued"), where the country could
    move to it.
64. **A petition for a law.** A firm seeking A Friendly Law at 70 or more petitions for the law it could move to that
    favors it most, not one being enacted.
65. **The other side.** In the month after a declaration, the firms that stand against the petition (makers against a
    lower tariff, buyers against a raise, the law table's opponents of a law) with 20 Connections spend 5 or 10 on it
    ("<firm> spends 10 Connections against the petition of <firm>"), and those for it likewise; the Politics section
    lists each side's sum, count and three largest. Read `te_pa_conn` before and after on one of them.
66. **The end event.** Six months on, `te_pa.4` names the law or the good and the level; Take it up and Refuse list each
    side's firms and what each spent; Refuse's hover says how many firms gain 5 Connections (counted in the event's
    immediate, `te_pa_pt_n_other`: check it matches the firms against). **Check that the
    description's law, good and level names render** (nested custom localization on the country) and that the
    tooltips' firm names resolve.
67. **Take it up, a tariff.** The tariff moves at once in the market panel (the `tariff_from_script` line), and the
    firm's detail reads "The government's pledge: <level> on imports of <good> for 60 more months". Lower it by hand:
    at the next month the pledge breaks ("… break its pledge on the import tariff on <good>, which counts as a
    refusal"), the firm's Grievance rises by 1 and its Connections fall by 10, and a notice says so. Raise the tariff
    past the ask by hand during the countdown: Take it up's hover says it is already met, and the answer leaves it
    where it is, with no pledge.
68. **Take it up, a law.** The detail reads "… to begin enacting <law> within 24 months"; six months before the
    deadline a notice reminds us. Begin enacting it: the next month "… keep its pledge on <law>", and the firm speeds
    it at no cost ("… speeds <law> at no cost, on the government's pledge"), once a year while it is enacted. Let a
    second pledge run out unbegun: it breaks.
69. **An AI government's pledge.** Over a decade, find an AI country that took up a law petition ("has its petition
    taken up: the government pledges …" with a reason). Since 2026-11-29 script starts nothing, and an AI government
    takes up a law only while its governing groups' stance on it is above 0: one whose groups don't favor the law
    stands aside "(the governing groups' stance on what it asks)", even for a Favored firm. Count how many law
    pledges end kept ("… keep its pledge on <law>") and how many broken ("… break its pledge to enact <law>"): the
    first run's two were a Favored firm's default and neither was kept, so say whether more are kept now, and whether
    AI governments still take up enough laws to be worth a firm's asking. An AI tariff pledge stays put for five
    years: the monthly check sets it again if the AI moves it.
70. **Refuse.** The petitioner loses 10 Connections and gains 1 Grievance; each firm on the other side gains 5; the
    firm does not ask again for five years. Stand aside: nothing changes, the same wait.
71. **The backing.** At the next election campaign after a Take it up, the firm gives campaign money to the governing
    party with the most clout ("<firm> gives … to the campaign of the party of <group>").
72. **Rules off with a pledge.** As the rules-off list's Private Actors section says: the petition's record and every
    pledge go, and none is counted broken; a tariff a pledge set stays where it is.

### Technology (Task 7)

73. **Research.** A firm whose goal is A Technical Lead logs "<firm> funds research on <technology>, +<n> progress"
    once a year. The technology is one its buildings use, the earliest the country can research, or the country's
    current research when that is on its list; the technology panel shows the bar moved by about 5% of its era's cost
    (era 1: 375). Say whether a firm pushing a technology the player did not choose feels like a will of its own or
    like noise.
74. **The Favored aim and State Intellectual Property.** Favor a firm seeking A Technical Lead: its next grant goes to
    the country's current research, whatever it is, and the posture's hover says so. Under State Intellectual Property
    every firm's goes there, and A Technical Lead's weight on the detail reads half what it did (as under No IP
    Protection).
75. **The laboratory.** A firm seeking A Technical Lead with two years' Funds founds a laboratory ("<firm> founds a
    laboratory in <state>", its seat): a Laboratory chip on its row, whose hover gives its strength, its state, the
    research lift and the throughput edge. It grows 5 a year (8 under Ministry of Science Established) and at 100 logs
    "builds its laboratory to full strength". Its next grants are larger (read `te_pa_rs_steps` on the firm: 8 at
    strength 0, 16 at 100).
76. **The laboratory's modifier.** From the quarter after it is founded, the country's modifiers show "<company>
    Laboratory", raising each of its building types' throughput (+5% at 100, in proportion). Under Minimal IP Protection
    and Open Source Innovation it shows nothing (the edge is 0); under Strict IP Protection twice the
    figure. Say whether the throughput moves the buildings' output as the cartel's cut does (`cartel_rents` reads the
    same kind of modifier).
77. **The patent pool.** Under Strict IP Protection a firm seeking Dominance or A Protected Market whose laboratory has
    reached 80 forms a cartel at 40% of its sector (Task 4a's branch reading `te_pa_lab`).
78. **Espionage.** A firm with a bold executive (`te_pa_bold_t` 0.25 or more) and A Technical Lead, where another
    country holds a technology on its list and has a firm of the same type or main building type, steals it: the
    thief's ledger reads "Author unknown: a firm steals research on <technology> from a firm of <country>", the
    victim's "Author unknown: a firm steals research on <technology> from a firm of this country", and the thief's row
    shows nothing of it. The progress is 2.5% of the era's cost.
79. **A theft exposed.** Against a country with high intelligence capacity (a great power) about a quarter of thefts
    are caught: both ledgers name the firm ("is exposed stealing research on …", "<firm> of <country> is exposed …"),
    the thief loses 15 Standing (its press discredited, its foundation tainted), the two countries' relations fall by
    5, and the victim's firm of that sector with a laboratory logs "has its laboratory robbed of 10 strength". Strict IP
    Protection on the victim's side makes it likelier, Minimal IP Protection less likely. A laboratory of 10 or less robbed
    so logs "no longer keeps a laboratory" straight after, its "<company> Laboratory" modifier goes at once, and its
    firm founds no new one for five years.
80. **The gate.** A firm with no gap (every technology of its sector held) and no laboratory never takes A Technical
    Lead and never reaches the research rules; a firm with a laboratory and no gap keeps its laboratory but has no
    research to fund.
81. **Rules off with technology.** As the rules-off list's Private Actors section says: every "<company> Laboratory"
    leaves the country within a month; switched back on, the modifiers return at the next quarter from the strengths
    kept.
82. **A laboratory's end.** Stop a laboratory's upkeep (set the firm's `te_pa_funds` to 0 with the console): it decays
    5 a year and at 0 logs "no longer keeps a laboratory", and its modifier goes at that quarter. A seat state ceded
    away ends it at the next quarter. A firm that is retrenching (Survival, § Relief) founds no laboratory.

### The workforce (Task 6)

83. **The Labour Associations laws.** In an 1836 country with a firm seeking Labor Peace (its seat in turmoil: set
    `te_pa_p_labor` high by raising the seat's radicals with the console), read which answer it takes at its turn
    under each law. Guild System, Combination Acts and Anti-Strike Laws: strikebreaking open and at half cost ("<firm>
    hires men to break its workers' strike in <state>"). Right to Associate: the line reads "Author unknown: a firm
    hires men …", and no town follows it that turn: no "builds a harsh company town" or "makes its company town harsh"
    line, no "<company> Company Town (Harsh)" on the seat, no town chip on the row (item 89). Corporatized Unions and
    Factory Councils: never strikebreaking, and under Corporatized Unions `te_pa_p_labor` is half what it was under
    Right to Associate. Say whether those readings of the laws feel right.
84. **Paternalism.** A firm whose executive is reforming, humanitarian or religious (`te_pa_patern` above 0) pays for
    welfare ("pays £… for its workers' welfare in <state>"); a market-liberal or authoritarian one (`te_pa_patern`
    below 0) breaks strikes where the law allows. A firm short of welfare's funds breaks strikes instead.
85. **Welfare's yield.** After a welfare turn: the seat gains loyalists (the state panel's pop chart), the firm's
    Standing rises by 2, and the seat holds a mild company town ("builds a company town in <state>"), its chip on the
    row, its line under Show Details, and "<company> Company Town" among the state's modifiers, at strength 10 (1/10
    of the full figures: −2.5% radicals and loyalists from SoL change, +1% migration pull).
86. **Strikebreaking's yield.** After a strikebreaking turn: Standing −5; within a month the seat carries
    "Strikebreakers" (radicals from political movements −25%) for a year and then loses it; the seat holds a harsh
    town ("<company> Company Town (Harsh)", its building types' throughput there +1% at strength 10), in the open
    only: under Right to Associate the town comes once the strikebreaking is exposed (item 89). A state that already
    carries vanilla's Strike Suppression shows no Strikebreakers while it does.
87. **The harsh town's throughput (probe 12).** Read `state_throughput_reach` in `debug.log`. Then, on the town's state,
    compare a building of the firm's type there with the same type's building in another state: the throughput
    breakdown shows the town's line in the first only.
88. **Bloodshed.** Over a decade about one strikebreaking in ten ends in blood: "breaks its workers' strike in <state>
    with bloodshed", a notification, radicals at the seat, Standing −20, its foundation −20 strength, a harsh town
    halved. Favor the firm first: the Trade Unions then show "Blood at a Favored Firm’s Gates" (−2 approval).
89. **Secret strikebreaking exposed.** Under Right to Associate, a secret strikebreaking is exposed at a few percent a
    year (more with an Inquiry or a rival's press): its earlier line gets the firm's name, "is exposed as having hired
    men …", the harsh town it owed then follows under the firm's name (founded, or its mild town turned harsh, and
    halved if the exposure came from bloodshed), Standing −25 in all (15 and 10), and about half the time "is taken to
    court over the men it hired": the row shows "In court", and twelve months on a notification with the verdict
    (lost: no strikebreaking for ten years, a harsh town broken).
90. **The town grows and turns.** A firm paying its town's upkeep sees it grow about 5 a year (more in a year it also
    pays welfare or breaks a strike); set its `te_pa_funds` to 0 and it decays 5 a year. A harsh town under Worker
    Protections or Right to Associate never passes 40. Five welfare turns turn a harsh town mild ("makes its company
    town mild"); one strikebreaking turns a mild one harsh. Enact Factory Councils: a harsh town ends at the next
    quarter.
91. **Labor Peace rises under a harsh town.** A firm's `te_pa_p_labor` rises about 5 a year its harsh town stands, up
    to 30, and its reason can read "its harsh company town turns its workers against it".
92. **Send Troops.** On a firm whose Labor Peace is 20 or more, the button sends troops: "has troops sent against its
    striking workers in <state>", Strikebreakers at its seat for a year, the Trade Unions −3 and the Industrialists +3
    approval (five years, decaying), radicals at the seat; the firm's Standing does not move and no bloodshed comes of
    it. Grayed under Corporatized Unions or Factory Councils, and for a year after.
93. **Arbitrate.** The firm's Labor Peace reads 0 for 24 months (the row says how many are left), it loses 5
    Connections (none if Favored), and at its next quarter "pays £… for its workers' welfare", whatever its executive
    would have done.
94. **Break the Town.** Only on a harsh town: "has its company town broken up by the government", its modifier gone
    from the state at the next month, the firm's Grievance +1, and the cost by Standing (as Bring Suit's).
95. **An AI government's labor actions.** Over a decade, in AI countries whose firms' seats are in turmoil (turmoil
    and radicals averaging 0.3), find ledger lines of troops sent (Industrialists governing without the Trade Unions),
    an arbitration, or a town broken (the Trade Unions governing). A firm no action fits (a harsh town and an
    arbitration still holding, the Trade Unions out of government and its seat already struck) is passed over the same
    quarter: the action goes to the next firm in turmoil, not to nobody until that firm's next turn.
96. **The petition for a labor law.** A firm seeking Labor Peace at 70 or more with 40 Connections petitions for the
    labor law it could move to that favors it most (`te_pa_g_labor_best_law`): the row's move line, the Politics
    section ("asks for the enactment of <law>, a labor law") and `te_pa.4`'s labor text name it; the other firms spend
    for and against as for any law.
97. **The Strike entry (probe 15).** In a country where vanilla's Strike entry is active, read `strike_read`. With the
    timer readable, a firm's strikebreaking moves the entry's bar 3 months toward the general strike and its welfare 3
    months back (`strike_timer_var` before and after the turn); no second strike entry or strike modifier appears. In
    a general strike already under way (the bar full and the timer past 60, its status the general strike), a
    strikebreaking takes the timer 3 further and never back to 60, and welfare takes exactly 3 off. Open (unread
    offline: vanilla's strike events are not in the snapshot): do strike.3 and strike.5-9 read the timer past 60? Note
    `strike_timer_var` before and after a firm's turn in such a strike and whether the events that follow change; if a
    timer past 60 does something they don't expect, hold the harden at the timer as it stands once it reaches 60.
98. **Automation Policy.** A firm in an automatable sector that has sought Labor Peace five turns running
    (`te_pa_labor_years` 5) reads `te_pa_gen_stance_law_unrestricted_automation` 2, not 1.
99. **Rules off with the workforce.** As the rules-off list's Private Actors section says: every "<company> Company
    Town" (either kind) and "Strikebreakers" leaves its state within a month, and every interest group loses "Troops
    Sent Against Strikers", "Strike Put Down" and "Blood at a Favored Firm’s Gates"; switched back on, the towns and a
    strikebreaking still within its year return at the next month.
100. **A firm dissolved.** Disband a firm with a company town: its town's modifier leaves the state at the next month.

### Relief (Task 8)

101. **A firm retrenches.** A firm whose goal becomes Survival logs "stops paying for its press, to cut its costs" at
    that turn (or its foundation, or its laboratory, the first of those it holds), and one more of them each quarter
    in that order; its detail shows "Retrenching: …". Each unpaid holding decays at its own rate (read `te_pa_press`,
    `te_pa_found`, `te_pa_lab` a year on). When Survival is no longer its goal it logs "pays for its holdings again",
    and the holdings above 0 grow back. A retrenching firm founds no press, endows no foundation and founds no
    laboratory.
102. **The petition.** A firm with Survival 80 or more at two turns running (`te_pa_surv_turns` 2) and 5% of the
    country's building levels, or Favored, declares a petition for relief: the alert, the row's move line ("a relief
    line from the treasury" or "a tariff to save it") and the ledger's "petitions the government for …". The Politics
    section's "The Petition" reads "<firm> asks for a relief line from the treasury" (or the tariff), its hover is "A
    Petition for Relief", and it shows no For and Against.
103. **The largest goes first.** In a slump with several failing firms, the largest (by its share of the country's
    building levels) declares first, and before any other petition that month; the rest wait the twelve months. Across
    months too: a larger failing firm whose turn falls after a smaller one's, or that found the slot closed at its
    turn, still declares first when the slot opens (it stands nominated, `te_pa_rl_stand` on the firm, renominated
    each month the slot is open), and its standing goes once it declares or stops asking.
104. **The tariff ask.** Where the market imports the firm's output and the country owns its market (no Tax Code
    customs option, a trade policy that lets a tariff collect), the petition asks for a tariff on its output one level
    up; `te_pa.100`'s description names the good and the level, and Rescue sets it the way Task 5b's petitions do
    (its five-year pledge, item 59 on). Under the Tax Code's customs option it asks for a line instead. A tariff raised
    to the ask during the countdown: Rescue grants the line instead.
105. **The event.** `te_pa.100` shows the firm, what it asks, the line's cost a year (or the tariff), and, in a banking
    panic, the two years at once; its picture is vanilla's closed factory. Its four options read as the frame's; the
    default answers as the posture has it.
106. **The relief line's cost.** From the quarter after a Rescue the country's modifiers show "<company> Relief Line",
    the budget's expenses rise by its weekly figure, and the Budget panel's Breakdown lists it under Energy and Industry
    Programs (Program Costs), named for the firm. The figure is about a fifth of the firm's share of the country's
    building levels as a share of GDP a year, never more than 0.5% of GDP a year (a firm with 5% of the levels: 1% of
    GDP asked, so 0.5%). The `relief_line_cost` self-check reads it.
107. **The money reaches the firm.** Each quarter the firm's Funds and the investment pool both rise by what the
    treasury paid since the last quarter (read `te_pa_funds`, `te_pa_rl_paid` and the pool's figure); the accrual a
    payment lands for holds it above the claim's cap (`te_pa_rl_cap_raise` on the firm, the payments since the last
    quarter, a panic's two years included), so a firm at its cap still shows the payment in its Funds; at the accrual
    after, what it holds past its cap shrinks to it, and the pool keeps the rest. The firm stops retrenching at the
    Rescue.
108. **The lift at the seat.** From the month after a Rescue the seat state shows "<company> Relief Works": its
    building types run at +10% throughput there and nowhere else. Whether a state modifier reaches only that state's
    buildings of the type is probe 12, Task 6's `state_throughput_reach` self-check; if it doesn't, the line pays funds
    and gives no throughput (take the lift out in `te_pa_relief_state_monthly`, or set `relief_lift` to 0 in
    `private_actors_config.py`). The owner's ruling on the lift is open (spec § 18 open 2).
109. **The failing count.** At the Rescue the firm's `te_company_months_failing` goes, and while the line runs it
    stays unset even though the firm fails the monthly test, so an AI country never drops it (`ai.md`). It counts again
    from the month the line ends.
110. **In a banking panic** the Rescue pays two years at once: the treasury falls by that sum, the firm's Funds and the
    pool rise by it, the ledger says "is paid … at once in the banking panic", and the weekly line starts two years on.
111. **The line ends.** After five years "<company> Relief Line" and "Relief Works" go and the ledger says "draws its
    relief line no longer, after …"; earlier if the firm's goal stops being Survival at a turn (the rest is never
    paid). End the Relief Line in the firm's detail ends it now and lets the firm fail at half strength.
112. **Rescue on terms.** A Rescue for a firm with a cartel or a captured regulator the state knows of opens
    `te_pa.101`: no term, or on condition it dissolves its cartel or releases the regulator. A firm at Boldness 55 or
    more (the description shows its figure) turns a term down: the ledger reads "has its petition for relief left
    unanswered (it turned down the government's terms)", and nothing is granted. Otherwise the term is kept (the
    cartel ends and may not re-form for five years; the regulator goes) and the rescue goes ahead. An AI country names
    no term.
113. **Let it fail.** Its holdings keep half their strength at once (their modifiers at the next quarter and state
    pulse), radicals rise at its seat, its Grievance rises by 1, and it may not petition for relief for ten years.
114. **The Boldness swing.** After a Rescue every firm of the country reads Boldness 5 higher for ten years
    (`te_pa_bold_swing` 5 on the country, its timer `te_pa_bold_swing_until`); after a Let it fail 5 lower. Firms of a
    country that rescues go on secret moves (espionage at 0.25 on the -1 to 1 scale, secret money at 0) a little more
    readily; judge whether that reads in the ledger.
115. **An AI government's answer.** An AI country rescues a large firm with a solvent treasury, lets a small one fail
    when deep in debt or when its executive's group is marginalized, and the ledger gives the reason ("its share of the
    country's building levels", "the state of the treasury", "a government hostile to its owners").
116. **Ties.** A fossil firm under Managed Fossil Phaseout, or while it is enacted, reads Survival 20 higher (unless it
    prospers), so its owners can petition; a country with a firm rescued twice qualifies for "Too Large to Break"
    (`amendment_petition_events.4`) as hard times do.

### Abroad (Task 9)

117. **A concession opens.** A firm whose goal is Cheaper Inputs or Dominance, with Funds to spare (at least one and a
    half times the cost), opens a concession in a state of another country within two years: one that makes its
    input, one that holds its own main building type, or a decentralized nation's. Both ledgers say "opens a
    concession in <state> for £…", the row shows the Concession chip, and the Abroad sections of both countries list
    it. Judge whether the sites it picks are plausible (and whether the search, the home's interest regions and its
    neighbors, finds any at all for a country with few interests: `every_scope_held_interest_marker` is unread in
    the mod before this).
118. **The soft caps.** The cost doubles for a home with no interest tier in the region, for a host of equal or higher
    rank and for one on poor terms, and halves for an unrecognized host and for a subject or bloc partner (read the
    ledger's sizes: a great power's concession in a minor's state it has an interest in costs a year of the firm's
    accrual; one in another great power's state with no interest, four times that).
119. **At most two a state.** A third firm finds no slot in a state that holds two; a firm never opens a second in a
    state where it holds one.
120. **Growth and the yield.** A paid concession grows 5 a year (7.5 under investment rights in the host); its firm's
    Funds accrue a quarter faster at strength 100; in a weaker country the state shows "<company> Concession" in its
    modifiers and the firm's building types there run at up to +10% throughput, in that state alone (probe 12, the
    `state_throughput_reach` check, is the same question). Since the concessions track a concession pays a subsidy
    and draws investment in place of the Funds and the throughput: items 250 to 264.
121. **The frontier.** A concession among a decentralized nation's people shows no throughput; where its home grows a
    colony in the same state region, the colony's state shows "<company> Trading Post" and grows faster. Judge whether
    `is_incorporated = no` finds the colony's state and only it.
122. **Involvement.** The home's Involvement in the concession's strategic region rises each quarter (the diplomatic
    lens's region tooltip lists its sources: does a script-added line show, and with what name?), up to its cap of
    strength × 30. Probe 1's other questions: does it decay once the concession closes, does the engine cap it under the
    treaties' 5,000, does a negative `add_involvement` take it back (Task 10's Forbid will need it).
123. **Rivalry.** Two concessions of different homes in one state, or in one state region, contest it: each home's
    ledger reads "contests <state> with a firm of <country>" when it begins, the stronger gains and the weaker loses 5
    strength a quarter, relations between the two homes fall 3 a year, and the weaker is in the end "driven out". A
    concession rival is also an espionage target (`te_pa_rival_firm`).
124. **Trouble.** A concession's Trouble (its row in the Abroad section) rises with turmoil and radicals in its state,
    under Command Economy or Cooperative Ownership in the host (+30) or a closed trade policy (+15), with the host on
    poor terms with its home, with a rival, a host firm seeking A Protected Market in its good, on the frontier, and
    while an expulsion is declared. Above 50 it wears the concession down.
125. **Security of Its Assets Abroad.** A firm whose most troubled concession has high Trouble takes the goal, its reason
    "trouble at its concessions abroad". Judge how often: the goal should come and go with trouble, not hold for good.
126. **Bribes.** A firm with the goal and a pacifist or mild executive bribes: both ledgers read "Author unknown: a firm
    bribes officials at a concession in <state>", the host's Abroad section counts a bribe of unknown authorship, and
    the Trouble falls by 20 for a year. Higher counterintelligence in the host (its intelligence capacity and economic
    covert defense) exposes more: the line then names the firm, both lines get their author, the firm loses Standing,
    the concession its Standing with the host, and relations between the two countries fall 5.
127. **Hired force.** A forceful executive hires armed men (both ledgers, Standing −5, Trouble −25 for a year, "Armed
    men guard it" in the row's hover); one time in five an incident: the home country gains infamy with the host as
    the incident's victim (read the diplomacy panel) and both ledgers say whose men they were.
128. **Expel (a player host).** On a foreign concession in our state the Abroad section's Expel button declares the
    expulsion: both ledgers, the home's player notified, any country with an interest in the region allied with or
    rival to either side sees the yellow "A Move Abroad" alert, and six months later `te_pa.120`: carry it out (the
    concession closes, relations with its home −20, the tooltip saying "fall by 20", or 10 within a year of an exposure
    of the firm's campaign money there; the ledger's line "is expelled from <state>") or let it stay. The button is
    grayed, with its reason, while another expulsion runs, for a year after one, and once the row's concession has
    closed or another firm holds its slot (the row is a quarter old at most). Cede the state within the six months:
    the expulsion ends with no line, no relations lost and no year's wait.
129. **Expel (an AI host).** An AI host with a troubled foreign concession, a law against foreign property, poor relations
    or a firm of its own pressing declares one, and after six months expels it if it still leans to, the reason on the
    line ("over the Trouble there", "under a law against foreign property"…). Judge how often: rare is right.
130. **Decolonization.** A newly independent country's full nationalization (`decolonization_events.15`'s first option)
    ends every foreign concession in it; the selective one raises their Trouble for five years. Both say so in the
    ledgers.
131. **Retrenchment and Let it fail.** A retrenching firm that has cut its press, foundation and laboratory stops paying
    for its weakest concession ("stops paying for its weakest concession"), which decays unpaid; Let it fail halves
    its concessions' strength with its other holdings.
132. **The Abroad section.** Foreign concessions here, then ours abroad by host, each with its strength, Trouble and
    protector; the hover says what it yields. In another country's tab (National Info) the same lists read for that
    country and the Expel button doesn't show. A concession its firm keeps quietly (item 142) reads "A foreign firm" in
    its host's list, naming no firm and no home.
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

135. **A petition for protection.** A firm seeking Security of Its Assets Abroad whose most troubled concession reaches
    Trouble 60, or whose host declares an expulsion, petitions its government (the alert, the notice, the row's move
    line: "protection of its concession abroad"). Six months on, `te_pa.140`: Back, Stand aside, Forbid, or as our
    policy has it. Judge how often a country sees one: rare is right. The host's player and any country with an
    interest in the region allied with or rival to either side see the yellow "A Move Abroad" alert for the six
    months, and the host's Abroad row says the petition is under way.
136. **Back against a country.** Our Involvement in the region rises at once by about 1,500 (look at the diplomatic
    lens before and after), the concession's Trouble falls by 30 and stays down while the pledge holds, relations with
    the host fall by 20, both ledgers say "has its concession in <state> guaranteed by its government for ten years",
    and the Abroad row's hover says its home has pledged to protect it.
137. **Back on the frontier.** Our Involvement rises, we hold a claim on the state region (the colonization lens), the
    diplomacy panel shows our Colonization Rights over the host and a truce with it, both ways, for ten years, and the
    ledger says "has its government claim the land around its trading post in <state> and take colonization rights
    over its people". If we start a colony there, it grows faster than one without the rights (compare its growth
    with the rights and, after a console `remove_diplomatic_pact`, without them), and the state's modifiers show no
    doubled trading-post growth while the rights hold. Try a Back while at war with the host: no rights, no truce, and
    the trading post's growth reads twice over. The event and, for a Favored firm, the alert say what a lapsed
    countdown does.
138. **Stand aside and campaign money abroad.** After Stand aside, a bold firm (Boldness 30 or more on its row) whose
    host's government is behind its Trouble (Command Economy, Cooperative Ownership, a closed trade policy, or poor
    relations) puts secret money behind the host's group least hostile to foreign property: both ledgers "Author
    unknown: a firm gives £… in secret to the … of <host>", the host's patronage of that group in its Politics
    section, or its party's momentum in a campaign. If we run Election Interference against that host, its ledger
    shows a second line.
139. **Campaign money exposed.** The host's counterintelligence (or an Inquiry, item 140) exposes it: the line gets its
    author, "is exposed giving money to …", relations −5, the concession's Trouble +20 for a year, and an expulsion
    within the year costs 10 relations instead of 20.
140. **Inquire.** On a foreign concession in our states, the Abroad row's Inquire button opens a year's inquiry
    (grayed for a year after), our ledger says so, and a secret payment of the firm's there is likelier to come out.
141. **Forbid, and Comply.** Connections −30 and Grievance +1 on the row, the executive's interest group −2 approval,
    relations with the host +10. Most firms comply: the concession closes ("gives up its concession … as its
    government ordered") and our Involvement in the region falls by what it had built (see `involvement_taken_back`).
142. **Stay quietly.** A firm with Boldness 30 or more may keep the concession open at half strength in secret from us:
    from the firm's next quarter nothing of ours names it, as if it had complied: no line in our ledger, no concession
    on the firm's row, no blue on the Concessions map, nothing in our Abroad section, no "<company> Concession"
    modifier left on the host's state, and our Involvement in the region doesn't creep back. The host's Abroad section lists it as "A foreign firm", and its lines there read "Author
    unknown". The firm bribes, hires men and petitions for it no more, and no rival contests it. The host may still
    expel it: no notice to us, no relations lost. Exposed at the firm's yearly roll: relations with the host −10, our
    ledger shows the line "keeps its concession in <state> open against its government's orders" (its hover dated
    from the Forbid) and "is exposed … and gives it up", and the concession closes.
143. **Defy openly.** A firm with Boldness 55 or more may defy us: the notice, both ledgers, "Defiant Firm Abroad" in
    our modifiers (authority cost), every firm's Boldness +5 on their rows, and Enforce the Order on the firm's row.
    The modifier goes the month the concession closes, by any road. Enforce the Order: a twelve-month case ("is taken
    to court for defying …"); won, the concession closes and the firm's holdings halve; lost, "wins its case", and the
    button is grayed for ten years ("It has not won a case against us in the last ten years" crossed out).
144. **Seek a protector.** A firm with Boldness 75 or more, where a country with an interest in the region is not at
    war with us, not our rival and not on poor terms, may ask it to take the concession under its flag: three
    ledgers. A player candidate gets `te_pa.141`; declined, the firm defies us, keeps it quietly or complies as its
    Boldness allows. A candidate still deciding one firm's request is not asked for another's. Accepted, our "A Move Abroad" alert and the firm's detail line count six months down, then
    `te_pa.142`: Reverse ("Reversed Order Abroad" for two years), Compensate (the treasury pays the quoted sum, the
    firm's Grievance clears, the concession closes) or Let it go (the Abroad row's protector becomes the other
    country, relations −20, and the region's Involvement it builds goes to the protector). On a frontier, Reverse's
    tooltip names a claim, not a guarantee. An AI home compensates only when its treasury holds the sum.
145. **A pledge lost.** Superseded by items 1348 to 1358 (the protection pledge, 2026-12-13): a pledged concession
    lost opens the pledge's avenge clock, and the old country-wide redress is gone.
146. **AI governments.** An AI government answers petitions for protection by its army against the host's, its
    infamy, its pacts with the host, its ruler's ideology and the firm's backers in government, the reason on the
    ledger line ("(the state's strength against the host)"…); it presses a play for a pledge (items 1355, 1356), enforces against
    a defiant firm, and answers a protector's countdown. Judge whether its answers read as reasoned.
147. **A nationalization.** `decolonization_events.15`: each foreign firm whose concession is closed or troubled
    petitions its government for protection that month (or, pledged, its pledge's avenge clock opens). A backed
    petition for a concession already gone opens the avenge clock at once, with no `te_pa.143` for a player.
148. **Incidents and expulsions say who.** A hired men's incident posts "An Incident in <state>" to both players,
    naming the firm; an expulsion's notice to the firm's home gives the host's reason.
149. **The rule off and on.** With a defiance, a pledge and a protector countdown under way, switch the rule
    off: the four modifiers go at the next pulse, the countdown and the "A Move Abroad" alerts go; back on, a
    standing defiance's cost returns at the next quarter, the pledge and the flag hold, and the pledge's months left
    are what they were when the rule went off.

### Review A's fixes (the chassis, the trust, the frame, the state's actions)

150. **A secret cartel names no flagship.** Under Antitrust Enforcement, a firm with a flagship (Krupp, the Essen
    Works) forms a secret cartel: "Restricted Supply (author unknown)" carries its sector's throughput lines, and none
    for the company's flagship, so neither its tooltip nor the flagship's throughput breakdown names the firm. Once
    exposed, its "<company> Cartel" adds the flagship's line.
151. **A firm the mod removes.** An AI country drops a failing firm that holds a cartel, or a Disband Company treaty
    removes one on a relief line: the Cartel modifier (and its Wealth Concentration) and the relief line's weekly cost
    leave the country at once, and the ledger reads "<firm> is dissolved" once, not twice. **Not seen in game: whether
    `remove_company` fires `on_company_disbanded`**; either way the firm is cleared once (the clear before the removal
    removes `te_pa_init`, which the on-action's clear needs).
152. **A charter come too late.** Under Guilds and Chartered Monopolies, let a firm petition for a charter, then end
    its cartel during the six months (set `te_pa_share` to 0.3, or enact Command Economy): at the end Grant's hover says
    no charter is granted and nothing is paid, and after it the ledger reads "has its petition granted too late", with no
    monopoly, no Connections and no Petty Bourgeoisie modifier. A Favored firm's default and an AI government's answer
    do the same.
153. **The backers' cost holds.** Bring Suit against a firm at Standing 80: its executive's group shows "State Action
    Against Its Firm" at −3 approval (a rung of whole points), and a month later still about −3, decaying slowly, not 0.
154. **Favoring a firm costs its rivals.** Favor one of two firms of ours that share a main building type: at each
    quarter the other's Standing falls by 2 (on its row), down toward 30 over a few years, and stops falling once the
    first is Tolerated again. A firm in another sector is untouched.
155. **A suit's target dissolved.** While a buyers' suit petition runs, disband the cartel's firm: the move ends at
    once, the alert goes, and the ledger reads "<buyer> sees its petition to sue a cartel lapse: the cartel's firm is
    dissolved"; no `te_pa.2` fires.
156. **Grant a Charter during a petition.** While a firm's own charter petition runs, its Grant a Charter button is
    grayed, its hover saying the petition is answered when it comes due; once the petition is answered, the button is
    as before.
157. **The printed chance and a secret regulator.** Sue a firm that has captured the regulator in secret: the ledger's
    "taken to court" line gives the chance without the regulator's term (50, plus or less Judicial Independence and
    Connections), and the case's hover says a regulator captured in secret would lower it; the verdict still counts it.
158. **Arbitrate.** Arbitrate a Tolerated firm: its Connections bar on the row is 5 lower at once, not at its next
    quarter.
159. **A move abroad's alert after its firm disbands.** While a firm's petition for protection, or a protector's
    countdown, shows "A Move Abroad" to the host or a third country, disband the firm: the alert goes from every
    country at once.
160. **A mod update.** To imitate one with the console: set a country's `te_pa_gen_ver` to 1 while one of its firms
    petitions for a law or a tariff; at its next monthly pulse the move lapses ("sees its petition lapse unanswered
    after an update to the game"), its pledges drop and the ledger's goods and laws read "a good", "a law". Set a
    state's `te_pa_st_gen_ver` to 1 where a foundation, a company town or a concession stands: at its next pulse the
    modifiers come off and go straight back under the same firm's name (read the state's modifiers before and after).

### Second pass: strength is bought, kept and capped (Task R2)

161. **A save from the first version.** Load a save with a press or a cartel at 100 that a Tolerated firm holds
    under no friendly speech law: after its next quarter the holding reads 98.75 (its ceiling about 40 for the press,
    Market Power x 100 for the cartel), falling 1.25 a quarter until it reaches the ceiling, never dropped there at
    once and never closed for it. A cartel whose firm's Market Power has been read below the line less 0.05 ends as
    before (the first turn on the new build reads it; until then the share stands in).
162. **Points bought.** A firm with Funds and a holding below its ceiling: at its quarter its Funds fall by the price
    of each point it buys (at most 3 a holding, together at most half the quarter's income; a point dearer than
    what is left is bought in part, the strength rising by a fraction), and it keeps a year's upkeep of everything
    it holds. A Dominance firm's cartel buys first, a Friendly Law firm's press, a Labor Peace
    firm's town, a Technical Lead firm's laboratory. Read `te_pa_<h>_price`, `_upk`, `_ceil` with the console
    before and after.
163. **The regulator in Connections.** A firm that has captured the regulator pays its upkeep and buys its points in
    Connections (its Funds unchanged by it); without a cartel, or under a law with no regulator, it decays 5 a year.
164. **What the moves leave.** A firm with nothing left to found and no paid move it cannot afford spends what it
    holds above its reserve on points at its yearly turn (up to 10 a holding); one saving for a foundation, a press,
    a laboratory or a campaign does not.
165. **Retrenchment.** A Survival firm's press, foundation and laboratory go unpaid in that order and decay 5 a
    year; its cartel's upkeep is never cut. A retrenching firm buys no points.
166. **Secrecy.** A secret cartel's or captured regulator's ceiling, price, upkeep and state read 0 on the row
    (`te_pa_r_cartel_ceil` and kin) until it is exposed.

### Second pass: Funds are the firm's own money (Task R3)

167. **Kept back from the pool.** With the console, read a firm's `te_pa_funds`, its `te_pa_ret_q` and its home's
    investment pool (the budget panel) before and after a quarter: the pool falls by the sum of every firm's
    `te_pa_ret_q` (besides the engine's own weekly flows), and each firm's Funds rise by its own. A firm at its cap
    (`te_pa_funds_fill` 1) keeps back nothing and the pool keeps it; under Command Economy or Cooperative Ownership,
    or with an empty pool, nobody keeps back anything.
168. **Spending moves nothing else.** A firm that buys points, pays upkeep or opens a campaign: its Funds fall by
    the sum and the pool does not move for it.
169. **The tallies.** At a firm's turn its `te_pa_inc_<src>_y` (ret, rent, conc, relief, other) and
    `te_pa_out_<use>_y` become the year just ended and its row carries them (`te_pa_r_inc_<src>`,
    `te_pa_r_out_<use>`); the `_acc` tallies start again at 0. A new firm's first year shows its starting capital
    as `other`. The parts `ret`, `rent` and `conc` of a quarter add up to its `te_pa_ret_q`.
170. **The Levy on Rents.** A levied cartel's firm: each quarter its Funds fall by half its `te_pa_rent_q` and the
    treasury rises by the same sum; the pool does not move for it.
171. **Relief and compensation.** A rescued firm's Funds rise by what the budget line paid, and the pool does not
    move for it; a Compensate does the same from the treasury in one payment. The relief line's weekly cost on the
    budget is unchanged.
172. **A firm wound up.** When a firm with Funds is disbanded, its home's pool rises by what it held.

### Second pass: scales, the ledger and the row's figures (Task R4)

173. **Routine money replaces its line.** A firm that gives campaign money or patronage to the same group a second
    time: its newest line for that group moves to the top of the ledger with this month's date and the two sums
    added ("gives £… in patronage to …"), and no new line is written. A firm that patronizes two groups keeps a line
    for each; a secret gift and an open one are separate lines. Over a few years patronage takes a few lines of a
    country's 20, not most of them.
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

### Second pass: two fixes from the smoke run (Task R5)

176. **The government's party in a campaign.** A firm whose petition was taken up backs the government's side at the
    next election campaign: its momentum goes to the active party whose members in government hold the most clout
    (`te_pa_party_gov_clout`), and `error.log` has no line naming `te_pa_party_gov_clout`. The first version had no
    such value, so its order fell back to none.
177. **`firm_research`: does a firm's research land?** Open since the six-month smoke run of 2026-11-28, which logged
    `BROKEN firm_research tech=bessemer_process amount=500 after<375` in May 1836 with nothing about technology progress
    in `error.log`. Two readings fit it: the grant from a firm's turn does not land (or cannot be read in the effect
    that adds it), or the check misread `has_technology_progress`, whose `progress = Y` is an equality and whose Y
    vanilla's loc prints as a percentage, so possibly a share of the cost. The check now logs one line that tells them
    apart (§ Self-checks): `scale=points` or `scale=share` settles the second reading and says the grant lands;
    `landed=no` leaves the first, and then the technology panel on the named technology says whether its bar moved
    by the amount (item 73). Read the line in the next run's `debug.log` and record which.

### Second pass: the petition box and the roster's row (Task W1)

178. **The box shows and goes.** With a firm's petition under way, the tab shows the petition box straight under the
    overview (full screen, under it in the first column): the firm's icon and "<firm> asks for <what>", the months left
    at the right of the heading, "Left unanswered: <the posture's default>", and Grant, Stand Aside and Refuse. With no
    petition, no box and no gap. The firm's row carries the petition mark; no other row does.
179. **Each answer, early.** For each kind (a charter, a suit, a law or a tariff, relief, protection), answer once with
    each button in the countdown's first month, on copies of one save. Each button's hover gives what it does now and
    the posture's default, as the end event's option of that shape would; the click does what that option does, the
    ledger line is the same ("has its petition granted" and so on), the box and both alerts go at once, and no event
    comes at the old deadline. A Rescue where we could name a term opens `te_pa.101` at once, and its choice lands as
    from the event. The law's Grant and Refuse hovers list the firms for and against.
180. **One answer only.** Click an answer twice quickly: one ledger line, one answer. Answer on the month the countdown
    ends (`te_pa_move_months` 1, then click before the pulse): one answer, and no event after it.
181. **Another country's petition.** Open another country's National Info Private Actors tab while it has a petition
    under way: the box shows its firm, the ask and the months, with no buttons; the rows have no arrow.
182. **The row on one line.** Each row is one line: icon, name (two lines at most, cut with an ellipsis), the goal over
    its keyword, three short bars (Funds, Connections, Standing; each hover gives the figure and what it means), the
    chips in two rows, the petition mark, the arrow. Hover the keyword: the concept's text. Hover the goal cell: the
    goal, the keyword and the reading behind it ("Input Prices: Iron costs 34% more than its base price."). A firm with
    no goal reads "No Pressing Aim" and no keyword. The arrow sets `te_pa_actor_focus` and `te_popup` (the window
    itself is Task W2's).

### Second pass: the Private Actors window (Task W2)

183. **Opening it.** A roster row's arrow opens the Private Actors window on that firm: the country's firms at the
    left (icon, name, the petition mark beside the one petitioning), the firm shown greyed there, its page at the
    right. Click another firm: its page replaces the first. Close with the X, with Escape and with a click outside.
    The arrow on a state card's line of our own firm opens it the same way (item 198). With no firm named (the
    console: clear `te_pa_actor_focus`) one line asks for one; with the rule off one line says so.
184. **The page's head.** The company's icon with vanilla's company tooltip, the name, the posture with Favor,
    Tolerate and Restrain (the one in force grayed; a click changes it, the posture's line and the ledger follow at
    once), the executive, the headquarters' state and, where the works stand elsewhere, the works' (one state only
    where they are the same; the seat alone before the firm's first turn on this build), the goal and its keyword.
    Compare the headquarters' state with vanilla's company panel.
185. **The petition box on the firm's page.** While a firm's petition runs, its page shows the tab's box under the
    head; no other firm's page does. Hover each part: the heading, the months, the ask, "Left unanswered", each button
    (what it does now; the reason when grayed). Answer from the page: the box goes from the page and the tab at once,
    both petition marks and both alerts go, and the ledger's line follows, as from the tab (item 179).
186. **The left column, before and after a turn.** On a save from the first version, before a firm's first turn or
    quarter on this build, Currencies' year (income, spending, Connections and Standing), Market Power's parts and
    Boldness's terms read "Not read yet" with their bars at 0, and nothing is drawn out of place; Boldness's total
    shows, with the ladder's three lines on its bar, each line's hover its step. Each fills at the firm's next turn
    or quarter, Reach's largest part marked, and Boldness's terms add up to its total (item 174). The goals: eight
    bars, the held one ticked, its pressure and weight on each hover; the position under them (the law, Grievance,
    campaign money, a pledge, a retrenchment) as the old detail had it.
187. **Holdings and Show All.** A firm with four holdings or more shows three cards and Show All; Show All lists the
    rest and turns to Show Fewer, and stays open on the next firm's page. The order: bring suit against one firm's
    cartel (or, with the console, give a concession Trouble 50 or more), and that card goes first, its status word at
    the right saying why; the order's hover (the heading's count, the status word) gives the rule; ties go by
    strength, then the chips' order. A firm with no holding reads "None"; a secret cartel draws no card.
188. **The state's actions on the cards.** Each button sits on the card of the holding it acts on (Bring Suit, Levy
    on Rents or Lift the Levy, Grant a Charter on the cartel's; Close the Press on the press's; Break the Town on the
    company town's; Enforce the Order on the concessions'), and Inquiry, Audit the Regulator, Send Troops,
    Arbitrate and End the Relief Line after the cards. Each grayed one says why; each click does what the old
    detail's did, and the card shows it at once.
189. **Property.** Open Property (it starts collapsed): the headquarters' assets, a line a building with its icon,
    its name and state and the levels owned, vanilla's hover on each, the same buildings and levels as vanilla's
    company panel. With Charters of Commerce each regional headquarters follows under its own heading; without the
    DLC only the headquarters shows, and nothing logs. A company whose headquarters is not built yet reads one line.
190. **Recent.** The firm's own lines of the ledger's last 20, newest first, each with the tab's hover; a line still
    "Author unknown" is not among them; a firm with none reads "None".
191. **The company icon's click.** On the page's head a click closes the window and opens vanilla's company panel
    on the firm; on the roster row and in the petition box a click opens the company panel.
192. **A first-open hitch.** On a late save with 20 firms or more, open the window and switch firms quickly: note
    any hitch on the first open and on each switch (only the shown firm's page is built). With it open at speed 5,
    the frame rate should drop no more than with the tab open.

### Second pass: the state card (Task W3)

193. **Showing and hiding.** A state holding one of our firms' works, headquarters, foundation, company town or
    laboratory, a trading post or a foreign firm's concession shows a Private Actors card at the foot of its
    Overview, under the tourism card; a state with none shows no card and no gap. The lines come at the country's
    first quarter on this build, and after Expel, Inquire and Break the Town at once (item 196). A firm's lines in one
    state stand under its name once; a trading post on a colony state where its firm has another line joins them,
    and where another firm's line or a foundation with no firm stands there too it carries its firm's name again.
194. **Each figure against the state's breakdown.** For each kind, hover the state's own figure and compare the
    modifier's line with the card's: a foundation's education access and mortality, a mild town's radicals from
    changes in standard of living and its migration pull, a harsh town's throughput, a concession's throughput
    (whoever owns the buildings), a trading post's colony growth, and the relief works at the works while a relief
    line runs. Each matches to the rounding. The laboratory's throughput matches the country's modifier, and its note
    says so.
195. **A quiet concession.** A foreign firm that keeps its concession in our state quietly (item 142) reads "A
    Foreign Firm", with the concession's chip, no flag and no arrow, and its hover names no firm.
196. **Inquire, Expel and Break the Town update the card at once.** On a foreign firm's concession in our state, the
    card's Inquire and Expel do what the Abroad row's do, with the same hovers; after either, the line shows the
    inquiry or the declared expulsion at once. Break the Town on a harsh company town (the firm's page): its line
    leaves the state's card at once.
197. **No buttons for others.** An observer sees the card with no buttons and no arrows. Another country's state
    (open it from the map) shows its card, a foreign concession there without Inquire and Expel, and its firms'
    lines without the arrow.
198. **The arrow.** On our own firm's first line in a state, the arrow opens the Private Actors window on that firm
    (item 183); closing it leaves the state view as it was.
199. **The rule off.** Switch the rule off: every card goes at once (its gate), and the lines with the teardown.
    Switched back on, the cards return at each country's next quarter.
200. **Two GUI forms no mod panel had used.** (a) `GetVariableSystem.Set` with a value read at the click
    (`'te_pa_actor_focus', Company.GetNameNoFormatting`): from the row, the window's list and the state card the
    window opens on the firm clicked, never an empty or stale name. (b) `.IsSet` on a variable in the GUI
    (`Country.MakeScope.Var('te_pa_move_firm').IsSet`): the petition box, its panel and both marks show while a
    petition runs and hide when it ends, answered early or at its event, and with no petition the tab has no gap and
    `error.log` no GUI line for them. If (a) fails: a key a firm, `Concatenate( 'te_pa_actor_', … )`, as the old
    detail's `te_pa_firm_open_<name>` was. If (b) fails: gate on the guarded `te_pa_v_move_months` above 0.

**Seen in game on 2026-11-29** (a copy of the owner's September 1882 Byzantium save, after the setup that runs each
firm's turn and the quarter). The petition box drew under the overview with its three buttons (Peloponnese Metals
asking for a monopoly charter, six months left, "Left unanswered: Favored, it is granted"). The roster's rows were
one line each, the goal over its keyword. The window opened on Kouppas with real figures: Market Power 16 from Hold
90% and Reach 18%, its cartel ended (the Recent line), its press at 98 above a ceiling of 50 and its foundation at 62
above a ceiling of 60, each card's ceiling a line on its bar. The state card drew at the foot of Stereá Elláda's
Overview, so the state's list of script containers is readable from the GUI (the design's § 7 fact 4 holds). Not
seen: any hover, a button pressed, the Property section opened, Show All (Kouppas holds three holdings), another
country's state. The look found the five fixes items 201 to 205 check (screenshots on D:,
`vic3te-data/pa-second-pass/shots/`).

### Second pass: the polish after the first look

201. **The petition box draws the firm's icon once.** The box's large company icon, then "<firm> asks for <what>"
    with the name in the company's link color and no small icon before it (`GetNameNoIcon`). Hover the name: vanilla's
    company tooltip.
202. **A long name in the window's list.** "East Roman Plantations Inc." reads on two lines with no "..."; the rows
    of shorter names keep the list's height. Give a firm a long name (a save with a dynamic name of 40 letters or
    more, or rename a company where the game allows it): its row grows to three or four lines and its neighbours move
    down, nothing overlaps, and the hover gives the name whole. A single word wider than the line (an Austrian game's
    "Erste Brünner Maschinenfabriks-Gesellschaft") may still elide that word: note whether the game breaks it at the
    hyphen. If the row does not grow (the `container` with `resizeparent`, vanilla's `add_wargoal_type_item` form),
    fall back to a fixed 212 × 46 with `fontsize_min = 12`, as vanilla's window headers shrink.
203. **Signs and colors.** On each card and each state card line, every effect figure carries its sign and is green
    when it is good for the country and red when bad: a foundation's "+6%" education and "-3%" mortality, both
    green, on its card and its state's line alike; a cartel's throughput ("-N%") and the Funds its rents add ("+N%"),
    both red; the captured regulator's cut to its cartel's exposure ("-N%") red; the press's own exposure "-29" red, its rivals' "+29" green, its campaign
    money "+24%" in the plain figure color; a town's throughput, radicals and migration pull green, its Connections
    plain; a laboratory's research and throughput green; a concession's throughput, a trading post's colony growth
    and the relief works green on the state card. The state card's "+" comes from the `=` format flag: if it prints
    no "+", the figure's sign is missing but its color holds.
204. **Points Bought.** Under Spending Last Year the first line reads "Points Bought", and its hover what the firm
    paid for new points of strength.
205. **The Concessions card.** A firm with one concession: the card's head says "Above Ceiling" (or Unpaid,
    Troubled, Contested) at the right; no "Strongest" bar and no summary line; the concession's row gives its state
    and Trouble, its strength on a bar with its ceiling as a line (hover: what raises the ceiling), the ceiling, the
    next point and the upkeep, and no status line of its own. A firm with two or more: the "Strongest" bar with "N
    abroad", "Most Troubled: <state>, N Trouble", then each row, each with its own Above Ceiling or Unpaid in red. An
    expulsion declared shows its red line on its row either way. The overview's Market Power box (item 18) names
    Kouppas with "Highest: 16" on the 1882 save.

### Second pass: the goals as concepts, and the second look's two leftovers (2026-11-29)

206. **The goals as concepts.** Hover a goal's name in each of its four places: the roster row's goal cell (over its
    keyword), the firm page's header ("Goal: ... Why: ..."), each of the page's eight goal bars, and the overview's
    Common Goal box. Each shows the goal's concept: its full name as the heading ("Security of Its Assets Abroad",
    even where the label reads "Security Abroad") and its three parts, each reason keyword in it a link of its own.
    The cell or row around the word keeps its own hover: on the row, beside the words, the goal, the keyword and the
    reading; on a bar, the pressure and weight; on the box, the count. Note what the game does where a link sits
    inside a widget with a hover of its own (the keyword's case, item 182, also unseen): the word's concept, the
    widget's hover, or both. If the widget's hover always wins, the goal's name and the keyword lose their concepts
    there, and the fallback is a plain name with the concept named in the widget's hover. The goal and the keyword
    now both print in the link color: note whether the row's two lines still read apart.
207. **Reach's mark at 0.** A firm whose Reach reads 0% (East Roman Plantations Inc. on the 1882 save: Market Power 0,
    Reach 0%) shows no mark beside any part; a firm whose Reach reads 1% or more marks its largest part.
208. **The overview's Market Power box on an older save.** Load a save from before the box read Market Power, look
    before the first month passes: the box reads "Highest: 0" over "None", not over a firm's name. After the first
    monthly pulse it names the firm with the most Market Power and its figure, and Common Goal counts the goals the
    firms hold then. The in-game setup that runs every firm's turn by console (`verify_window/pa_window_setup.txt` on
    D:) does not refresh the overview: end it with `te_pa_ov_refresh = yes`, or the two boxes read the old build's
    figures until the month passes.

### Second pass: four more sources of Standing (the owner's, 2026-11-29)

The overnight run of 2026-11-28 left 43% of firms at a Standing of exactly 50, since only a cartel or a company town
moved the neutral value. Four terms now move it, each its own figure on the row (`te_pa_r_sn_<term>`), first guesses:
the political climate (±10), employment at its seat (0 to +10), the wage share at its works (±5) and the price of its
good (−10 to +5).

209. **Fewer firms rest at 50.** After ten years with the rule on, the save scan's "firms with Standing exactly 50"
    is well under the run's 43%, and the neutral values (`te_pa_r_stand_anchor` where Standing sits below the
    foundation's floor) spread from about 35 to 65. Say whether any term dominates: one country's firms all at the
    climate's cap, every big employer at +10, every firm at the price's −10.
210. **The terms add up and read sense.** For a few firms read the row's six terms (`te_pa_r_sn_cartel`, `_town`,
    `_climate`, `_employ`, `_wage`, `_price`): 50 plus them, held to 0–100, is the neutral value. The climate is
    positive where the Industrialists and the Petite Bourgeoisie hold more clout than the Trade Unions and any group
    led by a socialist, negative the other way, and moves when a group is marginalized; employment is high for a firm
    whose types are a large share of its seat state's buildings (a mining town) and near 0 in a big mixed state; the
    price term turns negative when its good is dear (electricity in a short state counts: its seat's own price).
211. **The wage share is plausible.** `te_pa_r_wage_share` reads between about a fifth and four fifths for most firms
    with staffed works at their seat (the 1936 save of 2026-11-29: median 0.44, quartiles 0.30 and 0.61, on which the
    term's centre of 45% and its ends at 5% and 85% were sized), lower in a sector known for its margins, and 0 (with
    a wage term of 0) for a firm with no such building. Read the `wage_share` self-check's line first (§ Self-checks); if the shares cluster at
    0 or 1 the formula's reads are wrong in kind and the term should be switched off by its fallback.
212. **A secret cartel still moves nothing.** As item 175: with a secret cartel, `te_pa_r_sn_cartel` reads 0, and
    falls by a fifth of its strength once exposed; the other five terms are the same either way.

### Second pass: a pledge kept while the rule is off (the owner, 2026-11-29)

213. **A pledge survives a rule-off.** With a law pledge a few months old, note its months left on the firm's row and
    its `te_pa_pl_until`, switch the rule off for a year or two (past the deadline), then on. At the first month back
    the pledge is still there, `te_pa_pl_until` is later by the months off (`te_pa_off_month` and `te_pa_off_gap` are
    gone from the country), the row shows the same months left as at the switch, and no "breaks its pledge" line
    (54, 55) is written that month. Off and on in the same month moves nothing. A tariff pledge's re-assert and a
    law pledge's yearly free speed wait the same months they had left.

### Second pass: the firm's page shows what moves Standing (2026-11-29)

214. **The page's Standing breakdown adds up to "Drifting To", and each hover reads sense.** On a few firms' pages
    (one with a known cartel, one with a company town, one with a foundation stronger than its resting level) the
    Currencies section shows under Standing's bar the Base (50), then Political Climate, Employment, Wages, Price of
    Its Good, Cartel and Company Town, each signed, green for a rise and red for a fall (say how a 0 prints),
    then Drifting To. Without a foundation holding it up, 50 plus the six is Drifting To, give or take a tenth for
    the figures' cut; with one, the Foundation line shows its strength and Drifting To lies between the sum and it.
    Each line's hover says what the term reads and its size: Wages gives the share ("63% of what its works earn goes
    to wages", or that there was nothing to read), Employment the firm's share of its works' state's levels,
    Cartel its known cartel's strength, Foundation its strength and the 2 a year. A firm before its first quarter on
    this build shows "Not read yet" over the terms and its Drifting To row under it, nothing out of place. The
    column runs about eight lines longer: scroll it to Goals and say whether it reads too long beside the holdings.

### The roster's two views (the owner, 2026-11-29)

215. **Compact and Expanded.** (a) *Switching.* At the right of the Firms heading, beside the count, two buttons read
    Compact and Expanded, the one in force greyed; Compact is in force on a fresh launch. Click Expanded: the list
    becomes a card a firm, and Compact's button lights. Close the window, reopen it, and switch to full screen: the
    view holds in both layouts and in another country's Private Actors tab in National Info, which shows the same
    buttons. Compact draws exactly the one-line rows as before. (b) *What a card shows.* On a firm like Eastern Thrace
    Fabrics: its icon (hover for the company, click to open it) and its name on one line, the petition mark and the
    arrow at the right; under the name its goal (hover the word for the goal's concept, the cell for the reading),
    Market Power and Boldness with the page's hovers; the reading behind the goal on its own line ("Market Power: its
    Market Power is 85."), the keyword a concept link; Funds, Connections and Standing as long bars, 16 thick since 2026-11-29 (they should read as bars and the card's parts, now 2 apart, should not crowd), with their figures
    (Funds in money, abbreviated from 1,000; Standing "55 → 62" while it drifts a point or more, and its figure alone
    at rest), each with the compact bar's hover; and its holdings as chips with their names and strength over their
    ceiling ("91/85" in red for a cartel above its ceiling, "60/60" plain for a press at its ceiling, "Concessions 2").
    Say whether the card reads too tall: it is 210 high, about four firms to the screenshot's full screen against
    seventeen compact. (c) *No holdings.* A firm with none reads "No Holdings", and its hover lists what a holding is.
    A secret cartel draws no chip. (d) *A long name.* "United Eastern Thrace Paper Producers" reads whole at 17; a
    longer one shrinks toward 12 and then elides, with the whole name on its hover. A law reason naming one of the
    five longest laws (the labor ministries) may elide its reading's third line, the whole reading on the hover. (e)
    *Twenty firms.* On a late save with twenty firms or more, scroll the expanded list in the window and full screen:
    note any hitch against the compact list (its rows out of view should cost nothing), and that each card's bars and
    chips sit at the same height as its neighbors'. (f) *Before a firm's first turn.* On a save from before the second
    pass, a firm not yet read shows "Not read yet." where Market Power and Boldness go, its chips' strength without a
    ceiling, and Standing without a drift, nothing out of place.

### Second pass: Dominance, chance, refusals and Reach (the owner, 2026-11-29)

216. **Size the Trade Advantage ends.** On a save made a year or more after this build, run
    `scripts/analysis/pa_save_scan.py` and read its two new lines: the raw trade advantage's spread (min, p10, p25,
    p50, p75, p90, p95, max) with the counts of firms at or above the upper end and at or below the lower (the scan reads the two from the checkout), and the raw world
    share's spread. Move `te_pa_reach_adv_lo` and `te_pa_reach_adv_hi` so that few firms read full (the owner: "full
    should be rare - it implies a lot of market power"), keeping par below a half. **Done once, 2026-11-29**, from a
    harness run a year on from a 1936 save (170 firms with a reading: 9 full at +0.20, so the owner set +0.30, which
    leaves 5); read it again after a long run, the lower end above all, which is still a first guess.
217. **The two hovers print the firm's own reading.** Hover a firm's Trade Advantage and World Share before its first
    turn on this build: both say "Now: not read yet." After its turn: "Now: +x% against par" (signed and colored) and
    "Now: x.x% of the world's supply". The ends read −10% and +20%, and par 33%. A quarter of the world's supply
    reads 50% of the World Share part.
218. **Chance in the goal's score.** A goal's hover on the firm's page shows "Chance this turn: ±x.x" only for a goal
    with any pressure, never more than 5 either way, and the bar is not cut short at its right end. Over ten years no
    firm goes back and forth between two goals year after year.
219. **A refusal's cost.** Refuse a petition for a charter and one for a suit: each hover gives the Connections line
    and the Grievance line with what each means, the firm loses 10 Connections and gains a point of Grievance, and
    Stand Aside does neither.
220. **Dominance is held by fewer firms.** After ten years on this build, the save scan's "firms seeking Dominance" is
    well under a half of the firms, and no other goal is held by more than about four firms in ten. Say which goal is
    the most common.
221. **Grievance fades.** Refuse two petitions from one firm, or take any two rulings against it, and note its
    Grievance on its page (2.0) and the Grievance term of its Boldness (+16). After its next turn it reads 1.9 and the
    term +15, and the page's Grievance hover and the Boldness bar's hover give the fade as 5% a year. A firm that never
    had one reads "None". Rescue a firm whose Grievance has faded below one: it reads "None" after, never a negative
    figure.
222. **A firm asks for a trade policy.** Under Protectionism, find a firm whose market exports its output (its page's
    trade readings) seeking A Friendly Law: once Free Trade favors it more than any law of its sector, its reason
    names Free Trade and its petition asks for it, the firms whose output the market imports stand against it and the
    exporters for it, and the end event names Free Trade. Take it up: the pledge is kept when Free Trade is enacted
    within two years. Under Free Trade a firm whose output the market imports asks for Protectionism. No firm asks
    for Isolationism, the Canton System or Sakoku. While Mercantilism is enacted from Protectionism, exporters back
    the side for it; enacted from Free Trade, against it.
223. **Equally favored laws are drawn.** On a save a year or more after this build, the roster's reasons show A
    Friendly Law's firms naming laws of several groups (labor associations, antitrust, economic
    system, children's rights, labor rights, trade), not the same two or three. A firm names the same law in its
    reason, its petition and its hover for the whole year between its turns, and a petition under way keeps its
    law after the firm's next turn.

### Second pass: the cartel suit's odds and pressing the court (the owner, 2026-11-29)

224. **The suit's odds before.** Under an antitrust law that forbids it, hover Bring Suit on a known cartel at Judicial
    Independence 50 (say strength 76, Connections 26): "Our chance as things stand: 59%", with Base 50, the case's
    strength +13, the firm's influence −4, our pressure +0 and "up to +20 more", then the line on Judicial
    Independence at 50%. Say whether the whole hover reads too long.
225. **The case's card.** After suing, the cartel's card shows "Our Chance in Court: 59%" and three buttons, No
    Pressure grayed. Click Pressure on the day you sue: it grays, and Pressure on the Courts appears among the
    country's modifiers at 100 authority. A month on, "Our pressure so far" reads about +1 and the up-to line has
    shrunk. Clicked a day later instead, it reads +0 after the first month and counts from the next. Heavy Pressure
    is grayed, with the free-authority line, while authority is short.
226. **Pressure counts by the months kept, each at its lowest level.** Switch Heavy Pressure on during the eleventh
    month and hold it: the chance rises by about a twelfth of the level's full figure. Switched on during the last
    month, it adds nothing. Set Heavy Pressure the day before a monthly pulse and No Pressure the day after, for three
    months: "Our pressure so far" stays at +0.
227. **The verdict.** At the verdict the modifier goes, the buttons go, and the ledger's chance is the card's last
    figure (less a regulator captured in secret, which the card never counted).
228. **No "−0".** Bring Suit against a firm at Standing 31 to 33: the hover says the move costs no approval, and no
    "−0 Interest Group Approval" line appears. Then watch the group's approval panel over the five years: as State
    Action Against Its Firm decays below half a point, note whether the panel prints "−0" again.
229. **The rule off, and the cartel lost mid-case.** Switch the rule off mid-case with Pressure on: the modifier goes;
    switch it on: it is back within a month, the months to the verdict are what they were when the rule went off, and
    the tally carries on. Grant the cartel a charter mid-case with Heavy Pressure on: within a month the cost is gone.
230. **A suit petition's Grant.** Its hover gives the chance as a number with the same terms.
231. **An AI government presses.** In an observer or probe run, an AI government with a suit running carries Pressure
    on the Courts at a level its free authority affords, and drops it when in deficit.
232. **The terms as concepts.** Hover each term where a label names it: Funds, Connections and Standing (the expanded
    row's three cells and the page's three meters), Market Power (the overview box, the expanded row, the page's
    heading and Hold and Reach under it), Boldness (the expanded row and the page's heading), Grievance (its line under
    the goals and Boldness's term), a holding card's Strength, Ceiling, Next Point and Upkeep, the posture line, the
    petition box's heading, the Abroad rows' strength and Trouble, the concession card, and the state card's Strength
    and Trouble. Each shows its concept, its figures read live (a ceiling of 40, Grievance's fade of 5%, a Restrained
    firm's point every 5 years). The hovers around them now give only the firm's figures: the currencies' "N of 100",
    Market Power's parts, Boldness's total and ladder, what Grievance adds to Boldness, each ceiling's own terms. Note,
    as in item 206, what the game shows where the link sits in a textbox with a hover of its own (the posture line,
    the petition box's heading, Grievance's line, the Abroad rows, a card's Strength and Ceiling, the concession
    card's lines): the word's concept, the hover, or both. And check the three that sit inside a hover (the compact
    bars, the chips, the view buttons): locking the tooltip should let the link open its concept.

### Second pass: what the reviews of 2026-11-29 changed

233. **Mercantilism only from a closed policy.** Under Protectionism no firm asks for Mercantilism; exporters ask for
    Free Trade. Under Isolationism or one of its variants, Mercantilism can be asked for.
234. **An AI stands aside from a law it would not enact.** An AI country's ledger shows a petition "left unanswered (a
    law its government would not enact now)": Child Labor Allowed without a Market Liberal ruler, say, or the Guild
    System after Corporatism.
235. **Forced market opening.** In a country that lost an Open Market war, no firm names a trade policy for five
    years, and Take it up on one already under way says it is no longer a law the country could move to.
236. **No petition for a law liked no more than the one being enacted.** While a law is being enacted, no firm
    petitions for another it favors exactly as much.
237. **An update keeps petitions and pledges.** Load a save from before 2026-11-29: after the first month, petitions
    and pledges under way are still there, and the reasons and ledger lines still name their laws, not "a law".
238. **Several rises while paused.** With 250 free authority, pause and set Heavy Pressure on one suit: another
    suit's Pressure and Heavy Pressure gray, and the line reads 50 free, counting today's changes. Note whether the
    Authority figure in the top bar changed before unpausing (it answers whether the engine counts a cost the same
    day).
239. **An AI's pressure.** An AI government at Judicial Independence 99 or more carries no Pressure on the Courts. One
    with two pressed suits carries one copy of the modifier, whose figure is their sum, in the month one of them
    reaches its verdict too.
240. **The rule back on resumes the state's actions.** Switch the rule off with a suit running, an inquiry under way
    and a firm barred from re-forming its cartel; wait a year; switch it on: each has as many months left as when
    the rule went off.

### Second pass: concessions (the Concessions track, Tasks C1 to C7)

A concession now stands on a legal basis its home holds in the host, read each quarter. For each quarter its upkeep
is paid, its host pays it a subsidy through a budget line (a trading post earns frontier trade instead); it draws
investment to its state by construction efficiency, and it decays once its basis goes. A firm can petition for
investment rights, and Corporate Concessions licenses one firm. These items replace item 120's yields: a concession
no longer speeds its firm's Funds or raises throughput. Every figure is a first guess; § Self-checks has the track's
four lines.

250. **A subject's concession.** A firm's concession in a state of its home's subject: its card and its home's Abroad
    row read "Basis: Subject", and the row's hover and the card's ceiling hover give +20 to the ceiling for it (a
    Tolerated firm whose home has an interest in the region: 40 + 20 + 4 = 64).
251. **A first-version concession with no basis.** Load a save from before this branch with a concession where its
    home holds no basis (three of the owner's four: Middle Egypt, Blue Nile, Virginia). At its first quarter both
    ledgers read "loses the legal basis for its concession in <state>" once, and not again at the next quarter,
    and its home's player gets "<firm> Loses Its Legal Basis". The card's head reads No Basis, the home's row
    "Basis: None. It is owed no subsidy.", and the hover on that line lists what would give one (Investment
    Rights, Corporate Concessions, the host as a subject, a power bloc, Globalization). Each quarter it buys no
    points, is billed no upkeep and loses 1.25 strength, and at the first quarter its Trouble rises by 30, other
    things equal. Once its Trouble reaches 60 its firm can still petition for protection (item 135).
252. **A regional headquarters abroad.** A firm with a regional headquarters in another country's state where its
    home holds a basis, seeking Cheaper Inputs or Dominance with Funds to spare (the console can set its
    `te_pa_funds`): its next concession opens in that state, even where a state elsewhere would cost less, and no
    state keeps a `te_pa_cn_rhq_of` after its search. No self-check reads `every_scope_regional_hqs`' `state` link
    (plan P10), so this is the only check of it.
253. **Concession Subsidies on the host's budget.** A host with a paid foreign concession on a basis: from its next
    quarter its budget's expenses carry a "Concession Subsidies" line, and the Budget Breakdown's Energy and
    Industry Programs row includes it. The line's weekly figure is the sum of "Its subsidy costs this country £… a
    week" over the foreign rows of its Abroad section. The host's line is set at its own quarter and its firms'
    figures at theirs, so after a change the two can differ for up to a quarter. Read the `cn_privilege_cost` line
    first.
254. **Privilege on the firm's page.** A concession under Investment Rights in a state where its home's investors own
    levels of the firm's building types: the card's Privilege a quarter is 13 times the Abroad row's "Privilege £…
    a week", and its hover gives the multiples (0.75, rising to 1.50 at four levels owned). With enough levels
    behind it (two, or four for a Restrained firm) "Pays for Itself" shows beside the basis: the
    firm keeps it with its Funds at 0, and retrenchment never stops paying for it. A year on, the Funds section's
    Concessions income line is about four quarters of it.
255. **A basis that ends.** Cancel the Investment Rights treaty under item 254's concession: at its next quarter both
    ledgers read "loses the legal basis…", the card's head reads No Basis and its Privilege row hides, and at the
    host's next quarter its Concession Subsidies fall by that concession's share, or go if it was the only one.
    Sign the treaty again: "regains a legal basis…" at the next quarter, which pays the subsidy again.
256. **An unpaid quarter.** A firm short of Funds before its quarter (the console can set its `te_pa_funds` to 0)
    with a concession that does not pay for itself: after the quarter its card shows Unpaid for the subsidy, the
    Abroad rows read "Unpaid: it is owed no subsidy this quarter.", the host's state card shows Unpaid in its Cost
    a Week cell, the concession loses 1.25 strength, and at the host's next quarter its Concession Subsidies fall
    by that concession's share. A concession that pays for itself is paid in the same quarter, Funds at 0 or not.
257. **A quiet concession seen by its host.** A concession its firm keeps quietly (item 142): on the host's Abroad
    section and state card it reads "A Foreign Firm", "Basis: Undisclosed" and its subsidy's cost a week, with no
    Construction figure and neither the firm nor its home named, and the host's Concession Subsidies include it.
    On its firm's own page no concession row shows it, and a year on its subsidy is in the Funds section's
    Earnings line, not Concessions.
258. **A trading post.** A concession among a decentralized nation's people: its card reads "Basis: Frontier" and
    Frontier Trade a quarter (half its upkeep), its home's Abroad row "Frontier Trade £… a week, new money.", and a
    year on its firm's Funds section has a Frontier Trade income line of about four quarters of it. No budget pays
    for it, and it shows no Construction. One kept quietly earns nothing.
259. **The draw on the state card.** For a concession that draws (on a basis, not kept quietly, in a country), its
    host's state card shows Construction +N%, N being its strength over 100 times 20 (+10% at 50); the hover names
    its building groups, and the state's "<company> Concession" modifier carries the same construction efficiency
    lines. A building of those groups queued in that state goes up faster than in a like state without one. A
    nuclear plant in a state with a Rosatom concession at 50 reads +10% from it, not +20% (Power only, not Clean
    Power as well). A Disney concession shows no Construction. Trouble and Cost a Week sit on the line under it.
260. **The petition for investment rights.** A firm seeking Cheaper Inputs or Dominance whose best site has no basis
    (its `te_pa_cn_ask` set after a search) petitions at a later turn: the ledger reads "petitions the government
    for investment rights in <host>, to open a concession in <state>", the petition box reads "investment rights
    abroad, to open a concession", and the host's player sees "A Move Abroad" with its notice naming our country.
    Answer it once from the box's Grant and once from `te_pa.160` (its picture, the title "A Petition for Rights
    Abroad", text naming the host and the state, "Take it up" first). Grant's tooltip gives three years and the 10
    Connections. After a Grant the firm's page shows the pledge's line under the law pledge, its months counting
    down, and six months before the deadline "Rights Pledged to <firm> Fall Due" arrives. Let one pledge run out:
    "Rights Pledged to <firm> Not Obtained", Grievance +1, Connections −10 and the "break its pledge of rights"
    line. For another, sign the treaty: the next month the "keep its pledge of rights" line, Connections +10, and,
    with the Funds, the concession opens that month (line 120).
261. **An AI government signs the treaty.** In a long game with the rule on, the `rights_treaty` line appears. With
    OK, the host's diplomacy panel shows an Investment Rights treaty with the home, and the home's ledger reads
    "has the government sign an investment rights treaty with <host> for its concession in <state>", then the "keep
    its pledge of rights" line the next month. Say how often AI governments do it.
262. **Corporate Concessions in the treaty window.** With the rule on and Corporate Charters researched, draft a
    treaty: Corporate Concessions is listed, and its picker lists the receiving country's firms (in a war goal, the
    holder's). The short description names the receiving country by its adjective, the effects tooltip shows 75%,
    and with the granting country under Isolationism or in an embargo with the other the ratify tooltip says it
    must be open. Once in force, the named firm's concession there reads "Basis: Corporate Concessions" with +10 on
    its ceiling, and another firm of the same country in the same host reads its own basis. In force, the article
    is not frozen (until the review's fix it froze at once). Have the host adopt Command Economy: the article
    freezes within a month; say whether the concession still reads Corporate Concessions while it is frozen.
    The logs hold no line on the AI block's `company_input_filter`; read the `cc_names_firm` line, and say whether
    an AI proposes the article naming a firm.
263. **The rule off with subsidies on a budget.** Switch the rule off while a host pays Concession Subsidies:
    within a month the line is gone from its budget and from the Budget Breakdown's Energy and Industry Programs
    row. Switch it on again: the line returns at the host's first quarter after each concession's firm has had its
    own. A firm holding a pledge of investment rights at the switch keeps it, its `te_pa_rp_until` later by the
    months off.
264. **An embargo closes the host.** With a concession under Investment Rights in a host, start an embargo between
    the two (either side): the concession stays, "Basis: Investment Rights" and paid, but no firm of its country
    opens a new concession in that host while the embargo lasts, and a concession there under Globalization reads
    No Basis at its next quarter.
265. **A lost basis frees its firm's place.** A firm with two concessions, one of which loses its basis (cancel
    the treaty under it): at its next quarters it may open a third where it has a basis and the Funds, since only
    concessions with a basis count toward its two. The one with no basis adds no Involvement (the diplomatic lens's
    figure in its region stops rising) and, as a trading post whose home gives up its colonial affairs law, its
    "<company> Trading Post" leaves the home's colony state. Its firm's next petition for investment rights names
    that concession's state, not a new site.
266. **An AI government that cannot deliver stands aside.** An AI country's firm petitions for rights in a
    player's state, or in a host it is at war with: its ledger reads "has its petition for investment rights for a
    concession in <state> left unanswered (no investment rights treaty it could sign with the host now)", and no
    treaty is offered to the player. An AI home holding a pledge whose host is an AI tries the treaty each month:
    say how many pledges an AI home keeps against how many break.
267. **Take it up's hover when a basis stands.** Declare a petition, then sign the Investment Rights treaty with
    its host before answering: the box's Take it up and `te_pa.160`'s option say "We hold a legal basis in <host>
    already, so the pledge is kept at once", not three years; the click gives the 10 Connections and, with the
    Funds, the concession opens that month. The error log holds no new line from hovering it.
268. **A quiet concession with no basis.** A concession kept quietly (item 142) whose basis ends: its host's
    Abroad row reads "Basis: Undisclosed" and its Cost a Week cell shows the cost, never "No Basis".
269. **Corporate Concessions ends with its firm.** With an article in force, disband its named firm (the console)
    or let it pass to another country: at the next update the article breaks, and the receiving country's
    upkeep for it stops. With the rule off, an article whose firm still stands stays in force. In the treaty
    window, a draft with two Corporate Concessions articles to an AI receiving country: its acceptance rises little
    for the second.
270. **An old ledger line keeps its host.** After a petition for investment rights and a signed treaty (item 261),
    let the state pass to another country: the old lines still name the host they were about.
271. **An AI host names the cost.** In a long game with subsidies paid in AI hosts, look for an expulsion declared
    "over what its subsidies cost the country"; say whether any comes, and how often.
272. **Legal Basis and Subsidy as concepts.** Hover the concession card's "Basis:" line and each Abroad row's
    second line: "Basis" opens Legal Basis, with the ceiling's +20 and +10 and the no-basis +30 Trouble read live;
    each basis hover's heading carries the same link, and its body says only which basis stands. Hover the card's
    Subsidy (or a trading post's Frontier Trade) cell, Pays for Itself, the state card's Cost a Week, the Funds
    section's Concessions and Frontier Trade lines and the Abroad rows' subsidy figure: each opens Subsidy, with
    75% rising to 150% at 4 levels and the trading post's 50% read live. The hovers beside them now give only this
    concession's figures (its pay a week and a quarter; Pays for Itself, its pay against its upkeep). As in item 232,
    note what the game shows where the link sits in a textbox with a hover of its own (the Basis line, the cells),
    and lock the basis hover to check that its heading's link opens the concept.

### The firms in the law tooltip (2026-11-29)

The owner asked: "Is it feasible/possible to inject into the law enactment tooltip such that private actor's opinions
on passing laws shows there?" The player's own law tooltip (`FancyTooltip_Law`, generated by `gen_law_effects_gui.py`)
now has a Firms block after Movements and Agitators (private_actors.md § Politics at Home, "The law tooltip"). Play a
country with several firms in different sectors (a 1900 Germany, Britain or the United States), the rule on.

273. **The hovered law reaches script.** *Seen 2026-11-29* (a harness session on a copy of a 1936 save, as Byzantium): Laissez-Faire in force read "For: 7" over Peloponnese Metals, Eastern Thrace Fabrics and East Roman Home Goods with their Market Power, Regulatory Bodies in force "Against: 7" over the same three, and `error.log` held no line from the block; the names came through `ExecuteTooltip` with no scope header. Still to see: a law with firms on both sides. Open the change-law panel of a covered group (Antitrust, Labor Rights, the
    Economic System) and hover a law you are not enacting, and your law in force. After Movements and Agitators:
    the title "Firms:", then "Firms in favor: N" and "Firms opposed: N", each over up to three of your firms with
    "(Market Power N)" beside each (item 669; the session above read the old wording, "For: 7"). A side with no firm
    is left out. Note `debug.log` and `error.log` while
    hovering: no line naming `te_pa_tip_law` or `type`. A scope of the wrong type would show there as about one line
    an evaluation from the readers' guard (`exists = scope:te_pa_tip_law.type`, the outer limit of each
    `te_pa_gen_tip_*` in `te_pa_gen_values.txt` and `te_pa_gen_effects.txt`), with no block: the case below. Check
    one count: enact the law, and after the next quarter the tab's Politics section gives the same number of firms
    on each side. **If the block never shows on any covered law**, the tooltip's `AddScope( 'te_pa_tip_law',
    Law.MakeScope )` does not arrive in script as a law (with `law_tooltip` OK, the script half is sound): set
    `FIRMS_ANY_LAW = False` in `gen_law_effects_gui.py`, rerun it and `organize_loc.py`, and the block keeps only
    item 274's level. If the counts show but no names do, the scripted GUI's saved scope is the part that fails:
    drop the names' textboxes (`_names`) from `firms_block` and keep the counts.
274. **The law being enacted.** *Seen 2026-11-29* (the same session, Workers' Protections being enacted, its sides open after the firms' turns): "Against: 7, £1.32M put in openly" over the three largest spenders with their money, after Movements and Agitators and before the divider, so the reused Politics lines find their country in the tooltip. Still to see: a side with firms and no spender (its three largest by Market Power), and the days between an enactment starting and its sides opening. Enact a covered law that splits your firms. Once its sides open (the next quarter,
    or a firm's turn), its tooltip gives "Firms in favor: N" and "Firms opposed: N", each with "Money given openly:
    £X" under it once a firm on that side has given some (item 670), and under each the firms that have put most in
    openly with their sums: the same figures as the tab's Politics section,
    which now counts the firms from the day the sides open rather than from the first spend. A side on which no firm
    has put money in yet names instead the three with the most Market Power, as item 273 does (with `FIRMS_ANY_LAW =
    False`, it shows its count alone). Before the sides open, the block is item 273's. If the firms' lines print a
    raw key or nothing while the Politics section prints them, the block's `datacontext = "[GetPlayer]"` does not
    give the lines their `Country`: give the tooltip lines keys of their own that read `GetPlayer`.
275. **Three names, most Market Power first.** *Seen 2026-11-29*: with seven firms on a side, three names, 42, 38 and 37, in that order. On a law where four or more of your firms stand on one side, three
    names show, ordered by the figure beside them, and "and N more" under them gives the rest (item 670). If every firm on the side is
    listed, `max` is not honored in a tooltip's walk: name the three by position instead (three `ordered_company`
    with `position` 0, 1 and 2, each behind `te_pa_side_top_one`'s count guard). If they are out of order,
    `order_by` is not honored there; note it, the names alone still say who is on the side.
276. **Hidden otherwise, and gone with the rule.** *Seen in part 2026-11-29*: Presidential Republic's tooltip had no block and no blank line, and the frame rate with a covered law's tooltip up was about 80 against 100 with none. Not seen: the rule switched off, an observer, another country's law. Hover a law of a group the firms ignore (Governance Principles), a
    covered law with no terms (Restricted Child Labor), a law no firm of yours has a stance on, your trade policy in
    force (a firm's stance on a trade policy is on the move to it, so the one in force reads 0), another country's
    law (its National Info), and, after switching the rule off mid-game, any covered law: each tooltip is vanilla's,
    with no blank line where the block would sit. While hovering a covered law on which your firms stand on both
    sides, in a large late-game country, the frame rate is not noticeably lower than over an uncovered law. Each
    frame the block costs up to eleven passes over your firms (the gate, each side's gate and count line, each side's
    names, and since 2026-12-04 the four passes of the "and N more" lines; item 674), each behind a ladder of up to 51
    comparisons on the law's type; an uncovered law still runs the gate's
    ladder, with no pass. If it is noticeably lower, note the two frame rates: the counts can be stored at the
    month as level 1's are, or level 2 dropped (`FIRMS_ANY_LAW = False`).
277. **A petition abroad says where.** A firm of yours petitions for investment rights (or for protection of a
    concession): the petition box, the yellow and red alerts and the declaration notice name the state and, while a
    foreign country holds it, that country ("investment rights in Egypt, to open a concession in Lower Egypt";
    "protection of its concession in X, under the government of Y"; a trading post "at X, on the frontier"). Open
    another country's Private Actors tab while its firm petitions: its box names the place too. Note any blank name,
    which would mean `GetPlayer` or `Country` inside the custom loc's keys does not reach the move's target.
278. **The Move Abroad alert only for the parties.** As a country with an interest in the region that is the rival
    or ally of a petitioning firm's home or of the host, but neither of them: the feed notice comes, and no "A Move
    Abroad" alert sits on the top bar. As the host of the same petition: the alert stays for the six months. A mark
    written before the change (a save from 2026-11-30 or earlier) loses its alert on a bystander at once and keeps it
    on the host.

### The QoL pass: trends, the Watch line, standing orders and cross-links (2026-11-30)

Holding trends on the cards, a Watch line on the firm's page, the tab's Standing Orders and arrows to states, laws
and firms (private_actors.md § Strength's "The trend", § The Window's "The Watch line" and "Cross-links", § The State's
Actions' "Standing orders"). Play a country with several firms and a cartel the law forbids (a 1900 Germany or the
United States under Antitrust Enforcement), the rule on, for a year or two.

279. **The trend beside the ceiling.** On a firm's page, each holding card's strength row reads "Strength N", the bar,
    "Ceiling N" and at its right a trend: "+N/yr" while it buys points, "-5/yr" while it is unpaid or above its
    ceiling, "Steady" at its ceiling. A card in its first quarter on this build shows no trend. Check one figure: a
    holding at 30 under a ceiling of 60 that reads "+8/yr" is near 32 a quarter later. A concession's row on the
    concessions' card reads the same, and a concession losing to a rival reads its rival's take in its trend. The
    hover explains it. Note any cell that spills past the card's edge.
280. **The Watch line.** On a page whose firm is near a line: "Watch" and a line an item. Look for at least one of: a
    goal trailing by 10 or less ("trails its goal ... by N"), its next turn often changing the goal; a cartel the
    state knows of whose Market Power has fallen below 50 ("Its cartel ends below Market Power 45, and the firm is at
    47"), which ends a quarter after it falls below 45; a failing firm one turn from its petition for relief; a
    concession at Trouble 50 or more. A secret cartel never shows. A page with nothing near a line shows no Watch.
    The goal and concept links open on hover as the goal cell's do.
281. **Bring Suits on a standing order.** Set Bring Suits to At 60% on the tab's Standing Orders panel (the button
    in force grays). Within a month, every firm that is not Favored with a known cartel the law forbids, whose Bring
    Suit hover gives 60% or more, is in court: the cartel's card shows the case at No Pressure, the ledger's line
    ends "by standing order", and the backers' approval and the seat's radicals move as Bring Suit's would. A
    Favored firm, one shielded by National Champion Exemption and one immune after winning are left alone. Off stops
    new suits and leaves running ones.
282. **Oversight on a standing order.** Restrain two firms and set Oversight to On. Within a month each is under
    inquiry (the page's "under way" line), each with a ledger line "by standing order"; one with a known cartel under
    a law with a regulator is audited too. Its Inquiry button grays with "It is not under standing oversight". A
    year later each inquiry is renewed in the month it ends. Tolerate one: its Inquiry button opens again.
283. **An arrow to a state.** On a page, click the arrow beside the headquarters, the works, a foundation's,
    laboratory's or company town's "In X", or a concession's state: the window closes, the state's panel opens and
    the map moves to the state. The same from an Abroad row on the tab, where the tab stays open. Note which panel
    tab the state panel opens on.
284. **An arrow to the laws.** Beside "Enacting:" in the tab's Politics section and the page's law being enacted:
    the Politics panel opens (its default tab). Note whether it shows the law being enacted; if not, the panel's
    laws tab name is the follow-up. Another country's tab in National Info shows no law arrow.
285. **Another country's firm, read-only.** On your own tab's Abroad section, click the arrow beside a foreign
    firm's concession in one of your states: the Private Actors window opens on that firm, with a line "A firm of X,
    read-only" over its page, its figures, holdings and Watch line, and no posture buttons, no action buttons and no
    petition box. Its concessions' card lists its own country's concessions. Click one of your own firms at the left:
    your firm's page returns, with its buttons. The same from a foreign concession's line on your state's card, and
    from a firm's line on another country's state's card. Another country's tab in National Info shows no arrow beside
    any firm. Note `error.log` and `debug.log` while the page
    shows: a line naming `te_pa_view_cap` or `te_pa_view_rows` would mean the stored capital's country or the list
    does not reach the window (fallback: open the company's own panel instead). A firm dissolved while its page is
    open leaves the window's right side blank, with no log line.
286. **Our own firm from a link.** The arrow beside one of your own firms in your Politics section opens its page
    with its buttons, as the roster's arrow does.

### The third pass: investment rights through an overlord, asks within reach (2026-11-30)

A firm's petition for investment rights reads the overlord's grant, asks the country that can grant, prefers asks
within reach, and says what would meet it (private_actors.md § Legal Bases and Subsidies, "The third pass's rights
track"). Play a great power of the mid twentieth century with private ownership, several firms and investment rights
in another great power that has puppets (the owner's case: rights in Russia, a firm that wanted Iraq, Russia's
puppet), the Private Actors rule on, for two or three years.

287. **The overlord's grant is a basis.** Where you hold investment rights in an overlord, a concession or a candidate
    site in one of its puppets has a legal basis: the Abroad row's "Basis:" reads Investment Rights, and its hover
    names the overlord ("The host's overlord, Russia, has granted ..."). No firm of yours petitions for rights in that
    puppet. `debug.log` holds `TE_SELF_CHECK OK rights_overlord_basis` with the host and the overlord. A BROKEN line,
    or a petition for rights in the puppet, would mean basis 2 misses the overlord's grant: note the host, the
    overlord and the line.
288. **A puppet's rights are asked of its overlord.** A firm of yours petitions for rights in a puppet whose overlord
    has granted you none: the petition box reads "investment rights in <puppet>, which its overlord <overlord>
    grants"; the end event's description names the overlord as the one the treaty would be with. A petition naming the
    puppet alone, or a blank name, would mean `GetTopOverlord` does not resolve in loc.
289. **The reach in the box.** While a petition for rights stands, the box shows "Reach:" and a word: a weak
    country below your rank reads Within Reach; a great power, Outranks Us or Sheltered by Its Own Power Bloc; a
    major power in another great power's bloc, Sheltered by <the leader>; a country whose capital's region holds none
    of your interest, No Interest in <region>. Each word links its concept. Hover the line: who grants, and the four
    ways (a treaty, which a play can force; a subject; your bloc's Foreign Investment; Corporate Concessions).
290. **The end event says it.** When the six months are up, `te_pa.160`'s description ends with one sentence of the
    reach (the same word as the box's). For a puppet, the description names its overlord, and Take it up's hover
    names the overlord's treaty.
291. **Asks within reach first.** Over a few years, the firms' petitions for rights go mostly to countries below
    your rank or unsheltered; a petition for rights in a great power or a sheltered major power comes only from a
    firm whose goal reads 80 or more on its page (the floor), or to restore a concession it already holds. A ledger
    with many petitions for rights in great powers from firms below 80 would mean the floor does not hold.
292. **The month's slot.** With two firms ready to petition in the same month, one for rights in a sheltered major
    power and one for a law or a tariff, the other petition is the month's (the rights petition's rank is its goal
    score times its reach).
293. **The pledge on the firm's page.** Take a petition for rights in a puppet up: the firm's page shows "The
    government's pledge: a legal basis in <puppet> for <state> within N months, through its overlord <overlord>.
    Reach: <word>", and its hover lists the ways with the overlord named. A month later the line still reads (the
    page reads the pledge's monthly copy). Sign Investment Rights with the overlord: the pledge is kept the next month
    (ledger line 162).
294. **The overlord is told.** As a country with puppets, while another country's firm petitions for rights in one
    of them: the feed notice reads "... asked its government to obtain investment rights from us for <puppet>, our
    subject ...", and the Move Abroad alert sits on your top bar for the six months. As the puppet (a second game, or
    an observer), the notice names the overlord as the one the treaty would be with.

### The third pass: the campaign for a law (2026-11-30)

A firm campaigns for a law until it would probably pass and would not stir unrest, and only then petitions; a country
hears one petition for a law every five years; a Labor Peace firm leaves out a law a movement opposes; a campaign's
money backs a movement or works against one (private_actors.md § Politics at Home, "The campaign for a law", and §
The Workforce). Play a country with several firms in the twentieth century under a law that lets firms spend on
politics (a 1900 United States or Germany), the rule on, for ten years or more; a technocracy too, for the movement
money without elections; and one country under Command Economy for item 307.

295. **A campaign, not a petition.** A firm seeking A Friendly Law (or Labor Peace, or Cheaper Inputs asking for
    Antitrust Enforcement) whose law is below 25% to advance, or not 10 points likelier to advance than to stall,
    shows, under its goal on its page, "Campaigning for <law>: N% to Advance, M% to Stall; petitions at 25%, 10 points
    above its chance to stall." with what holds it, and the ledger reads "begins to campaign for <law>". Check both
    figures against the law's Advance and Stall in the Politics panel's enactment preview (the page reads them at the
    firm's last turn). The law's arrow opens the Politics panel. The hover names the movement with most support
    against the law and its mood in vanilla's words. A law likelier to stall than to advance (Free Trade in 1836
    Britain: 25% and 36%) says it would stall too easily.
296. **A movement that would turn to unrest.** Where a movement against the law has 10% support or more and 25%
    activism or more, or is insurrectionary, the page says so and no petition comes even
    once the chance reaches 25%. Note whether the line ever shows for a movement the Politics panel shows as Passive.
297. **The petition once ripe.** Within a turn of the chance reaching 25% (with the movement quiet, 40 Connections and
    no other petition under way), the firm petitions; its campaign line goes without a line of its own, and the
    petition's line follows. The petition box and the end event give "If enacted now: N% to Advance, M% to Stall" and
    its strongest opponent with its mood; check them against the enactment preview. Answer it.
298. **One petition for a law every five years.** After that answer, however given, no firm of the country petitions
    for a law for five years: a campaigning firm's page says "The government heard a petition for a law within the
    last 5 years: N months to wait." A firm seeking A Protected Market still petitions for a tariff in that time, at the
    usual twelve months apart.
299. **Labor Peace leaves out a law a movement opposes.** In a country with a labor movement of 5% support or more
    against Combination Acts, a Labor Peace firm does not campaign or petition for Combination Acts; it campaigns for
    another labor law it favors, or with none it keeps to welfare, its company town and arbitration. Where labor is
    weak it may campaign for Combination Acts, and petitions only once ripe.
300. **Issue #2169.** While a labor law is being enacted, a Labor Peace firm asks only for a labor law it favors more
    than that one. Two Labor Peace firms of the same sector, with tied laws, name different laws in some games.
301. **The campaign's lines.** The ledger reads "ends its campaign for <law>" when the goal or the law it names
    changes, and "sees <law> in force and ends its campaign for it" when the law passes another way. Enact a
    campaigning firm's law: its page says the campaign waits on the enactment, no "ends its campaign" line comes
    while it runs, and the "sees <law> in force" line follows once it passes. Enact another law the firm favors as
    much: the page says it waits while that runs, and the campaign goes on afterwards with its months unbroken.
302. **Movement money.** Outside an election campaign, a campaigning firm with Funds gives to the movement that stands
    for its law, or spends against the one against it: the ledger reads "gives £N to the <movement>" or "spends £N
    against the <movement>", a firm's newer line of the same kind rewriting its older one. The tab's Politics section
    shows a row a movement, "The <movement>: +N% support from firms' money" (signed). All Modifiers shows "Money from
    Firms: <movement>", and a state's pop attraction for the movement in its tooltip names it. Note the figure after a
    year of spending, and whether the movement's support has moved. No firm gives to an insurrectionary movement, and
    no money line names a cultural or a religious movement (majority or minority): its money goes to patronage.
303. **Money for and against cancel.** Two firms on opposite sides of a law leave the movement's row near the
    difference of their money. A firm with a press alternates for and against where both movements are found.
304. **Momentum first in an election campaign.** During an election campaign, a campaigning firm's money buys a
    party's momentum, as before, and no movement line appears that year.
305. **Secret movement money.** Under Donation Limits or Publicly Funded Elections, part of the money goes in secret:
    the secret line names no firm. When the firm is exposed, the movement's row falls by what its secret money bought,
    and its secret lines now name it. Under Publicly Funded Elections every campaigning firm's page reads the same on
    money, bold executive or cautious.
306. **The rule off and on.** Switch the rule off: the movement money modifiers go, the Politics rows go. Switch it
    back on: they return at the next quarter, and a campaigning firm's page gives the months of the country's wait it
    had left.
307. **Once private ownership has ended.** Under Command Economy (and under Cooperative Ownership), no firm campaigns
    or petitions for an economic system law or a labor law; a firm seeking A Friendly Law may campaign for another
    law (an intellectual property or a resource transition law), its page saying "Private ownership has ended here, so
    it spends nothing on the campaign and presses through its Connections alone.", and no money line follows.
308. **The royalists' names.** Where a Royalist or an Absolutist movement stands against a law, the page, the
    petition box and any money line name it "Royalist Movement" or "Absolutist Movement", not a raw key.
309. **The self-checks.** Read `debug.log` for `TE_SELF_CHECK OK|BROKEN law_camp_chance` (after ten campaigns
    begin), `law_camp_chance_enacting` (after five campaign readings while the country enacts another law) and
    `law_camp_mv_modifier` (a month after the first movement money modifier); § Self-checks gives what each means and
    the fallback. Read in game on 2026-11-30 (1836 Britain, Census Voting being enacted): Free Trade still read 0.24 to
    advance and 0.35 to stall, Right to Associate 0.30 and 0.19, so the enacting line should read OK.

### The third pass: Favor (items 310 to 329)

310. **Favor on the row and the page.** With the rule on, a firm's compact row has four short bars, the fourth Favor;
    its hover gives Favor of 100 and the year's earned, petitions met, spent, lost and faded. The expanded card's head
    shows "Favor N" right of the name (the name shrinks toward 12 before it elides), and the page's currencies end with
    a Favor meter and its five figures. Every figure 0 until something earns it.
311. **A law it wanted.** Enact a law some firms are for (the Politics section's "for" side). When it passes, each of
    them gains 15 a point of its stance (5 before 2026-12-01), and the ledger has one line from the largest of them ("counts X, now in force,
    in its government's favor, one of N firms that do"). Repeal and re-enact a law of the same group within ten years:
    no second earn.
312. **A trade policy.** The same with a trade policy a firm is for: it still earns, though its stance reads 0 once
    the policy is in force (the stamp taken while it was enacted).
313. **A tariff its way.** Raise the import tariff on a firm's output (or lower one on its input) through the Tax
    Code. At its turn a year on, still raised, it gains 5 and a line names the good. Toggle the tariff off and on
    within ten years: no second earn. Under a trade policy that collects no tariffs, nothing.
314. **A petition met.** Take up a petition for a law. Its answer's hover says "Favor N when the pledge is kept: twice
    the N/2 the same law earns it unasked". Nothing changes at the answer; when the law comes into force the firm gains
    the double and a line "counts its petition, met, in its government's favor: Favor +N". The settlement pays it
    nothing more for that law.
315. **The other petitions' answers.** A tariff petition's Take it up (10 at its five years held), a rescue (40 at the
    relief line's natural end, or 40 for a rescue's tariff), Back abroad (40 at its ten years), rights (24 when the
    basis stands), a charter (30 at once) and a buyers' suit (10 at once): each answer's hover states it (the figures
    since 2026-12-01). Refuse says
    "Favor -10, never below 0"; Stand aside "no change either way". The review's fixes: Back abroad over a concession
    lost meanwhile pays nothing at ten years, only when the redress is kept (broken, -30 and nothing else); a Back
    whose concession was already gone, with no redress, records nothing. A firm whose rights petition is before you
    when the basis appears gets no unasked 12: Grant then pays 24, never 36. With a standing order suing two cartels in
    one month, each suit's line names a buyer of its own good.
316. **Losses.** Break a pledge (let a law pledge's deadline pass, or End the Relief Line early): -30, the End the
    Relief Line hover saying so first. Bring Suit, Levy on Rents, Close the Press, Send Troops or Break the Town: each
    hover says the firm's Favor falls by 5, and it does.
317. **Fade and Favored.** A firm at Favor 40 that the government has not earned or spent Favor with for ten years
    holds 39 a turn later (item 774 has the rule of 2026-12-07). A Favored firm below 20 gains 1 a year; at 20 or more,
    nothing.
318. **The Favors card.** On a firm's page, after the state's actions: "Favors", its Favor, and four buttons, Ease the
    Cartel and Stand Down, Back This Law and Back the Groups in Government, each its price and the firm's Favor on its
    hover, greyed with a reason a condition. "Back the Groups in Government" fits its button.
319. **Ease the Cartel.** On a firm with a known cartel and the Favor: the hover's price lines name the antitrust law
    in force ("Under Freedom of Contract its cartel is lawful, a right it gives up: +50%"); with a charter, +100% more;
    under Trust Busting, -25%. Under Dirigiste Policy a firm not Favored is priced as lawful too ("whatever posture we
    give it"), so switching its posture does not change the price. A chartered cartel near full strength costs 100,
    the hover saying the price is held to Favor's most. Click: the next quarter the cartel's throughput cut is gone from the country's
    modifiers (the building's throughput breakdown), the card says "Its cartel eased: N months left", the cartel's
    strength and upkeep stand, and five years later the cut returns with a line. Dissolve the cartel meanwhile: the
    ease ends with a line, no refund. Read the `favor_cartel_eased` line in `debug.log`.
320. **Stand Down.** Enact a law a firm is against: Stand Down costs 10 or 20 by its stance (no law named); a cartel
    firm that favors a law threatening its cartel is offered it too, at 20, the hover saying its cartel is threatened.
    After it,
    the firm stalls the law no more and puts no money against it, open or secret, for this enactment; the card says
    so. A new enactment frees it.
321. **Back This Law.** On a firm against the law being enacted: the price grows with its stance (+200% or +300%).
    Click: it stands down, the law gains a speed (unless a firm sped it within the year, said in the hover), and its
    campaign money goes for the law (the Politics section's "for" side). Under Publicly Funded Elections with a
    cautious executive the hover says "No money: ... its cautious executive will not risk for us" and the speed still
    happens. Under Donation Limits with a cautious executive whose room is used up: "No money: ... its room to give
    openly is used up", not the Funds line. A firm for the law whose money and speed cannot go: the button greys
    ("Backing the law would do something"). With part of the money secret, the price line says "+N%" with N the
    secret share.
322. **Back the Groups in Government, outside a campaign.** The hover says "<firm> spends £N of its own money: the
    <group> gain political strength" and "None of it goes to the treasury", naming the largest group in government.
    The treasury does not move; the group's patronage modifier rises; the ledger line names the group. A year before
    it can be asked again.
323. **Back the Groups in Government, in a campaign.** The hover names the governing party ("the <party> gain
    momentum"); the party's momentum rises; the ledger line names the party's largest member. Note whether the group
    and party names print in the hover (`SCOPE.gsInterestGroup('te_pa_cm_ig')`, `SCOPE.sParty('te_pa_cm_party')`): a
    blank name means the hover's saved scopes do not reach the loc (fallback: the button's row loc reads the groups
    from the country).
324. **The money under each Electoral Finance law.** Under No Campaign Finance Laws or Unregulated Donations no secret
    share and no risk line. Under Donation Limits with a bold executive past its room: "+N% ... would go in secret" and
    the red risk line naming -5 and -10; under Publicly Funded Elections all secret, the price doubled. A cautious
    executive under Donation Limits gives only its room, under public funding nothing: the button greys.
325. **The scandal.** Ask for secret money, then expose it (an Inquiry, or wait for the yearly roll): the ledger says
    "is exposed giving £N in secret campaign money at its government's request", the country takes "Money We Asked of X
    Exposed" (-5 or -10 legitimacy for five years) and a notice. A second exposure replaces the scandal, never two.
    Change the Electoral Finance law between the ask and the exposure: the size is the law it was asked under.
326. **Private ownership ended.** Under Command Economy or Cooperative Ownership, Ease the Cartel and Back the Groups
    in Government grey with one reason, "Under <law> our firms keep no money of their own"; Stand Down works; Back
    This Law says "No money: under <law> it keeps no money of its own" and costs its base. An eased cartel's ease ends
    with a line at the next quarter when the law arrives.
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
329. **Logs.** With the card open and its hovers up, `error.log` shows no line naming `te_pa_fv_`, and the answer
    hovers raise none.

### pa4: Invest Here, Keep the Peace and the company town's employment term (items 365 to 379)

Design: `docs/superpowers/specs/2026-11-30-pa-favor-requests-design.md`; how it is built: `private_actors.md` § Favor
and § The State Card.

365. **The state card's section.** With the rule on, a state of yours shows the Private Actors card at the foot of its
    Overview even with no holding there: "Ask a Firm to Invest Here" and "List the Firms". A foreign state's card has
    no such section; an observer sees none.
366. **The list.** Click "List the Firms": one line a firm of yours that could build one of its building types there
    now (its icon, its name, its Favor, "Invest Here"); a state where none could says so. "Close the List", or listing
    another state, takes it away. Check the lines against the state: a state with iron and no mine lists your iron
    miner, a landlocked one lists no shipbuilder. If no state ever lists a firm, `can_construct_building` reads false
    from script: record it (the list would read `has_building` or `has_potential_resource` instead). Read the
    `favor_invest_could` line in `debug.log` after the first lists: OK once a list counts a firm that holds one of its
    building types there and can build another. Then, on a large country (twenty firms or more), open a state's list
    and leave it open for a minute at speed 5: each line's button reads its conditions and price up to ten times a
    second, so the game should keep its speed. If it slows, record the country, the number of lines and the speed with
    the list open and closed.
367. **Invest Here's price.** The button's hover gives the price in its lines: 20; +50% where the state has none of
    the firm's building types and none of the resources they stand on; +50% under Laissez-Faire, -25% under
    Interventionism or Dirigiste Policy (each naming the law in force); Grievance; held to 100. Greyed with a reason a
    condition: not enough Favor, its investment already leaning to a state, nothing it can build there; under Command
    Economy or Cooperative Ownership the one reason "our firms keep no money of their own". The reasons hold no line
    of debug text, and a firm that qualifies shows every reason met (the line's firm and state are saved bare, before
    the reasons, as vanilla saves a scope before the reason that reads it; if a stray line shows above the reasons,
    that save is what prints it).
368. **The lean.** Click: the firm's Favor falls by the price, the ledger says "leans its investment to <state> for ten
    years at its government's request, for N Favor", and the firm's Favors card says "Invests in <state> at our request:
    120 months left". Over the next years, watch the private construction queue in that state against a like state:
    the firm's building types should be chosen there more often. Read the `favor_invest_pull` line in `debug.log`.
369. **Two firms, one state.** Two firms of different types leaning to one state: each type's buildings are favored. A
    state whose concession slot the firm also holds (a home state taken from a host, before the slot's next quarter
    closes it) adds no second pull.
370. **Invest Here's ends.** Ten years on, a line "no longer leans its investment to <state>: the ten years are out" and
    the card's line goes. Give the state away (a peace deal, a release): the line says the state left the country, at
    the firm's next quarter, and the lean stopped at the state's next monthly pulse. Enact Command Economy: "keep no
    money of their own". No Favor comes back. Ask again at once: the full price again.
371. **Keep the Peace's button.** On the Favors card, a fifth button, "Keep the Peace": 15; +50% while the executive's
    Paternalism (the Temperament hover) is below 0; +50% under Guild System, Combination Acts or Anti-Strike Laws,
    -25% under Right to Associate or while a court bars the firm from strikebreaking, each naming the law in force.
    Greyed under Corporatized Unions or Factory Councils with the law named, while an arbitration holds the firm, with
    its Funds below a year's welfare, or with its seat not ours.
372. **Keep the Peace's effect.** Click: the Favor falls by the price, the firm's Funds by a year's welfare (line 60 and
    line 249 "keeps the peace at its works for five years ..."), loyalists at its seat, Standing +2, a mild company
    town founded at its seat where no town stands or its town grown (as the hover says), and a running Strike entry
    eased. The card says "Keeps the peace at its works at our request: 60 months left".
373. **No strike broken.** For the five years the firm's turn breaks no strike, open or secret (no line 61 from it),
    and, while it seeks Labor Peace, pays welfare instead where its Funds allow; it founds no harsh company town and
    turns no mild one harsh; a harsh town it held stands (Break the Town still works on it). A secret strikebreaking
    from before the term exposed during it founds, hardens and grows no town (no line 65 or 66, the town's strength
    unchanged), and a harsh town's welfare turns toward mild are kept. Five years on, line 250, and strikebreaking may
    come back.
374. **Keep the Peace's other end.** Enact Command Economy during the term: line 251 at the next quarter.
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
376. **The company town's employment term.** A firm with a company town at its seat where it holds half the seat's
    building levels or more: the town's ceiling hover says "its share of its seat's building levels: +20" and the
    ceiling is 20 higher than before (60 at a Neutral posture); with a quarter of the levels, +10. A town its firm's
    seat has moved away from reads +0. A harsh town under Worker Protections or Right to Associate stays at 40.
377. **The rule off and on.** With Invest Here and Keep the Peace in force and a list open: switch the rule off: the
    state's lean goes at once (no pull), the list closes; switched back on, the terms' months left are where they were,
    the lean back at the state's next monthly pulse.
378. **A firm gone.** Dissolve a firm with a line on an open list: the line shows nothing and logs nothing; a firm
    leaning to a state that is dissolved: the state's lean goes at its next pulse.
379. **Logs.** With the state card's list open and the buttons' hovers up, `error.log` shows no line naming `te_pa_fv_`,
    `te_pa_ih_` or `te_pa_st_ih`.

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

330. **A petition's alert opens the firm's page.** *Seen 2026-11-30* (run 20261130T223032Z): "A Firm's Petition"'s
    hover ended "Click to open the Private Actors window on the firm's page", and the click opened the Private Actors
    window on the East India Company's page with the petition box (Grant, Stand Aside, Refuse; 6 months left) and no
    Companies panel; "A Petition Falls Due" did the same with 1 month left. If a later build opens the Companies
    panel instead, item 333 says how to tell why. Fallbacks: if the names stop matching, compare `Alert.GetAction`
    with the action text's `Localize`; if the buttons stop taking the click, redefine `topfrontend` from the same file
    with the buttons as children of vanilla's own button, which collides with the Community Mod Framework's
    `00_com_topfrontend.gui`.
331. **A Move Abroad opens the tab.** *Seen 2026-11-30* (the same run): with no popup open, the click opened the
    Timeline Extended window on the Private Actors tab, with no Companies panel, and the hover ended with the new
    action text. While a popup is open (the Private Actors window, a chart, a Help page), the first click on any
    alert only closes the popup, as a click anywhere outside it does: the popup's click-outside backdrop
    (`te_ui_popup`) covers the top bar. A second click reaches the alert (seen twice). The same holds for the
    petition alerts with the window open on another firm.
332. **The rest of the alert is vanilla's.** On each of the three: the hover shows the alert's tooltip, ending "Click
    to open the Private Actors window on the firm's page" or "Click to open the Private Actors tab of the Timeline
    Extended window" (seen 2026-11-30); a right click hides the alert, as on a vanilla alert; a click plays the
    alerts' sound. Note whether the hover glow and the press animation play as on a vanilla alert beside them (the
    buttons sit inside vanilla's, so they may not; cosmetic). A click on the alert's outermost ring, its last few
    pixels, opens the Companies panel: expected, since the buttons cover the picture, 63 of the alert's 70. A vanilla
    alert ("No Active Research", "Can Establish a new Company") and the mod's other alerts (Banking, the Nuclear tab,
    the Space Race's) open their panels as before.
333. **The logs.** *Seen in part 2026-11-30*: `error.log` and `debug.log` held no line naming
    `00_te_alert_clicks.gui`, `alert_icon`, `EqualTo_string`, `Alert.` or `te_pa_move_firm`. `gui.log` held no
    "already registered" line at all (48 lines that session), though the redefinition plainly won: on 1.15.2 the
    proof is the behavior, not that line. Still to see: the logs in a longer session with the alerts up. If item 330
    or 331 fails on a later build, either the names did not compare equal or vanilla's button took the click. To tell
    which, give `te_alert_click` a texture in a variant copy of the file
    (`texture = "gfx/interface/buttons/default_button_mousepress.dds"` with `alpha = 0.5`): a square drawn over the
    three alerts and no other means the names match, and a click that still opens the Companies panel then went to
    vanilla's button.
334. **Another language, and the Community Mod Framework.** In German (its translation memory gives the alerts'
    names their own words): the three clicks lead where items 330 and 331 say, since both sides of the comparison
    print the same key in the player's language. With the Community Mod Framework enabled (Workshop 3385002128),
    which redefines `topfrontend` and instances `alert_icon` unchanged: the same three clicks, and its own
    `com_alert_action` hook unaffected for other alerts.

### Top-bar alert clicks for the other systems (issue #2186, 2026-11-30)

The same hook leads eight more alerts to the Timeline Extended window: the Space Race's six, Colonial Stability
Falling and Unused Seabed Claims (`gui/00_te_alert_clicks.gui`; the systems' own items, how each alert is raised, are
in `docs/testing/top-bar-alerts-playtest.md`). Each button sets the keys the destination's own buttons set, then the
tab and the window, as item 331's does; each alert keeps its `open_panel` (the Journal; the Construction panel for
the seabed) for a click the names don't match. The Space Race's need the window's Space Race tab open
(`sr_in_space_race`), and all but the rival's Solar System Colonization running, so a late game: a copy of the owner's 2050 game as the
USA holds colonies and fleets, and the 1964 copy runs the Moon race. On such a copy, variables raise each alert:
the queue emptied with `sr_mq_remove_1` until no `sr_mq_1_site` is left, then `sr_mq_recount`, and `sr_fab_stock`
set to 0 (empty) or far past the cap (full); `sr_aut_alert_ask_site` or `sr_aut_alert_break_site` set to a held
colony's index (1 is Valles Marineris), with its `_n` 1; `sr_earth_inbound_first` set to a tick far ahead; every
`sr_rival_hi_<milestone>` set far above the goals; and the bar of the Colonial Empire entry set under 30
(`te_debug_colonial_empire.1`'s last band) where its trend is down; for the seabed, the five
`te_seabed_unbuilt_<basin>` with one at 10, and `te_seabed_shared`. Seen nowhere yet. For each item, a click that
opens the Journal (or the Construction panel) means the names did not match; one that opens the window on another
tab or view means the keys did not take.

335. **The module queue's alerts open Colonies' Modules view.** With a colony held, fabrication running and the queue
    empty: "No Colony Modules Queued" (green; "Colony Module Stock Full", yellow, once the stock is full). The two
    names are plain words now (they carried the concept's link), and each hover ends "Click to open the Modules view
    of Colonies on the Space Race tab of the Timeline Extended window". The click opens the window on the Space Race
    tab with Colonies on its Modules view: in the side panel on Solar System Colonization's Colonies tab, below any
    other milestone under way (a scroll down may be needed), and full screen in Colonies' own column. With the
    Colonies section folded beforehand, it opens unfolded.
336. **The autonomy alerts open Colonies' Autonomy view.** "A Colony Will Demand Self-Government" and "A Colony Nears
    Independence": the same tab and section on the Autonomy view, every colony's autonomy and drift with its charter or
    garrison and Abandon; the colony the hover names is among the rows, not opened on its own (the Colonies window
    can't be opened on it from the alert: `space_race.md`, the autonomy alerts).
337. **A Hostile Fleet Bound for Earth opens Fleets.** Under Full Colonies: the tab on Solar System Colonization's
    Fleets (side panel) with Space Fleets unfolded, under the overview's Hostile Fleet cell; full screen, the window
    in its three columns, Fleets in the third.
338. **A Rival May Lead the Race opens the Space Race tab**, its milestones' Rivals rows in their frames, with the
    milestone the hover names among them.
339. **Colonial Stability Falling opens the Colonial Empire tab**, Why Stability Is Moving on it.
340. **Unused Seabed Claims opens the Seabed tab**, each basin's unused claims under Free. The hover's hint now says
    the levels are queued from the Construction panel. A country that never took part in a sharing has the tab shut
    (`te_seabed_shared`), and the window then shows Nation; that should not happen, since claims come from sharings.
341. **The rest.** The nuclear, covert and banking alerts open their panels' mod tabs as before, with no button of
    ours (`docs/testing/top-bar-alerts-playtest.md` items 1 to 3); a right click on any of the eight hides it; with a
    popup open, the first click only closes it (item 331). In German, each of the eight leads where its item says; the
    module alerts read "Keine Koloniemodule in der Warteschlange" and "Koloniemodul-Bestand voll" (their
    translations kept, the link taken out), and their action texts show in English until the next translation pass.

### Rivals: pressure on a rival's holding (issue #2160, items 350 to 364)

Built on the offline gate alone (no self-check: nothing here rests on an unverified engine fact). Console to set a
case up: a firm's goal, Boldness and Funds are company variables (`te_pa_goal`, `te_pa_funds`); the turn is
`te_pa_turn` from the firm's yearly pulse.

350. **An attack and its line.** In a country with two firms of one sector, one seeking Dominance with a harsh
    company town or a cartel and Funds over a year's accrual plus a year's upkeep: at its turn the other presses it
    (Undercut the Cartel against a known cartel). The ledger has "undercuts the cartel of <firm> in <good> for £N:
    pressure 10 on its Ceiling (a competitor; its goal is …)", the Funds' Rivals spending shows £N, and the attacker
    makes no second attack for a year whatever the kind. A firm that can't afford a press goes on rolling its Funds
    into points at its turn: it never saves up for an attack.
351. **The card.** The pressed holding's card shows "Under pressure from <firm>: Ceiling −10" under its strength
    row; the hover gives the pressure, the fade of 5 and the cap of 30 and the pressure taken over its last year; the
    ceiling's own hover ends "Less its rivals' pressure: −10". The ceiling mark moves down at the holding's next
    quarter, not at once.
352. **Wearing down, never ended.** A holding above its lowered ceiling loses 5 a year (a quarter of it each quarter)
    and stops at the ceiling; its trend reads "-5/yr". Pressure never takes a ceiling below 10: a Restrained firm's
    press under Censorship (bare ceiling 0 to 20) shows little or no cut, and no rival pays to press it further. Nor
    does any rival pay to press a holding that would still sit under its lowered ceiling (a new press at strength 5
    under a ceiling of 40): every line 230 to 234 is followed by the holding's strength above its ceiling.
353. **The fade.** Left alone, 30 of pressure is gone in six of the target's turns (25, 20, 15, 10, 5, 0), with a
    line "is free of its rivals' pressure on its <holding>" at the last; the card line goes with it.
354. **Press War.** While a law is enacted that two firms with presses take opposite strong stances on (the Politics
    section's sides), one presses the other's press: "wages a press war on the paper of <firm>". A firm whose press was
    discredited (an exposure) in the last twelve months wages none.
355. **Hire Away Its Researchers.** A firm seeking A Technical Lead with its own laboratory presses a competitor's
    laboratory; without a laboratory of its own it doesn't.
356. **A secret cartel undercut.** Against a cartel you don't know of, the line reads "Author unknown undercuts a
    cartel in <good> whose firm is not known", with no sum; the attacker's Rivals spending doesn't rise (it is
    secret), and no card or Watch line shows the cartel's pressure. Once that cartel is exposed, its card shows "Under
    pressure, author unknown".
357. **Stir Up Its Town.** A bold firm (Boldness 0.25 or more) seeking Dominance presses a competitor's harsh town in
    secret: "Author unknown stirs up the workers of <firm>'s company town", the card "Under pressure, author unknown".
    A mild town is never stirred. A second stirring, a year on, writes a second line rather than rewriting the first.
    Accepted: the author can often be guessed from the competitors' goals (Dominance or A Protected Market) on their
    rows; the design takes that as it is.
358. **Its exposure.** With a free press and strong courts, a secret stirring is in time exposed: the 234 lines get
    the stirrer's name, a line "is exposed stirring up the workers of <firm>'s company town", the stirrer loses 15
    Standing (7.5 with a press) and 10 Connections, its press is discredited, and the target gains 10 Connections; the
    card now names the stirrer.
359. **Leave Them Be.** On a firm's Favors card, the fifth button: 10 Favor (20 while its goal is Dominance, more
    with Grievance). After it, the card reads "Leaves its rivals be: N months left", the ledger "leaves its rivals be for
    five years at its government's request", and the firm presses no one for five years; at their end, "may press its
    rivals again". Grayed while in force, without the Favor, and under Command Economy or Cooperative Ownership with
    the law named; and grayed, with the reason, on a firm that could press no one now (a cautious executive, or a goal
    such as Labor Peace with no press and strong stance behind it). A card whose pressure has no known author
    doesn't suggest it. An AI government never asks it.
360. **The Watch line.** A pressed holding (one you know of) whose strength stands within 5 of its ceiling gets a
    Watch item: "Its <holding> is under a rival's pressure, N below its Ceiling".
361. **Dissolution.** Dissolve a firm that has pressed a rival (console `disband_company` or its last building gone):
    the rival's card says "Under pressure, author unknown" at once (not after its next quarter) and the pressure fades
    as before; the lines that named a dissolved target read "a dissolved firm".
362. **The rule off and on.** Switch the rule off for two years and back on: no pressure faded or grew meanwhile,
    the attacker's year between attacks and a discredited press's wait resume where they stood, and Leave Them Be's
    five years run on from where they paused.
363. **The AI.** In an observer run with the rule on, a large economy's ledger has a few attacks a decade, not one a
    firm a year: count 230-234 lines in the probe's routine tier (`ai_probe_report.py`). Note if two firms press each
    other year on year and either goes short of upkeep (it should not: each keeps a year's upkeep in hand). Look at the
    holdings' strength too, not only the count of attacks: a press costs a year's accrual, so a firm that buys points
    can rarely afford one, and pressure may seldom climb past 10; compare the large economies' mean holding strength
    with a run on the base branch.
364. **The logs.** No `error.log` or `debug.log` line names `te_pa_rv_`, `te_pa_ledger_rv_` or
    `te_pa_fv_leave` (a missing scope in a card line or a ledger reason would log there).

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
382. **Involvement stays in bounds** (#2171). In a long game with concessions abroad, at least one Forbid answered
    (Comply, Stay quietly, Enforce the Order won or Compensate) and a home at Pervasive or Hegemonic in a region where
    its concessions sit: `error.log` holds no assertion line about Involvement (the engine's 0 to 10,000), and
    `debug.log` holds `fix_inv_add` and `fix_inv_take` (the Self-checks table says how to read them). A concession in
    a region where its home is Hegemonic adds nothing (`added=0`), and Back's step at Pervasive adds at most 1,000.
383. **The take-back is what could remain.** On a Forbid's Comply after several years of a concession's adds, the
    take-back (`taken` in `fix_inv_take`) is at most one quarter's add (125 at strength 100), however long the
    concession ran (`built` up to 3,000): the engine's decay (20 a week, about 260 a quarter) wears an add of 125
    down within its quarter, so that much at most is left of the adds when the home sits above its target. Look at
    the diplomatic lens's Involvement figure for the home in the region before and after: it falls by about `taken`
    or less. A home below its target keeps more of the adds than the take-back takes (the engine grows such an
    interest toward its target instead): expected, the fade reads the decay only.
384. **A charter stands against the laws that forbid monopolies** (#2188 and its second review). A small firm holding
    a cartel under a monopoly charter (Grant a Charter), its country enacting Antitrust Enforcement (or Laissez-Faire):
    the firm's row reads Against on the law being enacted, and its goal's reason, if it names that law, says it would
    burden the firm, never favor it; the law tooltip's Firms block counts it among those against; its money goes on the
    side against (`te_pa_side_against`), never for; it may stall the law and never speeds it; it never picks the law to
    campaign or petition for. A small firm with no cartel still reads For. The same chartered firm, if it is in
    infrastructure or utilities, reads For on Regulated Utilities (a charter keeps its cartel lawful and uncapped
    there), and a utility firm whose unchartered cartel is lawful under Freedom of Contract reads Against it. A small
    firm with a cartel the state does not know of (lawful under the law in force, never exposed or audited) reads
    neither For nor Against on the row and in the tooltip's Firms block, and spends on neither side; once the cartel is
    known it reads Against. Afterwards, with Antitrust Enforcement passed: does the chartered firm still hold its
    building-type monopoly (the Company panel)? The script keeps the charter (`te_pa_charter`); note what the engine
    shows.
385. **Favor reads the same side.** The same firm, asked to Stand Down, is priced as the most opposed (the cartel line
    of the hover: "The law would outlaw its cartel or take its monopoly charter"), and having stood down spends nothing
    against the law (`te_pa_fv_side_free`). Under Antitrust Enforcement in force, with Command Economy being enacted, a
    firm with a cartel the state does not know of shows no cartel line on Stand Down or Back This Law, and its price is
    the one its side's line states.

### pa5: Favor's earn table, movement money's two sizes, the movements probe off (items 386 to 389; 2026-12-01)

How it is built: `private_actors.md` §§ Favor ("The earn table's sizes") and Politics at Home ("Movement money's two
sizes"). Every figure below is read from the script values, so a hover that shows the old figure is a stale deploy.

386. **A law asked for and kept pays the new Favor.** Take up a firm's petition for a law it is for. The answer's
    hover reads "Favor 30 with <firm> when the pledge is kept, the law in force: twice the 15 the same law earns it
    unasked" (60 and 30 for a firm strongly for it). Enact the law: when it passes, the firm gains that much at once (held at 100 if it held more
    than 40 before; its page's meter shows 100, not more), the ledger has "counts its petition, met, in its
    government's favor: Favor +30" (or +60), and the year's "Petitions Met" figure on its page counts it. Every other
    firm for the law gains 15 a point of its stance at the settlement, one line from the largest of them.
387. **The other sizes on their hovers.** Grant a Charter unasked: Favor +15 (the hover says the petition's Grant pays
    30). A rescue's relief line and Back abroad: their answers' hovers read 40, twice a base of 20; the rights
    petition's 24, twice 12. Break a pledge (End the Relief Line early, or let a law pledge's deadline pass): -30,
    and the Favor concept's hover and the page's "Lost" hover both say 30 for a broken pledge. A refusal still costs
    10, an action against the firm 5, a tariff held its year 5.
388. **An observer run's two readings.** In an AI-only run, count the AI ledgers' Invest Here lines ("leans its
    investment to <its capital> ..."): with the earns raised and the threshold at 45, some AI governments should now
    ask (none did in the 1900 run, whose highest firm held 41). Note how many firms hold 45 or more in 1900, and
    whether the `favor_invest_pull` and `favor_invest_could` self-checks now log. In the same run's `debug.log`, no
    `TE_MV_LONG` line appears: the movements probe is off (`te_mv_probe_on = 0`).
389. **Movement money's two sizes.** A campaigning firm gives to a movement that stands for its law: All Modifiers
    shows "Money from Firms: <movement>" at most +25% to the movement's pull on pops (Pop Attraction in a state's
    tooltip names it), at a full total of money. Against a movement that stands against its law: at most -10%, the
    same modifier at a negative multiplier of at most 0.4. The Politics section's row says "+N% support from
    firms' money" (signed, up to +25% or down to -10%), and its hover "at most +25% for it and -10% against it". Two
    firms on opposite sides still cancel. Read `TE_SELF_CHECK ... law_camp_mv_modifier`: OK either way, its
    `after - before` the multiplier times 0.25. Over a year of money against a movement, note whether its support
    moves at all (the one reading before the change, -16.5% to its pull, was of the modifier, not of the support).

### pa5: who is a rival (items 390 to 394)

A competitor is now any firm of the country whose type shares a building type with the attacker's that one of the two
works and the other works or may extend into (private_actors.md § Rivals, "Who is a rival"), and Press War is open to a
firm seeking Dominance or A Protected Market against a competitor's press. No self-check: the test reads a firm's
`te_pa_g_type` by number, as Invest Here does. The first long run laid no pressure before 1900; these items check that
it now happens, and not too often.

390. **A competitor by a shared building type.** In Great Britain with the Hudson's Bay Company and Arthur Guinness Son &
    Co. both firms (the first may extend into the food industry the second works), one seeking Dominance with Funds
    over a year's accrual plus a year's upkeep and Boldness 0 or more, the other holding a cartel the state knows of
    (a secret one gets line 231, which names neither firm nor a reason) above the ceiling a press would leave: at the
    first one's turn the ledger has "undercuts the cartel of <firm> in <good> … (a competitor; its goal is
    Dominance)". Console: set `te_pa_goal` to 5 on the attacker.
391. **Press War against a competitor.** The same pair, the target's cartel at the cap or gone and both holding a press,
    with no law being enacted and no petition before the government: "wages a press war on the paper of <firm> … (a
    competitor; its goal is …)". A firm whose press was discredited in the last twelve months wages none, and a firm
    seeking A Friendly Law presses no competitor's press while nothing is before the government.
392. **The reason named.** While a law is enacted, a firm seeking Dominance with a strong stance on it presses the press
    of a competitor on the other side: the line reads "(the other side of the law being enacted; …)". Against a
    competitor on its own side of that law, the line reads "(a competitor; …)".
393. **An extension both may take makes no rivals.** In Turkey, Allatini Mills and the Ottoman Tobacco Company (whose
    only shared building is the Integrated Biorefinery, which neither works) never press each other as competitors:
    no line 230 or 232 between them that reads "a competitor", and no line 233 or 234 between them at all (Hire Away
    Its Researchers and Stir Up Its Town press only a competitor). A 234 line shows no reason, and no author until it
    is exposed: read the town's `te_pa_rv_town_by` on the console.
394. **How often.** In an observer run to 1900 or later, count lines 230 to 234 by decade in the probe's routine tier
    (`ai_probe_report.py`): the aim is a few a decade across the large economies by the 1880s and 1890s, more as
    countries gain firms, where the run of 2026-12-01 had none. Note any pair that presses each other every year for
    more than a decade, and whether their holdings stay worn down to the floor of 10.

### pa5: which law a firm asks for (items 398 to 405)

A firm names the law it favors weighed by its chance to advance if enacted now, and skips a law nobody in its
government backs (private_actors.md § Politics at Home, "Which law a firm names"; the `law_pick_chance` self-check).
Play a country with several firms whose government is hostile to the labor law they favor most (a 1900 Netherlands
or Chile, where the 64-year run read Combination Acts at 0.17 and 0.05 to advance), the rule on, for ten years or
more, and read a firm's law in the console with `te_pa_g_law_best_law` (its number in the law table) and
`te_pa_g_law_best_chance`. A law nobody backs reads only the country's `country_law_enactment_success_add`: the mod's
spare-authority bonus (`legislative_efficiency`, up to 5% at production twice usage, less with less authority to
spare), plus any other source the country holds, so read the country's spare authority and its modifiers beside each
check.

398. **No backing, the nearer law.** Under a government none of whose groups backs the law a firm favors most (its
    Advance in the Politics panel's enactment preview reads 5% or less), a firm seeking A Friendly Law names another
    law it favors that does have backing, or none: its page never says "Campaigning for" a law whose Advance reads 5%
    or less, and no ledger line begins a campaign for one. Check the law named against the preview: a law the firm
    favors less but with some backing. Then, where a law event's success modifier (or a power bloc's Ideological Union
    headquarters) lifts every law's Advance above 5%, note whether firms name and campaign for unbacked laws while it
    holds, and that those campaigns end with "ends its campaign" at the firm's next turn after it lapses.
399. **The far law where it is plausible.** Change the government (or wait for an election) so a group in government
    backs the law it favors most: at its next turn the firm names that law, and campaigns for it, where its chance is
    no worse than about half of the nearer law's (a law it favors twice as much at a chance above half the other's;
    where it already campaigns or petitions for the nearer law, the far law must score a quarter more, a chance above
    five-eighths of the other's).
400. **No law at all.** A firm whose every favored law reads 5% or less names none: no campaign, no petition for a
    law, its goal's reason never "<law> would favor it, and the country could enact it", and A Friendly Law is its
    goal only where a law in force or being enacted burdens it, a law being enacted favors it, or a tariff it wants.
    Note how often A Friendly Law is still the most common goal.
401. **A campaign does not flip.** Follow one campaigning firm for five years: its campaign's law stays the same
    from year to year while it keeps some backing, with no "ends its campaign" line followed by a "begins to campaign"
    line for another law in the same turn, unless the other law's chance jumped (a government change). Read the
    ledger's 180 and 181 lines across the country: count pairs within one turn.
402. **A campaign ends when its backing goes.** A government change that leaves the campaign's law with no backing
    (its Advance at 5% or less) ends the campaign at the firm's next turn ("ends its campaign for <law>"), and the firm
    names another law with backing or none.
403. **Labor Peace the same.** A firm seeking Labor Peace in a country with no backing for Combination Acts asks for
    a nearer labor law with backing (Anti-Strike Laws, Child Labor Allowed), or none, and keeps to welfare, its
    company town and arbitration; its page never campaigns for a labor law at 5% or less.
404. **Antitrust Enforcement only with backing.** A firm seeking Cheaper Inputs whose input a lawful cartel makes asks
    for Antitrust Enforcement only where its Advance reads above 5%; elsewhere it asks for a lower tariff on its input
    or nothing.
405. **The self-checks.** Read `debug.log` for `TE_SELF_CHECK OK|BROKEN law_pick_chance` (within a few months of
    switching the rule on, once 20 firms with a law they favor have had a turn) and `law_camp_chance` (after ten
    campaigns begin): § Self-checks gives what each means and the fallback. `law_camp_chance` should now read OK,
    every campaign's first reading above the floor (0.05, `te_pa_law_pick_floor`).

### A law that forbids monopolies: the charters end, or stand ten years (issue #2202, items 406 to 415)

Read in game on 2026-12-01 before the build (QA session `20261201T171217Z`, Britain on the 1900 fixture, build
`ebf1472e7`; it answers item 384's last question): under Interventionism Britain's three chartered firms each held the
engine's monopoly. Right after `activate_law = law_type:law_laissez_faire` they still did; 8 days later no company in
Britain held one. `te_pa_gen_charter_grant` (`add_company_monopoly`) on each, still under Laissez-Faire, gave all three
back, and they held 8 and 38 days later (a monthly tick included). `remove_monopoly = bt:building_fishing_wharf`
(country scope; the Hudson's Bay Company's chartered type) took that one away at once. `te_pa_charter` was untouched
throughout. Unread: whether the engine strips again later (a year on, on a reload, when one forbidding law replaces
the other); `charter_grandfathered` and item 410 read it.

406. **The event, once.** A player country with two or more chartered firms (Grant a Charter under Guilds and
    Chartered Monopolies) enacts Laissez-Faire. At the first monthly pulse after it comes into force, "Charters Under
    the New Law" (`te_pa.5`) opens as a window: its description names Laissez-Faire and the number of chartered
    companies and the largest by name (with one charter, its one variant names that firm); each option lists the firms
    (four at most, then "and N more") and says what happens to them. Left open past the next pulse, it does not open
    a second time (the country's `te_pa_ch_asked` is 1 until it is answered); once answered it does not open again,
    nor when Antitrust Enforcement is enacted later beside Laissez-Faire (one forbidding law joining or replacing the
    other). A country already under such a law with charters, on a save from before the change, sees it once at its
    first pulse.
407. **"The law applies to all".** Every chartered firm gets a ledger line "loses its monopoly charter: Laissez-Faire
    forbids monopolies"; the Company panel shows no monopoly for it; the cartel chip's hover no longer says it is
    chartered, and reads lawful or illegal by the antitrust law. Its Favor and Grievance are unchanged. Under Antitrust
    Enforcement instead, the cartel reads "known to the state, and illegal": Bring Suit can now be brought against it,
    and its cartel ends at a quarter when its Market Power falls below the line.
408. **The default.** Let the event lapse: the charters end as in 407.
409. **"Existing charters stand".** Each chartered firm gets a ledger line "keeps its monopoly charter 10 more years
    under Laissez-Faire, and counts it in its government's favor: N Favor", and its Favor rises by N, the figure the
    player guide's table gives a monopoly charter granted unasked (`te_pa_favor_charter`). The Petty
    Bourgeoisie gain "Resents a Monopoly Charter" (one copy, five years). From the next month the country holds
    "Grandfathered Monopoly Charters" (−5 legitimacy) in All Modifiers, and the legitimacy figure is 5 lower. The cartel
    chip's hover (tab and firm's page) says the charter stands under a law forbidding monopolies, with "Years left: 10".
410. **The monopoly holds.** In 409's game, the Company panel shows each firm's monopoly a month after the choice and
    each month after (the monthly grant restores one the engine strips; note any month it is missing). `debug.log` holds
    `TE_SELF_CHECK OK|BROKEN charter_grandfathered` about 14 months after the choice (`readings=13`, and `missed`).
    Then save, reload and read the Company panel at once and after a month; then enact Antitrust Enforcement beside
    Laissez-Faire and read it again after a month (enacted inside those 14 months, it voids the self-check's window
    instead: no line until a later grandfathering, there or elsewhere, has run its 13 readings).
411. **The ten years.** With a grandfathered charter (409), advance ten years (or, in the QA harness, set the firm's
    `te_pa_ch_until` to the current month index): at the next monthly pulse the ledger says "loses its monopoly charter:
    its 10 years under Laissez-Faire are out", the monopoly is gone from the Company panel and the cartel reads as in
    407. The legitimacy cost ended five years after the choice.
412. **The law goes, and comes back.** With a grandfathered charter, enact Interventionism (leaving every forbidding
    law): at the next pulse the cartel chip's hover says only that it holds a monopoly charter (no years left) and
    `te_pa_ch_until` is gone; the charter stands with its monopoly. Enact Laissez-Faire again: `te_pa.5` opens again.
    Its "Existing charters stand" hover now says these firms earn no Favor, having kept their charters the same way
    less than 10 years ago (or, with some new charters among them, how many earn it and how many don't). Choose it:
    the ten years, the monopoly, the Petty Bourgeoisie's resentment and the legitimacy cost come as in 409, but each
    such firm's Favor stays where it was and its ledger line reads "… and earns its government no Favor for it: it
    kept its charter the same way less than 10 years ago" (`te_pa_ch_fv_month` on the firm is the first choice's
    month).
413. **No new charter under such a law.** Under Laissez-Faire with Guilds and Chartered Monopolies, Grant a Charter is
    greyed, its hover's failing line reading "Neither Antitrust Enforcement nor Laissez-Faire is in force: each forbids
    monopolies". No firm declares a charter petition while the law stands. A charter petition declared before the law
    came into force and answered after it (the event's Grant, or an AI government's grant) grants nothing: its line says
    "granted too late: nothing changed".
414. **An AI government.** In an observer run (or the probe's report), an AI country with a Favored chartered firm that
    comes under Laissez-Faire or Antitrust Enforcement writes a 256 line for each of its chartered firms and takes the
    legitimacy cost; one with none Favored writes 255 lines. The probe counts 255 and 256 as the state's lines and 257
    as an outcome, never as unknown. In the QA harness, `play` another country while 406's event is open: the
    country left behind answers as an AI government would (stand with a Favored chartered firm, else end), every
    time.
415. **The rule off and on.** With a grandfathered charter and the legitimacy cost running, switch the rule off: the
    modifier leaves All Modifiers at the next pulse. Switch it on a year later: it is back at the first pulse,
    `te_pa_ch_until` and the country's `te_pa_ch_legit_until` are later by the months off, and the chip's years left
    are what they were at the switch.

### pa5: laws close in score are drawn (items 416 to 419)

Each law a firm could ask for has its score (its side times its chance to advance) multiplied by a factor drawn
between 0.95 and 1.05, afresh for each law at each pick, before the pick compares them, so two laws within about a
tenth of each other can change places, the closer the more often, and laws further apart never do (private_actors.md
§ Politics at Home, "Which law a firm names"; the `law_pick_factor` self-check). A campaign, a petition or a pledge
keeps its law as before: the keep rule reads the scores without the factor. Read a firm's law in the console as for
items 398 to 405 (`te_pa_g_law_best_law`, `te_pa_g_law_best_score`, `te_pa_g_law_best_chance`; Labor Peace's
`te_pa_g_labor_best_*`).

416. **Like firms name different close laws.** Find firms of one company type in two or three countries alike in
    their laws and governments, all favoring two laws equally whose Advance reads within a few percent of each other in
    the enactment preview (the 1900 save had Sweden's No Workers' Rights at 0.1744 and Child Labor Allowed at 0.17355
    to advance, both at side 2 for its labor-heavy firms). Over a decade or two, the firms that begin a campaign or
    name a law should name one of the two in some countries and the other in others (about 45% to 55% for Sweden's
    pair); before the draw every such firm named the higher. Where the two read more than a tenth apart, every firm
    names the higher.
417. **A campaign keeps its law.** Follow a campaigning firm whose law has a close rival for five years: its campaign's
    law stays the same from year to year, with no "ends its campaign" line followed in the same turn by a "begins to
    campaign" line for the rival, unless the rival comes to score a quarter more (a government change); then the law
    it names scores more than the one it left. Count the 180 and 181 pairs within one turn across the country, as in
    item 401: no more than before the draw.
418. **Campaigns that never ripen while a ripe law waits** (the owner, 2026-12-01, on a ripe law losing to an unripe
    one with a slightly higher score: "I think it might be worth seeing if it feels like they are spending too much
    effort on unrealistic things in game before bothering to change it"). Over a few decades of play, note the firms
    that campaign for a law that never ripens (its Advance stays below 25%, or within 10 points of its Stall) while
    another law they favor is ripe (25% or more and 10 points clear of its Stall, as a petition needs: read it in the
    enactment preview), and how long such campaigns last, from the ledger's "begins to campaign" line to its "ends its
    campaign" or the law's passing, and what campaign money they spend meanwhile (the firm's page). This is for the
    owner's judgment on whether ripeness should weigh in the pick; nothing changes it yet.
419. **The self-check.** Read `debug.log` for `TE_SELF_CHECK OK|BROKEN law_pick_factor` within a few months of
    switching the rule on (20 firms' turns): § Self-checks gives what it means and the fallback. OK's `draw` should
    spread from about -0.05 to about 0.05 and `same` be 0 or 1.

### pa5: the ministries weigh on a case, and laws weigh a firm's Connections (items 420 to 427; 2026-12-01)

The Ministry of Consumer Protection adds 5 a level to a cartel suit's chance where the law forbids the cartel, and the
Ministry of Labor moves a labor case's 5 a level, up under Pro-Labor Ministry of Labor and down under Pro-Capital
(private_actors.md § The State's Actions, "The ministries in a case"). Neither is scaled by Judicial Independence;
both are read at the verdict; the chance stays within 5 to 95. Since the owner's follow-up the institution and the
two laws carry the figures as script-only modifiers (`country_cartel_suit_chance_add`,
`country_labor_case_chance_add`), which the chance reads from the country's sum (self-checks `court_cartel_ministry`
and `court_labor_ministry`), and five laws weigh a firm's Connections in every case
(`country_firm_connections_in_court_mult`: Neocameralism +100%, Contracted Administration and Oligarchy +50%, Wealth
Voting and Hereditary Bureaucrats +25%, at most double in all; "Connections in court"). Use the console to set up what
the era would not give you (`set_institution_investment_level`, the laws, a firm's `te_pa_cartel_proven`, `te_pa_cartel_known` before pa7).

420. **The line on Bring Suit.** Under Antitrust Enforcement, with the Ministry of Consumer Protection at 4 levels,
    hover Bring Suit on a known cartel (say strength 60, Connections 20, Judicial Independence 50): "Our chance as
    things stand: 72%", with Base 50, the case's strength +5, "Our Ministry of Consumer Protection: +20", the firm's
    influence -3, our pressure +0. Lower the ministry to 0: the line goes and the chance falls by 20. Bring the
    suit: the ledger's line prints the same figure, and the card's Our Chance in Court hover has the same line.
    Hover the institution in the Politics panel: "Chance in a Suit against a Cartel the Law Forbids: +20" (5 a
    level), with its description. Note whether the hover now reads too long.
421. **Lawful, and the levels counted at the verdict.** Switch to Freedom of Contract (the cartel lawful): Bring Suit
    grays and its hover reads "Our Ministry of Consumer Protection: nothing, as our law allows this cartel". Back
    under Antitrust Enforcement, sue, and lower the ministry's investment during the case: the card's chance falls at
    once, and the verdict rolls at the lower figure (the ledger's verdict line, read against the card's last).
422. **A sure case.** With the ministry at 9 levels and a cartel of strength 80 at Judicial Independence 50, the
    chance reads 95% before any pressure; the Pressure and Heavy Pressure buttons say "With less pressure than this
    our chance already reaches 95% ... this would add nothing to it" and stay open, the hover's "up to more" line is
    gone, and an AI government in the same position (an observer run, or the console's AI tag) leaves the suit at No
    Pressure. At 6 levels and Connections 26 it should take Pressure, not Heavy Pressure.
423. **The Ministry of Labor in a labor case.** Under Right to Associate, expose a firm's secret strikebreaking until a
    labor case opens (half the time). With Pro-Labor Ministry of Labor at 4 levels, the In Court line's hover reads
    the chance as 50, "+20 from the government's Ministry of Labor, whose inspectors build the case", less the firm's
    influence, and the ledger's line 72 prints that chance; under Pro-Capital at 4 levels, "-20 ... which sides with
    the employer"; with No Ministry of Labor, neither. Switch the law during the case: the chance follows at once
    and at the verdict. A cartel suit and Enforce the Order's case show no Ministry of Labor line. The two laws'
    tooltips (and the institution under each) show "Chance in a Labor Case against a Strikebreaking Firm" at +5 and
    -5 a level.
424. **The laws show the weight.** Hover Neocameralism, Contracted Administration, Oligarchy, Wealth Voting and
    Hereditary Bureaucrats in the law panel: each lists "Weight of Firms’ Connections in Court" at +100%, +50%, +50%,
    +25% and +25%, in red, with its description. Corporate State and Unregulated Donations list none.
425. **The Connections line in the breakdown.** Under Oligarchy, hover Bring Suit on a known unlawful cartel with
    Connections 40 at Judicial Independence 50: "The firm's influence: -9, its Connections counted 50% more under our
    laws" (0.3 x 40 x 1.5 x 0.5), and the chance 3 lower than under Autocracy (-6). Under Neocameralism and
    Oligarchy together it reads 100%, not 150%. A suit petition's Grant hover and a labor case's In Court hover
    say the same; with none of the five laws, no such words.
426. **The worked case.** A cartel of strength 60, the ministry at 9 levels, Connections 60, Judicial Independence
    50, no pressure: 91% under another government law, 82% under Neocameralism; at Judicial Independence 100, 95%
    either way. An AI government in the Neocameralism case presses again where the room below 95% lets pressure buy
    something.
427. **The two self-checks.** With the rule on, a country with the Ministry of Consumer Protection at 2 levels or more
    logs `TE_SELF_CHECK OK court_cartel_ministry level=N read=5N`, and one under Pro-Labor or Pro-Capital Ministry of
    Labor at 2 levels or more `TE_SELF_CHECK OK court_labor_ministry` with `read` at 5 or -5 times the level. A
    BROKEN line names the fallback (§ Self-checks).

### pa5: laws that bring firms into the state make their favors cheaper (items 428 to 431; 2026-12-01)

Every request's Favor price is multiplied by the laws' script-only `country_firm_favor_price_mult` (private_actors.md
§ Favor, "The laws' discount"): Neocameralism -50%, Contracted Administration -25%, together -75%, after the request's
own terms and their floor of half the base, before the rounding; no price below 1 or above 100. The read is the one
the Connections weight makes (a law's line through `modifier:` on the country), so there is no self-check. Use the
console for the laws (`activate_law`) and a firm's Favor (`te_pa_fv`).

428. **The laws show it.** Hover Neocameralism and Contracted Administration in the law panel: each lists "Favor Price
    of Requests to Firms" at -50% and -25%, in green, under its "Weight of Firms’ Connections in Court" line, with
    the description on hover.
429. **The prices and the line.** With no such law, note each request's price on a firm's Favors card and Invest Here
    on a state's card. Enact Neocameralism: every price on the card is half (rounded), and each button's hover ends,
    after Grievance, with "The whole price 50% less under our laws"; add Contracted Administration: a quarter, "75%
    less". A firm holding less than the old price and at least the new one can now be asked (the button no longer
    greyed for "It holds the Favor this asks"); the ledger's line for the request prints the price paid, and the
    firm's Favor falls by that much.
430. **The holds.** Under Contracted Administration alone, a chartered cartel at strength 100 seeking Dominance (180
    before the law) still reads 100 with the note "held to its most"; under Neocameralism it reads 90 with no note.
    Under both, Stand Down from a firm at stance -1 reads 3 (2.5), never 0; no line "held to its least" shows (it
    would only below the guard).
431. **An AI government.** In an observer run, or with the console's AI tag on a Neocameralism country, an AI
    government's Favor ledger lines (Back This Law, Ease the Cartel, Back the Groups in Government, Invest Here,
    Keep the Peace) show the discounted price as their size, and it asks Invest Here from a firm at 45 Favor or more
    as before.

### pa6 S1: the actor's kind, the Funds rate by kind, a movement's readings (items 432 to 434; 2026-12-01)

The chassis's first slice (`docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md` § 8, S1): `te_pa_funds_year`
dispatches on the record's kind (`te_pa_is_ma`), a firm's rate moved word for word to `te_pa_funds_year_firm`, and
`te_pa_ma_values.txt` holds a movement actor's readings. Nothing makes a movement actor yet and nothing a player sees
changes. No self-check (S4 adds `ma_hooks_read`). A clean log proves nothing for a movement's path (the chassis § 7.7):
the readings below do. The three setups are the builder's (`/home/jakef/src/.vic3te-wave/scratch/pa6/s1/setups/`,
outside the repository): `pa6s1_eq.txt`, `pa6s1_ma.txt`, `pa6s1_clean.txt`, each given at `start`.

432. **The firms' rate is unchanged (the equivalence probe, § 7.7 item 3).** On the 1900 save of the 64-year AI-only
    run (`te_qa_fixture_4c788705a12e_d19000101`, the rule on), with this build deployed, run `pa6s1_eq` once loaded
    and again after a monthly pulse (`enter-game`, `advance 31`). Each run logs `TE_EQ te_pa_funds_year firms=N diff=0
    max=0` with N about 131, and `TE_EQ te_pa_funds_year nonzero=K is_ma=0 sample_new=X sample_old=X` with K above 0
    and the two samples equal. Any `diff` above 0, `is_ma` above 0, or `nonzero=0` (a comparison of zeros) fails it.
    Then delete `te_pa_funds_year_old` (`te_pa_core_values.txt`) in the next slice's pull request. **Read in game on
    2026-12-01** (QA session `20261201T225301Z`, the 1900 fixture `te_qa_fixture_4c788705a12e_d19000101`, vanilla
    1.15.3, the mod at `56765369a`): as loaded `firms=131 diff=0 max=0`, `nonzero=126 is_ma=0`, and after a monthly
    pulse `firms=132 diff=0 max=0`, `nonzero=127 is_ma=0`, the samples 1118422.79 and 1117586.61 (each run's two
    equal). Passed; S2 deleted `te_pa_funds_year_old`.
433. **A hand-armed movement reads above 0.** Same session: `pa6s1_ma` arms Britain's best-supported movement that is
    neither insurrectionary nor cultural or religious and logs one `TE_S1` line a reading. Expect `found=1`, `is_ma=1`,
    `hosted=2` (no type is hosted on `main`), a `support` above 0, `home_gdp` Britain's GDP, `dues_year` = support x
    GDP x 0.0025 (half that with `suppressed=1`), `funds_year` the same figure and `fy_is_dues=1`, `dues_quarter` a
    quarter of it, `cond=0` (no last support) and `cond_grown=1` (a last support of half today's), and, with
    `voice=1` or `3`, at least one `temper_*` line not 0 (with `voice=2` all four 0; `temper_attach` is the
    traits' and ideology's part alone: the culture term, +0.5 where the voice's culture is a primary culture of the
    country and -0.5 otherwise, is added by the movement actor's turn, `te_pa_ma_turn`, as the firm's turn adds it,
    and item 435 reads it). Then `pa6s1_clean` logs `cleared=1`. **Read in game on 2026-12-01** (the same session):
    `found=1`, `voice=1`, `is_ma=1`, `hosted=2`, `suppressed=2`, `support` 0.1546 (0.1556 a month on), `home_gdp`
    151,935,621 (154,747,884), `dues_year` 58,738.31 (60,216.27), which is support x GDP x 0.0025, `funds_year` the
    same with `fy_is_dues=1`, `dues_quarter` 14,684.57 (15,054.06), `cond=0`, `cond_grown=1`, Boldness -0.50,
    Force 0, Paternalism 1.00, attachment's part 0, and `cleared=1`. Passed. One engine assertion was logged when a
    setup ran on the country-select screen before `enter-game`: enter the game before the first setup.
434. **For S4's soak: dues against the pops' income.** The owner's bound (2026-12-01): dues are new money "as long is
    it is small relative to the pops total income". No script reads the pops' income; GDP is the nearest reading
    (`te_pa_ma_values.txt`, `te_pa_ma_dues_share`). In the soak's AI probe, print each movement actor's dues a year
    beside its country's GDP and the share, dues over GDP: 0.025% at a tenth's support, 0.25% at all of it, half while
    suppressed. Beside the soak's save, read the pops' wage bill (`scripts/analysis/econ_save_series.py`, the
    pops' budget's wages) for the same countries and give dues over wages: about 0.125% at a tenth's support at the
    median wage share one game measured (a fifth of GDP), at most about 4% at all of it where wages are a sixteenth
    of GDP. Larger than that, take it to the owner before S5 sets labor's share.

### pa6 S2: movement actors are walked beside firms and take their own turn and quarter (items 435 to 438; 2026-12-01)

The chassis's second slice (the design's § 8, S2; private_actors.md § The Turn, "A movement actor's turn and quarter"):
beside each of the chassis's company walks a walk over the country's political movements, a movement actor's own turn
(`te_pa_ma_turn`) and quarter (`te_pa_ma_quarter_one`, its dues as income), and its row on `te_pa_ma_rows`. Nothing
makes a movement actor on `main` yet (S4's attach), so a game shows nothing new and no self-check is added; a clean log
proves nothing for a movement's path (the chassis § 7.7): the readings below do. The setups are the builder's
(`/home/jakef/src/.vic3te-wave/scratch/pa6/s2/setups/`, outside the repository): `pa6s2_arm.txt`, `pa6s2_read.txt`,
`pa6s2_clean.txt`, each given at `start`; each logs `TE_S2` lines, and a reading of 0 is printed as a literal (a
variable set to 0 holds no value).

The session, on this build deployed: `start --as GBR --switch-rule te_private_actors_rule=te_private_actors_enabled`
with the three setups (a fresh 1836 save; the rule switched on 2 January), `enter-game` (before the first setup),
`run-setup pa6s2_arm`, `advance 122`, `run-setup pa6s2_read`, `run-setup pa6s2_clean`, `stop`; then `grep -a TE_S2`
the run's `debug.log`. Four monthly pulses pass: the actors' turn at the first, their quarter at the third.

435. **Armed by hand, each takes one turn and one quarter.** `pa6s2_arm` logs `rule=1`, `actor=1 found=1` (Britain's
    best-supported movement that is neither insurrectionary nor cultural or religious) with its `support`,
    `home_gdp` and `dues_quarter` (support x GDP x 0.0025 / 4, half while suppressed), and `actor=2 found=1`
    (France's, an AI government's). With `actor=1 found=2` Britain has no such movement: start again `--as USA`.
    `pa6s2_read` then logs, for each actor: `turns=1`, `turn_in` 8 or 9 (12 at the turn, less the pulses since),
    `age_q=1`; `funds` above 0, `dues_acc` the same figure (the quarter's dues, nothing spent: it holds no holding),
    and `funds_per_dues_q` above 0 (Funds against one quarter's dues read now: about 1 where support held steady over
    the two months, below 1 where it grew, as the quarter's dues were collected at the lower support, and above 1
    where it fell); `dues_y=0` (the first turn tallied no year). Any `turns` but 1, `age_q` but 1, or `funds=0` fails
    it. (Corrected 2026-12-01: the item first asked for 0.9 to 1.1, which assumed steady support; France's movement
    went from 12% to 18% support between its quarter and the read and gave 0.73.) **Read in game on 2026-12-01**
    (QA session `20261202T010347Z`, the S3 slice's "before" run on the build with S2 merged, the fresh save
    `te_qa_fixture_2fb1153d2fac_sda90a2cd`, vanilla 1.15.3, as GBR): `rule=1`, `actor=1 found=1` (Britain: support
    0.1554, GDP 26,589,193, `dues_quarter` 2,583.97) and `actor=2 found=1` (France: support 0.1183, `dues_quarter`
    1,751.24). On 13 May 1836 each had `turns=1`, `turn_in=9`, `age_q=1`, `dues_y=0`; Britain `funds` 3,838.06 =
    `dues_acc`, `dues_q_now` 4,004.38, `funds_per_dues_q` 0.958; France `funds` 1,892.92 = `dues_acc`, `dues_q_now`
    2,590.43, `funds_per_dues_q` 0.730 (support 0.1200 at its turn, 0.1806 at the read). Passed.
436. **The turn wrote the record from the movement's readings.** For each actor: `cond=0` (the first turn has no
    last support), `sup_last` above 0 and near `support`; `cycle` the country's economic cycle (any figure, 0 at a
    neutral cycle); `ig=1` with `ig_gov` and `ig_marginal` 0 or 1 (`ig=2` when it influences no group, then both 0);
    `voice` 1 (a supporting character) or 3 (its group's leader), and with `voice=2` every temperament line 0 and no
    `attach_raw` line; `bold`, `force` and `patern` each -1 to 1; `attach` equal to `attach_raw` + 0.5 with
    `primary=1` or `attach_raw` - 0.5 with `primary=2`, held to -1..1 (the culture term, as the firm's turn adds it);
    `seat=1` (the capital) and `fallback=1`; `posture=0` for Britain's (a player's government sets none), and for
    France's `posture=1` with `ig_gov=1`, else `-1` with `ig_marginal=1`, else 0 (the AI government's posture, line
    14 to 16 in France's ledger, in the firm's words until S3). After the quarter `conn` is 19.00 with `ig_gov=0`,
    20.25 with `ig_gov=1` and posture 0, 20.88 with `ig_gov=1` and posture 1 (20 less the quarter's 5% fading, plus
    a quarter of 5 a year in government, times 1.5 while Favored), and `stand` 50.00 (no Standing terms: its anchor is
    the neutral 50). An `attach` that equals `attach_raw` with a voice fails it (the culture term not added). **Read in
    game on 2026-12-01** (the same session): both `cond=0`, `cycle=0`, `ig=1` with `ig_gov=0` and `ig_marginal=0`,
    `voice=3`, `seat=1`, `fallback=1`, `posture=0` (France's AI government left it Tolerated, its group neither in
    government nor marginalized), `conn` 19.00 and `stand` 50.00; Britain `sup_last` 0.2222 (support 0.2247 at the
    read), Boldness 1.00, Force 0.50, Paternalism 0, `attach` 0.50 from `attach_raw` 0 with `primary=1`; France
    `sup_last` 0.1200 (0.1806 at the read: its support rose half again in the months between, so "near" did not
    hold, and nothing is wrong), Boldness 0, Force -0.50, Paternalism 0, `attach` 0.50 from 0 with `primary=1`.
    Passed.
437. **Its row is on its own list.** For each country `ma_rows=1`; for each actor `row=1`, `on_ma=1`, `on_firms=2`,
    `row_firm=1` (the row names the movement), `row_funds` equal to `funds` (the row synced at the quarter, nothing
    since), `row_dues=0` (the year's dues reach the row at the second turn), and no `row_power` line (a firm's figure
    on a movement actor's row). The Private Actors tab's Firms roster and overview show the same firms as before the
    arm: no movement there (S3 draws their section). Then `pa6s2_clean` logs `cleared=2`. **Read in game on
    2026-12-01** (the same session): `ma_rows=1` for each country; for each actor `row=1`, `on_ma=1`, `on_firms=2`,
    `row_firm=1`, `row_funds` equal to `funds` (3,838.06 and 1,892.92), `row_dues=0`, no `row_power` line
    (`firm_branch=2`). The Firms roster was the same picture on both builds (item 443). `pa6s2_clean` was not run in
    that session (S3's setups followed). Passed.
438. **The rule off and on, by hand.** With a movement actor armed (`pa6s2_arm`, a month passed), switch the rule off
    (the change-country screen, or a session's `--switch-rule` on a save of it): at each country's next monthly pulse
    its `te_pa_ma_rows` goes with every row destroyed, and each movement actor keeps its record (`te_pa_init`,
    `te_pa_funds`, `te_pa_turn_in`): read `has_variable_list = te_pa_ma_rows` no and the record's fields yes. Switch
    it on again: the first pulse after rebuilds the list (`te_pa_rows_check`, `ma_rows=1` in `pa6s2_read`), and the
    actor's months to its turn resume where they stood. Not read: the harness switches a rule only in a fresh save of
    its own, so a mid-game switch is the owner's, by hand. S4's item 450 plants a year off instead and reads the
    resume's movement walk.

### pa6 S3: a movement actor's row, page, ledger lines and text (items 439 to 444; 2026-12-01)

The chassis's third slice (the design's § 8, S3; private_actors.md § The Tab, "Movements", § The Window, "Movement
actors", § The Ledger, "A movement actor's lines"): the movement actors' own section on the tab and heading in the
window, their row and page, the ledger line's and Recent's movement variants, the entry's kind (`te_pa_l_akind`) and
the turn's lines 343 and 344. Nothing makes a movement actor on `main` (S4's attach), so a game there shows nothing new;
a clean log proves nothing for a movement's widgets, and the pictures below do. The setups are the builders'
(`/home/jakef/src/.vic3te-wave/scratch/pa6/s2/setups/` and `/home/jakef/src/.vic3te-wave/scratch/pa6/s3/setups/`,
outside the repository): S2's `pa6s2_arm.txt` and S3's `pa6s3_turn.txt` (a second turn, so the year's dues reach the
row), `pa6s3_lines.txt` (one line of each form a movement actor's ledger can hold, written through the ledger's one
writer) and `pa6s3_read.txt`, each given at `start`; each logs `TE_S2` or `TE_S3` lines.

The session, once on the build before this one (the "before": `main` deployed, without this slice) and once on this
build deployed, the same steps on the same fresh save: `start --as GBR --switch-rule
te_private_actors_rule=te_private_actors_enabled` with the four setups, `enter-game` (before the first setup),
`run-setup pa6s2_arm`, `advance 122`, `run-setup pa6s3_turn`, `advance 31`, `run-setup pa6s3_lines`, `run-setup
pa6s3_read`; then the pictures (`view set:com_open_window=te_systems_window then set:te_systems_window_tab=private_actors`,
`crop`, `hover`, `click` inside the standing HUD grant), `stop`, and `grep -a TE_S` the run's `debug.log`. With
`actor=1 found=2` in `pa6s2_arm`'s lines Britain has no fitting movement: start both runs again `--as USA`.

439. **Each movement actor's line carries its kind.** `pa6s3_lines` logs, for each actor, `verb=343`, `344`, `15`,
    `14 known=0` and `16 gone=1`, each `akind=2` on this build (`akind=1` on the before), and `verb=344 target=1`
    while the actor has a voice. `pa6s3_read` logs, for each country, `ma_lines` equal to `ma_akind` (every line a
    movement actor wrote, by hand or at its turns, carries the field) and `firm_akind=0` with `firm_lines` above 0
    (no firm's line has it, on either build). Then, for each actor, `row_sup` equal to `sup_last` (above 0),
    `row_dues` above 0 (the second turn moved the year's dues to the row) and `row_cond` 1, 2 or 3; on the before
    `row_sup=0`. Any `akind=1` on this build, or a `firm_akind` above 0, fails it. **Read in game on 2026-12-01** (QA
    sessions `20261202T010347Z`, the before, and `20261202T013307Z`, this build on the fresh save
    `te_qa_fixture_72ee61b513e0_sda90a2cd`, both vanilla 1.15.3 as GBR): on this build every line `akind=2` and
    `verb=344 target=1` for both actors; `ma_lines=5`, `ma_akind=5` and `firm_akind=0` for both countries
    (`firm_lines` 2 for Britain, 0 for France, which had no firm's line yet); Britain `row_sup` = `sup_last` = 0.1997,
    `row_dues` 3,657.25, `row_cond=2`; France 0.1510 for both, `row_dues` 1,886.30, `row_cond=1`. On the before
    every line `akind=1`, `ma_akind=0` and `row_sup=0`. Passed.
440. **The tab's Movements section.** On this build, the tab in its narrow layout: after Standing Orders, a heading
    "Movements" with the count 1, then one row, Britain's movement: its icon, its own vanilla name (the movement's
    name as the Politics panel gives it, no "firm" anywhere), its condition (Growing, Steady or Weakening, as
    `row_cond`) over "Dues: £…" (the figure `row_dues` gives), four short bars, and the arrow; then "Firms" and the
    roster. Full screen (`set:te_systems_window_wide=yes`): the section at the foot of column 1. Hover the icon:
    vanilla's movement tooltip. Hover the condition cell: the rule (growing at a fifth's rise, weakening under 3% and
    falling) and the dues. Hover each bar: Funds (its money and the cap), Connections, Standing, Favor, each about
    "the movement". Click the icon: the movement's own panel opens. On the before there is no Movements heading.
    **Read in part on 2026-12-01** (the crop `crop_03_after_tab_wide.png` of session `20261202T013307Z`, full screen):
    the Movements section at the foot of column 1 with the count 1 and one row, the Royalist Movement (its name cut
    by the crop's edge), "Steady" over "Dues: £3.65K", four bars and the arrow. The narrow layout, the hovers and the
    icon's click were not taken.
441. **The window on a movement actor.** Click the row's arrow: the window opens with "Movements" above "Firms" in the
    list, the movement's row greyed; the page shows its icon and name, "Posture:" (Tolerated for Britain's, as a
    player's government sets none), "Voice:" and a character's name (or "None"), "Condition:" and "Support:" (the
    share `sup_last` gives), Grievance at 0, then Currencies: Funds with Dues, Other, Points Bought and Upkeep;
    Connections' four tallies; Standing's Drifting To and From Events; Favor's Earned and Faded. Hover Posture: what
    each posture does to a movement and how an AI government sets it; hover Voice: the four temperament figures.
    Click the page's icon: the window closes and the movement's panel opens. Click a firm in the list: its page is
    the firm's, as on the before. **Read in part on 2026-12-01** (the crop `crop_08_after_ma_page.png` of the same
    session): "Movements 1" above "Firms 2", the page's icon and "Royalist Movement", "Posture: Tolerated", "Voice:
    Edward Smith-Stanley", "Condition: Steady", "Support: 19%" (`sup_last` 0.1997: the `|%0` format truncates, so S4
    shows a tenth of a percent), "Grievance: 0.0", Funds £3.65K with Dues £3.65K, Other £0, Points Bought £0 and Upkeep
    £0, Connections 19 (Gained 0.0, Spent 0.0, Faded 1.0, From Events 0.0), Standing 50 (Drifting To 50, From Events
    0.0), Favor 0 (Earned 0, Faded 0.0). Whether the row is greyed cannot be told from the crop; the hovers and the
    clicks were not taken.
442. **The ledger lines and Recent.** Open the tab's ledger (`set:te_pa_ledger_open=yes`): among the firms' lines,
    newest first, "A disbanded movement is now Restrained by the state", "Author unknown: a movement is now Favored by
    the state", "<movement> is now Tolerated by the state", "<movement> has a new voice, <character>" and "<movement>
    is weakening", each name the movement's vanilla name, for Britain's actor; hover one: "Recorded this month." The
    firms' lines read as on the before. In the window, the movement's page's Recent lists its three known lines that
    are not gone (Tolerated, the new voice, weakening) and no firm's; a firm's page's Recent lists none of them.
    **Read in part on 2026-12-01** (the same session's crops): the tab's ledger shows the five lines, newest first,
    in those words with "Royalist Movement" and "Edward Smith-Stanley", above the firms' two (East India Company's
    patronage and its new goal); the movement's Recent lists its three; Hudson's Bay Company's page reads "Nothing
    recorded of it lately." The hover was not taken.
443. **The firms are unchanged.** On both builds, the same save at the same date: crop the tab's Firms roster (full
    screen, column 2) and one firm's page (its arrow, the firm first in the roster): the two builds' pictures are the
    same (the narrow tab moves the roster down by the Movements section on this build, and nothing else). **Read on
    2026-12-01** (the two sessions above): the Firms roster's crops are the same picture (787 x 248 px, no pixel
    whose three channels differ by more than 30 in all); Hudson's Bay Company's page is the same but for the list column's Movements
    heading and three figures that moved with the date (the before was read on 23 June, this build on 28 June: Funds
    £465 and £464, Political Climate +5.1 and +4.9, Drifting To 55 and 54). Passed.
444. **The before's one company read on a movement, and the logs.** On the before, the tab's ledger draws a movement
    actor's lines with the firm's row, whose text reads `Var('te_pa_l_actor').GetCompany.IsValid` on the movement:
    note what it shows ("A dissolved firm …" when the read is false, a blank name when true) and any `gui.log` or
    `error.log` line naming a `gui/te_pa_*.gui` file, `GetCompany`, "Failed to", "Invalid promote", "Could not find" or
    "is not valid" from that moment. On this build no such line is drawn by the firm's row (item 442), and a line
    of either log naming a `gui/te_pa_*.gui` file, `GetPoliticalMovement`, `te_pa_ma_` or `te_pa_l_is_ma_value` is a data
    error in a movement's widget: report it with the picture it went with. **Read in part on 2026-12-01**: neither
    session's `error.log` or `debug.log` holds a line naming `te_pa_widgets.gui`, `GetCompany`,
    `GetPoliticalMovement`, `te_pa_ma_` or `te_pa_l_is_ma_value` (`gui.log` was not copied into the run folders). The
    before's ledger was closed in its crop, so what its firm row drew for a movement's line was not seen.
    **That "no line" was wrong about one (2026-12-02).** The short dated run of 2026-12-02 (run `20261202T071724Z`,
    `main` at A1a) begins its `fixture_error.log` with `Invalid promote 'Var'(1) for
    'ScriptContainer.MakeScope.Var('te_pa_r_firm').GetPoliticalMovement.GetCountry', requires non const promote` and
    `failed reading property, at gui/te_pa_widgets.gui:7929`: Recent's `datacontext` in `te_pa_ma_page_recent`, there
    since S3. Every S4 session's `error.log` (`20261202T030222Z` on) begins with the same two lines (at line 7763 then).
    The engine logs them as it loads the `.gui` files, before the database. Both S3 sessions' copies of `error.log` and
    `debug.log` (`20261202T010347Z`, `20261202T013307Z`) begin about a minute later, at the database's checks (`Flag
    'BAL' is set but is never used`), so the logs this item read held none of the load's lines. Both sessions started
    with `--switch-rule` and the S4 sessions did not; whether that made the copies late is not known. With the property
    dropped, Recent kept the window's `Country`, which is the movement's, so item 442's Recent drew right. Item 459 makes
    that the design and checks the logs from the launch on.

### pa6 S4: a movement actor's record is made, mirrored, re-attached and carried through a civil war (items 445 to 453; 2026-12-01)

The chassis's fourth slice (the design's § 8, S4; private_actors.md § The Movement Host): the host's attach and
suspend, the country's mirror of each record, the resume's movement walk and the civil war's restore. On `main` nothing
is hosted (`MA_HOSTED` empty, `te_pa_ma_debug_on` 0), so a game there shows nothing new and every reading below needs
**the debug host's build**: `main` with that one value set to 1, deployed for the night and never committed. A clean
log proves nothing for a movement's path (the chassis § 7.7): the readings below do. The setups are the builder's
(`/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/`, outside the repository, written by `make_setups.py` beside them): `pa6s4_read.txt`, `pa6s4_suspend.txt`,
`pa6s4_back.txt`, `pa6s4_offyear.txt`, `pa6s4_offyear_read.txt` and `pa6s4_clean.txt`, each given at `start`; each
logs `TE_S4` lines, with a 0 printed as a literal and codes 1 yes / 2 no.

**The debug host's build** (in the main checkout, on `main` with S4 merged; no pull, merge or edit in the main checkout
until it is put back, since the deploy watcher would deploy it and a dated run then ends `build_changed`; worktrees
are fine; the scripted-effect count does not change):

    cd ~/src/Vic3TimelineExtended && git switch main && git pull --ff-only && git status --short   # prints nothing
    sed -i 's/^te_pa_ma_debug_on = 0$/te_pa_ma_debug_on = 1/' common/script_values/te_pa_ma_values.txt
    git diff --stat                    # 1 file changed, 1 insertion(+), 1 deletion(-)
    ./scripts/deploy.sh                # the dry run, on its own: te_pa_ma_values.txt, and no `deleting` line
    ./scripts/deploy.sh --apply

**Putting `main` back** (after items 445 to 453's debug sessions, before item 451):

    cd ~/src/Vic3TimelineExtended && git checkout -- common/script_values/te_pa_ma_values.txt && git status --short
    ./scripts/deploy.sh                # the dry run: te_pa_ma_values.txt back, no `deleting` line
    ./scripts/deploy.sh --apply

445. **The soak: every movement type hosted, 1836 to 1900.** With the debug host's build deployed and the machine quiet
    (no test suite or audit beside it): `python3 -m game_qa fixture --until 1900 --dry-run` gives a key of its own
    (not `4c788705a12e`, the 1900 run of 2026-12-01) and `rules.last_applied` must list `te_private_actors_enabled`
    (the run plays under the owner's last lobby rules); then, with the owner's grant of the hours, `python3 -m game_qa
    fixture --until 1900 --permission "<the owner's grant>" --max-hours 6` in the background. Read the reply's
    `timing` against the band four recent runs to 1900 give for a whole run, 0.62 to about 0.78 s a game day: 0.620
    (2026-12-01, 4 h 4 min, the fast one: the soak's profile per tick matched two host-less runs within about 5% and
    was slower than this one in every tick by the same share, ticks with no script pulse included), 0.712 (the soak
    of 2026-12-02, 4 h 39 min, every type hosted), and 0.65 to 0.74 (2026-11-29, 1.15.2, to 1882) and 0.69 to 0.78
    (2026-11-16, 1.15.1) by eight-year period. Above the band, or a gap that grows with the movement actors (the
    soak's world held 714 to 821 from 1837 and its extra time a day did not follow them), is the host's cost, to
    report with the years it grew in. From the run folder's `fixture_debug.log`:
    `grep -a "TE_SELF_CHECK" fixture_debug.log | grep " ma_"` gives `ma_hooks_read` OK in the first months (item
    447), `ma_mirror_round_trip` OK at the first type to re-form a month or more after its movement disbanded (item
    452) and, only where revolutionaries won, `ma_revolution` OK (item 452 reads a BROKEN); `grep -a "TE_SELF_CHECK
    BROKEN"` should hold no
    line it did not hold in the last run. `python3 scripts/analysis/ai_probe_report.py report <run>/fixture_debug.log
    --md <scratch>/soak_report.md`, section 6c: the movement actors a country holds (the world's movements were about
    1,090 in 1836 and 1,329 in 1900 in the last run, the actors those less the cultural and religious and the three
    types a country can hold two of, `Plan.ma_keyed`: 7 slave revolts in 1900 and no other; about 35 form
    and 17 disband a year), not yet turned falling to a few percent
    after the first year, the conditions' shares, their dues a year, and the host's lines (organized, re-formed,
    disbanded) above 0 by the 1850s. From the 1900 save: `python3 scripts/analysis/pa_save_scan.py
    "<save games>/te_qa_fixture_<key>_d19000101.v3" --json <scratch>/extract_soak_1900.json`, then `python3
    scripts/analysis/pa_save_scan.py soak=<scratch>/extract_soak_1900.json --movements --movements-csv
    <scratch>/ma_1900.csv`: movement actors about the save's movements less the cultural, religious and keyed ones, Funds
    above 0 for every actor that has turned, and dues above 0 but where the Funds stand at their cap (dues are credited
    only up to the room under it, `te_pa_ma_effects.txt`'s quarter: 553 of 822 actors read dues 0 in the soak's 1900
    save, 544 of them at a fill of 1.0), Connections and Standing inside 0 to 100, "Records waiting"
    the types disbanded and not re-formed, their months waited spread from 1 to decades (a record waits whole), and,
    under the table, "Types held twice in a country, hostable (expect none): 0" (a hostable type held twice would
    give its second movement the first's record: a finding, with the lines' ids) and the keyed or excluded ones, for
    the record (22 in the 2026-12-01 run's 1900 save, every one `religious_minority` or `cultural_minority`; the
    extract's `movement_types_held_twice` holds both). Item
    434's dues against GDP and wages comes from the same save and report.
    **Read on 2026-12-02** (the soak, run `20261202T072404Z`, `main` at `eb18d1786` with the debug host on; the
    analysis in `/home/jakef/src/.vic3te-wave/scratch/pa7/soak/analysis/report.md`): 0.712 s a day, 4 h 39 min,
    inside the band above; the soak against the 2026-12-01 run 1.08 to 1.20 by decade, and its profile per tick
    equal to or lighter than the host-less runs'. 6c by decade: actors 700 to 804; not yet turned 11.7% in 1836-39
    (48% in 1836, 4% in 1837), under 1% after; growing / steady / weakening 5 to 14% / 86 to 94% / 0.1 to 1.0%; dues
    £449K a year in the 1830s to £1,769K in the 1890s; 1837 to 1899, 872 organized, 166 re-formed, 431 disbanded. The
    1900 save: 1,277 movements, 831 of hostable types, 822 actors (the nine missing in uprisings still at war); Funds
    above 0 for all 822, dues 0 for 553 (the Funds cap: the expectation above is corrected); Connections 6.2 to 75;
    Standing exactly 50 on all 822 (movement actors have no Standing terms yet); 269 records waiting, months waited
    5 / 61 / 147 / 318 / 756 by quartile; hostable types held twice 0; keyed or excluded types held twice 22, every
    one a cultural or religious minority. Self-checks: `ma_hooks_read`, `ma_mirror_round_trip` and `ma_revolution` OK;
    new BROKEN lines `org_took_power` (item 454: fixed in the soak fixes' pull request), and two outside Private
    Actors (`ai_conscript_refresh`, Germany 1886; `law_sweep_unbuilt_country`, the Saskatchewan Uprising 1894). Most
    actors in one country: 10, Denmark. Passed.
446. **The firms against the 1900 run before it.** `python3 scripts/analysis/pa_save_scan.py
    pa5=/home/jakef/src/.vic3te-wave/scratch/pa5/extract_1900.json soak=<scratch>/extract_soak_1900.json` sets the
    soak's firms beside the 2026-12-01 run's (`firms_1900.csv` is the same extract's firms, a row each), and `python3
    scripts/analysis/ai_probe_compare.py side
    A=/mnt/d/vic3_qa_backups/runs/20261201T102948Z/fixture_debug.log:scripts/analysis/ai_probe_key.json
    B=<run>/fixture_debug.log:scripts/analysis/ai_probe_key.json --md <scratch>/soak_vs_1900.md` the two probe logs
    (`main`'s key reads both: it gained only ledger lines since). pa5's changes landed between the runs (Favor's earn
    table, who is a rival, which law a firm asks for, the monopoly law, the ministries), so Favor, rivals, law picks
    and charters may differ; S1 to S4 must leave the rest alone, and one run is one sample. Read the firms and their
    countries (131 in 77), their goals' shares, Funds and the year's income, Connections, Standing, the holdings and
    the declared moves against the budget (6b: movement actors declare nothing yet): a difference beyond what two
    runs of one build show (a tenth or so) is a finding to take to the owner with both tables. In 6a, "Executives,
    firms founded or ended" and "Threshold" now count the movement actors' 340 to 344 lines too: subtract 6c's.
    **Read on 2026-12-02** (the soak against the 2026-12-01 run, 1900 saves): firms 114 in 68 countries against 131 in
    77; goals (A Friendly Law / Dominance / Labor Peace / Cheaper Inputs) 51 / 27 / 12 / 14 against 64 / 32 / 21 / 6,
    the shares within about 5 points by decade; cartels, presses, foundations, company towns and labs 12 / 59 / 47 /
    27 / 3 against 18 / 65 / 44 / 27 / 2; Funds median £1,193 against £1,139, income median £1,423 against £1,829,
    Connections 29.3 against 28, Standing 57.5 against 56; firm-years 3,448 against 3,893, declared moves 114 against
    141 (the same rate a firm-year within a tenth), the state's actions 213 against 230. Two differences beyond a
    tenth: fewer firms and Market Power's median halved (0.097 against 0.207), from worlds that diverged (the
    2026-12-01 run's subject countries fell from 95 to 48 in 1880-85; the soak's stayed about 97), not from the host;
    and the 20-line ledgers 78% movement lines (2,729 of 3,494, 1,399 of them 344, "has a new voice"), crowding the
    firms' patronage and campaign lines out: the soak fixes stop writing 344.
447. **The hooks read on a movement (`ma_hooks_read`).** In the soak's log, `TE_SELF_CHECK OK ma_hooks_read
    turns=20 dues=20 support=20 axis=` 1 or more, with `first_dues` above 0 and `first_support` between 0.01 and 1.
    BROKEN names which read failed; the Self-checks table gives the fallback. **Read on 2026-12-02** (the soak): `OK
    ma_hooks_read turns=20 dues=20 support=20 axis=11 first_dues=132 first_support=0.065`, January 10, 1836. Passed.
448. **The first pulse attaches every hosted movement.** On the debug host's build: `python3 -m game_qa start --as GBR
    --switch-rule te_private_actors_rule=te_private_actors_enabled --setup pa6s4_read=/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/pa6s4_read.txt --setup
    pa6s4_suspend=/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/pa6s4_suspend.txt --setup pa6s4_back=/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/pa6s4_back.txt --setup
    pa6s4_offyear=/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/pa6s4_offyear.txt --setup pa6s4_offyear_read=/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/pa6s4_offyear_read.txt --setup
    pa6s4_clean=/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/pa6s4_clean.txt --permission "<the owner's go-ahead>"` (a fresh save of this build is made
    first, two to four minutes), `enter-game`, `advance 31`, `run-setup pa6s4_read`. Expect `rule=1`, `debug=1`,
    `hosted` = `actors` = `ma_rows` = `mirrors` = `mirror_match` (Britain's movements less the cultural, keyed and
    religious; `movements` counts those too), `unhosted=0`, `bare=0`, `waiting=0`; for each of the three actors
    printed, `funds` above 0 (a year's dues to start), `born` the month of that pulse (`te_history_month_index`, the
    year × 12 + the month counted from 0: 22032 for January 1836, 22033 for February), `conn` 20.00,
    `stand` 50.00, `fields` above 0, `row=1`, and `turns=1` with `turn_in=12` for an actor whose first turn fell at
    that pulse, else `turns=0` and `turn_in` 1 to 11. No 340 line yet (`te_pa_q_in` is set at that pulse, after the
    attach). Any `bare` or `unhosted` above 0, or `mirror_match` below `actors`, fails it. **Read on 2026-12-02**
    (session `20261202T121959Z`, a fresh 1836 game as Britain): three hostable movements attached at the January
    pulse (`born=22032`), none bare or unhosted. Passed.
449. **Suspended by hand, the record waits and comes back whole.** Same session: `advance 92` (a quarter passes), then
    `run-setup pa6s4_suspend`; `wait=1` or `found=2` asks for `advance 31` and the setup again. It lets go the
    best-supported actor whose turn and quarter are more than a month away (as its movement's disbanding does, the
    mirror written; the movement stays, as one that re-forms). Expect `found=1 wait=2`, its `type`, its record, then
    `after_init=2`, `after_turn_in=2`, `after_row=2`, `after_kind=1` (the other fields stay until the movement goes),
    `mirror_month_now=1`, `mirror_funds_same=1`, `mirror_born_same=1`, `mirror_init=1`, `mirror_turn_in_same=1`,
    `rows_naming_it=0`, `lines_342=1`. Then `advance 31` and `run-setup pa6s4_back`: the next pulse attached it again.
    Expect `found=1`, `gap=1`, `init=1`, `kind_2=1`, `funds_same=1`, `born_same=1`, `turns_same=1`, `age_q_same=1`,
    `turn_in_one_less=1` (the countdown ran after the attach), `fields_same=1`, `rows_naming_it=1`, `lines_341=1`,
    `lines_342=1`, `lines_340=0`, `mirror_month_now=1`, and `voice=2` (the voice is not mirrored, and attach drops
    the one the movement kept through the hand suspend: the record has none until its first turn; `voice_was` reads
    2 always since the soak fixes, which dropped the last voice with the 344 line); and in the run's `debug.log`
    `TE_SELF_CHECK OK ma_mirror_round_trip` with `fields` = `of`, `funds` = `funds_was`, `turns` = `turns_was`,
    `months=1` and `stamp` = `now`, unless the country's pulse fell in the month of the suspend (`gap=0`): the
    round-trip self-check does not fire then, and is left for a later suspend. On the tab, the movement leaves the
    Movements section at the suspend and is back, with its figures, after the pulse, its page reading "Voice: None"
    until its next turn. **Read on 2026-12-02** (session `20261202T121959Z`): the suspend left the row and the record
    waited in the mirror; the restore kept Funds, turns, age and the field count, with no voice. The round-trip
    self-check did not fire: Britain's pulse fell in the month of each suspend (`gap=0`); the soak read it OK (item
    452). The setups' prints read three unset variables with no guard (`te_pa_fv`, `te_pa_inc_dues_y`,
    `te_pa_ma_sup_last`): the harness's noise, not the mod's. Passed.
450. **A year of the rule off, planted: the stamps move by 12 and a waiting record's once.** The harness switches a
    rule only in a fresh save of its own, so this plants the year: `run-setup pa6s4_offyear` lets one more actor wait
    (its stamp `te_pa_ma_sc_month` set to this month first, so the mirror holds it), plants the same stamp on every
    other movement actor of Britain's, and sets Britain's `te_pa_off_month` 12 months back, as a rule switched off a
    year ago leaves it. Expect `planted=1`, `waiting=1` and `stamped_attached` the actors left. Then `advance 31` and
    `run-setup pa6s4_offyear_read`: at the pulse, `te_pa_resume` moved every attached record's stamp by the months
    off, and the attach after it gave the waiting record back with its stamp moved by its own wait alone. Expect
    `off_month_gone=1`, `pulse_month` one more than `planted_month` (or equal), `attached_moved_12_off` =
    `stamped_attached` (each stamp now the pulse's month + 12: 12 months off and the month since the plant),
    `attached_moved_otherwise=0`, `attached_stamp_gone=0`, `wait_init=1`, and `wait_moved` = `wait_want` (the
    months from the plant to the pulse, 1 or 0: never 12 more). `wait_stamp=2` means the round-trip self-check was
    still armed and read the stamp (its `TE_SELF_CHECK` line, `stamp` = `now`, says the same). Then `run-setup
    pa6s4_clean` logs `cleared` (the actors it marked), and `stop`. `grep -a "TE_S4\|TE_SELF_CHECK [A-Z]* ma_"` the
    run's `debug.log` for the record. The round-trip self-check stays silent if the pulse falls in the month of the
    suspend, as item 449 says. **Read on 2026-12-02** (session `20261202T121959Z`): the planted year moved the two
    attached stamps by 12 and the waiting record's by its own wait alone; the round-trip self-check did not fire
    (Britain's pulse fell in the month of the suspend). Passed.
451. **Back on `main`, the host leaves nothing behind.** After putting `main` back: `python3 -m game_qa start --as
    <the tag with the most movement actors in item 445's "Most in one country"> --save te_qa_fixture_<the soak's
    key>_d19000101 --setup pa6s4_read=/home/jakef/src/.vic3te-wave/scratch/pa6/s4/setups/pa6s4_read.txt`, `enter-game`, `advance 31`, `run-setup pa6s4_read`,
    `stop`. Expect `debug=2`, `hosted=0`, `actors=0`, `unhosted=0`, `ma_rows=0`, `mirrors=0`, `waiting=0`: the first
    pulse let every record go without a mirror write and cleared every mirror of a type no longer hosted. The tab's
    Movements section is gone, and the firms read as before. A session for reading only: a save made on the debug
    build leaves the records' other fields on its live movements once the host is off, so it is never one to play
    on (private_actors.md § The Movement Host). **Read on 2026-12-02** (session of 06:43, plain `main` at `479d1016d`
    with the debug switch 0, as Denmark, on the soak's 1900 save `te_qa_fixture_d5105e6304fc_d19000101`): `rule=1`,
    `debug=2`, `movements=12`, `hosted=0`, `actors=0`, `unhosted=0`, `bare=0`, `ma_rows=0`, `mirrors=0`, `waiting=0`,
    `mirror_match=0`: the first pulse let every record go and cleared every mirror. A1a's read on the same game:
    `organizations=0`, `other_actors=0`, and `record=2` for Denmark's labor movement, which still carries its old
    fields (`stage=3`, `cell=5.00`, `mil=60.50`, `named=1`), as § The Movement Host says a save made on the debug
    build does. Not read: the tab on `main` (not opened), so the Movements section's absence and the firms' rows are
    unseen. Passed but for the tab.
452. **Disbanding and re-forming for real, and a revolution.** In the soak's log and report: 6c's "Disbanded,
    waiting" and "Re-formed" above 0 (the on-action `te_pa_movement_disbanded` ran, and a later movement of the type
    took its record back), `ma_mirror_round_trip` OK (item 449's reading, on a real disbanding), and, where an
    uprising won, `ma_revolution` OK (the last run saw 160 civil wars begun and 102 won by 1900, so it should read).
    BROKEN with `born` and `want` means the restored record is not the nation's; BROKEN `loser=none`, logged at the
    win itself, means the loser did not resolve at `on_civil_war_won`, so no mirror was copied: either goes to the
    owner with the Self-checks table's fallback. No `ma_revolution` line means no revolution won where the loser held
    a mirror: note it, the check stays open. **Read on 2026-12-02** (the soak): 431 disbanded and 166 re-formed from
    1837 to 1899; `ma_mirror_round_trip` OK (`fields=79 of=79`, `months=1`, `stamp=22048 now=22048`, Makran, May 6,
    1837); `ma_revolution` OK (`born=22032 want=22032`, May 12, 1838, after Modena's peasant revolt won). Passed.
453. **Many movements on the tab.** Before putting `main` back: `start --as <the tag of item 451> --save
    te_qa_fixture_<the soak's key>_d19000101`, `enter-game`, `view set:com_open_window=te_systems_window then
    set:te_systems_window_tab=private_actors`, and crop the Movements section: its count, five rows and a "Show All"
    button under them, with Firms below in reach. Click "Show All": every row, and the button reads "Show Fewer";
    click it again: five. Full screen (`set:te_systems_window_wide=yes`): the same at the foot of column 1. A row's
    hovers and arrow read as item 440's; its arrow opens the movement's page (item 441's), with its figures after 64
    years: Funds held to its cap, Connections, Standing and Favor where they stood, its tallies, and Recent. The
    owner looks at both pictures. `stop`. **Read on 2026-12-02** (run `20261202T133143Z`, the debug host's build of
    `main` at `479d1016d`, as Britain, the soak's 1900 save; pictures in the run folder under
    `/mnt/d/vic3_qa_backups/runs/`): the Movements section shows its count (8), five rows and "Show All", with Firms
    below in reach (`crop_05_movements_narrow.png`, narrow; `shot_33.png`, full screen, at the foot of column 1).
    "Show All" in the full-screen layout drew all eight rows and the button read "Show Fewer" (`shot_46.png`). In the
    full-screen layout a row's arrow opened the page (item 457's `crop_39_page_union.png`). Not read: the click back
    to five rows; the arrow in the narrow layout (the harness's console covers the left fifth of the screen even when
    see-through). Passed but for the click back.

### Organizations A1a: an organization's identity, militancy, stages and holdings (items 454 to 458; 2026-12-01)

Slice A1a of the organizations design (private_actors.md § Organizations): the labor movement's organization, the
Union, on the movement actor's record, with its name, militancy, stage and holdings; the uprising's join, defeat and
win. On `main` nothing is hosted, so every reading below needs **the debug host's build** (§ pa6 S4 above says how to
make it and put `main` back), on `main` with A1a merged; under it the labor movement is an organization and every other
hosted type stays a bare movement actor. The setups are the builder's
(`/home/jakef/src/.vic3te-wave/scratch/pa7/a1a/setups/`, outside the repository, written by `make_setups.py` beside
them): `pa7a1a_read.txt`, `pa7a1a_force.txt` and `pa7a1a_back.txt`, each given at `start`; each logs `TE_A1A` lines,
with a 0 printed as a literal and codes 1 yes / 2 no. `check_terms.py` beside them reads `pa7a1a_read`'s lines.

454. **The soak's organizations, 1836 to 1900.** Item 445's soak, run again with A1a merged (the same commands, a new
    key; the scripted-effect count rises by 24, to 5,770). From the run's `fixture_debug.log`:
    `grep -a "TE_SELF_CHECK [A-Z]* org_"` gives `org_joins_uprising` OK where a labor uprising began (a revolution
    that only brewed is not one), `org_war_reads_started` OK a month into it and, where one won, `org_took_power`
    OK; a BROKEN goes to the owner with the Self-checks table's fallback. `grep -a "TE_ORG_STAGE"` gives the game's
    first 200 stage changes (20 before the soak fixes), a line each, with the movement's type as its number
    (`type`, `te_pa_gen_mv_n`) and its country's tag, a reading and not a check: `from`/`to` and `why` (1 the readings, 2 a ban,
    3 a defeat, 4 power, 5 a request); for `why=1` up, `mil` at or above `line_up` with `up_n` 2, and down, `mil`
    below `line_down` with `down_n` 2; `org`, `cell` and `arm` as `before>after`, so a fall shows `org=N>0` and
    `cell` the most of 5, its strength and N/2, a return `org` at least 10. A line that reads otherwise goes to the
    owner with the line. No `org_joins_uprising` line means no labor movement rose:
    note it, the check stays open. The probe's Z4 line (`ai_probe_report.py`): organizations by stage, the ledger's
    360 to 368 above 0 by the 1850s, militancy by band. From the 1900 save, `pa_save_scan.py ... --movements`:
    "Organizations (a stage)" about the countries whose labor movement reached 3%, "Stage (Moderate / Militant /
    Underground / Armed)" spread over the first three with few Armed (the Union's Armed line is 80), and "Militancy"
    quartiles to set beside § 8.1's worked readings (the Union under the Combination Acts 55.6). The design's figures
    are first guesses: the spread is the reading the owner tunes from, not a pass or a fail. Since the soak fixes,
    `grep -a "TE_ORG cw_"` gives a line at each revolution's start (`kept`, `method`, `vanilla_var`, `built`) and at
    each revolutionaries' win (`kept`, `built`), and `org_cw_type` the first start's verdict (Self-checks table);
    the probe's Z4 prints `n_org_<name>` for each of the lines 360 to 368. **Read on 2026-12-02** (the soak,
    `eb18d1786`): `org_joins_uprising` OK (`joined=22261 war_read=22261 link=1`, Portugal, February 24, 1855) and
    `org_war_reads_started` OK (Portugal, March 26, 1855); `org_took_power` BROKEN `type=none` at a peasant revolt
    (April 20, 1838): vanilla removes `civil_war_type_var` before the mod's hook, the verdict was spent on a type with
    no organization, and the Union's own win (Portugal, October 8, 1855) was never marked (fixed by the soak fixes;
    the OK is unread). The 20 `TE_ORG_STAGE` lines (the old cap, all by October 7, 1852): 16 rises Moderate to
    Militant at militancy 30.2 to 44.6 with `up_n` 2 against a line of 30, 4 falls Militant to Moderate at 13.3, 0, 0
    and 0 with `down_n` 2 to 4 against a down line of 20, all `why=1`, holdings unchanged and none under the floor of
    5: every line obeys the rules, though none named its country (fixed). The probe could not count 360 to 368
    (fixed); the 1900 ledgers kept 46 stage lines from 1884 to 1899: 20 grows militant, 8 goes underground, 4 comes
    out of hiding, 12 returns to lawful politics, 1 joins an uprising (Bali 1893), 1 defeated (South Africa 1891). The
    1900 save: 40 organizations, 16 Moderate, 19 Militant, 5 Underground, 0 Armed; militancy quartiles 0 / 19.6 / 29 /
    41.4 / 62.6; every labor movement at the floor holds one (40 of 40); Underground first in 1855, five by 1899, the
    smallest Unions (3.0 to 6.3% support). Passed but for `org_took_power`, open.
455. **The Union forms at the floor, is named, and its terms are the model's.** With the debug host's build deployed:
    `python3 -m game_qa start --as <a tag whose labor organization reads stage 1 or 2 in item 454's save, from
    pa_save_scan.py's --movements --tag table> --save te_qa_fixture_<the soak's key>_d19000101 --setup
    pa7a1a_read=/home/jakef/src/.vic3te-wave/scratch/pa7/a1a/setups/pa7a1a_read.txt --setup
    pa7a1a_force=/home/jakef/src/.vic3te-wave/scratch/pa7/a1a/setups/pa7a1a_force.txt --setup
    pa7a1a_back=/home/jakef/src/.vic3te-wave/scratch/pa7/a1a/setups/pa7a1a_back.txt`, `enter-game`, `advance 31`,
    `run-setup pa7a1a_read`. Expect `rule=1`, `debug=1`; `labor_at_floor_no_org=0` (every labor movement at 3% or more
    holds an organization; one in a country whose uprising is running waits for the war's end);
    `labor_record_no_name=0` (the floor wraps the attach: no labor record without an organization);
    `organizations` at least `labor_at_floor` (a founded organization stays when its support falls back);
    `named=1`, `name_part` 1 to 5 (the Union's names; 6 to 8 are its wing's, `wing_part`, drawn at its first arms) and `stage` 1 to 4. Then `python3
    /home/jakef/src/.vic3te-wave/scratch/pa7/a1a/setups/check_terms.py <the session's debug.log>`: a line a term, each
    term as it reads now beside the model's figure from the inputs printed, and the stored terms' sum beside `mil_raw`
    and `mil`; `RESULT: OK`. A term that DIFFERS: its input is read differently in game from the model's reading
    (the term's name and both figures go to the owner). **Read on 2026-12-02** (session `20261202T123116Z`, the soak's
    1900 save as Britain): `labor_at_floor_no_org=0`, `organizations=40`, Britain's Union named, stage 2, militancy
    36.57; `check_terms.py` `RESULT: OK`, every term equal to the model. Passed.
456. **A non-organization type is a bare actor.** In item 455's `read`: `other_actors` above 0 (the debug host holds
    every hostable type) and `other_actors_with_org_fields=0`: no stage, militancy, name, holding or term on any
    movement actor outside `ORG_BUILT`. On the tab (item 457's picture), a socialist or liberal movement's row shows
    its movement's name and no stage, and its page no Organization or Holdings section. **Read on 2026-12-02**
    (session `20261202T123116Z`): `other_actors=782`, `other_actors_with_org_fields=0`. The tab's picture was not
    taken (item 459). Passed but for the picture.
457. **The row and the page.** In the same session: `view set:com_open_window=te_systems_window then
    set:te_systems_window_tab=private_actors`, and crop the Movements section: the labor row shows the organization's
    name (an adjective and a Union part: "British Labor Assembly", "British Trades Council" and their kin) over "Labor Movement" in the lore color, and the stage word
    (Moderate white, Militant yellow, Underground gold, Armed red) over "Militancy N". Hover the stage (the line it moves up at, and the one it moves down below) and
    the militancy (the eighteen terms by name, "Together" equal to N). Click the row's arrow: the page's Organization
    section (name, kind "Union", stage and militancy cells) and Holdings (Union locals with a figure; Secret cells and
    the Workers' militia "Hidden" or none at Moderate). The owner looks at both pictures. **Read on 2026-12-02** (run
    `20261202T133143Z`, item 453's session): the labor row reads "British Union of Tr …", cut with an ellipsis in
    the narrow layout and in the full-screen one (item 468), over "Labor Movement", and "Militant" in yellow over
    "Militancy 36" (`crop_05_movements_narrow.png`). The militancy hover lists the eighteen terms by name with
    "Together 36.5, held to 0 to 100" under "Militancy: 36 of 100" (`crop_14_hover_militancy.png`: Its kind 10.0, Its
    voice's temperament 10.0, Its voice's ideology 3.0, Shut out of power 9.1, Repression 5.0, Favor -0.5, the rest
    0.0); the terms that raise militancy were drawn green and the one that lowers it red (item 469). The name's hover:
    "The Union of Trades" in bold, then "The organization of the Labor Movement: its members, offices and leaders, who
    decide how far outside the law the movement goes." (`crop_18_hover_name.png`). The page
    (`crop_39_page_union.png`): "Labor Movement", Posture: Restrained, Voice: William Fothergill, Condition: Steady,
    Support: 9.0%, Grievance: 0.0; Organization: "Name: British Union of Trades", "Kind: Union", "Stage: Militant",
    "Militancy: 36"; Holdings: "Union locals: 57 of 50, -5 a year" (item 470), "Secret cells: a secret, its strength
    unknown", "Workers' militia: a secret, its strength unknown"; Funds £153K, Dues £21.8K, Upkeep £1.03K,
    Connections 21, Standing 50, Favor 5; Recent: "The Union of Trades grows militant, and strikes and marches in open
    defiance (militancy 45)". Not read: the stage's hover (cropped as `crop_16_hover_stage.png`, its text not read).
    Passed but for the stage's hover and the name's ellipsis.
458. **A forced stage change writes its line and moves the holdings.** In the same session, `run-setup
    pa7a1a_force` (what a ban does at the next quarter: `te_pa_org_stage_set` TO 3 WHY 2): `before` the stage (1 or 2)
    and the three holdings; `after` `stage=3`, `org=0`, `cell` the most of 5, its strength before and half of `org`
    before, `arm` as before; `stage_month` = `now`; `ledger_verb=361`, `ledger_why=2`, `ledger_named=1`. The feed shows
    the notice (bad), "… goes underground"; crop it, the row's "Underground" in gold, and the page's Recent line naming
    the organization. `advance 1`, then `run-setup pa7a1a_back` (TO 2 WHY 5): `after` `stage=2`, `org` half the cells
    before or 10, the larger (its seed), `cell` halved, `ledger_verb=364`, `ledger_why=5`; the feed's notice (good), "… comes out
    of hiding". Each writes a `TE_ORG_STAGE` line (`why=2`, then `why=5`) while the game has logged fewer than 200.
    `stop`. **Read on 2026-12-02** (run `20261202T133143Z`, item 453's session): `pa7a1a_force`: before `stage=2
    org=57.50 cell=0 arm=0`; after `stage=3 org=0 cell=28.75 arm=0`, `stage_month=22801` = `now`, `ledger_verb=361`,
    `ledger_why=2`, `ledger_named=1`; `TE_ORG_STAGE n=22 type=21 country=GBR arch=1 from=2 to=3 why=2 mil=36.5 up_n=0
    down_n=0 line_up=55 line_down=20 org=57.5>0.0 cell=0.0>28.7 arm=0.0>0.0`. Recent's first line then read "The
    Union of Trades goes underground (banned; militancy 36)" (`crop_42_page_after_force.png`). The page's
    Organization and Holdings cells still showed Militant and the locals at 57 until the next row sync: the setup
    calls `te_pa_org_stage_set` alone and syncs no row (item 471). After `advance 1` (the quarter's step fell on that
    day) the row read "Undergro…", cut, in gold (`shot_46.png`, item 468). `pa7a1a_back`: before `stage=3 org=0
    cell=27.50`; after `stage=2 org=13.75 cell=13.75`, `ledger_verb=364`, `ledger_why=5`, `ledger_named=1`;
    `TE_ORG_STAGE n=23 type=21 country=GBR arch=1 from=3 to=2 why=5 … org=0.0>13.7 cell=27.5>13.7`. Every figure is
    the rule's (the cells the larger of 5, 0 and half of 57.5; the locals back at half the cells, above the seed of
    10). Not read: the feed's notices of both changes (not cropped). Passed but for the notices.

### pa7 fix: a movement's widgets read its country from the list they are drawn from (item 459; 2026-12-02)

A movement read out of a variable is const, and the engine refused `PoliticalMovement.GetCountry` on it at every load
from S3 to 2026-12-02 (item 444's correction; GUI guide, "A Movement Read Out of a Variable Is Const"). The movement
page's Recent reads the `Country` it is drawn under, which is the movement's: it is drawn only from that country's
`te_pa_ma_rows`. #2253 read the organization's adjective the same way inside custom loc, which cannot see the widget's
`Country` (the session below); since the soak fixes the row's and the page's own keys put the adjective before the
part custom loc picks (`te_pa_org_row_name`, `te_pa_org_page_name`), and the hover and a ledger line name the
organization with the article alone (GUI guide, "Text a Custom Localization Picks Reads a Data Context Only When Called Directly on It"). The session needs **the debug host's build** (§ pa6
S4 above says how to make it and put `main` back) on `main` with #2253 merged, and the soak's 1900 save (item 454);
it can be item 455's session with these readings added. The setups are A1a's (§ Organizations A1a above).

459. **No movement chain is refused at load, and the organization's name and Recent draw.** `python3 -m game_qa start
    --as <item 455's tag: GBR if Britain's labor organization reads stage 1 or 2 in the soak's save> --save
    te_qa_fixture_<the soak's key>_d19000101 --setup
    pa7a1a_read=/home/jakef/src/.vic3te-wave/scratch/pa7/a1a/setups/pa7a1a_read.txt --setup
    pa7a1a_force=/home/jakef/src/.vic3te-wave/scratch/pa7/a1a/setups/pa7a1a_force.txt` (no `--switch-rule`: the
    soak's save has the rule on), `enter-game`, `advance 31`, `run-setup pa7a1a_read` (`named=1`), then `view
    set:com_open_window=te_systems_window then set:te_systems_window_tab=private_actors`. Crop the Movements section:
    the labor row's first line is the organization's name with the played country's adjective ("British Labor
    Assembly" and its kin, as Britain) over "Labor Movement" in the lore color; hover the name: "The Labor Assembly"
    (the article, no adjective: a hover on a list's item cannot read the country) in bold, then "The organization of
    the Labor Movement: …". Click the row's arrow: the page's Organization section reads "Name: <the row's name>", and
    Recent, beside the page, lists the organization's known lines or reads "Nothing recorded of it lately." Then
    `run-setup pa7a1a_force` (`ledger_verb=361`): Recent's first line is "The <part> goes underground (…)", with no
    adjective; crop it. `stop`. In the run folder's `error.log`: `grep -a -c "Duplicated key
    has_indian_primary_culture"` is 1 or more (the copy covers the load; 0 means it began after the `.gui` files
    loaded, as S3's did, so the next grep proves nothing: start again), `grep -a -n "Invalid promote\|failed reading
    property\|gui/te_pa_"` prints nothing, and `grep -a "Data error in loc string 'te_pa" error.log | wc -l` is
    0. `grep -a -n "te_pa_org\|GetAdjectiveNoFormatting\|GetPoliticalMovement"
    error.log debug.log | grep -av "TE_A1A\|TE_ORG_STAGE\|TE_ORG cw_\|is set but is never used\|is used but is never set"`
    prints nothing. The row's name without its adjective: the row's own key does not see the `Country` its list is
    drawn from (fallback: carry the country's capital on the row in `te_pa_org_row_copy` and read
    `Var('<it>').GetState.GetCountry.GetAdjectiveNoFormatting`, gotcha #11's form). Any `Invalid promote` or
    `failed reading property` line goes to the coordinator with its file and line. **Read on 2026-12-02, failed**
    (session `20261202T123116Z`, `main` at `5800a088a`): the name did not draw. #2253's `te_pa_org_adj_row`
    (`[Country.GetAdjectiveNoFormatting]`), reached through `ScriptContainer.GetCustom`, logged "New data types does
    not contain a 'Country' data context" and "Data error in loc string 'te_pa_org_adj_row'" 891 times in a few
    minutes, at about 60 a second from the moment the tab opened, two seconds before the session's first hover, and
    the window stopped answering (`game_gone`), so the pictures of items 453 and 457 to 459 were not taken. The
    session was stopped and restored cleanly. Fixed by the soak fixes (above); to read again. **Read again on
    2026-12-02** (run `20261202T133143Z`, the debug host's build of `main` at `479d1016d` with the soak fixes, as
    Britain): the name draws with the adjective on the row and the page ("British Union of Trades"), and with the
    article in the hover and in Recent's lines ("The Union of Trades", item 457's crops). The game's live `error.log`
    before the stop (2,751 lines): 0 `Data error in loc string 'te_pa…`, 0 "does not contain a 'Country' data
    context", 0 `Invalid promote` or `failed reading property` lines other than vanilla's `NAVAL_BATTLE` ones, 0 lines
    naming `te_pa_ma_effects.txt`, no script error naming a `te_pa` scripted effect or `te_pa_widgets.gui`. Not read:
    the live log's first lines, so whether it covers the load's start (the `Duplicated key
    has_indian_primary_culture` grep, #2254) is unknown, and the zeros prove nothing of the load itself. Passed but
    for the load's start.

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

460. **Each action greys and prices by law.** `run-setup pa7a1b_read`: `org` lines, then the stage (1 or 2), the
    marks (all 2), `expose` (the hover's sum for the country's laws), `case_chance`, `terms_value`, the three prices
    (hold and open 20 or more, arms 30 or more; higher with militancy and Grievance) and the tests: at an open stage
    `can_inquiry=1`, `can_recognize=1` (the Union, not banned), `can_ban=1`, `can_prosecute=1`, `can_sweep=2`,
    `can_terms=2`, `can_open=2`, `can_arms=2`, `can_hold` 1 where its Favor covers the price. Then `run-setup
    pa7a1b_protected` and `run-setup pa7a1b_outlawed`: `speech=4`, then `speech=1`; `expose` 15 lower under Protected
    Speech than under Outlawed Dissent (−10 against +5), `ban_legit_each` 15 and 0. Open the page
    (`view set:com_open_window=te_systems_window then set:te_systems_window_tab=private_actors`, the labor row's arrow)
    under each law and crop the Requests and The State's Actions sections: the greyed buttons' hovers name the failing
    condition, crossed; Ban It's hover gives the legitimacy for the law in force (15, then none); the exposure line and its
    hover. The owner looks at both pictures. **Read on 2026-12-02, held** (session D, run `20261202T151614Z` under
    `/mnt/d/vic3_qa_backups/runs/`, the debug host's build of `main` at `c0e7975fa`, as Britain, the soak's 1900 save):
    Britain's Union at stage 2, militancy 36.5, Favor 5.2, Grievance 0, under its own speech law (`speech=3`):
    `expose=17`, `case_chance=47`, `terms_value=61`, `price_hold=35`, `price_open=35`, `price_arms=52`,
    `ban_legit_each=8`; `can_inquiry=1`, `can_recognize=1`, `can_ban=1`, `can_prosecute=1`, `can_sweep=2`,
    `can_terms=2`, `can_open=2`, `can_arms=2`, `can_hold=2` (Favor 5.2 against 35), `can_em=2`. After
    `pa7a1b_protected`: `speech=4`, `expose=12`, `ban_legit_each=15`. After `pa7a1b_outlawed`: `speech=1`,
    `expose=27`, `ban_legit_each=0`: 15 lower under Protected Speech than under Outlawed Dissent. Not read: the
    buttons' hovers under each law (not cropped).
461. **A ban forces Underground; an Armed organization stays Armed.** `run-setup pa7a1b_ban`: `before stage` 1 or 2,
    after `stage=3`, `banned=1`, `backlash=1`, `org=0` and `cell` up (A1a's move), `fv` half of before, `recog=2`; the
    country `te_pa_osa_ban_legit` 1 under Censorship or the freer laws (2 under Outlawed Dissent), `te_pa_c_banned_n=1`;
    the ledger's "is banned by the government" and its stage line, "goes underground (banned; …)". Then reload the
    session's save (or a fresh session), `run-setup pa7a1b_armed` (`stage=4`) and `run-setup pa7a1b_ban`: `before
    stage=4`, after `stage=4` and `banned=1`: the floor leaves an Armed organization as it is, with no stage line.
    Where the session goes on without the reload (as on 2026-12-02), the organization is banned already, and the
    setup's direct second ban halves Favor again (100 to 50), which play cannot do: Ban It is closed on a banned
    organization (`can_ban=2`). Read that halving as the setup's, not the rule's, and `run-setup pa7a1b_favor` after it
    (Favor set to 100, nothing else). **Read on 2026-12-02, held** (session D): `pa7a1b_ban` at stage 2 under Outlawed
    Dissent: after `stage=3`, `banned=1`, `backlash=1`, `org=0`, `cell=28.1` (half of 56.2), `fv` 5.2 to 2.6,
    `te_pa_c_banned_n=1`, `te_pa_osa_ban_legit=2` (none under Outlawed Dissent), `te_pa_c_under_month=22802`; the log's
    `TE_ORG_STAGE type=21 country=GBR arch=1 from=2 to=3 why=2 mil=47.4 … org=56.2>0.0 cell=0.0>28.1`; Recent on the
    page "goes underground (banned; militancy 47)" and "is banned by the government" (`crop_13_page_banned.png`, item
    467). Then `can_ban=2`, `can_lift=1`, `can_recognize=2`, `can_terms=1`. After `pa7a1b_armed` (stage 4, `arm` 0 to
    10, Favor 100) and `pa7a1b_ban` again, with no reload: `stage=4` before and after, no stage line (Favor 100 to 50,
    the setup's doing). In session E (run `20261202T152557Z`), "Ban it outright." taken in the event under Right of
    Assembly: `banned=1`, `backlash=1`, `fv` 5.2 to 2.6, `te_pa_c_ban_legit=8`.
462. **Prosecution and its verdicts.** On an organization at stage 1 or 2: `run-setup pa7a1b_prosecute` (`case=1`,
    `case_end` the current month, the chance printed), `advance 31`, `run-setup pa7a1b_verdict`: `case=2` and either
    `convicted=1` with `org` and `cell` halved and `arm=0`, ledger "has its leaders convicted" and the feed notice "Its
    Leaders Convicted"; or `immune=1`, ledger "has its leaders acquitted" and "Its Leaders Acquitted". Both raise
    Grievance by 1. Run it a few times from the same save for both verdicts against `case_chance`. A convicted Armed
    organization (`pa7a1b_armed` first) reads `arm=0` for five years and its seed, `arm=10`, from the first quarter
    after, with no ledger line (the wing re-forms quietly); the arithmetic is `test_pa_osa.py`'s, so this is read in a
    soak's later year, not waited for. An acquittal leaves the organization immune from Prosecute for five years, so
    item 464's Prosecute breach cannot follow it in the same game. **Read on 2026-12-02, held for an acquittal**
    (session D): `pa7a1b_prosecute`: `case=1`, `case_end=22801`, chance 47. After `advance 31`, `pa7a1b_verdict`:
    `case=2`, `immune=1`, `convicted=2`, Grievance 0 to 1.0, `org` 57.5 to 56.2 (a quarter's wear). Then
    `can_prosecute=2`, prices 41, 41 and 61 (Grievance in the price), `terms_value=50`. The ledger read "The Union of
    Trades has its leaders prosecuted (the government's chance 47%)" and "The Union of Trades has its leaders
    acquitted, and cannot be prosecuted for five years" (`crop_13_page_banned.png`); the page read "Acquitted: no case
    against it for 59 months". Not read: a conviction (not seen), the feed notice.
463. **Emergency Measures set and lifted in one month cost and gain nothing.** On an Armed organization
    (`pa7a1b_armed`), in a country with 150 authority free (`can_em=1` in `pa7a1b_read`). Britain had 58 on 2026-12-02,
    so first `run-setup pa7a1b_free_auth` and `advance 1`: it adds the mod's `te_authority_boost` ("Cabinet Authority
    Asserted", `country_authority_add = 100` and nothing else) untimed at multiplier 3, so 300 authority for the rest of
    the session, counted from the next day, and changes nothing else this item reads (legitimacy, the Emergency
    Measures modifiers and stamps). It logs `boost_before` (2 unless an event already gave one) and
    `free_authority_before`; from the next day every `free_authority` reading is 300 above the country's own (subtract
    300 to compare), and the authority breakdown carries the setup's +300 line beside any Emergency Measures line.
    Then: `run-setup pa7a1b_country` (note `free_authority`, about 300 above `free_authority_before`, `can_em=1`, and
    `legitimacy`), `run-setup pa7a1b_em_on`
    (`em_set=1`, `em_in_force=2`), `run-setup pa7a1b_em_off` (`em_set=2`), `advance 31`, `run-setup pa7a1b_country`:
    `te_pa_osa_em_auth=2`, `te_pa_osa_em_legit=2`, `te_pa_c_emergency=0`; authority and legitimacy as the month's own
    drift has them, no Emergency Measures line in either breakdown. Then `pa7a1b_em_on` alone and `advance 62`: from the
    month after, `em_in_force=1`, `te_pa_osa_em_auth=1`, the authority line in the breakdown (150), and
    `te_pa_osa_em_legit` under Right of Assembly or Protected Speech. **Not exercised on 2026-12-02** (session D):
    `pa7a1b_em_on` read `can_em=2`: Britain had 58 authority free against the 150 it needs (`te_pa_c_armed_n=1`), so
    nothing was set (`em_set=2` throughout, `te_pa_c_emergency=0`). `pa7a1b_free_auth` is the setup it lacked; to
    read. **Read on 2026-12-02, held** (session F, run `20261202T163042Z`, the debug host's build of `main` at `b6b3c17b8`, as Britain, the soak's 1900 save): after `pa7a1b_ban` (Britain's own `free_authority` -81
    that day) and `pa7a1b_free_auth` (`free_authority=323` the next day), `pa7a1b_armed`, `pa7a1b_em_on`: `em_set=1`,
    `em_in_force=2`, `te_pa_c_emergency=22801`; `pa7a1b_em_off` the same day: `em_set=2`, `te_pa_c_emergency=0`; after
    `advance 31`, `te_pa_osa_em_auth=2`, `te_pa_osa_em_legit=2`, `te_pa_c_emergency=0`, `free_authority=253` (the
    month's own drift: Britain's free authority swung by 60 to 70 a month in every session on this save). Then
    `pa7a1b_em_on` alone and `advance 62`: `em_set=1`, `em_in_force=1`, `te_pa_osa_em_auth=1`, `te_pa_osa_em_legit=1`
    (Right of Assembly), `free_authority=103`, exactly 150 below the reading before. Not read: the authority and
    legitimacy breakdowns (not cropped).
464. **Lay Down Arms and its breach.** `run-setup pa7a1b_armed` (Favor 100), `run-setup pa7a1b_arms`: `stage=2` (3 if
    banned), `arm=0`, `pledge=1`, `deal_until` 60 months on, `fv` down by `price_arms`; the ledger's "lays down its arms
    at the government's request, for N Favor". Then the breach, by one of two acts. Prosecute only in a game with no
    verdict before it: after item 462's acquittal the organization is immune for five years and Prosecute is closed
    (2026-12-02). There, `run-setup pa7a1b_breach` (Prosecute while the pledge holds). In session 1, after 462, the
    Sweep breaks the pledge instead: `run-setup pa7a1b_breach_sweep`. A Sweep needs the organization Underground or
    Armed (Lay Down Arms leaves a banned one Underground, as session 1's is after 461), a holding exposed in the last
    three years or Emergency Measures in force, and 100 authority free (463's `pa7a1b_free_auth`). Where neither an
    exposure nor the measures open it, the setup first stamps the network exposed this month (`planted=1`: the stamp an
    exposure roll writes, with no ledger line); with 463's measures still in force it reads `planted=2`. Either act:
    `pledge=2`, `griev` up 2, `fv` down 30, `outrage` 15 or more, `broke_month` now; ledger "has the amnesty's pledge
    broken by the government". The Sweep adds its own: `sweep=1`, its cut to the network (30, 45 under Emergency
    Measures) and its ledger line. The act's button's hover before it (Prosecute's, or Sweep's once it is open), with
    the pledge running, opens on the red breach line. **Read on 2026-12-02 in part: the request read and held, the
    breach not exercised** (session D): `pa7a1b_armed` (Favor 100), `pa7a1b_arms`: `price_arms=61`, `fv` 100 to 39,
    `stage` 4 to 3 (banned, so Underground), `arm=0`, `pledge=1`, `deal_until=22863` (60 months on); `TE_ORG_STAGE …
    from=4 to=3 why=5`. `pa7a1b_breach` changed nothing (`pledge=1` after): its Prosecute was closed because the
    organization was immune from item 462's acquittal. Not read: the breach, the request's ledger line and the hover.
    **Read on 2026-12-02, held, the breach by a Sweep** (session F, run `20261202T163042Z`, the debug host's build of `main` at `b6b3c17b8`, as Britain, the soak's 1900 save): `pa7a1b_favor` (Favor 100), `pa7a1b_arms`:
    `price_arms=59`, `fv` 100 to 41, `stage` 4 to 3 (banned), `arm=0`, `pledge=1`, `deal_until=22864`.
    `pa7a1b_breach_sweep` with item 463's Emergency Measures in force (`hidden=1`, `exposed=2`, `em_in_force=1`,
    `planted=2`): after, `pledge=2`, `griev` 0 to 2.0, `fv` 41 to 11 (30 less), `outrage=15.0`, `broke_month=22804`,
    `sweep=1`, `known=1`, `cell` 26.2 to 5.0 (the Sweep's cut, held at the floor). Not read: the ledger's lines (the
    request's and the breach's) and the breaching act's hover with its red breach line (not cropped); the breach by
    Prosecute.
465. **The two events, the alerts and Offer Terms.** Session 1, Britain's Union at stage 2: `run-setup pa7a1b_ev1`:
    the popup "Gone Underground" with the organization's movement named, a description that opens on its largest term,
    the Union's flavor (the committee's instructions, a list), the picture, and four options: Open an Inquiry, Offer
    Terms (open: it is underground now, holds no pledge and has had no offer), Ban It, Let It Be (the default). Take Ban
    It: the ledger's "is banned". The yellow alert "An Organization Gone Underground" is on the top bar; a click opens
    the Private Actors tab. Session 2, Denmark: `advance 31`, then `run-setup pa7a1b_ev2` (Underground to Armed by the
    readings): "Under Arms", the Union's flavor (one voice), the options Sweep (greyed with its reason unless a holding
    is known or Emergency Measures are in force), Emergency Measures, Offer Terms, Let It Be. Crop each event with an
    option's hover. Take Offer Terms: either the feed notice "Our Terms Accepted" (ledger "accepts the government's
    terms", `arm=0`, a pledge running, its stage line "on the government's terms") or "Our Terms Refused" (ledger
    "refuses the government's terms"; the button greyed for two years); `run-setup pa7a1b_read` gives `terms_value`
    against the answer. The red alert "An Organization Under Arms" shows while it is Armed, beside the yellow one in the
    three months after a rise to Underground. The owner reads both events' text, and looks at both pictures in game:
    vanilla's videos since the review of #2255, `europenorthamerica_political_extremism` on "Gone Underground" and
    `europenorthamerica_springtime_of_nations` on "Under Arms", chosen by vanilla's own uses (radicals and anarchists
    organizing; armed revolutionaries in the streets); each should read as the 1840s to 1900s, with no one country's
    uniforms, and with what it shows in the left half, clear of the text panel. One that does not is a picture to
    replace. **Read on 2026-12-02 in part: the two events read and held; Offer Terms and the alerts' clicks not**
    (session E, run `20261202T152557Z`, a fresh session as Britain, its Union at stage 2): `pa7a1b_ev1` raised it to
    Underground by the readings (`TE_ORG_STAGE … from=2 to=3 why=1 … org=57.5>0.0 cell=0.0>28.7`) and `te_pa_org.1`
    was pending with four options. The popup (`crop_04_event_underground.png`): "Gone Underground", "Event in Home
    Counties"; the description opens "Its leaders are bold, and they do not rule out force.", then "The organization of
    the Labor Movement has gone underground. …"; the Union's flavor (the central committee's instructions, a list);
    options "Open an inquiry. We need to know who runs it now.", "Offer them terms before this goes any further.", "Ban
    it outright.", "Leave it be for now." (the default, ticked). The picture: a crowd around an equestrian statue in a
    nineteenth-century square, a speaker on the plinth, in the left half (item 472). "Ban it outright." was taken (item
    461's reading). Then `pa7a1b_ev2` in the same session (`TE_ORG_STAGE … from=3 to=4 why=1 … arm=0.0>10.0`) and
    `te_pa_org.2` pending with four options (`crop_06_event_arms.png`): "Under Arms"; the same opening sentence (item
    473), then "The organization of the Labor Movement has taken up arms. …"; the Union's flavor (the brother's words);
    options "Order a sweep of its network." (greyed), "Declare emergency measures." (greyed), "Offer them terms to put
    the weapons down." (live), "We will not act yet." (the default, ticked). The picture: men with muskets and a sabre
    on a barricade, 1848 in dress, in the left half, no country's uniforms. "We will not act yet." was taken. Not read:
    Offer Terms and its answer, the alerts and their clicks, the greyed options' hovers, and session 2 (Denmark).
    **Offer Terms read on 2026-12-02, held for an acceptance** (session G, run `20261202T164802Z`, a fresh copy as
    Britain, `main` at `b6b3c17b8`): `pa7a1b_ev1` (Britain's Union to Underground by the readings), then "Offer them
    terms before this goes any further." taken in the event: after, `stage=2`, `org=14.3`, `cell=14.3` (half of 28.7
    each way), `arm=0`, `banned=2`, `recog=1`, `pledge=1`, `deal_until=22860`, `fv` 5.2 to 20.2, `terms_value=69`,
    `can_terms=2`, `can_recognize=2`; the page after it, `crop_06_page_after_terms.png`. Still not read: a refusal, the
    feed notice, the alerts and their clicks, the greyed options' hovers, and Denmark's session.
466. **The AI quarter after a year.** `advance 365`, `run-setup pa7a1b_ai`: a line each AI organization, with its
    posture, `ig_gov`, `suppressed` and `ai_supp` (1 only where the posture is −1, the speech law is not Protected
    Speech and the country had 100 authority free when it was placed; never on an organization frozen in an uprising), and the marks the quarter's actions left. In the soak's probe (`ai_probe_report.py`, Z5): the
    `n_org_*` counters above 0 where AI organizations reached Militant or beyond; `grep -a "TE_SELF_CHECK [A-Z]*
    org_ai_suppress"` gives OK, or BROKEN with the Self-checks table's fallback. Dirigisme favors no organization by
    itself: each `posture=1` reads `ig_gov=1` (its group governs and it is Moderate or Militant) or its group is the
    strongest in government, under Dirigisme or not. The soak's seven Unions in government at militancy 0 (LAN,
    CUB, FIN, LIB, HAI, SWE, OMA) read `ig_gov=1`: the quarter may have recognized them, and has banned, prosecuted or
    swept none. An organization with `pledge=1` reads `case=2`, and Z5's `n_org_breach` is 0: an AI government keeps
    the pledges it gives. **Not exercised on 2026-12-02**: neither session ran a year (session D two game months,
    session E its first days); to read in a session or soak that runs one. Sessions D and E logged the AI posture's
    script error fixed since (`is_strongest_ig_in_government` asked of a group outside government: nine lines in D,
    one in E, all from `te_pa_org_ai_posture`): the next reading's `error.log` has none. **Read on 2026-12-02,
    held** (session F, run `20261202T163042Z`, the debug host's build of `main` at `b6b3c17b8`, as Britain, the soak's 1900 save), after `advance 183` twice (15 May 1901): `pa7a1b_ai` read 38 AI organizations, by stage 15
    Moderate, 19 Militant, 4 Underground; by posture 28 Tolerated, 6 Favored, 4 Restrained; every Favored one
    `ig_gov=1` (6 of 6); 9 recognized; 2 with a case running; 3 under inquiry; none banned; none with a pledge;
    `suppressed=1` on 6 and `ai_supp=1` on none at the read; no organization with `ig_gov=1` banned, prosecuted or
    swept. `TE_SELF_CHECK OK org_ai_suppress … country=Greece … date=September 8, 1900` (§ Self-checks). The session's
    `error.log` (264 lines) holds no `is_strongest_ig_in_government` line and no script error naming a `te_pa` file.
    Not read: the probe's Z5 counters (no soak ran), so the pledges kept (`n_org_breach` 0) are unread; the self-check's
    line prints the movement as `_name` (a saved scope's name in a `debug_log`, cosmetic: open, § Self-checks gives the fix).
467. **The row's chips and the posture's buttons.** In item 460's session after `pa7a1b_ban`: the labor row's second
    line reads "Banned" in the dues line's place, with its hover; on the page, the three posture buttons under the
    posture line (the one in force greyed) and "Its movement: …" beside it; a posture set by hand and back within a
    month buys nothing (the Favor line, Connections and militancy as before). `stop`. **Read on 2026-12-02 in part**
    (session D): after the ban the labor row's second line read "Banned" in the dues line's place and its stage
    "Undergro…" (cut, item 468) over "Militancy 47" (`shot_05.png`, `crop_07_tab_icons.png`). The page
    (`crop_13_page_banned.png`, `shot_11.png`): "Posture: Restrained" with the three buttons Favor, Tolerate, Restrain;
    "Its movement: neither bolstered nor suppressed"; Organization: "Name: British Union of Trades", "Kind: Union",
    "Stage: Underground" with its icon, "Militancy: 47"; Holdings with their icons: "Union locals: none", the cells and
    the militia "a secret, its strength unknown"; Requests ("Favor: 2"): Industrial Truce, Come Into the Open, Lay Down
    Arms; The State's Actions: "Chance of exposure: 27% a year", "Acquitted: no case against it for 59 months", and the
    buttons Open an Inquiry (live), Prosecute (greyed), Recognize (greyed), Lift the Ban (live), Sweep (greyed), Offer
    Terms (live); Recent: the four lines in order (goes underground (banned; militancy 47); is banned by the
    government; has its leaders acquitted; has its leaders prosecuted). The page had updated at once after the ban (item
    471). Not read: the chips' hovers, and a posture set by hand and back.

### Seen in the sessions of 2026-12-02 and not yet fixed (items 468 to 473)

Open items from the readings of items 453 to 458 (run `20261202T133143Z`, the debug host's build of `main` at
`479d1016d`, as Britain, the soak's 1900 save; pictures in the run folder under `/mnt/d/vic3_qa_backups/runs/`), and
472 and 473 from those of items 460 to 467 (sessions D and E, runs `20261202T151614Z` and `20261202T152557Z`, `main`
at `c0e7975fa`). Each says what was seen and where; an item is closed by a reading that shows it gone.

468. **The organization's name and the stage word are cut.** The labor row's first line read "British Union of Tr …"
    and, after the forced fall, its stage cell "Undergro…", each with an ellipsis, in the narrow layout and in the
    full-screen one (`crop_05_movements_narrow.png`, `shot_46.png`; items 457 and 458). The style guide's rule:
    nothing a player reads ends in "...". Measured in the game's own EBGaramond at 17 (A1b's review, 2026-12-02; the
    engine elided "British Union of Tra…" at 149.9, so it draws a little wider than the measure): the names run 158
    ("British Labor Assembly") to 291 ("Austro-Hungarian Trades Confederation") against the name cell's 146 (150
    before A1b's chips took 4), so no width fits one line; "Underground" in bold is 97.6 and "In the Uprising" 110
    against the stage slot's 88, which can reach 92 at most between the bars (aligned with the firms' at 320) and the
    arrow. Neither is a small change to the cells, so both stay open for a layout the owner picks: for the name, give
    an organization's row its name over two lines in place of the movement's lore line (the movement stays on the
    name's hover and the icon's); for the stage, move the movement row's bars 12 left of the firms' or take the room
    from the name. A1b's own text in the row, the chips, fits: the condition cell is 134 for "Recognized, Pledge"
    (129.7). Laid out in A2b (#2284): to read again under item 520.
469. **The militancy hover's colors read the wrong way round.** Its terms that raise militancy were drawn green and
    the one that lowers it (Favor, -0.5) red (`crop_14_hover_militancy.png`, item 457). Militancy is a figure the
    government whose tab this is would rather see fall, so a term that raises it is bad news to the reader: green is
    good for the player and red bad, whatever the direction (`gui_style_guide.md` § 5). Fixed in A1b (#2255): each
    term is signed and colored as a cost (`|=-1`), and so is the page's yearly change of the network and the armed
    wing (`|=-0`); to read again.
470. **A holding above its ceiling reads oddly.** The page's Holdings read "Union locals: 57 of 50, -5 a year"
    (`crop_39_page_union.png`, item 457): a strength above its ceiling after the Restrained posture lowered the
    ceiling, with no word of why it stands above it or that it is falling back.
471. **The page lags a stage change made outside a turn, a quarter or a click.** After `pa7a1a_force` the page's
    Organization and Holdings cells read Militant and the locals at 57 until the next row sync, though the record had
    gone Underground (`crop_42_page_after_force.png`, item 458). Only a setup changes a stage that way today (it calls
    `te_pa_org_stage_set` alone); a button's click and the quarter sync the row, and A1b's sessions (items 461 and
    467) should show a Ban's click update the row and the page at once. A1b's review (2026-12-02): every effect a
    button of the page or a stage event's option runs ends in the row's sync (`test_pa_org.py`,
    `test_every_click_syncs_the_organizations_row`), so only a setup's direct call lags; the reading of 461 and 467
    closes it. **Read on 2026-12-02, closed** (session D, items 461 and 467): after `pa7a1b_ban`, which runs Ban It's
    own effect (`te_pa_osa_ban`, ending in the row's sync), the row read "Banned" and the page Underground at once
    (`shot_05.png`, `crop_13_page_banned.png`). The setup called the button's effect; the button itself was not
    clicked.
472. **The "Gone Underground" picture shows a public rally more than a body going into hiding.** Vanilla's
    `europenorthamerica_political_extremism` on `te_pa_org.1` (`crop_04_event_underground.png`, item 465, session E):
    a crowd around an equestrian statue in a nineteenth-century square, a speaker on the plinth, in the left half.
    The owner looks; a picture to replace if they agree. ("Under Arms", vanilla's
    `europenorthamerica_springtime_of_nations`, was seen as men with muskets and a sabre on a barricade, 1848 in
    dress, in the left half, no country's uniforms, `crop_06_event_arms.png`; the owner looks at it too.)
473. **Both stage events opened on the same cause sentence in one session.** "Gone Underground" and "Under Arms"
    each opened "Its leaders are bold, and they do not rule out force." (`crop_04_event_underground.png`,
    `crop_06_event_arms.png`, item 465, session E): each description opens on the organization's largest term, and the
    same term led both times, as designed. Noted for the owner's read of the two events' text.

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

474. **The Union chooses an aim and takes one verb a year.** `run-setup pa7a2a_read`: `goal` one of 301, 302, 303,
    304, 306 or 308 once it has had a turn (none before: no line on the page), the six pressures (`p_demand` 40 + 60 ×
    `activism` with a most desired law; `p_recog` 50 unrecognized and out of government, else 0; `p_share` 10 a harsh
    town, +20 for a labor law, +30 under the Strike entry; `p_defend` 0: no Paramilitary organization exists before
    slice B), the five tests, `price` a quarter of a year's dues. `run-setup pa7a2a_open` (Militant, `org=50`, reach 1,
    Funds 5000), then `run-setup pa7a2a_turn`: `goal` the highest pressure's (the held aim kept on a tie), and Funds less
    the price of the first verb on the aim's list it can take (a quarter's dues for Drive, Strike and Boycott, half a
    year's for Rally, a full campaign's for Campaign) (§ 21.4's lists: the Demand Campaign then Rally;
    Recognition Rally; Growth Rally then Drive; Labor's Share Strike, Drive, Boycott; Resistance and Defend Its Own none
    in this slice, Funds unchanged). The page's Organization section reads "Aim: <name>" under Kind, with its hover;
    crop it for the owner.
475. **Drive presses the harshest town, and its card names the Union.** `run-setup pa7a2a_drive`: `town_p_before`
    then `town_p_after` 10 × reach higher (10 at reach 1, held to 30), `town_cut_after` the cut that pressure makes on the
    town's ceiling (at most its ceiling less 10), `by_org=1`, `known=1`, Funds a quarter's dues lower; the ledger's
    Recent on the country "organizes the workers at <firm>'s company town for £N: pressure 10 on its Ceiling". On the
    firm's page, after its next quarter (or `advance 92`), the town's card reads "Under pressure from the organization of
    the <movement>: Ceiling −N" and its hover "Pressure From Its Workers" with the pressure, the cut, the floor, the
    wear and the fade. The owner looks at the card and the hover.
476. **Strike raises the seat's Labor Peace for six months and slows its state.** `run-setup pa7a2a_strike`:
    `labor_after` − `labor_before` = `seat_term` × `staff` × `factor` (20 × reach at the seat), `strike_until` six
    months on, `strike_at=1`; in `debug.log` `TE_SELF_CHECK OK org_strike_seat` with the same figures (§ Self-checks);
    the ledger's "calls a strike at the works of <firm> for £N, raising its Labor Peace pressure by 20, for six months".
    Then `advance 31` and `run-setup pa7a2a_strike_after`: the state named, `modifier=1`, `st_pts` and `st_mult` (the
    reach) as set, the firm's `seat_term` unchanged; the state's hover lists "Strike" at −5% throughput × the reach (the
    owner looks). The firm's Workforce card shows the higher Labor Peace at its next quarter.
477. **Boycott takes Standing and Connections from the town's firm.** At Militant (`pa7a2a_open`): `run-setup
    pa7a2a_boycott`: `stand_after` and `conn_after` each `step` (5 × the open body's reach) below `stand_before` and
    `conn_before`, never below 0; the ledger's "calls a boycott of <firm> for £N: its Standing and Connections −5 each".
478. **Underground, the Drive is secret and its author unknown.** `run-setup pa7a2a_under` (last: it leaves the Union
    Underground): `stage=3`, `reach` the network's (40 ÷ 50 = 0.8), `can_drive=1`, `town_p_after` 8 higher, `by_org=1`,
    `known=2`; the ledger shows no line until the network is exposed (line 401 is written unknown), and the town's card
    reads "Under pressure, author unknown". Where the session can expose the network (Open an Inquiry, then the turn's
    roll), the line appears, the card names the Union, and its hover reads as in 475. Before the exposure the card's
    hover opens "Pressure, Author Unknown" and names no firm (A2a's review). Where `pa7a2a_strike` runs after
    `pa7a2a_under` instead, the struck state's hover lists "Strike" with "A secret strike committee has called out the
    workers of a company seated in this state" (`te_pa_org_strike_secret`), and after an exposure, at the next month,
    the description that names the labor movement's organization (`te_pa_org_strike`). The owner looks at both.
479. **The firms' hooks reach the Union.** `run-setup pa7a2a_hooks` (each from one home firm): after `blood`,
    Grievance 2 and outrage 10 above `hooks_before` (outrage held to 30); after `welfare`, `mild_until` twelve months on
    and `hardship` 2 lower where it was 2 or more; after `troops`, Grievance 1 more, `repress` 5 more, Favor 5 lower. On
    `main`'s own build (the debug host off) a hook does nothing: its first test is the host's switch. The review's
    limits (A2a, the owner's rule of 2026-12-02 for Grievance): `run-setup pa7a2a_hooks` three times in the same month
    adds Grievance 3 in all, not 2 + 1 + 2 + 1 + ... (bloodshed and Send Troops together at most 3 in twelve months;
    outrage, repression and Favor still move each time), and a pledge broken in that month (Offer Terms on the
    organization's page, then break them) still adds its 2; Arbitrate the same firm twice in a year (each time it is troubled) and the Union's
    Favor-from-the-government rises 5 once, with no line for the second. With the Union frozen (its movement's uprising
    begun), a hook changes nothing on it.
480. **A mass Union shut out long enough reads a fringe's lockout.** `run-setup pa7a2a_shut`: `shut_years=17.5`,
    `fade=0.5`, `shut_shown=17.5` and `lockout_after` above `lockout_before` by 25 × `activism` × (`support` ÷ 0.2,
    at most 1) × 0.5, scaled by 1.5 if its group is marginalized; `in_gov=2` (in government the stamp resets at the
    quarter and the term is 0). The row's militancy hover reads "Shut out of power: N, for 17 years"; before the fade
    begins (under ten years) it reads as before, with no years. The owner looks at the hover. Then (the review's
    change: a law passed, not one in enactment, resets the stamp) pass a law the labor movement approves of in the
    console (`effect activate_law = law_type:law_right_to_associate` where it holds a worse one) right after
    `pa7a2a_shut`, and `run-setup pa7a2a_read`: `shut_years=0` (the stamp set to the present by `te_pa_org_law_passed`,
    from `on_law_activated`), where without the law it would read 17.5; a law in enactment alone leaves it there.
481. **A strike's modifier ends with its mark.** A second session (the same start, `run-setup pa7a2a_open`, `run-setup
    pa7a2a_harsh`, `run-setup pa7a2a_strike`), then `advance 200`: `run-setup pa7a2a_strike_after` reads
    `mark=2` or `modifier=2` once the six months have run (the state pulse removes the modifier and the mark's
    variables in the month the mark ends), `seat_term=0` and the firm's Labor Peace back by the term. With the rule
    switched off mid-strike, the next month the state has no `te_pa_org_strike` (the teardown removes it from every
    state on the list), and switched back on, the mark's months left resume (`te_pa_orgv_state_resume`). A third
    variation (A2a's review): mid-strike, give the struck state to another country in the console
    (`effect s:<state region>.region_state:<the country's tag> = { set_state_owner = c:<another tag> }`); at the next month the state has neither strike modifier and
    no `te_pa_st_strike_*` variable, and at the Union's next quarter `strike_at=2` and it may strike again.

### pa7: the firm's page, a cartel's proof, its cut (items 482 to 491; 2026-12-02)

The owner's words of 2026-12-02: the firm's page gets its own list scroll and a summary at the top; "a cartel is
always known", and what can be hidden is the proof a suit needs; and "the cartel impact should scale to the overall
company throughput bonus - i.e. at maximum, it can cancel out the company bonus completely". In the full-screen
layout (`view set:te_systems_window_wide=yes`), on the soak's 1900 save as Britain: `python3 -m game_qa start --as GBR
--save te_qa_fixture_d5105e6304fc_d19000101 --capture --setup pa7win_plant=/home/jakef/src/.vic3te-wave/scratch/pa7/firms/window/pa7win_plant.txt --setup
pa7win_read=/home/jakef/src/.vic3te-wave/scratch/pa7/firms/window/pa7win_read.txt --setup pa7cut_read=/home/jakef/src/.vic3te-wave/scratch/pa7/firms/cartel/pa7cut_read.txt`, then `enter-game` paused, `run-setup
pa7win_plant` and `run-setup pa7win_read`. The plant gives the country's firm with the most Market Power (A) a cartel
at 60, ceiling 80, proven; the next (B) one at 35, ceiling 50, unproven; and names the strongest firm with none (C). It
logs each name (`TE_WIN plant a=`, `b=`, `c=`); read them off the window's list if a name prints as an error. The save
was made before pa7: a cartel it holds has no proof mark until its quarter, so it reads as unproven until then (a
lawful one is proven at its first quarter, an illegal one only once proof is found).

482. **The list scrolls in its own box.** `view set:te_pa_actor_focus=<A> then set:te_popup=pa_actor`, `crop
    --settle`: the list of movements and firms stands in a box of its own at the left. `wheel` over the page (x about
    0.6, y 0.6, -10): the page scrolls to its foot (Favors, Recent) and the list does not move. Where the plant logged
    more than about 15 rows, `wheel` over the list (x about 0.30): the list scrolls and the page does not.
483. **A's summary.** Under the page's head, under a rule: "Favor: n" with its meter; "Cartel: 60" on a bar at 60 with
    a cream line at 80 and no "Unproven"; "Market Power: n"; "Boldness: n" on a bar with three marks; "Grievance:" a
    figure or None. Each hover is its section's own (the cartel's is the Holdings chip's, then a pointer to its card).
484. **B's summary says Unproven.** `view set:te_pa_actor_focus=<B>`: "Cartel: 35", the line at 50, and "Unproven" in red
    at the right. Its hover: the state knows of the cartel but holds no proof, so no suit and the Bring Suits order
    passes it by, and how proof turns up.
485. **C's summary says None, and an organization's page gets its Favor.** `view set:te_pa_actor_focus=<C>`: "Cartel:
    None", no bar, hover "The firm holds no cartel." Where the list shows movements, open an organization's page: its
    head shows "Favor: n" with its meter after the Grievance line.
486. **B's card and its actions.** On B's page, its cartel card under Holdings reads "Unproven", and its status line in
    the hover says it is illegal and unproven, the state sees the cartel and lacks the evidence. Sue and Levy are
    greyed, each hover ending "It holds a cartel we can prove: an unproven one needs its proof found first, by the
    yearly chance an Inquiry raises" (under a law that forbids its cartel; under one that allows it, they are greyed
    as lawful). Ease the Cartel (where Favor allows) reads the cartel itself, open on B as on A, and so does Grant a
    Charter under Guilds and Chartered Monopolies. On A, Sue and Levy are open where the law forbids its cartel.
487. **The Bring Suits order passes an unproven cartel by.** With the order set (the Oversight orders) and a law in
    force that forbids both cartels, advance a month: no suit is brought against B; A is sued if its chance meets the
    line. (`activate_law = law_type:law_trust_busting` in a setup gives the law where Britain lacks it.)
488. **The cut is the company bonus times the company's share of its sector, and the rents follow it.** Advance past
    the next quarter, `run-setup pa7cut_read` (the copy under `cartel2/`, item 521's setup): the `TE_CUT country=`
    line gives the bonus read (vanilla's 0.1 and Britain's laws, principles and traits), the factor for companies over
    the limit, the rents' reference 0.2 and the ratio's hold 4; each `TE_CUT firm=` line has its part, `part` =
    `bonus` x `share` x `strength`/100 (0 while eased), `ratio` = the smaller of `bonus` x `share` / 0.2 and 4, `rents`
    = `ratio` x `strength`/100 (the Wealth Concentration modifier's multiplier: 5 x `rents` on the country's Wealth
    Concentration) and `funds` = 1 + `rents` (its Funds' accrual); the country's cut on each building type is a
    `TE_CUT type=` line (item 527). Under Guilds and Chartered
    Monopolies (bonus 0 or below 10% outside the top ten) the cut and the rents are that small. The cartel's hover (on
    its chip, its card and the page's summary) ends with item 522's sentence; the card's Funds Accrue figure is `rents`
    in percent.
489. **A cartel's lines always name it.** A cartel formed in the run writes "forms a cartel in <good>" under its firm's
    name, never "an unknown firm"; a rival's undercut of it is the open line (230), naming both. When proof is found
    (by the yearly roll, an Inquiry or a buyer's money), the ledger reads "is caught: proof is found of its cartel in
    <good>", and the card's "Unproven" goes.
490. **Standing counts an unproven cartel.** B's Standing hover lists its cartel's term, as A's does (it counted only a
    known cartel before pa7).
491. **The self-check.** It needs no setup: it judges at the first monthly pulse, in the first country outside the
    top ten with none of the lines it rules out (the Self-checks table; in the 1900 save 231 of the 241 countries past
    tenth: none has the principles or the technologies, and ten of them have an entrepreneur ruler). A month after
    `enter-game`, `debug.log` holds one `TE_SELF_CHECK OK cartel_co_bonus read= low= high= country=` line with `low <=
    read < high`: under Guilds or Freedom of Contract `low` about 0 and `high` 0.1, so `read` is that country's
    prestige_ranking part (0.1 times 1 less its rank over the count of countries); under Command or Cooperative
    Economy (Australia, Belgium and Paraguay in 1900, all past tenth) `low` about 0.1 and `high` 0.2. A `BROKEN`
    line gives the three numbers and the country: read its modifiers (the Self-checks table).

### pa7: patronage is split three ways, and the Politics box says who and why (items 492 to 498; 2026-12-02)

The owner's words of 2026-12-02 (about 10:50): "Hmm, maybe we split it three ways? 50%, 25%, 25% - with the large
share being law for law goals and the owners for the rest? Ideally, the owner bit could be from the owners in the
company headquarters building, since capitalists can sometimes favor an IG other than industrialists." A firm's
campaign money goes half to its lead and a quarter to each other part: the lead is the side that stands best on its
law while its goal is A Friendly Law, its owners' group under any other goal; the others are the rest of the law's
side, its owners' group and its executive's own (`te_pa_cm_share_lead` 0.5, `te_pa_cm_share_other` 0.25). Two roles
that are one group make one part with both shares; a missing role's share goes to the lead, or, the lead missing, the
others share it evenly; the government's side takes it all. The owners' group is the owners' kind's usual group,
read at the firm's turn (the Landowners where its headquarters employs more aristocrats than capitalists, else the
Industrialists; the owner's first three fallbacks cannot be read in script, `docs/systems/mod_systems/private_actors.md`
§ The owners' group). The wager is now on the first part, the lead's. On the soak's 1900 save as Britain, in the
full-screen layout: `python3 -m game_qa start --as GBR --save te_qa_fixture_d5105e6304fc_d19000101 --capture --setup
pa7pat_plant=/home/jakef/src/.vic3te-wave/scratch/pa7/firms/politics/pa7pat_plant.txt --setup
pa7pat_read=/home/jakef/src/.vic3te-wave/scratch/pa7/firms/politics/pa7pat_read.txt`, `enter-game` paused, `run-setup
pa7pat_plant` then `run-setup pa7pat_read`, `view set:te_systems_window_wide=yes`. The plant gives the country's three
firms with the most Market Power Funds, reads their owners' group (as their turn does) and their stakes again and runs
a full campaign spend for each, then a quarter's patronage step and the rows' rebuild, so the section can be read
paused. It logs `TE_PAT plant form=` once and a `k= firm= spent= goal= law= sign= trade= own= exec_ig= a= b= c= sh=
sh2= sh3= why= why2= why3= nl=` line a firm (groups by number, 1 Armed Forces to 8 Trade Unions; marks 1 the law's
side, 2 its owners', 4 its executive's, added). If it logs `form=campaign`, an election campaign is under way and the
money buys momentum (item 497): read 492 to 496 in another country or after the campaign.

492. **The owners' group.** Each `k` line's `own` is the Industrialists (3) or, for a headquarters with more
    aristocrats than capitalists, the Landowners (5); 0 only for a firm with no headquarters. Britain's Hudson's Bay
    Company, whose capitalists favor the Industrialists, reads 3.
493. **The split.** With three different groups, `sh` is 0.5 and `sh2`, `sh3` 0.25; the first part `a` is the law's
    side (`why=1`) with `goal=4`, the owners' group (`why=2`) otherwise. Where two are one group, that part's `why`
    adds their marks (3, 5 or 6) and its share theirs (0.75 or 0.5), and `c` is 0. With `nl` 1 or 2 (no part for its
    law), the owners' group takes 0.75 and the executive's 0.25, or, with `goal=4`, half each. `sh + sh2 + sh3` is 1.
494. **The rows.** On each `TE_PAT read ig=` line, u1 + u2 + u3 + other + org + rest is about 1 (less a share under 1%,
    which the hover leaves out; `org`, the movements' organizations' share, is 0 on `main`, whose host holds no type). Each firm's `r` is the `why` of the part that went to that group and its `x` that part's
    share.
495. **The hover says who and why.** Hover each group in the Tab's Politics section: "Where its patronage comes from:"
    lists up to three firms, each with its share of the group's patronage, the part of its own money in words ("half",
    "a quarter") and what the part was for ("as the group that most favors <law>, which it wants", "as its owners'
    group", "as its executive's own group", or two of them joined), the law named. A part with no law's side adds why
    ("it has no law at stake"). "Other firms" and "Given in secret, or by firms since gone" show only at 1% or more. No
    line runs past the box at full-screen width.
496. **One ledger line names every part.** Each firm whose money was split has one line, "gives £X in patronage to the
    <A> (half, for its owners' group), the <B> (a quarter, for its side on <law>) and the <C> (a quarter, for its
    executive's group)". A secret line names the groups and shares without what each is for. Running the plant again
    grows the same line rather than adding a second.
497. **An election campaign.** In a campaign the money buys momentum for the parties in the same split, and the
    `momentum_from_pulse` self-check reads OK for the first party's part.
498. **The fade, and the read's self-check.** Advance a year: each group's total fades, and the shares in its hover
    hold. `debug.log` holds one `TE_SELF_CHECK OK owners_read pops=` line with `pops` above 0 (the Self-checks table).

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

499. **The sums add up.** On the `TE_KB country=` line `kb_q` equals `sum_of_firms_q` and `kb_rent_q` equals
    `rent_q_sum` (to the penny: both are the same quarter's sums), `kb_year` is 4 × `kb_q`, and `kb_share` is
    `kb_year` over `income_year`, which is 52 × `gross_weekly`. On each `TE_KB firm=` line `row_year` is 4 ×
    `ret_q`, `row_rents_year` 4 × `rent_q`, `row_share` `row_year` over `row_income_year`, and `row_income_year`
    is the country's `income_year`. A firm with `fill` 1.00 (at capacity) reads `ret_q=0.00`.
500. **The pool's income is the budget's.** Open the budget panel's investment pool: its weekly income before
    expenses is `gross_weekly` (vanilla's trigger text calls the read "Weekly income to Investment Pool before
    expenses"). If the panel's figure is a month's, `kb_share` and every share below are 4.3 times too small: report
    it.
501. **The Funds hover.** Hover a logged firm's Funds on its page and on its tab row: "Funds: £X, n% of capacity.
    The capacity is 5 years' worth of the dividends it keeps back, at today's rate, and is where the bar ends."
    Then "Its Investment Reduction is £Y a year at last quarter's rate, s% of the yearly income of this country's
    Investment Pool (it keeps that money rather than invest it).", Y its `row_year` and s its `row_share` in
    percent (one decimal), and for a firm with `rent_q` above 0, "Of that, £R a year is its cartel's rents." (R its
    `row_rents_year`). A firm with `ret_q=0.00`: "Its Investment Reduction is zero: it kept back nothing last
    quarter, so for now it takes nothing from this country's Investment Pool." A figure under 1,000 prints whole
    (`850`), one over it short (`1.23K`). "Investment Reduction" is a link whose hover is the concept (item 504).
502. **The cartel's hover.** Hover a logged cartel's chip on the tab, its card's name and strength, and the "Cartel"
    line of its page's summary: each ends "Its rents are £R a year of the firm's Investment Reduction, at last
    quarter's rate.", R its `row_rents_year`, or "Its rents added nothing to the firm's Investment Reduction last
    quarter." where `rent_q` is 0 (the review shortened the line: the linked concept says the money leaves the pool).
    Its card's Funds Accrue hover ends the same way.
503. **The overview's line.** Under the overview's four boxes, in the tab and in the full-screen layout's left column:
    "Investment Reduction: £T a year, s% of the Investment Pool's income", T the country's `kb_year` and s its
    `kb_share`, "Investment Reduction" a link. Its hover says what it is ("It leaves the Investment Pool (they keep
    it rather than invest it).", "A firm's Investment Reduction is zero once its Funds reach capacity"), gives the
    cartels' part (`kb_rents_year`) and says it can be up to three months old. Another country's panel shows that
    country's figure in the same words.
504. **The concepts.** Hover "Funds" on any label: the concept says "What it keeps back leaves the pool: its
    Investment Reduction." with the new term a link. Hover that link: Investment Reduction is "Money a firm's owners
    would normally pay into the Investment Pool that the firm keeps as its Funds instead", last quarter's sum as a
    yearly one, zero at capacity, and it ends on a line of its own, "All British firms together: £T a year, s% of
    the pool's income.", the player's own figures (T `kb_year`, s `kb_share`) whatever country's panel is open.
505. **Freedom of Contract has no company throughput line.** Britain holds Freedom of Contract in 1900. The law's
    modifiers (the Laws panel) list no Company Throughput Bonus, and Guilds and Chartered Monopolies' still list
    −10%. `run-setup pa7cut_read`: the `TE_CUT country=` line's `bonus_read` is 0.1 higher than before this change
    (0.30 against 0.20 on this save), and every Britain cartel's `ratio` reads its `bonus` x `share` / 0.2 (1.5 for Bolckow Vaughan, which owns its sector).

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

506. **The Union petitions for its Demand.** `run-setup pa7a2b_open` (Militant, Favor 60, the gaps cleared), then
    `run-setup pa7a2b_demand`: `od_law_n` the number of its movement's most desired law in `ORG_DEMAND_LAWS` (1 Worker
    Protections, 2 Compulsory Primary School, 3 Right to Associate, 4 Factory Councils, 5 Pro-Labor Ministry of Labor; 0
    for any other, and then `can_demand_before=2` and `declared=2`), `can_demand_before=1`, `declared=1`, then
    `move_org=1`, `move_firm=2`, `kind=7`, `months` the firms' countdown, `pt_ask=1`, `pt_law` the same number. The
    country's Recent shows "petitions the government for a pledge to enact <law>"; a notice "<organization>: A Petition" whose text names the organization ("The Union of Trades has petitioned…");
    the yellow alert "An Organization's Petition" with its own picture (the union hall with the parchment), which opens
    the Private Actors tab. No firm can declare while it runs (`slot_open=2`). The owner looks at the alert and the
    notice.
507. **The petition's event.** `run-setup pa7a2b_due`, `advance 31`: `te_pa_org.5` fires with the picture of the
    picket line, its description naming the law ("…enact <law>… our pledge that the law will be in force within two
    years"; at Militant the ultimatum's variant), the union's letter as flavor, and four options. Grant's hover says
    nothing enacts the law, Favor +30 if kept, −30 and Grievance +1 if broken; Refuse's lists Grievance +1, Connections
    −10, Favor −10, the five years' wait and, at Militant, outrage +5. Take Grant: `run-setup pa7a2b_read` gives
    `pl_law` the law's number, `pl_until` 24 months on, `move_org=2`, `law_gap_over=2` (the country's five years
    between law petitions run from this answer, so the firms' law petitions wait too); Recent "has its petition for a
    pledge to enact <law> granted by the government". The owner reads the event and its four hovers.
508. **A pledge kept or broken.** With 507's pledge: enact the law from the console and `advance 31`:
    `pl_law` gone, `pl_kept` this month, `fv` 30 higher, `kept_lately=1`, `not_shut=1`; Recent "sees the government keep
    its pledge: <law> is in force". Or, not enacting it, `run-setup pa7a2b_pl_due` then `advance 31`: `pl_law` gone,
    `fv` 30 lower (never below 0), `griev` 1 higher; the notice "<organization>: Our Pledge Broken" ("We pledged the <organization> that…") and Recent "has the
    government's pledge to enact <law> broken". While the law is being enacted at the deadline the pledge waits.
509. **Recognition, Stand Aside and Refuse.** `run-setup pa7a2b_open`, `run-setup pa7a2b_recog`: `pt_ask=2`, the
    alert; answer from the event (`pa7a2b_due`, `advance 31`) with Stand Aside: `pt_again` 60 months on, nothing else;
    or Refuse: `griev` +1, Favor −10, `pt_again` 60 months on. The five years' wait is `pt_again` (in `pa7a2b_read`,
    60 months past the answer); `pa7a2b_open` clears it, so do not run it again before reading.
510. **The talks.** `run-setup pa7a2b_talks` (Underground, banned, Restrained, its Demand written): `a1=4` (the ban
    lifted), `a2=1` (its Demand, while its law is one the country could move to and is not being enacted), else `6`
    (the Restrained posture dropped); `a3=6` after the Demand, or `5` only where it has convicted leaders (recognition
    is not asked while it is banned), `talks_round=1`,
    and `te_pa_org.10` fires: "What It Wants for a Deal", one paragraph an ask, the union negotiators' exchange as
    flavor; options Accept, one "Agree to the rest, but …" for each ask stated (two at most dropped in all), Break Off.
    Drop one: `run-setup pa7a2b_read` gives `d1` that ask, `fv` 10 lower (or `pen=15` if Favor was under 10), and a
    month on (`advance 31`) either the settlement (Recent "accepts the government's terms", the ban lifted if kept, the
    posture Tolerated if kept, `talks_round` gone) or `te_pa_org.11` "Our Counteroffer Refused". Break Off: `griev` +1,
    `outrage` +5, Recent "has the talks broken off by the government", no notice. The owner reads both events.
511. **Call Off the Strike.** `run-setup pa7a2b_open` then `run-setup pa7a2b_strike`: `strike_until` six months on,
    `can_calloff=1`, `called_off=1`, then `strike_until_after` this month, `fv_after` = `fv_before` − `calloff_price`
    (the logged price: 15 × (1 + militancy/50 + Grievance/10)), `can_strike_after=2` (no new strike for six months), `calloff_month` this month; with vanilla's
    Strike entry running its progress eases twice. `struck=2` means no firm holds a harsh company town (try another
    country). A second Call Off within the year: `can_calloff=2`, `called_off=2`, Favor unchanged. The same from the
    page: "Call Off the Strike" beside "Lay Down Arms", priced in its hover, greyed with its reason after.
512. **Armed, Sabotage.** `run-setup pa7a2b_armed` (`stage=4`, `arm=50`), `run-setup pa7a2b_sabotage`: the harshest
    town's firm named; its strongest of cartel, regulator, press, town and laboratory 15 lower (`sabot_cut` 15 at reach
    1), none below 1, read on the firm saved before the cut; `seat_modifier=1`, `seat_by=1`. The seat state's hover
    lists "Sabotage" at −10% throughput, ending in a year. The wing set up by `pa7a2b_armed` is secret, so Recent shows
    the line with its author unknown ("sabotages the works of <firm> through an armed cell", code 408) and the notice
    does not name the organization; once the wing is exposed, "sabotages the works of <firm>, for £N: its strongest
    holding −15" (407) and "Sabotage at <firm>": "The armed wing of the <organization> has sabotaged…". Give the seat's
    state to another country from the console and `advance 31`: the modifier is gone (the review's fix). The owner looks
    at the state's hover.
513. **Assassinate, the kill.** `run-setup pa7a2b_assn`: `can_assassinate=1`, `chance` 50 less 5 a level of the
    Ministry of Home Affairs and 15 under Secret Police, the firm named; on success `sc_armed=1` (`victim_marked` may
    read 2 if the engine has removed the dead character at once), Recent "kills the head of <firm> through an armed
    cell" (410; 409 once the wing is known) and the notice "<firm>: Its Head Killed". The target is never a ruler or an
    heir (the review's fix): a firm whose executive heads the country is passed over. A month on (`advance 31`)
    `debug.log` has `TE_SELF_CHECK OK org_assassin_exec` with the firm (§ Self-checks), and the firm's page shows a new
    executive. On failure (repeat after `pa7a2b_open`/`pa7a2b_armed` until one fails, or with Secret Police): Recent
    "fails in an attempt to kill the head of <firm>", the wing exposed (line 380), the notice "An Attempt on the Head
    of <firm>". `run-setup pa7a2b_read` (not `pa7a2b_assn`, which clears the stamp) logs `can_assassinate=2` for five
    years after either.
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
517. **Stand Down and Back This Law.** While a law is being enacted, on a Moderate or Militant Union's page: "Stand
    Down" (10 Favor at no militancy) and "Back This Law" (15), each priced in its hover; Stand Down's hover says it gives
    no campaign money of its own for the rest of the enactment, and Back This Law's names the spend (a full campaign's)
    and that it goes to the group or party that stands best for the law. Click Back This Law: Recent "backs <law> at
    the government's request, for N Favor" and a campaign line to that group (not the Union's own, unless its group is
    the law's best friend); both buttons greyed "It has not already stood down on this law" / "It does not already
    back this law" after; at its next turn it takes no Campaign. When the enactment ends the marks go (`down_law` gone in
    `pa7a2b_read`).
518. **Back the Groups in Government.** On the same page, "Back the Groups in Government" (15): its hover names the
    governing group (or, in an election, the party) with the most clout and the money; click: Recent "gives patronage to
    the <group> at the government's request", the group's patronage rises; greyed "It has not given at the
    government's request in the last year" for a year. Under Publicly Funded Elections a Moderate Union's button is
    greyed on "Its Funds hold a full campaign's spend, and the Electoral Finance law lets it give".
519. **The page's Petitions and Talks section, and the Funds hover.** While the Union's petition runs, its page shows
    "It petitions for …" with Grant, Stand Aside and Refuse (yours alone; the same answers as the event's); while a
    pledge runs, "Pledged: <law> in force within N months" with its hover; while talks run, "Talks with the government:
    round N". The section is gone when none of the three is. The Funds hover reads "Funds: £N, X% of capacity. The
    capacity is 5 years' worth of its dues, at today's rate, and is where the bar ends." The owner looks at the section
    and the hover.
520. **The organization's row, laid out again (item 468).** Its own name ("Union of Trades", no country's adjective)
    sits over up to two lines in the name's cell, with no ellipsis: "Workers' Defense Corps" and "Trades Confederation"
    wrap. Its stage over "Militancy N" now sits in the second cell, where "Underground" and "In the Uprising" are
    whole; in the slot right of the bars sit its chips a word a line ("Recognized," over "Pledge"), or with none its
    movement's condition ("Weakening"), whose hover gives the dues. The name's hover begins with the full name, the
    country's adjective in front; on the page, the name's hover has no adjective. The four bars line up with the
    firms' rows. The owner reads it by hand in the narrow layout and the full-screen one and says whether the layout
    reads better than A1a's.

### pa7 follow-up: the cut sized by the company's share of its sector (items 521 to 526; 2026-12-02)

The owner's words of 2026-12-02 on the rule: "I think this is good - it actually has a good side effect in my view:
the company buildings then net get a bonus and non-company buildings net get a loss, which is an okay abstraction of
monopoly power"; on the rents: "I might push that 3x up to 5x - half the estimated dividends withheld." The same save
and start as items 499 to 505, with one more setup:
`--setup pa7big_cartel=/home/jakef/src/.vic3te-wave/scratch/pa7/cartel2/pa7big_cartel.txt`.

521. **The share is read at the quarter.** Advance past the next quarter, `run-setup pa7cut_read`: each `TE_CUT firm=`
    line has a `share` from 0 to 1 and `home_levels`, the country's levels of the firm's types. In 1900, Bolckow
    Vaughan's `share` is 1.000 (380 of 384 levels at home and 715 abroad, held to the country's), Krupp's (Germany)
    about 0.79 and a Danish agriculture firm's about 0.29; the save's figures are the PR's table. A firm whose types
    have no levels at home (Pirelli in the Netherlands) reads 0 and cuts nothing.
522. **The hovers.** On a logged cartel's card, the Throughput hover reads "The cartels' cut to the throughput of the
    firm's building types, so their goods cost more. On each building type it is this country's company throughput
    bonus, now B%, times the type's Cartel Control. This firm's Cartel Control of its types, averaged by their levels,
    is K% (S% at full strength), so its part of the cut is P%." (B the line's `bonus`, P its `part`, S its `share`,
    K = P / B, which is its `share` times its strength / 100 as its quarter read them). Hover "Cartel Control": the
    concept says what it is (each cartel firm's levels of the type at its strength, over the type's levels in the
    country, 0 to 100%, levels abroad counted up to the country's) and that the cut is the bonus times it. The
    cartel's hover (chip, card name and strength, the page's summary) is "Cartel", "Strength: N of 100." and its
    status (an illegal unproven one: "It is illegal under the antitrust law in force, but unproven: the state sees the
    cartel but cannot sue until it finds proof, which an Inquiry, a free press, stronger policing and its buyers' money
    make likelier."), then "Its part of the cut to its building types' throughput across the country is P%, so their
    goods cost more, and it keeps back X% more of its dividends as Funds." and the rents line (item 502), with no
    full-strength sentence; it never runs past about 490 characters. The Funds Accrue hover opens "The cartel's rents
    make the firm's Funds accrue X% faster" (X its `rents` in percent, 0% while eased) and gives the rise at 20%
    (100%) and the most (400%).
523. **The self-check.** `debug.log` holds one `TE_SELF_CHECK OK cartel_sector` line after five cartels' quarters
    (the Self-checks table).
524. **Competition splits the sector.** No setup: compare any two firms of one country that share building types
    (the firm page's competitors). Each one's Market Power and `share` count only its own levels; the guide's
    sentence ("a second company ... splits the sector") is what a player sees. Judge only that the text matches what
    the firms show.
525. **The rents' hold.** Not reachable on this save (it needs a cut of 80%, a bonus of 0.8 or more); the model
    test pins it (`CartelCutTest`). Nothing to read in game.
526. **A judgment, not a reading: can the player bring a dominant firm's cartel down?** The owner, 2026-12-02: "it
    does make it critical that we allow for the player to adequately address it - it makes me wonder if we need
    different levels of anti-trust or something. But that's more something to see after playtesting." `run-setup
    pa7big_cartel` before the quarter plants the case: Bolckow Vaughan at strength 100, Britain's bonus 0.30, its
    share 1.00, so a cut of about 30%, a ratio of 1.5 and Funds at 2.5 times the rate. After the quarter write down
    the cut (`TE_CUT`), the firm's Investment Reduction (its Funds hover) and Britain's total (the overview line). Then
    try each tool in turn from that point (reload between them): the Levy on Rents (where open: what it takes a
    quarter against the rents), Ease the Cartel (its Favor price, and the cut and Investment Reduction the quarter
    after), enacting Antitrust Enforcement (how long the enactment runs, whether the firm stalls it, and what the
    cartel does once it is illegal and unproven) and then Bring Suit once proof is found (what it costs, how long the
    case runs, its chance). For each, note the months until the cut and the Investment Reduction fall by half, and
    whether anything short of the top antitrust law brings them down. The verdict for the owner: are the tools
    adequate, and is a middle level of antitrust needed?

### #2288: the cut a building type's (items 527 to 532; 2026-12-02)

The coordinator's rule of 2026-12-02 on the owner's test ("the total cartel effect of multiple firms is always strictly
less than (or maybe less than or equal) to the effect of a single firm formed from them combined"): the cut is one
country modifier a building type, "Cartels in <building>", at the company bonus times the share of the type's levels
the country's cartel firms own, each in proportion to its strength, never more than the bonus; the rents stay one
modifier a firm type under the company's name. Same save and setups as items 521 to 526, the reader regenerated with a
line a type (`make_cut_read.py` writes `pa7cut_read.txt` under `cartel2/`).

527. **The country's cut a type.** Advance past the next quarter, `run-setup pa7cut_read`: each `TE_CUT type=` line has
    `sum` (each cartel firm's strength/100 x its levels of the type, held to the country's), `levels` (the country's
    levels of the type) and `pts` = 100 x `bonus` x the smaller of `sum` and `levels`, over `levels`: never more than
    100 x `bonus`. `throughput` is the country's sum of the type's throughput, which already counts the cut (minus
    `pts`/100). Each `TE_CUT firm=` line's `part` is its own cut averaged over its types, and a firm alone on its types
    has `part` = the levels-weighted mean of its types' `pts`/100.
528. **The country's modifiers.** All Modifiers (the Nation tab) lists one "Cartels in <building>" a type with a line
    in item 527, its throughput at minus `pts`%, and "<company> Cartel Rents" a cartel; no "<company> Cartel" is left.
    The description says what it is (the bonus times the type's Cartel Control, a link) and that the Private Actors
    window shows each cartel and its part on its firm's page. Judge the names: "Cartels in Shipyards", "Cartels in
    Motor Industries". On this save, made before the change, no raw `te_pa_cartel_company_` key shows and `error.log`
    holds at most a line a former cartel for the old modifiers at load (the owner, 2026-12-02, on their vanishing:
    "that's fine"), none after.
529. **Two cartels on one type.** Where two cartels share a building type (in the owner's Byzantium 1927 save, the North
    German Federation's motor industry under Schichau and Renault; any shared type in a run), the type's `pts` is at
    most 100 x `bonus` (it was 1.9 x the bonus there under one share a firm), and the two firms' `part`s are each their
    own.
530. **A cartel that ends between quarters.** End one (a suit won, a law that bans it), then `run-setup pa7cut_read` at
    the first of the next month and the month after: by the second its types' lines are gone or lower (the month's
    rebuild, `te_pa_cut_rebuild`), not left until the next quarter; its rents modifier goes at once. The last cartel's
    end leaves no "Cartels in" modifier.
531. **The rule off and on.** Switch the Private Actors rule off: by the next month no "Cartels in" or "Cartel Rents"
    modifier is left and `pa7cut_read` logs no type. Switch it on: they come back at the next quarter.
532. **The self-checks.** `debug.log` holds one `TE_SELF_CHECK OK cartel_rents type=` line (the type's number in the
    generated order) a month or two after the first cut, and `favor_cartel_eased` reads OK where an eased cartel was
    alone on its main type (the Self-checks table).

### #2296: an organization's petition answer gives its own reason (item 533; 2026-12-02)

The petition answers' reason container (`te_pa_org_pt_why_c`) shared its name with the stage lines'
(`te_pa_org_why_c`), and the engine kept the stage lines' copy, so an answer read "militancy N" or "at the government's
request". Renamed; lines 397 to 399 read the new one. Any save where an organization has petitioned (item 506's setups,
or an AI country over a few years).

533. **The answer's reason.** `error.log` holds no `Duplicated key te_pa_org_why_c` line at load. An AI government's
    answer reads "has its petition for <ask> granted by the government", "sees the government stand aside on its
    petition for <ask>" or "has its petition for <ask> refused by the government", each followed by one of "(its
    posture's default)", "(the governing groups' stance on what it asks)", "(a law its government would not enact
    now)", "(its interest group's place in government)" or "(what accepting would cost the government against what it
    offers)"; a player's own answer has no reason, and one left to the posture's default reads "(its posture's
    default)". No answer line reads "militancy" or "at the government's request". The stage lines (360 to 365, "grows
    militant", "goes underground" and the rest) still end with "(militancy N)", "(banned; militancy N)", "(at the
    government's request; militancy N)" or "(on the government's terms; militancy N)".

### #2298: the AI's answer to a Demand reads its governing groups (items 534 and 535; 2026-12-02)

`te_pa_gen_od_gov_stance`, the governing groups' summed stance on a Demand's law that an AI government's answer reads
(`te_pa_org_pt_ai_lean`), is now four `every_interest_group` iterators a law with each band's `law_stance` test in the
iterator's limit, in place of an `if` chain inside one iterator. The old chain read right in game (in the owner's
2003.10.1 autosave five AI governments granted a Demand with reason 5, the stance, which needs a sum of 2 or more), but
the load-time check typed its `if`s against the country and logged 20 lines at every launch.

534. **No load-time lines.** On the next launch `error.log` holds no
    `Inconsistent trigger scopes … te_pa_gen_values.txt` line (there were 20: four a law, at
    `te_pa_gen_od_gov_stance`).
535. **An AI government's answer follows its governing groups.** Once the Union petitions for its Demand in AI
    countries (a year or two after the rule is on), the ledger's answered lines (397 to 399, the reason 5 "the
    governing groups' stance") still come: a Grant with reason 5 from a Tolerated or Restrained organization means the
    stance carried it. `debug.log` holds one `TE_SELF_CHECK OK org_gov_stance` line (§ Self-checks); a BROKEN line
    means the AI answers a Demand on its posture alone.

### #2321: an organization's campaign money finds its own line (item 536; 2026-12-02)

`te_pa_cm_line_prev`, which finds the line a campaign-money spend would rewrite, compared every firm's line with the
spender once an organization spent through the firms' path, and logged `Left side and right side during comparison
were of different types (left was 'company', right was 'political_movement')` at `te_pa_politics_effects.txt:899` (33
lines in 18 game months of a played 2003 game). It now ties the line's kind to the spender's, as
`te_pa_ledger_add_replacing` does. The ledger was right before (the writer's own walk already tied the kinds), and is
the same now: an organization keeps one campaign line for each verb (43 a campaign, 44 patronage), known flag and
group, its sum added at each spend, as a firm does. Any save where a labor organization spends while firms' campaign
lines (43, 44) are in the ledger: an AI country's Union over a year or two, or the builder's setup
(`/home/jakef/src/.vic3te-wave/scratch/rel150/fix-cmline/pa2321_spend.txt`, outside the repository; `TE_2321` lines,
run twice on the same day).

536. **No type error, one line rewritten.** `error.log` holds no `different types` line at
    `te_pa_politics_effects.txt` (the comparison is now near line 913). With the setup: the first run logs `spent=1` and
    `after orglines` one more than `before orglines` where the organization had no line for that verb and group, the
    same where it had; the second run logs the same `orglines` before and after and an `orgsum` higher by the spend.
    On the ledger tab the organization shows one "gives ... in patronage to <group>" (or "to the campaign of the party
    of <group>") line, its sum the two spends', not two lines.
    **Read 2026-12-02** (QA harness, the 2005 East Rome save on the full playset, 1.15.3). The setup's 5,000 Funds
    bought nothing there (`spent=2`: a full campaign costs half a year of the organization's funds, 1,853,445.9 in
    that save), so the runs used a copy giving it 100,000,000. On the fixed build (run `20261203T033300Z`, the three
    fixes of #2320 to #2322 deployed): two spends, `spent=1` each, `orglines` 1 before and after both, `orgsum`
    1,750,769.7, then 3,604,215.6, then 5,457,661.5, `firmlines=6`, and no `different types` line, nor any in the
    month played after. On `main` at `019b4e80c` (run `20261203T033933Z`), the same spend once: six `different
    types` lines at `te_pa_politics_effects.txt:899`, one for each firm's line, and the same ledger figures. The
    ledger tab's line was not looked at.

### Organizations B1: the Vanguard or paramilitary, Street Fight, the attacks, the regicide and the March (items 537 to 548; 2026-12-03)

Slice B1 of the organizations design (private_actors.md § Organizations, "The Vanguard or paramilitary"). The
sixteen types are hosted on `main`, so a plain build serves. No setups were written with the slice: an observer run
reads the AI's side, and for a player's the stage and holdings are set from the console as A2b's setups did
(`te_pa_stage`, `te_pa_arm`, `te_pa_cell`, `te_pa_mil` on the organization; the setups' pattern is in
`/home/jakef/src/.vic3te-wave/scratch/pa7/a2b/setups/`, outside the repository). Countries that host them early: a
socialist or anarchist movement over 3% in France or Italy by the 1880s, a reactionary or legitimist one in France or
Spain at the start, the pro-slavery one in the United States or Brazil.

537. **Hosted and named.** A country with a socialist, fascist or legitimist movement over 3% shows an organization
    for it on the tab: its own name (no real party's), its kind and its stage. A cultural majority's movement showed
    no organization until B2 (item 568).
538. **Goals.** On a Vanguard or paramilitary's page the aim is one of Its Demand, Growth, Resistance, Power or Defend
    Its Own, never Recognition or Labor's Share; Power appears only at Underground and Armed. A Legitimist never reads
    Defend Its Own above 0.
539. **Street Fight.** A Militant fascist organization in a country with a Militant socialist or labor one: within a
    few turns Recent shows "fights the <organization> in the streets" with the rivals' pressure on it, and the foe's
    outrage term in its militancy hover rises by 10. Through its network at Underground the line reads "through its
    network" and names no author until the network is exposed. A Legitimist never fights.
540. **Expropriate.** A Vanguard flavor at Underground: "robs the treasury of £N", the treasury lower and its Funds
    higher by twice a year's dues (less where its Funds near their cap); a notice names it, or no author while its
    network is unexposed.
541. **Attack and Sabotage of infrastructure.** An Armed organization: the incorporated state with most turmoil shows
    "Armed Attacks" (tax collection −15%, construction −10%) or, for the Vanguard flavor, "Sabotaged Infrastructure"
    (infrastructure −20%, construction −10%) for a year, scaled by the wing's reach, one copy a state. The country's
    political violence (−2 legitimacy an attacker) counts it. Give the state to another country from the console and
    `advance 31`: the mark is gone.
542. **Assassinate a leader.** An Armed fascist organization: the Trade Unions' leader killed, or a left
    organization's voice; an Armed communist or legitimist one: the leader of the governing group that disapproves most
    of its Demand. The line and the notice name the group or the organization; the group or movement has a new leader
    next month. A failure exposes the wing and says so.
543. **The head of state.** An Armed anarchist, nihilist or legitimist organization under No Police or Local Police
    (where its chance is above 0): over many attempts about one in ten aims at the ruler or the heir. On a success the
    player's event "The Head of State Is Killed" ("The Heir Is Killed") offers Prosecute, Ban, Sweep and Emergency Measures at their
    prices and Hold Firm; the country shows "The Head of State Killed" (authority −20%) and has a new ruler; the
    organization's Standing falls 30 and its movement's attraction carries the revulsion for two years. A month on,
    `debug.log` has `TE_SELF_CHECK OK org_regicide_succession` (§ Self-checks). Under Militarized Police with a high
    Ministry of Home Affairs the chance reads 0 and no attempt aims at the ruler.
544. **The year of public anger.** After any attempt on the ruler or heir, for twelve months the organization's Ban
    costs no legitimacy (the hover says so), Prosecute's chance reads 20 higher and its cost half, and a Sweep against
    it counts as half; Emergency Measures' price is unchanged.
545. **The March.** A Militant fascist or reactionary organization whose turn was a Rally or a Street Fight, not
    marched in three years: the player's event "The Militia Marches" offers Let It March (its movement's attraction up for a year, the left's
    outrage up), Police the Route (authority cost +25 for six months) and Forbid It (Grievance and Favor against it,
    and under Protected Speech legitimacy −3 for a year). Recent shows the line for each.
546. **The Favored rival rule.** Favor a fascist organization while a socialist one lives: the socialist one's
    Standing falls each quarter as a firm's does with a Favored rival; the same the other way. Favoring a Legitimist
    costs no one.
547. **An AI government's side.** An observer run on a plain build to 1920: the probe's Z7 line counts
    `n_org_fight`, `_expropriate`, `_attack`, `_infra`, `_lead`, `_voice`, their unknown-author `_s` lines, the failed
    attempts, `_regicide`, `_heir`, `_regicide_failed`, `_heir_failed` and the March's three answers, by country. Most
    attacks read with the author unknown; a regicide is rare (a few in a run, if any).
548. **The rule off.** Switch Private Actors off with a state marked and a March's or the revulsion's modifier
    running, `advance 31`: the state marks, `te_pa_org_march`, `te_pa_org_revulsion`, the March's answers' modifiers and
    the regicide's shock are gone; on again, nothing returns but the waits, moved on by the months off.

### A Move Abroad's alert once its mark is gone (item 549; 2026-12-01)

The owner saw "A Move Abroad" on Byzantium with blank names, NULL_STATE and "answers in 0 months"; the save made then
(5 March 1998) held none of the `te_pa_fm_*` the alert's `valid` requires, since the month's countdown had cleared
them. So the top bar can keep an alert after `valid` turns false, and reads its text live. The text's first line is
now for a mark that is gone (`te_pa_fm_kind_now`, `te_pa_fm_text_over`).

549. **The alert past its mark.** As a country with a move abroad on the top bar, play to the month its countdown
    ends (`te_pa_fm_months` 1 in the console's variable view) and pause the day it goes: if the alert is still there,
    its hover reads "This move abroad is over." with no blank name, and the alert is gone a day later. Note how long
    it stayed (the rest of the paused day, or longer): that is the engine's refresh, which no one has measured. An
    alert that stays past the next day means something else keeps it, and goes to the owner.

### Organizations C: the National organization, the identity slots and the names (items 550 to 567; 2026-12-03)

Slice C of the organizations design (private_actors.md § Organizations, "The identity slots" and "The National
organization"). The eleven National types are hosted on `main`, so a plain build serves; for a player's side set the
stage and holdings from the console as for B1 (`te_pa_stage`, `te_pa_arm`, `te_pa_cell`, `te_pa_mil`). Countries that
host them early: Austria, the Ottoman Empire and Russia (cultural and religious minorities at the start), the United
States and Brazil (a slave revolt), British India (the Hindu and Muslim nationalists later), the German and Italian
states before unification (the pan-national types), Russia's Cossacks. The design's first task for the slice, counting
movements a country on the 1900 and 1936 fixtures to confirm that four slots suffice, needs the game and is item 554's.

550. **Hosted and named.** A cultural minority's movement over 3% shows an organization named for its people with no
    country adjective ("Irish People's Council", "Czech National Union"), a religious minority's for its faith
    ("Catholic Rights Committee"), the Cossacks' "Cossack ..." and a pan-national type's its cause's adjective ("German
    National Union", never "German National National Union"). Check the row, its hover, the page's Name line, a ledger
    line and a notice. This is the design's open question (§ 12.2): if the name reads with nothing before the part ("
    People's Council"), the culture or faith read from a container variable does not render, and the fallback is
    § 12.2's `[Adj] National <part>` for the people types (in `org_part_text` give "who" the "adj" route for them, and
    let the widgets keep the adjective).
551. **A notice and a petition's alerts.** A notice about a people's organization names it through the country's
    staged copy (`te_pa_l_who`): "the Irish People's Council". A petition's two alerts, which last months and so do not
    read the staged copy, name it through its movement: "the Irish National Movement's organization". Both read right,
    with no blank and no raw key.
552. **Long names.** A long people's name in the row's two-line name cell ("Afro-Brazilian Autonomy Congress") elides
    at the right and the hover gives it whole.
553. **Two minorities in one country.** A country with two cultural minorities' movements over 3% (Austria) shows two
    organizations, each named for its own people, and `debug.log` has `TE_SELF_CHECK OK org_two_slots` and
    `OK org_slot_key` (§ Self-checks). A BROKEN line goes to the owner with the fallback the table names.
554. **The cap of four.** In a country with five or more minority or faith movements over 3% (Austria, the Ottomans,
    Russia, British India), four organizations form, the four largest, and the fifth movement has none. Count each
    country's movements of the five slot types on the 1900 and 1936 fixtures: if many countries have more than four
    above 3%, four slots may be too few (§ 18 C).
555. **A displacement.** Raise a slotless movement past the smallest slotted one by both margins (1.25 times its
    support and a point more): nothing happens at the first quarter; at the second, if the slotted one has held its
    slot a year, it disbands (ledger 369, "disbands, displaced by a larger minority or faith movement"), the player
    has the notice "<movement>: Its Organization Disbands" naming both movements, and the larger movement's organization forms (340). The old one's holdings, pledges, cases and
    talks close with no verdict and no breach. `debug.log` has `TE_SELF_CHECK OK org_slots_largest`.
556. **A waiting slot.** A slotted movement that disbands leaves its record waiting: if it re-forms before a challenger
    comes, its organization returns (341); otherwise a challenger takes the slot at its first reading past it, once the
    slot has been held a year.
557. **A revolution won by a slot type.** Its organization comes back in power where it is the only slot of the
    winning type. With two slots of that type, neither is set in power: a revolution names a type, not a people. Say
    whether that is acceptable.
558. **A secession won by a minority.** The new country starts with no slots, and its own movements rank afresh at its
    first quarter.
559. **Autonomy and Disobedience.** A culture people's organization at Militant where its people's acceptance is
    below 40 in a homeland state: its aim reads Autonomy, and Disobedience lands on one of its homeland states (state
    tax collection −15% for a year, "Tax Refusal"), with the notice and ledger 436 (437 with the author unknown,
    Underground, until the network is exposed). It does not disobey again for two years.
560. **Parallel Administration.** The same organization at Underground or Armed: Parallel Administration lands on the
    homeland state with the most turmoil (tax collection −25%, bureaucracy cost +10%, two years), ledger 438 (439
    secret), its Funds rise at setup and at its next turn. A Sweep against it ends the administration at once, with
    ledger 443.
561. **A faith's Autonomy.** A religious minority's organization reads its pressure in the three incorporated states
    with the most turmoil, and its verbs land there; a pan-national type's or the Cossacks' never takes Autonomy.
562. **Concessions in a minority's homeland.** A foreign concession in a homeland state of a Militant culture people's
    organization: its Trouble hover rises by 10. After a Boycott (Militant, ledger 440), 15 more for a year; after a
    Sabotage (Armed, ledger 441, 442 secret), 20 more for a year and the concession's strength falls by up to 20.
563. **The armed verbs at home.** An Armed National organization's Attack and Sabotage of infrastructure land in its
    homeland states (a culture people's) or its three most-turmoil states (a faith's or a cause's), and its
    Assassinate aims at the leader of the governing group most hostile to its Demand. An Armed slave revolt's or
    pan-national organization's attempt sometimes aims at the ruler or the heir (§ 10.10, item 543's figures).
564. **An AI government's side.** An observer run on a plain build to 1920: the probe's Z8 line counts the National
    verbs (`n_org_disobey` to `n_org_parallel_swept`) and Z4 the displacements (`slot_lost`, ledger 369), by country.
565. **The rule off.** Switch Private Actors off with a Tax Refusal, a Parallel Administration and a concession's mark
    running, `advance 31`: the state modifiers are gone; slots, records and mirrors stay. On again, nothing returns
    but the waits and the concession marks, moved on by the months off.
566. **The debug switch.** With the debug host on, then off, holding a slot whose type is no longer hosted: the slot
    and its mirror are let go at the next monthly pulse.
567. **The cost.** Every quarter each country ranks its slots, and every month each recordless movement of a slot type
    looks for its slot (up to 5 types times 4 slots of tests). Compare the tick time of a late game with the rule on
    against main's.

### Organizations B2: the attack on civilians, Protect and the cultural majority's organization (items 568 to 583; 2026-12-03)

Slice B2 of the organizations design (private_actors.md § Organizations, "The attack on civilians"). The cultural
majority's type is hosted on `main`, so a plain build serves; for a player's side set the stage and holdings from the
console as for B1 (`te_pa_stage`, `te_pa_arm` on the organization). The deed needs a state where pops below acceptance
40 (Violent Hostility, Cultural Erasure) are at least 5% of the people: a country whose laws hold a large minority there
(read each pop's acceptance in the state's pop list; a country that has turned to an ethnostate is the surest). Enslaved
victims die but do not flee. Every figure is a first guess, so note where one feels wrong.

568. **Hosted and named.** A country with a cultural majority movement over 3% shows an organization for it on the tab,
    of the Paramilitary kind: its own name (no real party's), its stage and its holdings. Its goals and verbs are a
    fascist organization's.
569. **Rare, and at its own turn.** An Armed fascist, pro-slavery or cultural majority organization with its armed wing
    at 10 or more: over a few years, now and then (a 20% roll at a turn where it is open, at most once in two years),
    Recent shows "attacks civilians in <state>: N killed and M driven abroad". It never happens while an amnesty's
    pledge runs, in its movement's uprising, in a state under Protect or while another attack's six months run in the
    country. No button, request or option makes it happen.
570. **The victims, by standing alone.** In the struck state, the pops below acceptance 40 are about 0.5% fewer from the
    deaths and 3% fewer from the flight, and 20% of them radical; every pop at 40 or above is the same size. `debug.log`
    has `TE_SELF_CHECK OK org_victims_by_standing` (§ Self-checks); if it reads BROKEN, the fallback is in the table.
571. **The flight.** The capital state of the largest country whose primary cultures include a victim pop's culture
    gains pops of that culture; where there is none, a bordering country's capital (the most open citizenship law
    first). Enslaved pops do not move. `debug.log` has `TE_SELF_CHECK OK org_flight_abroad`. Relations with each of
    those countries fall by 5.
572. **The event.** As a player, `te_pa_org.3` "Attack in <State>": who did it, how many died and how many fled, and the
    country the largest group fled to (it renders as a country's name, never blank), in plain words, with no number on
    an option. Its options are Prosecute, Ban, Sweep and Protect the State, each greyed with its reason where it can't
    be taken, and Look Away, the default; each one's tooltip lists its column of the costs. With no one fled the
    description says so. The picture is of arguing politicians, not of the deed. **The owner reads this text in the
    game** (design § 22 asks for the owner's read of every line before B merges; the PR asked for it on the loc).
573. **The state's unrest.** The struck state shows "Attack on Civilians" (construction −25%, migration pull −50%,
    throughput −5%) for two and a half years. A firm's Invest Here request for that state is greyed with the reason, and
    a foreign concession there shows Trouble +20 in its hover.
574. **The alert.** A red "An Attack on Civilians" on the top bar with the months left; a click opens the Private Actors
    tab. It goes once the government has acted, and in any case when the six months end.
575. **Acting.** Prosecute (or Ban, or Sweep) the organization within the six months: the action's hover says it counts
    as acting against the attack, and the alert goes. Six months on there is no second event; Recent shows "is answered
    for its attack on civilians in <state>", and a National organization of the victims' people, where one stands, gains
    Favor 5. An inquiry, Offer Terms and Emergency Measures don't count.
576. **Protect the State.** Beside Emergency Measures on any organization's page while the six months run: greyed with
    its reason when the state is no longer ours, already guarded, or 50 authority isn't free. Taken: the country's
    authority shows "States Under Guard" holding 50 for two years, no organization attacks civilians there in that time
    (its Attack verb still can), and Recent shows "sees the government put <state> under guard after its attack". Give
    the state away: the guard and its authority end at the next month.
577. **Looking away.** Let the six months pass: `te_pa_org.4` "No Answer Was Given" names the state's region and the
    organization, with one option listing the costs. Then: infamy +5; relations −15 more with each country that took in
    those who fled or where the victims' people live; the state's unrest now runs five years from the attack; 10% more
    radicals among the victims in every state, 5% among the state's pops at acceptance 80 or more; every interest group
    but the organization's own −2 approval for five years ("An Attack Left Unanswered"); legitimacy −10 for five years
    ("Blamed for an Attack"); a National organization of the victims' people Grievance +2 and outrage +15. Recent shows
    "goes unanswered for its attack on civilians in <state>, and the government is held responsible".
578. **Favored.** Favor the organization before its attack: in `te_pa_org.3` each acting option says the costs fall
    whatever is done, the alert stays until the government acts, and `te_pa_org.4` fires six months on with the Favored
    text.
579. **The cap.** Two tolerated attacks with the same kin country: its relations fall by 40 in all from them; a third
    adds nothing.
580. **The author gone.** Disband or ban the organization out of existence inside the six months without acting against
    the attack: the verdict still lands, and `te_pa_org.4` still names it.
581. **An AI government's side.** An observer run on a plain build to 1920: the probe's Z9 line counts the attacks
    (`n_org_deed`), the Protects and the two verdicts (`_deed_let`, `_deed_answered`), by country. Most AI governments
    answer (Prosecute, else Ban, else Protect); one whose governing groups include the organization's looks away.
582. **The rule off.** Switch Private Actors off with an attack's six months and a Protect running, `advance 31`: the
    unrest, the patron's blame, the groups' approval and the guard's authority are gone. On again: the six months and
    the guard's two years resume where they stood, moved on by the months off.
583. **A revolution inside the six months.** Its winner's verdict lands with no kin countries to count (the kin list, a
    variable list, is not inherited); everything else lands as item 577 or 575 says.

### The play-test notes of 2026-12-03: U4, U2 and P6's first step (items 584 to 592; 2026-12-04)

Display and text packages from `docs/superpowers/plans/2026-12-03-playtest-notes.md`, and Oversight's reach. A plain
build serves: a country with firms holding concessions abroad, a foreign firm with one in its states, and an
organization of each built kind (set the stage from the console where a step needs one).

584. **The Abroad lists collapse (U4).** On the tab's Abroad section, both lists (foreign concessions here, ours abroad)
     sit under a header like the ledger's, closed at first, each header with its count. Open and close each: the rows
     show and hide, and nothing else on the tab moves but the section's height.
585. **The most troubled concession (U4).** Under the list abroad, open or closed, a line names the concession with the
     most Trouble and its Trouble; with none troubled, no line. A concession kept quietly never appears there.
586. **Aims as concepts (U2).** An organization's page reads "Aim:" and its aim as a concept link: hover it for what the
     aim wants, what makes the organization want it more and its moves by stage. Each of the eight aims reads its own.
587. **Its Demand names its law (U2).** An organization whose aim is Its Demand, with a Demand set, reads "Aim: Its
     Demand (<the law>)", the law's name as Laws shows it; with none set, "Its Demand" alone. It reads the organization's last turn, so a
     Demand set since shows at its next turn.
588. **Kinds as concepts (U2).** "Kind:" on the page links the Union's, the Vanguard's and the National organization's
     concepts; a Reform league, if one appears, reads its plain name.
589. **Oversight reaches organizations (P6).** Oversight On, an organization Restrained, no inquiry open: at the next
     month an inquiry opens on it at its Inquiry button's price (its group's approval or loyalists, as the button's
     hover says), and the ledger's line for it ends ", by standing order".
590. **Its Inquiry is closed (P6).** On that organization's page Inquiry is grayed, its hover saying it is not under
     standing oversight, which keeps an inquiry open on it. A Tolerated or Favored organization's Inquiry stays open.
591. **The order's words (P6).** The Oversight row's hovers say "Restrained firm and organization" and give an
     organization's exposure figure beside a firm's.
592. **Off.** Oversight Off: no further inquiry opens on the organization; the one open runs its year, and its Inquiry
     opens again once that year is out.


### The play-test notes of 2026-12-03: U3, a holding's ceiling and its terms (items 593 to 598; 2026-12-04)

The owner's note: "Reason for holding ceiling is not shown - should have a breakdown". Each ceiling's hover now lists
its terms in figures (`docs/systems/mod_systems/private_actors.md` § Strength, "The terms"). A plain build serves: a
firm holding a press, a cartel and a laboratory, one with a concession abroad, and an organization holding its open
body. A save from before this build shows "The ceiling's terms show from the holding's next quarter" until then.

593. **The breakdown.** Hover a holding card's ceiling (the line on its strength bar, or "Ceiling" beside it): the
     first term, then a line a term that isn't 0, each signed and named (Base 40, Favored +20 or Restrained −20, the
     law in force by its name, its own readings), then **Ceiling** in bold. The lines add up to the ceiling, give or
     take 1 where a term is a fraction (Market Power, Connections ÷ 5, militancy), since each prints whole.
594. **Rivals and caps.** A press or a laboratory pressed by a rival shows "Rivals' pressure" negative, and the old
     "Less its rivals' pressure" line is gone. A holding whose terms pass 100 or fall below 0 shows "Held between 0 and 100"
     with what the bound took. A cartel outside the utilities under Regulated Utilities shows the cap's term and a
     sentence giving the cap and how far a captured regulator lifts it.
595. **A law changes.** Enact Censorship (or Protected Speech): at the press's next quarter its hover names the new law
     and the ceiling moves by its term. The hover reads the last quarter, so it changes then, not on the day.
596. **A concession.** On a firm's concessions card, hover a concession row's ceiling: Base, the posture, Legal Basis,
     its home's interest in the region where it holds one, and the ceiling (at most `te_pa_cn_max`).
597. **An organization's holdings.** On an organization's page, hover its open body (and its network or armed wing
     where it holds them): under the holding's description, its ceiling's terms, ending in the ceiling; "Closed by its
     stage" where its stage shuts the holding, the whole sum taken off. A holding it doesn't hold shows no list.
598. **Secrets.** A captured regulator the state doesn't know, and an organization's network kept secret, show no
     card and no list. Expose the regulator: its card's hover lists its terms after the next sync.

### The play-test notes of 2026-12-04: laws and institutions on secrets and cartels (items 599 to 607; 2026-12-04)

The owner's note: "Are secrets more likely to come out with good intelligence ministries and/or good freedom of speech
laws? We should make both yes. Open government or freedom of information should increase it for regulators while
state secrets should reduce it. Privacy rights should reduce it somewhat. Less strict IP laws should weaken cartels."
(`private_actors.md` § The Trust, "Laws and institutions on secrets and cartels"). A late-game build serves: a country
with the Ministry of Intelligence and Security, the Right to Information, Privacy Rights and Intellectual Property laws
open, and a firm holding a cartel. Every figure is a first guess.

599. **The law tooltips.** Hover Freedom of Information, Open Government and State Secrets in the law panel: each lists
     "Chance of Exposing a Captured Regulator" at +5, +10 and −10, green for the two rises and red for State Secrets.
     Moderate Data Privacy and Strong Privacy Rights list "Chance of Exposing Firms’ Secrets" at −2 and −5, red. No IP
     Protection, Creative Commons and Open Source Innovation list "Cartel Ceiling" at −20, green. Each name's hover gives
     its description, with no raw key.
600. **The ministry's panel.** The Ministry of Intelligence and Security's institution panel lists "Chance of Exposing
     Firms’ Secrets" at +2 a level of investment, and the country's modifier breakdown shows it at 2 times the level
     (the same engine fact as the self-check `court_cartel_ministry`: an institution's script-only line reaches the
     country's sum scaled by its level; until that check reads OK, read this one by hand).
601. **The cartel's ceiling.** Enact Minimal IP Protection with a firm holding a cartel: at the firm's next quarter its
     cartel card's ceiling is 20 lower than its Market Power. The ceiling's breakdown (item 593) lists "Intellectual
     Property law: −20" after the Regulated Utilities cap's line, and the lines add up to the ceiling. Under Regulated
     Utilities the cap's line and this one both show: the law takes its 20 off the capped figure. Under Traditional or
     Strict IP Protection the line is gone. A cartel above its new ceiling wears down 5 a year toward it.
602. **The Help page.** The tab's Help, "Holdings", names the Ministry of Intelligence and Security among what finds
     proof against a cartel, says Moderate Data Privacy and Strong Privacy Rights make a firm's secrets harder to find,
     and says Freedom of Information and Open Government make a captured regulator likelier to be exposed and State
     Secrets less likely.
603. **An organization's chance.** On an organization's page, the Chance of Exposure hover gives "Our laws and
     institutions give" a figure and names Home Affairs, the Ministry of Intelligence and Security and "Chance of
     Exposing Organizations’ Secrets"; the figure is the sum of that line in the country's modifier breakdown, and the
     page's yearly chance moves with it once the organization's next turn reads it.

The owner's second note the same day: the other terms of the two chances "ideally these should be shown (e.g. by new
script only modifier types)", and of an organization's speech law: "Is a free society, in this sense, harder to
watch? That seems like a privacy law thing." The figures are the old ladders', moved to the laws and institutions
(the vanilla ones by INJECT, `te_pa_secrets_law_injections.txt`), but an organization's speech law, which now runs as
a firm's.

604. **The speech laws.** Hover Outlawed Dissent, Censorship and Protected Speech in the law panel: each lists "Chance
     of Exposing Firms’ Secrets" and "Chance of Exposing Organizations’ Secrets", both at −6, −3 and +5, beside the
     laws' vanilla lines and the mod's other ones (the INJECT summed, not replaced: Protected Speech still shows its
     legislative override and art lines). Right of Assembly lists neither.
605. **The policing and internal security laws.** No Police, Dedicated Police and Militarized Police list "Chance of
     Exposing Organizations’ Secrets" at −5, +5 and +10, Local Police none; Secret Police (and Shinsengumi, Third
     Section, Okhrana, Extraordinary Commission where they show) +15, National Guard +5, Guaranteed Liberties −10, No
     Home Affairs none. Intrusive Surveillance System lists it at +10 and Strong Privacy Rights at −10.
606. **The institutions.** The police institution's panel lists "Chance of Exposing Firms’ Secrets" at +1 a level;
     Home Affairs' lists it at +2 and "Chance of Exposing Organizations’ Secrets" at +3; the Ministry of Intelligence
     and Security's lists +2 and +3. In the country's modifier breakdown each reads its figure times the level of
     investment (the engine fact of `court_cartel_ministry`). Under Intrusive Surveillance System, which raises the
     ministry's impact by 20%, the ministry's two lines may read 20% higher (2.4 and 3.6 a level). The owner, 2026-12-04:
     "I think it does, but that's fine". Either reading is accepted, so note which one shows; neither is a defect.
607. **The chance moves with a law.** With a firm holding a secret, enact Protected Speech from Censorship: the
     breakdown's "Chance of Exposing Firms’ Secrets" rises 8 the day the law passes, and an organization's hover sum
     rises 8 too (it fell 13 before the owner's note).

### The play-test notes of 2026-12-03: P1, Hold by type, the count in the market and Dominance at the ceiling (items 608 to 614; 2026-12-04)

Hold counts, building type by building type, the levels a firm owns in its market (its owned levels split in and out
of the market as its country's investors' levels of the type are: issue #2289), held to its market's levels of the
type, and where the country's firms that run a type own more of it between them than the market holds, each one's
count is scaled by the market's levels over their sum. While a firm holds a cartel, Dominance's pressure falls as the
cartel nears its ceiling (`private_actors.md` § Market Power and § Goals). A plain build serves; the owner's 2020
Byzantium save shows the figures.

608. **The Hold hover and concept.** On a firm's page, the Hold label links the new Hold concept, which gives the
     rule. Hover Hold: it gives the levels the firm holds of the levels of its types in
     its market, the imports, and the levels it owns with how many of them stand in its market. Where the firm owns no
     levels outside its market and shares no type, the held figure and the in-market figure are the same.
609. **Levels outside the market.** A firm with many levels outside its market (Basic Fabrics' cotton plantations in
     the 2020 save: 1,844 worldwide, 263 in a market of 765) reads an in-market figure near the true one (about 275
     there) and a Hold to match (about 0.47 with its imports, 0.84 before).
610. **Two firms on one type.** Where two of the country's firms run the same building type and own more of it between
     them than the market has, their held levels of it add up to the market's at most (each firm's turn reads the
     others' counts as of their last turns, so a count that has grown since, or a market that has grown, can leave a
     little over until each firm's next turn).
611. **The first pulse.** The month the build loads, nothing changes on the page; each firm's Hold changes at its own
     turn. No error line in `error.log` names `te_pa_hold_type`, `te_pa_gen_hold_read`, `te_pa_hs_` or `b:building_`.
612. **The cost.** Over a year on a late save, the monthly pulse takes no visibly longer than before the build (each
     firm's yearly turn now walks every state once for each of its building types it owns levels of).
613. **Dominance at the ceiling.** A firm whose cartel stands at its ceiling reads Dominance's pressure at 0 and seeks
     another goal; its cartel keeps its strength. Hover Dominance among the goals on the firm's page: it says so
     in a sentence.
614. **No flip back.** The same firm, a year on, still seeks its other goal while its cartel stands near its ceiling;
     it turns back to Dominance only if the cartel is broken or falls well below its ceiling.

### The play-test notes of 2026-12-04: an organization's Demand may name any law of its cause (items 615 to 625; 2026-12-04)

The owner's rule (private_actors.md § Organizations, "The rule the identity bar serves, and laws"): a Demand may name a
law of any group, citizenship, church and state, minority rights and language policy included, in either direction.
`ORG_DEMAND_LAWS` gained those groups' laws; the Demand is still its movement's `most_desired_law`, so which law the
engine names is what these items read. Since the review of 2026-12-04 a Demand counts (is written, sets the Demand's
pressure and can be petitioned for) only where its law is open, it bears on the people the organization speaks for
(the owner's ruling of the same day: each type's law groups in `ORG_DEMAND_GROUPS`), and on citizenship and minority
rights only where it moves the country the type's way (the breadth gate, `ORG_DEMAND_LADDERS`,
`te_pa_gen_od_barred`); otherwise it asks for a law of its cause in its cause's order (the follow-up of
2026-12-04, items 626 to 630), and with none it has no Demand that turn and pursues another aim. A plain
build serves: Austria at the start (Czech, Polish and other cultural minorities; Subjecthood and Discrimination), a
country with a religious minority (the Ottoman Empire, Russia), the United States or Brazil (a slave revolt), and any
country once a fascist or cultural majority movement passes 3% (set its support from the console if none does).

615. **A cultural minority asks for wider rights.** In Austria at the start, a cultural minority's organization at
     Moderate, at its yearly turn: its aim reads "Its Demand (Indifference)", or a citizenship law broader than
     Subjecthood (Racialized, Assimilatory or Universal Citizenship), and its petition offers the pledge. Where its
     movement's first law is Cultural Citizenship, on Subjecthood's rung, it asks for a broader law of its cause
     instead (item 628). Protection appears once the country can enact it.
616. **Never narrower than the law in force (the breadth gate).** A cultural minority whose movement's ideology approves
     a narrower law than the one in force (Cultural or Racialized Citizenship in a country at Universal Citizenship,
     or Indifference under Protection): its organization never asks for that law. Its Demand is a broader law of its
     cause instead (item 628), or none at the top of both ladders, and no petition names the narrower law. In a
     country at Protection it may name Affirmative
     Action, which the first three pluralist ideologies now approve. The script reads the gate as it reads any trigger;
     what this checks is that `has_law` on each rung reads the country's law in force (`te_pa_gen_od_barred`'s
     `owner = { NOT = { OR = { has_law = ... } } }`), and that the engine's `most_desired_law` does not keep naming a
     barred law year after year while the movement wants something else it could have.
617. **A supremacist organization asks for narrower rights.** A fascist or cultural majority organization at Moderate
     or Militant: its Demand names a law on migration, Ancestral Citizenship, Violent Hostility, Ghettoization or
     another its ideology wants, never a citizenship or minority law broader than the one in force; a Grant pledges it,
     and an AI government grants it only where a governing group is above neutral on the law and none below.
618. **A religious minority, and a law its country cannot enact.** A religious minority's organization asks for
     Devolved Administration, Feudal Contracts, a ministry of religion or Total Separation, never a caste law (the
     Hindu nationalists' may), Primogeniture or No Women's Rights (outside its cause). Where its movement's first law is
     one its country cannot enact (a law a technology has not unlocked), it asks for a law of its cause it could
     enact instead (item 627), and no petition names the closed law. `te_pa_gen_od_open` gates the write at its turn
     and the pressure.
619. **A slave revolt and the pro-slavery movement.** A slave revolt's organization asks for Slavery Banned; a
     pro-slavery organization for a slavery law (Slave Trade, Debt Slavery, Legacy Slavery).
620. **Its foe.** A National organization with such a Demand that turns to Assassinate (Armed) aims at the leader of
     the governing group most against its law: for a minority's Universal Citizenship or Protection, a group that
     disapproves of it. (The paramilitary right aims at the Trade Unions or a left voice instead, whatever its Demand.)
621. **The words.** Hover Its Demand on the page: the text reads as plain sentences, says a minority's organization asks
     only for wider citizenship or minority rights and a paramilitary whose program ranks peoples only for narrower
     ones, and gives the order petition, then Campaign while Moderate, then Rally. The ledger line, the petition's
     alerts and its event name the law as Laws shows it.
622. **The Union keeps to work and welfare.** A Union whose movement's first law is Universal Suffrage, a tax or an AI
     law asks for a labor law instead (item 626); one whose first law is Workers' Protections, Compulsory Primary
     Schooling, a welfare law or an automation law names it.
623. **Terms name the law.** An Underground or Armed organization with a Demand petitions for terms: the event reads
     "an amnesty for its members, and our pledge to enact <the law>", and Grant's tooltip names the law. One with no
     Demand it could be pledged keeps the old text, and Grant's tooltip says it has no Demand to pledge.
624. **A minority's Demand under Official Nationality.** In Russia (Official Nationality, Subjecthood's rung), a cultural
     minority whose first law is Cultural Citizenship asks for a broader law instead (item 628); one whose first is
     Racialized Citizenship or broader names it.
625. **How often an organization is content.** An organization's Demand counts only in its type's law groups
     (`ORG_DEMAND_GROUPS`). Where its movement's `most_desired_law` lies outside them, it asks for the law of its cause
     its ideology rates highest instead (item 626). Over a few decades of an observed game, note for each kind of
     organization how often its page reads "The organization has no Demand" (every law of its cause already where its
     ideology wants it, or the laws it wants closed to its country). A type that is content for good in most countries
     is worth a look: its cause's groups may be too few, or its ideology may rate too few of their laws.

### The follow-up of 2026-12-04: a Demand from the organization's own cause (items 626 to 630; 2026-12-04)

The owner, on the causes: a cause's issues "should be the primary aim of some groups (e.g. low militancy cultural
minority groups should want better minority rights and/or wider citizenship and/or recognition of their language,
cultural supremacists should want the opposite)", and of a Demand outside them, "It'd feel odd for them to demand that
instead of something for their constituents?". Where its movement's most desired law does not count (outside its
cause, closed, or against its type's way on a ladder), an organization's Demand is now a law of its cause
(`te_pa_gen_od_best`), read in its cause's order: the type's group order in `ORG_DEMAND_GROUPS` is its priority. The
first group with a law its ideology approves above the law in force wins, or, on a citizenship or minority-rights
ladder, any law the type's way allows (a minority any broader law its ideology does not oppose, a supremacist any
narrower one). Only where no group has one does a law it rates neutral count. Within a group, the higher stance wins,
then the nearer rung. Read the self-check `od_movement_ideology` first (§ Self-checks): BROKEN means each cultural
minority asks by its first pluralist ideology, whatever its core.

626. **The Union asks for a labor law (`te_pa_gen_od_best`).** A Union whose movement's first law is Universal Suffrage
     (the movement's panel lists it), at its yearly turn: its aim reads "Its Demand (...)" with a labor law, its right
     to organize first. In a country with Right to Associate that is Factory Councils where the country could enact
     it; with those settled, Workers' Protections or a Pro-Labor Ministry of Labor, before any welfare or automation
     law. Its petition pledges that law, and the turn after the law passes it moves to the next one. Its Labor's Share
     pressure counts the labor law (20) whatever its movement's first law.
627. **A religious minority asks for its faith's place, then its standing.** A religious minority's organization
     whose movement's first law is Primogeniture & Entail asks for Total Separation or a Ministry of Religion first,
     then for a broader minority-rights or citizenship law, and only then for Devolved Administration or Traditional
     Vassalage. It never asks for Primogeniture & Entail, a caste law or the state religion.
628. **A minority asks broader, a supremacist narrower.** A cultural minority's organization in a country at Racialized
     Citizenship and Ghettoization asks for a broader minority-rights law first; with minority rights at Affirmative
     Action, for Assimilatory or Universal Citizenship, even where its movement's first law is Cultural Citizenship. It
     never asks for a narrower one. A fascist's organization in a country at Universal Citizenship asks for Ancestral
     Citizenship or another narrower law, before any law of rule, and never a broader one.
629. **A content organization says so.** An organization every law of whose cause is where its ideology wants it (a
     Union in a country with Factory Councils, a Pro-Labor Ministry and its welfare and automation laws, or a minority
     at Universal Citizenship and Affirmative Action) has no Demand after its turn. Its page shows the line "The
     organization has no Demand." with its reason, under its aim, and no petition for a Demand comes from it. The
     line appears only after its first turn (with an aim), never before.
630. **Recognize's cost and its militancy read the Demand.** Recognize an organization whose movement's first law lies
     outside its cause (a Union whose movement wants Universal Suffrage): the governing groups charged are those against
     its Demand, the labor law on its page, not those against Universal Suffrage. Accepting its terms charges the same
     groups. An AI government's lean on its recognition petition counts the same groups (`te_pa_gen_od_hostile_n`). An
     organization with no Demand after its turn shows the militancy hover's "Its demands met" line (−15) and stops
     counting years shut out of power (`te_pa_org_content`), even while its movement still lists a law it wants.

### The play-test notes of 2026-12-04: P4, giant firms' concessions by size, and large firms diversifying (items 659 to 668; 2026-12-04)

A firm's concession cap is now 500 times its profit's share of the world's GDP, rounded up, at least 1 (the owner's
ruling of 2026-12-04; 1000 and at least 2 since 2026-12-05, items 769 to 773), and a large firm whose holdings at home are full takes new kinds of holding whatever its goal
(`private_actors.md` § Abroad, "Size and the cap" and "Diversifying"). The size reads the headquarters' profit at each
firm's turn, so nothing shows until a firm has had its turn. A new 1836 game and the owner's 2020 Byzantium save both
serve; the figures below are read from them (the fixture save of July 1836 and `logothesion of the romans_2020_03_16`).

659. **The self-check.** In a new game with the rule on, a year after the first turns `debug.log` has
     `TE_SELF_CHECK OK firm_size` with `top_cap` 3 or 4 (2 before the cap was doubled on 2026-12-05) and
     `top_share_per_mille` about 3 (the East India Company's £1.2–1.4 million a year), and `main=0`. Loaded into the
     2020 save, the line a year on reads `top_cap` about 61 (31 before; SAP, £4.3 billion a year at a world factor
     of 178) and `top_share_per_mille` about 60.
660. **1836: three or four for the East India Company, two for the rest** (since the owner's answers of 2026-12-05;
     item 769). In a new game, the East India Company (when it seeks Cheaper Inputs or Dominance) opens a third
     concession; no other firm holds more than two on a legal basis.
661. **The giants of 2020.** In the 2020 save, each of Byzantium's large firms (all fifteen seek Dominance and hold two
     concessions) opens one more concession at each turn it has the Funds and a site, up to its cap (doubled on
     2026-12-05): SAP 61, FANUC 58, Hyundai 44, Rosatom 40, Disney 37, Verizon 28, Basic Metal Mining 25, TSMC 21,
     Samsung 15, Lockheed Martin and Saudi Aramco 12, Basic Home Goods 9, the sugar plantations and Basic Fabrics 8,
     Basic Paper 2 (at its cap with its two). The
     ledger's line 120 comes once a year a firm at most: the wait, a year for a cap above two, binds first; then Funds
     (an opening costs about a year's accrual, more where a soft cap doubles it, with half as much again in hand);
     then sites (two slots a state, its main building there, a legal basis). Over a decade, note how many each holds.
662. **Diversifying at home.** A large firm (cap 3 or more since 2026-12-05, a profit of more than 0.2% of the world's
     GDP; cap 2 or more before) whose cartel, press, foundation, laboratory and town are
     each at their ceiling or not held founds a laboratory at its seat (ledger 81) though it does not seek Technical
     Lead; a turn later, once that laboratory has reached its ceiling, a foundation (its ledger line) though its
     Standing is high; then, where its temperament pays welfare, a mild company town at its seat through a year's
     welfare (ledger 60, then the town on the map). Each kind comes only when the firm has its usual price in hand,
     and a turn takes the first in that order it can pay for: a firm short of a laboratory's price tries the
     foundation, then the town, the cheapest (a year's welfare). In the 2020 save, at their
     next turns: FANUC, Lockheed Martin, Saudi Aramco and Basic Fabrics found a laboratory; SAP, Disney, TSMC, Samsung
     and Basic Home Goods a town (or nothing, where the executive would break strikes); Hyundai, Rosatom, Verizon,
     Basic Metal Mining and the sugar plantations still have a holding to buy up, and Basic Paper is too small.
663. **Diversifying abroad.** A large firm that seeks neither Cheaper Inputs nor Dominance (Friendly Law, Labor Peace,
     Technical Lead) opens concessions in states with its own main building, up to its cap, once a year; Cheaper
     Inputs and Dominance firms open through their own verb as before.
664. **Small firms don't.** A firm whose cap is 2, the floor (1 before 2026-12-05), never diversifies, whatever its
     Funds; a large firm with a holding
     below its ceiling buys that first and founds nothing new that turn.
665. **Keep what you have.** A firm whose profit falls (a recession, its goods' prices falling) holds every
     concession it had; its count stays above the cap and it opens none until the count falls below it. Its card's
     head reads "Concessions: N of M" with N above M, and the hover says it keeps what it holds. A concession of its
     whose basis lapses may still be restored: its firm petitions for investment rights in that state though it is
     over its cap, and the right granted opens no new concession.
666. **The cost, and the Involvement bound.** Over a decade on the 2020 save, the monthly pulse takes no visibly
     longer as the concessions grow (the index of concession states, walked by each firm with a concession every
     quarter and by every country's Abroad refresh, might grow from about 100 states toward 300). Then grep the
     session's `error.log` for `INTEREST_MAX_INVOLVEMENT`: none. A home now holds many concessions in one region, and
     each quarterly add is held to its share of the room its tier leaves below 10,000 (issue #2171); a line there
     means the shares are not enough, or Back's step met a quarter's adds in the same week.
667. **The pages.** Byzantium's Abroad list, closed by default, counts the new concessions in its header; opened, a
     list of 50 or more rows scrolls and reads. SAP's page's concessions card lists each of its concessions with its
     figures; with 15 or more, the page still scrolls to the cards below it.
668. **Blanketing a rival.** Watch whether a favored giant fills a rival's states with concessions. What resists it:
     a legal basis the home must hold in the host (investment rights, a bloc, a subject), a host closed to the home
     (Isolationism, Command Economy, an embargo), the host's Expel, two slots a state shared with the host's own firms'
     rivals, and the concession's ceiling (40, the posture's ±20, the basis's 0–20). If one host ends with more than
     ten of one firm's concessions, note the host and its laws.

### The play-test notes of 2026-12-03: P5, technology gates for the bombings and their counters (items 631 to 636; 2026-12-04)

The owner: "Need to gate some actions with tech (e.g. Terrorism and Antiterrorism)"; on the plan's table, P-e: "As the
table" (`private_actors.md` § Organizations, "Technology gates"). Attack and the three Sabotages need Dynamite in the
organization's own country; a Sweep needs Identification Documents; Terrorism and Antiterrorism halves the authority
Protect the State holds; Mass Surveillance and Automated Surveillance each add 5 to an organization's chance of
exposure. Use a game from 1836 with an Armed organization (a Union, a Vanguard or a National organization) before
Dynamite, then console-research Dynamite and Identification Documents.

631. **No bombing before Dynamite.** Before the country has Dynamite, an Armed organization's ledger shows no Attack,
     Sabotage, infrastructure sabotage or concession sabotage line (codes 407, 408, 419 to 422, 441, 442), and no state
     carries Sabotage, Sabotaged Infrastructure or an organization's attack modifier from it. Assassination attempts,
     street fights, expropriations and parallel administrations still appear. After Dynamite is researched, the next
     Armed turns may bomb again.
632. **The fallback.** An Armed Legitimist, paramilitary or National organization before Dynamite whose aim is Power or
     Autonomy, and an Armed Union whose aim is Labor's Share, fights in the streets where it has a foe, or else
     petitions for terms (an alert and the "Petitions and Talks" section on its page), instead of doing nothing year
     after year. Its aim on the page stays as it was.
633. **The Sweep button and the events.** Before Identification Documents, the Sweep button on an Armed or Underground
     organization's page is grayed, and its hover's first line reads "We have researched Identification Documents" in
     red, with the other conditions in their own colors. In the "Under Arms" event and the regicide and attack events,
     the Sweep option is grayed with the same red line first and the usual sentence below it in green where the rest
     holds. An AI government in the same position Prosecutes or declares Emergency Measures instead (its ledger shows no
     Sweep line, 378).
634. **A Sweep under way.** A Sweep started in a country with Identification Documents runs its six months and its end
     cut whatever happens. (No in-game way removes a technology; this checks that nothing ends a running Sweep early.)
635. **Protect the State's authority.** In a country with Terrorism and Antiterrorism, Protect the State's button reads
     "We have 25 authority free" as its test, the cost line "It holds 25 authority while it lasts", and the line
     "Because we have researched Terrorism and Antiterrorism, the authority the guard holds is halved." The country's
     States Under Guard modifier holds 25 a guarded state. Without the technology the figures are 50 and the line reads
     "Once we have researched ...". A guard standing when the technology is researched holds 25 from the next month's
     end.
636. **Exposure and the text.** Mass Surveillance's and Automated Surveillance's tooltips in the technology panel each
     list +5 Chance of Exposing Organizations' Secrets, and an organization's Chance of Exposure hover gives the laws',
     institutions' and technologies' sum with them in it. Hover the Power, Resistance, Labor's Share and Autonomy aims
     and the three kinds: "attack" and "sabotages" are links to the Bombing concept, whose hover says Dynamite is needed
     and names the fallback; each but the Vanguard kind ends "Bombing needs Dynamite." and no hover runs past its box.

### The play-test notes of 2026-12-03: U6, the law tooltip's Firms block in vanilla's style and the Enact button's summary (items 669 to 674; 2026-12-04)

The owner's note: "Law enactment tooltips could use formatting to match others, Enact button tooltip and similar could
use it added as well." The law tooltip's Firms block (private_actors.md § Politics at Home, "The law tooltip") now
reads as vanilla's endorsement blocks beside it, and every Enact button's tooltip ends with a two-lines-a-side summary
("The Enact button's summary"). Items 273 to 276 quote this wording since 2026-12-04 (they had quoted "Your firms, by
what it does to them:", "For: N", "Against: N, £X put in openly"); what those items check otherwise still holds. A 1900
Germany, Britain or the United States with several firms in different sectors, the rule on, serves; the Antitrust,
Labor Rights and Economic System groups split firms most often.

669. **The Firms block looks like its neighbors.** Open the change-law panel of a covered group and hover a law you are
     not enacting on which your firms stand on both sides. After "Movements and Agitators:" and its icons, a blank line,
     then "Firms:" in the same title style as "Movements and Agitators:" (the word underlined as a concept link; its
     hover is vanilla's Company concept). Under it "Firms in favor: N" behind the green approval tick and "Firms
     opposed: N" behind the red disapproval mark, at the same indent as the movement icons, each with up to three
     "Name (Market Power N)" lines indented one step further. **Screenshot**: the title's size and color match
     vanilla's header, and the icons sit on the text's baseline at the size the "N Interest Groups endorse this law"
     line uses.
670. **"and N more", live.** On a law where four or more of your firms stand on one side, the side shows three names
     and then "and N more", N being the count above less three (5 in favor: "and 2 more"). On a side of three or fewer
     there is no such line. While a covered law is being enacted and its sides are open: "Firms in favor: N", then
     "Money given openly: £X" while some money has been given, the spenders with their sums, and "and N more" with N
     the count less the spenders listed; on a side where no firm has spent yet, the three with the most Market Power
     and "and N more" with N the count less three. The figure must never read below 0 or show as "and 0 more".
671. **The Enact button's summary.** Select a covered law you could enact and hover the Enact button. After the
     tooltip's own content (the chances, the approval changes, the movements), a blank line, then "Firms in favor: N"
     with "Leading firm: Name (Market Power N)" indented under it, and the same for "Firms opposed: N". A side with no
     firm is left out; a law no firm of yours cares about shows nothing and no blank line. Check the same on an Enact
     button in the interest group panel's list of laws (`law_enactment_controls`), which shares the tooltip. **If the
     leading firm's line prints nothing or a raw key** while the law tooltip's names print, the `$MAX$`/`$LINE$`
     parameters of `te_pa_gen_tip_names_<side>` are the part that fails: compare `te_pa_lawtip_lead_<side>_sgui` with
     `te_pa_lawtip_<side>_sgui` in `te_pa_sguis.txt`.
672. **Counts agree.** On the same law the summary's two counts equal the law tooltip's, and its leading firm is the
     first name under that side in the law tooltip.
673. **Hidden otherwise, and gone with the rule.** As item 276 for the summary: a law no firm stands on, a law of a group
     the firms ignore, another country's law (no Enact button there; the law tooltip as item 276), and, after switching
     the rule off mid-game, the Enact button of any covered law: its tooltip is vanilla's, ending with the movements,
     with no blank line after them. Note `debug.log` and `error.log` while hovering: no line naming
     `00_te_law_effects.gui`, `RegularTooltip_LawEnactment`, `te_pa_tip_law` or `te_pa_lawtip`. At load, gui.log's
     "already registered" line for `RegularTooltip_LawEnactment` is the expected one (vanilla_known_bugs.md, the
     `00_te_` prefix entry).
674. **The cost.** In a large late-game country with many firms, hover a covered law with four or more firms on each
     side, then its Enact button, and compare the frame rate with a hover over an uncovered law (item 276 read about 80
     against 100 with the old block). The law tooltip's block now costs up to eleven passes over your firms a frame
     (seven before), the Enact summary up to seven. If the drop is noticeable, the "and N more" lines are the four new
     passes: say so, and the fix is to drop the level-2 "and N more" (the count above already gives the total).


### The play-test notes of 2026-12-03: P6's second step and U1, the orders' exemption and Political Ties (items 637 to 648; 2026-12-04)

The per-actor override of the standing orders (the plan's decision P-f: Follow / Exempt, read by both orders) and a
firm's Political Ties (display only). A plain build serves: a country with an Electoral Finance law that allows open
money, several firms (one with a cartel the law forbids), and an organization; set postures and orders from the tab
and the pages, and let a few months pass.

637. **The row on a firm's page.** Under the posture: "Standing Orders: Follow" at the left in the posture's cell, then
     Follow Orders and Exempt, 140 each, under the posture's three buttons; Follow Orders grayed (in force). Nothing
     elides at 100% UI scale; at a smaller scale "Standing Orders: Exempt" shrinks before it cuts off. Another
     country's firm, read-only, shows the label and no buttons; an observer sees no buttons.
638. **Exempt from Oversight.** Oversight On and a Restrained firm with no inquiry: click Exempt. The label reads
     "Standing Orders: Exempt" at once (read live, not at the next quarter), Exempt grays and Follow Orders lights.
     At the next month no inquiry opens on it and no audit is made; its Inquiry button is no longer grayed, and opens
     one by hand at its usual price.
639. **Exempt from Bring Suits.** Bring Suits At 60% and a firm whose chance in court is above 60%: Exempt it before the
     month turns. No suit is brought against it; a suit already in court runs on to its verdict.
640. **Back to Follow.** Click Follow Orders: from the next month each order acts on it again, but only where its
     button's own test passes. An inquiry opened by hand while it was exempt runs its year and is not opened twice;
     the audit waits its year. Toggling Exempt and Follow back and forth in one month opens and pays for nothing.
641. **The label's hover.** Hover "Standing Orders": the rule and the exception in sentences, then one line read live:
     exempt; Restrained under Oversight, so its Inquiry is closed; Oversight in force but the firm not Restrained;
     or Oversight off. Set each case and check the line follows at once.
642. **An organization.** On a Restrained organization's page the same row sits under its posture's buttons, with the
     organization's own words (no "firm" in its text or its buttons' hovers). Exempt it with Oversight On: no inquiry
     opens on it at the next month, and its Inquiry opens again. A movement actor with no organization record (no
     stage) shows no row.
643. **The exemption keeps.** Exempt an organization, then let it disband (or switch the rule off): when it re-forms
     (or the rule comes back on) it is still exempt, and the tab's count still holds it. Through a revolution the
     winner's firms and organizations keep their settings. A firm that is wound up takes its setting with it; an
     organization displaced from its identity slot comes back as a new one, at Follow.
644. **The tab's count.** With any exempt, the Standing Orders panel shows "Exempt on Their Pages: N" under the two
     orders, N the exempt firms and organizations together, changing the moment a page's button is clicked; with
     none, no line. The AI's countries never show one (the AI sets none).
645. **Political Ties on a firm's page.** In the right column under Holdings: "Executive's Group" and "Owners' Group",
     each naming a group (hover: whether the group is in the government now, read live), or "none" where a firm has no
     executive or no headquarters' owners. A firm whose goal is A Friendly Law shows "Its Law" with the law its goal
     line names, and the hover gives the goal's reason.
646. **Its Patronage.** Outside an election, a firm that has paid patronage in the open: up to three lines, the largest
     first, each "<group>: +x% political strength". Hover one: the firm's share of all the group's patronage, the
     group's whole figure from patronage and the firm's part, which equals the share times the whole, and why its
     last spend went there (its law's side, its owners', its executive's, the government's side, or earlier money,
     fading). The whole figure matches that group's row in the tab's Politics section, and the firm's share there in
     the row's hover. A firm with none reads "The firm's open money gives no patronage now."
647. **Secret money stays hidden.** Under Donation Limits, a bold firm that gives in secret: its secret part adds to no
     line on its page (the group's whole figure rises; the firm's part does not), and a wager placed by a spend made
     all in secret shows no "Its Wager" line. After an open spend, "Its Wager" names the group, and its hover gives
     when it is settled and the Connections at stake; it goes when the wager is settled.
648. **An organization's group.** An organization's page reads "Its Group:" and the group its movement influences most,
     under its voice; the hover says whether the group is in the government now and that its campaign money goes
     there unless a request of the government sends it elsewhere. Self-check `pa_ties_ranked` (§ Self-checks): one
     line in `debug.log` once a firm patronizes a group heavily; BROKEN means every firm's Political Ties read empty.

### The play-test notes of 2026-12-03: P2, Favor's three more routes and What Our Firms Want (items 649 to 658; 2026-12-04)

The owner's note: "Favor feels hard to get from firms - I have free trade and antitrust, so I cannot move tariffs for
them or grant charters. Law enactments in their favor (and tariff moves) are necessarily rare. Getting a legal basis
they want seems rare (maybe I just don't know or am not paying attention to where they want it?), petitions are rare
(they probably should be kinda rare, so the player isn't spammed with them)." Three more routes pay 12 each: an export
market, a technology the firm wanted and investment rights where it holds a concession. The tab's What Our Firms Want
section lists what each firm wants now (`docs/systems/mod_systems/private_actors.md` § Favor, "Three more routes" and
"What Our Firms Want"; the `favor_market_goods` self-check). A plain build serves; a country with a dozen firms, some
exporting, one seeking A Technical Lead and one with a concession abroad on Corporate Concessions shows every line.

649. **The section.** On our own Private Actors tab, What Our Firms Want sits under Standing Orders, closed, its header
     giving the count of firms that want something. Click it open and closed. On another country's tab it is not
     there. With no firm wanting anything, it reads "None of our firms wants anything now that would raise its Favor."
650. **A firm's lines.** Each firm listed shows its name and, at the right, its arrow, which opens its page. Under it,
     one line a want: Law, Legal Basis, Investment Rights, Export Market, Research. Hover each: the tooltip names the
     action and what it pays, in plain sentences. Nothing is cut off at 480 wide in the narrow layout.
651. **A want met goes at once.** Research the technology a firm's Research line names: the line goes the day it
     completes, not at the firm's next turn. A law named on a Law line that passes leaves the line at the sides'
     settlement.
652. **Research pays.** The firm's Favor rises 12 the day the technology completes (or within the month). The ledger
     reads "counts <technology>, now researched, in its government's favor", with ", one of N firms that do" where
     several earned. A firm whose goal is not A Technical Lead shows no Research line and earns nothing for it. The
     Research line never names the technology we were researching at the firm's turn; after a payment the firm shows
     no Research line for three years.
653. **An export market pays.** A firm that exports its output (its Export Market line shows the good): get trade
     privileges from a country whose market imports that good. Within a month its Favor rises 12 and the ledger reads
     "counts the market <country> opened to its <good> in its government's favor". The line goes for five years.
654. **No reward for toggling.** Cancel those trade privileges and sign them again: nothing more. A second country's
     privileges within the five years pay nothing then, and pay the month the five years end, if the treaty still
     stands. A treaty that stood when the rule was first switched on, or when the firm was founded, pays nothing; one
     signed while the rule was off pays once the rule is back on, as a new treaty would.
655. **A promise of no tariffs.** A treaty in which another country agrees to set no tariffs on the firm's output pays
     the 12; one on another good does not. Read `TE_SELF_CHECK ... favor_market_goods` in `debug.log` at the first
     such article (Self-checks table): OK needs every such article to read exactly one good.
656. **Investment rights pay.** A firm with a concession on Corporate Concessions or the open world (its Investment
     Rights line names the host): sign investment rights with that host. At the concession's next quarter its Favor
     rises 12 and, within a month, the ledger reads "counts the legal basis its concession in <state> has
     gained in its government's favor", with ", one of N firms that do" where several earned that month: bring a
     host where several firms hold concessions into our power bloc and see one line, not one a concession. Cancel and
     sign again: nothing more. A firm that also had an ask in that host earns 12 once, not twice.
657. **The Favors card.** On our own firm's page, the Favors card shows "What It Wants" with the same lines, before the
     requests' buttons. A foreign firm's page shows none.
658. **How often, over a soak.** Over a few decades of an observed game (the AI probe counts ledger lines 460 to 462
     among the outcomes), note how much Favor the new routes add a firm a decade and whether AI governments earn by
     them too. The design's ceiling is 72 a decade for a firm that exports and seeks A Technical Lead (24 from markets,
     48 from technologies, the latter only where the country researches what it names)
     (`private_actors.md` § Favor, "Every route, sized"). Under Free Trade and an antitrust law that forbids charters,
     check whether a firm now reaches the price of a middle request (20 to 40) within ten years.

### The play-test notes of 2026-12-03: P3, holdings on request (items 675 to 694; 2026-12-04)

The owner's notes P3: the government spends Favor to have a firm found a mild company town, a foundation or a
laboratory in one of its states, or open a concession in a foreign state where our home holds a legal basis for it,
priced by how far the state is from the firm's own choice (`docs/systems/mod_systems/private_actors.md` § Favor,
"Holdings on request", and § The State Card, "Ask a Firm"; design `docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md`
§ 3). A plain build serves: a country with a dozen firms and some Favor (the console's Favor or a save where firms
hold 20 or more), one firm with a company town at its works, one with a foundation, one seeking A Technical Lead, and a
concession abroad under investment rights.

675. **The section on our own state.** Open one of our states. The state card's foot reads "Ask a Firm", with four
     buttons: Invest, Company Town, Foundation, Laboratory (Invest only while that request is on). Click each: the
     button grays while its list is open, one line under the buttons says what the kind does, and the list fills. "Close
     the List" takes it away. Nothing shows for an observer.
676. **The section on a foreign state.** Open a state of a country that granted us investment rights (or our subject,
     or a power bloc member under the foreign investment principle at tier 3 or more). The card's foot shows "Ask a
     Firm" with one button, Concession. A foreign state with no basis for any firm of ours shows no such section, and a
     state at war with us shows none.
677. **Who is listed.** Company Town lists only firms with a level of their building types in the state; Foundation and
     Laboratory list every initialized firm of ours; Concession lists firms with a basis there whose building types (or
     their resource) stand there or could be built there, not one that already has a concession there. Each line's
     second row gives the figures the price reads (levels here and at its works; literacy here and the lowest; its
     concessions on a basis against its limit) and matches the hover.
678. **The button's hover.** Hover a line's "Ask Here". The hover shows the firm's Favor, any reason the button is
     grayed (a town or foundation already in the state, its laboratory already there, no free concession slot,
     retrenching, its Funds, its Favor, Command Economy), then the price term by term (base, the will line where the
     firm would not choose this, the site line, the others), Grievance and the laws, and what it pays from its Funds.
     Under Neocameralism the price halves. Read it aloud: plain sentences, the figures sensible. The figures are the
     firm's own and not 0: the town's strength (10, or half the old one on a move), the foundation's will line (its
     Standing's line, not 60 for every firm), the site and price terms. Until the review of 2026-12-04 they read
     through the player's scope and showed 0 in game.
679. **A company town on request.** Ask a firm with no town for one in a state where it has buildings but not its works.
     Its Favor falls by the price, its Funds by a year's welfare, and the state shows a mild company town of that firm
     on its card at strength 10. Loyalists appear in that state; the firm's Standing rises. The home ledger reads
     "<firm> founds a company town in <state> at its government's request, for N Favor". The hover before the click
     ends "If the firm breaks a strike later, the town may turn harsh."
680. **The town's ceiling away from its works.** Over the next year, that town's ceiling hover shows "Employment in
     the town's state" with the firm's share of that state's building levels (the full 20 at half of them or more), so
     a town where the firm employs little settles lower than one at the works. A town at its works shows the same term
     as before this change. The hover's note names the state where the town stands.
681. **A move.** (Retired in step 3, `pn-pa-holdings3`: a request now founds one more beside those held, item 727;
     skip this item on that build.) Ask a firm that keeps a town (best a harsh one) for one in another state. The
     button reads "Move It
     Here" and the hover shows the move's 25% and, for a harsh town, 50% more. After the click the old state shows no
     town at the next state pulse, the new one shows a mild town at half the old strength (never below 10), the firm
     paid half a year's welfare, and the ledger reads "<firm> moves its company town to <state> ...". No line says the
     old town ended. A move brings no welfare yield: no loyalists appear in the new state from it and the firm's
     Standing does not rise; the click's hover says "A move comes with no year of welfare for the workers".
682. **A foundation on request.** Ask a firm with no foundation for one in a literate state, then another firm in our
     least literate state without one: the second is cheaper. The state shows the foundation at strength 5, and the
     state modifier appears at the next state pulse. A state with a foundation grays every firm's button with
     "No firm keeps a foundation in this state".
683. **A laboratory on request.** Ask a firm seeking A Technical Lead for a laboratory in a state away from its works:
     the price is the base plus half the site term. Its modifier appears with the next quarter. Ask a firm that
     closed one within five years: the hover adds the wait's 50%. Move a laboratory: the old one leaves no five years'
     wait.
684. **A concession on request.** On a foreign state with investment rights, ask a firm with a free slot there. Its
     Favor and Funds fall, the state shows the concession, and both ledgers read the opening (120); ours adds
     "<firm> agrees to open a concession in <state> at its government's request, for N Favor". A firm at its size's
     limit is still listed, its price 50% higher for each concession at or over the limit.
685. **The concession's site term.** For a firm whose own search has run (a concession or an ask in its history), the
     site term is 0 in the kind of state its search would pick (where it has a regional headquarters or its own
     buildings) and larger in a poorer one. A firm that never searched is weighed against a site with its own buildings.
686. **Ask in What Our Firms Want.** On our own tab, each firm listed has an "Ask" button left of its arrow. Clicking
     it opens the state of the firm's works and moves the camera there; the state card's Ask a Firm section is at the
     foot. On another country's tab the button is not there.
687. **Gates hold.** A firm retrenching, short of Funds or Favor has its button grayed with the reason. Under Command
     Economy or Cooperative Ownership every holding request is grayed with the law named. A state that leaves our
     country closes its open list at the next month; a foreign state that becomes ours closes its concession list.
688. **An AI government asks.** In an observer run or a long AI game with the rule on, find a ledger line 464 ("endows a
     foundation ... at its government's request", reason "a foundation for the least literate state") or 463 ("founds a
     company town ...", reason "a mild company town for the state in the deepest turmoil"). Note how often, against
     Invest Here's 245. An AI government asks at most one request a quarter and no holding request within a year of
     its last. It asks only a firm with none of that kind (step 3: under its cap of the kind by size), so no AI line
     reads a move (467, 468); a town only of a firm
     with Paternalism 0 or more or one barred from breaking strikes (law, court, Keep the Peace).
689. **The rule off and on.** Switch the Private Actors rule off with a list open: the section goes with the card.
     Switch it on: the section is back and a new list can be made. A holding founded on request stays as any holding
     does.
690. **The exploit lens.** Try to stack: one town and one foundation a state, whoever's, so a second request for the
     same state is grayed. Try to farm Favor: a request spends Favor and earns none. Try the posture: changing a firm's
     posture changes no price. Note any way a player gets more than the price paid for.
691. **The wait between requests.** Ask a firm for a foundation, then open the Foundation list on another state: the
     firm's "Ask Here" is grayed, its one reason "The firm was asked for a foundation in the last 12 months. It can be
     asked again in N months.", with N falling month by month to the date a year after the ask. Its Company Town and
     Laboratory buttons are not grayed by it. An AI government's asks wait the same way (no 464 line for one firm
     within a year). The months left read the firm's own and not 0 (a `SCOPE.ScriptValue` read on the list's
     temporary firm scope, unverified in game).
692. **The wait across the rule.** Ask a firm for a town, switch the Private Actors rule off for six months, then on:
     the wait shows the months it had left when the rule went off, not six fewer.
693. **The kind buttons with the requests off (optional, a build only).** `te_pa_hr_on` is a constant kill switch
     (`te_pa_hreq_values.txt`). In a build with it at 0, the Company Town, Foundation and Laboratory buttons are gone
     from our state's card and Concession from a foreign one, so no button opens a list that would show nothing;
     Invest stays while its own request is on.
694. **A town left behind by the works.** A firm whose works (seat) moved, keeping its town in the old state: that town's
     ceiling term now reads the firm's share in the town's state, not 0. Note whether its strength settles where it
     should.

### Holding requests step 2: the town, foundation and laboratory as records (items 695 to 700; 2026-12-04)

Build: `pn-pa-holdings` (`te_pa_rec_effects.txt`; `private_actors.md` § Strength, "Holding records"). Nothing a player
sees changes but the three cards' layout; a test runs the script and holds every figure to main's.

695. **The town's card.** Open the window on a firm with a company town. The card's head shows the icon, the name and
     the status word, and no strength row of its own. Below it, one row: "Company Town: N, in <state>" with the go-to
     arrow (click it: the map goes to the state), then the strength bar with the ceiling line and its figure, the
     trend, and the next point's price and upkeep (or "not read yet" before the firm's first quarter). The ceiling's
     hover lists its terms as before (#2347). Break the Town sits under the row, grayed with its reason on a mild town.
     Note anything cut off at 464 wide. Then open the window on a firm of the country with the most firms and note the
     frame rate against the window closed: each of the three cards reads the country's whole list of records every
     frame.
696. **The laboratory's and the foundation's cards.** The same for a firm with a laboratory and one with a foundation:
     "In <state>" with the arrow, then the strength row and the money row. The effects lines (research, throughput;
     education, mortality) stay on the card above the row.
697. **A save from before the update.** Load a save made on an earlier build of this version with a firm holding a
     town, a foundation or a laboratory. Until the first month passes the cards may show no row (the records are made
     at the country's first monthly pulse on this build). After one month, each holding has its row with
     the same strength, ceiling, price, upkeep and trend it had; a harsh town is still harsh (its icon, Break the Town
     enabled). Nothing else on the page moves. Then save, and load that save: every row is still there with the same
     figures (a record lives on its state).
698. **Break the Town from the row.** On a harsh town's row, click Break the Town: the town ends, its row and the
     card go, the state card loses the town's line, and the ledger has its line, as before.
699. **A move.** Ask a firm that has a town to found one in another state (Stage A's move): the row shows the new
     state at once; the old state's card line goes at the next refresh, as before. Then a change of owner: a state
     with a firm's town or foundation passes to another country at a peace. The holding does as it did before the
     update, and once it ends no row of it shows on either country's cards. Last, a record the engine removes: a split
     state merges when one owner takes the rest of it, or rebels win a state with a town. The row goes by the next
     quarter at the latest, no empty row stays, and neither error.log nor debug.log has a line about a destroyed
     container or the records.
700. **The rule off and on.** Switch the Private Actors rule off for a few months, then on: at the next month the cards
     have their rows again, with the figures they had (records stay while the rule is off).

### The play-test notes of 2026-12-04: Dominance's weight by the antitrust law (items 711 to 714; 2026-12-04)

The owner, 2026-12-04: "could we also have Dominance's weight increased when cartels are legal and reduced when they
are illegal (with the latter in inverse proportion to their boldness)"; asked which Boldness, the same day: "I'd lean
towards the firm page one". Where a firm may hold a cartel lawfully its Dominance weight is 0.2 higher; where a cartel
is unlawful but not banned it is 0.3 × (1 − Boldness ÷ 100) lower, Boldness being the 0–100 figure on the firm's page:
0.3 at Boldness 0, 0.18 at 40, 0.09 at 70 and nothing at 100 (`docs/systems/mod_systems/private_actors.md` § Goals,
"Dominance and the antitrust law"). The executive's temperament still adds its own 0.3 a unit, as before. A plain
build serves: a country with a dozen firms, the antitrust law set by console between turns, and each firm's Boldness
on its page, read just after its turn, beside its Dominance goal's hover ("weight N"). The weight moves only at the
firm's next turn, once a year.

711. **Lawful and unlawful.** For a firm neither prosperous nor in a boom or slump, with an executive of middling
     temperament (Temperament hover: Boldness 0), the Dominance weight reads 1.20 under Freedom of Contract or Guilds
     and Chartered Monopolies and 1.00 under Command or Cooperative Economy (where its pressure, and so its score, is
     0), whatever its page's Boldness. Under Antitrust Enforcement it reads 1 − 0.3 × (1 − Boldness ÷ 100): 0.70 at
     Boldness 0, 0.82 at 40, 0.91 at 70. An executive at temperament −1 or 1 reads 0.3 less or more throughout. A
     prosperous firm reads 0.15 more, a boom 0.2 more and a slump 0.2 less, the whole held to 0.5 to 1.5. The Boldness
     used is the one the page shows just after the turn. Where the turn's own move spent Funds, the page can show up to
     10 less. For a firm with a concession kept quietly the page shows up to 10 less than the firm's own Boldness.
712. **Regulated Utilities and the charter.** Under Regulated Utilities a power or infrastructure firm reads the
     unlawful weight and a firm of any other sector the lawful one. A chartered firm whose charter stands under
     Antitrust Enforcement (grandfathered) reads the lawful weight.
713. **Dirigiste Policy and the posture.** Under Dirigiste Policy, a Favored firm reads the lawful weight and a
     Neutral or Restrained one the unlawful weight, at its next turn. The exploit lens: Favoring a firm just before its
     turn and Restraining it after steers its goal toward Dominance for a year and earns the government nothing (no
     Favor beyond Favored's usual point at the turn, no cheaper Ease the Cartel, no proof). Note any gain.
714. **The goal choice and a standing cartel.** In a long AI game, count firms on Dominance by antitrust law (the AI
     probe's Dominance count): under Antitrust Enforcement fewer firms of low Boldness hold it, and a large firm (its
     Market Power) or one with Grievance is put off less. A firm that leaves Dominance
     while it holds an unlawful cartel keeps the cartel (its upkeep paid, its points still bought, its cut still
     taken) and turns to another goal, usually A Friendly Law. Its Ease the Cartel price falls (its goal no longer
     counts against), and Leave Them Be is no longer doubled for Dominance. The Dominance concept ends "The antitrust law sways it too."

### Holding requests step 3: several of a kind (items 715 to 735; 2026-12-04)

Build: `pn-pa-holdings3` (`te_pa_rec_effects.txt`, `te_pa_rec_values.txt`, `te_pa_rec_triggers.txt`;
`private_actors.md` § Strength, "Several of a kind"). A firm holds up to its cap of company towns, foundations and
laboratories by size: ceil(100 × its share of the world's GDP) laboratories and ceil(300 × it) of each of the others, at
least one. Each of n of a kind costs × (1 + 0.5 (n − 1)) in points and upkeep. A late-game save with a giant firm serves
best (the owner's 2020 save: SAP may hold 7 laboratories and 19 of each other kind); a 1836 start shows the caps at 1.

715. **The caps.** Open the window on SAP in the 2020 save. The laboratory card's head reads "N of 7 held" and the town
     and foundation cards' "N of 19 held"; the count's hover gives the share of the world's GDP (as the concessions'
     cap hover does) and the span with the count held. On a firm of a 1836 start, a card with one holding shows no head
     row (its cap is 1); the East India Company's laboratory card the same.
716. **The next laboratory.** Let SAP (or any firm with a cap of two or more seeking A Technical Lead) take turns. Its
     first laboratory goes to its seat; the next to the state with most of its buildings and none of its own
     laboratories, and only once every laboratory it holds is full (at its ceiling on its row), one founding a turn,
     until the cap. Note each founding's ledger line and that no two of its laboratories share a state.
717. **The next town.** A firm under its town cap whose goal is Labor Peace, whose seat already holds its town and
     whose every town is mild and at its ceiling pays welfare: a new mild town appears in the state with most of its
     buildings and no town of anyone's. While any of its towns is harsh or has room, welfare grows one of them instead
     (item 729). Strikebreaking never founds a second town away from the seat.
718. **The next foundation.** A firm under its foundation cap, every foundation it holds full, endows the next in the
     state its own rule picks (the least literate one for a Favored firm), never a state with a foundation. While one
     has room, it endows none.
719. **The span.** With two towns, each town row's price and upkeep hovers add "The firm holds 2 of this kind, so each
     point and each quarter's upkeep costs 1.50 times what one alone would". With three, 2.00. A firm with one shows
     no such line. The next point's price on the row is the spanned one (compare it with a firm of the same size with
     one town).
720. **Buying and the trend.** Over a few quarters, each record of a kind gains strength separately, the weakest
     first, and each row's trend is its own. The head's "Strongest" is the highest row.
721. **The worst status.** Let a firm run short of Funds so a weaker record goes unpaid while the strongest is paid: the
     card's head shows "Unpaid" and the card moves up the order. A record above its ceiling shows "Above Ceiling" in
     preference.
722. **Laboratories together.** With two laboratories at 80 and 40, the firm's throughput edge on its page is what one
     laboratory at 100 gives (80 + 0.5 × 40 = 100), under the same Intellectual Property law; with three at 100 it is
     twice that, and with a fourth two and a half times (no ceiling: the owner's ruling of 2026-12-04). The research
     figure on each laboratory row is the strongest's.
723. **The firm row.** On the Private Actors tab, a firm with three foundations shows its foundation chip with the
     strongest's figures and "×3"; the chip's hover ends "The firm holds 3 foundations. The figures here are for the
     strongest. Its card lists each one."
724. **The state card and the Map Room.** Each record shows on its own state's card under its firm. On the Map Room's
     Concessions map, every state holding one of the viewer's firms' laboratories is marked at home, not only the
     strongest's.
725. **Retrenchment.** A firm with several foundations and laboratories that turns to Survival stops paying for them
     one a quarter, the weakest first; the page's retrenchment stage moves on only after the last of a kind is cut.
726. **Break the Town.** A firm with two towns, one harsh: Break the Town on the harsh town's row breaks that town; on
     the mild town's row it is grayed with its reason.
727. **Ask a Firm past the cap.** Ask a firm at its cap of towns for one more: the price hover adds "Each town at or
     above that limit raises the price" with the count and the cap, and the request founds a further town beside the
     others (none ends). Under the cap there is no such line. An AI government never asks a firm that holds one of the
     kind (item 731).
728. **The frame rate.** With the window open on a giant firm holding 19 towns and 19 foundations in a large country,
     note the frame rate against the window closed: each card reads the country's whole list of records every frame.
     Then with the window closed, note the frame rate over a quarter's turn (the 1st of January, April, July or
     October) against a quiet day: each record's quarter loads, steps and saves it, but no longer scans its country's
     list of records (C1 of the review).
729. **Welfare's year with several towns.** A Labor Peace firm with two towns, one harsh: each welfare turn adds a year
     toward mild to the harsh one (its row's hover) and founds nothing. With all mild and one below its ceiling, the
     weaker grows 5. Arbitrate on a firm whose towns are all mild and full: its next quarter grows one and founds none;
     on a firm with no town and no town at its seat, it founds one at the seat.
730. **Diversifying's town.** A large firm, every holding full, whose seat holds a town (its own or another firm's) and
     which reaches the town in its diversifying order: a mild town appears in the state with most of its buildings and
     no town, with a year's welfare paid.
731. **How often an AI government asks.** In an observer run of 20 years from 1900, count the ledger lines 463 and 464
     per AI country: at most one a year, and never of a firm that already holds a foundation (464) or a town (463).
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
734. **How fast Technical Lead and Paternalism firms fill their caps.** In the 2020 save, note SAP's (or the largest
     firm's) laboratories and foundations at the start and after ten and twenty years. Since the owner's two at once
     (2026-12-04, `te_pa_rec_build_at_once` 2), the model (track pa-fillpace, PR #2385's model with the rule in) has a
     firm of SAP's size found its second once the first is full, then the next while one other is still below its
     ceiling: two laboratories in 3 to 4 years, seven in 10 to 13 and all seven at their ceiling in 13 to 17;
     nineteen foundations in 28 to 37, all at their ceiling in 31 to 41 (fewer while its Standing is over its line);
     nineteen towns by welfare in 27 to 36. A firm should found the next of a kind only while no more than one of
     that kind is below its ceiling (a raised ceiling may open them all at once, and then it waits), and never two of
     a kind in one year. Much faster than that means a gate is not holding; about PR #2385's pace (seven laboratories
     in 18 to 24 years) means the two at once is not.
735. **A rival's pressure on several towns.** A rival stirs up a firm with several towns: every town's ceiling falls 10
     (the row's ceiling hover names the rival), not only the strongest's; when one of the towns ends, the pressure
     stays on the others.

### The staged names read the country as ROOT (item 736; #2393, 2026-12-04)

The names a notice or an event gives a people's organization (`te_pa_oname_fc_<n>` and `te_pa_oname_fr_<n>`,
which `te_pa_org_name_cn` picks) and a petition's alerts give one (`te_pa_oname_who_pt`, which
`te_pa_org_pt_name_cn` picks) read `Country.MakeScope.Var(…)`. An event calls those entries as
`ROOT.GetCountry.GetCustom`, and a notice or an alert as `GetPlayer.GetCustom`. Text a custom loc picks reads a
data context only when the call is made directly on it, so neither call gave them a `Country`. They now read the
country as `ROOT` (`ROOT.Var('te_pa_l_who')`, `ROOT.Var('te_pa_move_org')`), vanilla's form in such text
(`coup_je_reason_text_1`; GUI guide, "Text a Custom Localization Picks Reads a Data Context Only When Called
Directly on It"). Items 550 and 551 check the words; this item checks the log.

736. **A people's organization named in a notice, an event and an alert.** Fire a notice about a culture's
    National organization, and one of its events (te_pa_org.5, a petition): each names it with its people
    ("the Irish People's Council"), not "the  People's Council". A petition's alerts name a people's organization
    by its movement ("the Irish National Movement's organization"). Then search `debug.log` for
    `New data types does not contain a 'Country' data context` and for `Data error in loc string 'te_pa_oname_`:
    neither appears.

### Holding requests steps 4 and 5: an organization's locals (items 737 to 763; 2026-12-04)

Build: `pn-pa-locals` (`te_pa_lc_effects.txt`, `te_pa_lc_values.txt`, `te_pa_lc_triggers.txt`; `private_actors.md`
§ Organizations, "Locals"). A Union holds up to 1 + its movement's support ÷ 5% locals (at most 6), each a state
modifier `te_pa_local_<type>` (radicals from political movements −10%, the movement's support +20% at strength 100).
A save past 1880 with a Moderate Union of some size serves best. The surfaces (stage e): the state card's Open a Local
Here line under Ask a Firm, its kind-9 line, the Union page's Locals card and the Map Room's mark (items 745 to 756), then what only the game can show of the engine facts the build rests on (items 757 to 763).

737. **The first local.** A Moderate or Militant Union with half a year's dues in its Funds opens a local at its yearly
     turn: the ledger's line 470 names the state and the Funds paid. The state is the incorporated one with a harsh
     company town and the most turmoil, else the most populous incorporated state (compare the country's states by population and turmoil: this checks that both script values work as `order_by`). The state's modifiers show "Local: <movement>" at
     radicals −1% and support +2% (strength 10).
738. **One copy, growing.** A year on, the state shows one copy of the modifier, its lines the local's strength ÷ 100
     times −10% and +20% (the self-check `org_local_modifier` says whether the sums moved).
739. **Closed at the fall.** The Union goes Underground or Armed, or you ban it: at once every local closes, each
     writing line 471, those you asked for and one in a state an uprising holds included. The Union's page counts 0
     and its upkeep for locals stops. The modifier is gone from each state within the month, and the state cards'
     lines and the page's rows go the same day where the fall came at the quarter, at a defeat or at your Ban, else
     (an AI government's Ban) within the month. Back to Moderate or unbanned, the Union starts again from no locals.
740. **The rule off and back on.** Switch the Private Actors rule off: every local's modifier goes; on again, they come
     back within the month at the strength they had.
741. **A lost state, an uprising.** A state ceded in a peace loses its local and the modifier at the next month (no
     ledger line: no organization is in scope at the state pulse). The Union's page counts one fewer by our next
     monthly pulse, which checks that a state keeps its variables across a change of owner: if N falls only at the
     next quarter, the engine made the state anew, the local ended unseen, and the quarter's prune cleared the index.
     A state the labor uprising holds keeps its local while the Union stays open, its modifier off while held; if the
     Union goes Armed to join the uprising, every local ends at once, those in held states too. A local in a held
     state that survives the war comes back with its modifier at the first quarter after the state returns.
742. **The verbs at a local's seat.** A Strike or Boycott at a firm seated in a state with the Union's local is larger
     than one at a firm without (reach: the larger of the local's and the Union's, plus 0.25, up to 1.75; the ledger's
     size).
743. **Strikebreaking at a local's seat.** The firm's strikebreaking lowers the local's ceiling (its hover's rivals
     line) until its pressure reaches 30; past that, or with the local already at 30, it lowers the Union's own (the
     open body's rivals line). The firm is named on both. The pressure fades over the next years.
744. **How fast the locals fill.** In an observer run of 30 years from 1880, note the largest Union's locals each
     decade: the first full before the second, then at most two growing at once, up to its cap. Note what the locals'
     upkeep does to its Funds.
745. **Open a Local Here: the price.** On the state card of the most populous state, the Union's line under Ask a
     Firm: the button's hover prices the request at 15 × (1 + militancy ÷ 50 + Grievance ÷ 10), 21 at militancy 20; in
     a state with a twentieth of its people, 28 (a small state above the most populous one checks that `min =` inside
     the value's `every_scope_state` keeps the largest population). A state with a harsh company town costs as the
     most populous. Past the Union's cap each local more costs 7.5 more, rounded, up to 100. Not shown on a state
     abroad.
746. **The hover, enabled and greyed.** Hover Open a Local Here where it is enabled: the four conditions all read met;
     then where it is greyed for Favor alone: only the Favor line is crossed. The pay line's price and Favor are not 0.
     While hovering, `error.log` and `debug.log` gain no "Undefined event target", "Value of wrong type … none" or
     "Failed to fetch variable" line. Each reason finds the organization itself (the earlier build saved it inside a
     hidden trigger, which the hover's pass loses).
747. **The Union's page with locals.** A row a local under "N of M held". At launch, no "Invalid promote" or "failed
     reading property" line names a gui/te_pa_*.gui file.
748. **The click.** Press it in a state whose population you know: the Union's Favor falls by the price hovered, the
     ledger's line 472 carries it, the state card gains the local's line at once, and the page's N rises with a new row,
     its next point and upkeep "not read yet" until its first quarter. A fast double click gives one local and one
     charge.
749. **The kind-9 line's hovers.** Fewer radicals reads its figure once, "reduced by 3%", with no double negative; the
     support figure is plain (#v); the arrow opens the Union's page from the state panel. A local whose movement is
     gone for a while (suspended) reads 0% on both.
750. **After the Union's yearly turn opens a local.** The same day, N equals the rows: the turn marks the country and
     the monthly pulse makes its cards again. The new row's next point and upkeep read "not read yet" until its first
     quarter, as a requested local's do.
751. **The line's cost.** On a country of 150 states or more, with the state panel open on our largest state and the
     button hovered, the frame rate holds (the price walks the country's incorporated states, at most ten times a
     second).
752. **The Map Room.** On Concessions: a state with only our Union's local is marked at home, its hover "One of our
     organizations keeps a local here"; with a local and a firm's seat, the hover names both; with a foreign
     concession and our local, the concession's hover.
753. **A conquest of a state holding our local.** The local ends at the state's next pulse (no ledger line), its
     modifier gone; its state card line, the page's row and N follow at our next monthly pulse, together.
754. **Ban the Union.** Its locals' lines and rows go at the Ban's click; an AI government's Ban, within the month.
755. **The rule off and back on, on the surfaces.** Rule off: the lines and rows go with the cards, the button with the
     state card; on again, they come back at the next quarter with the locals' strength.
756. **How it reads to a player.** Does the trade (calmer streets now, a larger movement there) show on the state's
     modifiers and the Union's page well enough to choose by? Note what was missing.
757. **The state sums the self-check reads.** When `org_local_modifier` speaks, compare its `radicals` and `support`
     sums before with the state's modifier tooltip: note whether `modifier:` on a state includes country-wide
     modifiers. A RETRY line is not a failure on its own (see the Self-checks table).
758. **Rounding.** Find a request priced at a half (the hover's price at a militancy and Grievance that give 28.5):
     note whether the price shows 28 or 29; the price paid matches the hover either way.
759. **A civil war holding locals.** A labor uprising that takes states with our locals while the Union stays out of it:
     after the war, each held state's local is ours again with its modifier at the first quarter back; if the uprising
     won, the new government's Union holds them.
760. **A suspended movement.** The Union's movement dissolves for a while (its support falls away) and comes back: its
     locals wait, with no modifier, and resume with their strength.
761. **Requests at the cap.** Ask for locals past the Union's cap: each costs more, up to 100 Favor, and the Union
     opens none of its own while its count is at or past its cap.
762. **German lengths.** In German, "N of M held" fits its 122 px slot on the Union's page and Open a Local Here its
     228 px button.
763. **The self-check's RETRY.** If `TE_SELF_CHECK RETRY org_local_modifier` appears, note the law or technology that
     changed that month or a change of the state's owner, and whether OK or BROKEN followed at the next local's read.

### The owner's answer of 2026-12-05: locals go over to the cells at the fall (items 764 to 768; 2026-12-05)

Build: `pn-lc-cells` (`te_pa_lc_fall_one` in `te_pa_lc_effects.txt`, `te_pa_lc_fall_cell_chance` and
`te_pa_lc_fall_cell_share` in `te_pa_lc_values.txt`; `private_actors.md` § Organizations, "Locals", "The fall's
cells"). The owner: "fine, but perhaps locals should have a chance of spawning the cells or whatever they are called
here". Each local that ends in a fall rolls once at 50 in 100; one that goes over adds a quarter of its strength to the
Union's secret cells, past their ceiling up to 100 (the owner's choice of 2026-12-05: "they are already organized when
they go underground, but the police then break them up if they can"), and the cells then wear down to the ceiling at
5 a year. The cells are hidden, so read their strength in a save before and after
(`scripts/analysis/pa_save_scan.py <save> --movements-csv OUT`, the column `te_pa_cell`) or with them exposed.

764. **The fall's lines.** A Union holding three or more locals goes Underground by its readings: each local writes one
     line, 473 ("closes its local in <state> as it goes underground") or 474 ("folds its local in <state> into its
     secret cells as it goes underground"), and no local writes 471 ("worn down to nothing") at a fall. Both lines name
     the state.
765. **What the cells gain.** In the same fall, the cells' strength after it is the larger of 5, the cells before and
     half the open body, plus a quarter of the strength of each local that wrote 474, at most 100, past the cells'
     ceiling where it comes to that (the Secret cells hover's ceiling at Underground). A year later, cells that stood
     above the ceiling are 5 lower (or at the ceiling), and no point was bought for them in that year.
766. **The roll is a coin.** Over several falls (or a ban and lift repeated on a test save), about half the locals write
     474: neither every local nor none every time. This checks that `random` reads the named chance
     (`te_pa_lc_fall_cell_chance`, 50) as a percentage, as `te_pa_cn_incident_chance` is read.
767. **A ban.** Ban a Moderate Union holding locals: the same lines and the same gain as a fall by its readings, at the
     click. Ban one whose movement's uprising holds it at Moderate or Militant: every local writes 473, and the cells
     do not change.
768. **No roll outside a fall.** A local worn to nothing still writes 471; a local in a state lost in a peace ends with
     no line; a suspended movement's locals wait. None of these changes the cells.

### The owner's answers of 2026-12-05: the concession cap doubled, at least 2 (items 769 to 773; 2026-12-05)

The cap is now 1000 times a firm's profit's share of the world's GDP, rounded up, at least 2 (`te_pa_cn_max_firm`;
`private_actors.md` § Abroad, "Size and the cap"). The owner: "What I want is that sizable firms feel sizable. If most
of those at 1 are legitimately tiny, then that is fine", and, offered both changes, "I think both is fine, those tiny
ones would probably not have the finds to do much anyway, and if they get funds I am not against them having a second
concession." Diversifying keeps its old line: a firm diversifies when its cap is 3 or more, a profit of more than 0.2%
of the world's GDP, the same firms as before (`te_pa_dv_cap_min`). Items 659 to 664 carry the new figures.

769. **Two for every firm.** In a new game with the rule on, every firm's concessions card reads "Concessions: N of 2"
     once the firm has had its turn, except the East India Company's, which reads "N of 3" or "N of 4". The card's hover
     says one concession for each 0.1% of the world's GDP and "Every firm may hold at least 2", with the firm's own
     share and its figure. Over the first twenty years, note how many small firms seeking Cheaper Inputs or Dominance
     open a second concession (an opening costs a year's accrual, with half as much again in hand). The owner expects
     few.
770. **Petitions for rights.** A firm with one concession on a legal basis, whose best site has no basis, petitions for
     investment rights there again, as every firm could before #2369 (at a cap of 1 it could only petition to restore
     a concession it held). Note whether the petition box fills noticeably more often in the first twenty years than
     in a game on the old rule. A concession on request (a foreign state's card, Ask a Firm) from a firm holding one
     shows no term for its cap in the price's hover, where at a cap of 1 it showed 50% for one at the cap.
771. **Small firms still don't diversify.** A firm at the floor (cap 2), with every holding at its ceiling or none
     held, founds no laboratory, foundation or town outside its goal and opens no concession outside Cheaper Inputs and
     Dominance, whatever its Funds. In a new game the East India Company is the first firm that may diversify; in the
     2020 save, fourteen of Byzantium's fifteen large firms may, as before (all but Basic Paper, at 2). A request for a
     holding outside a small firm's goal still carries the 50% will term.
772. **The yearly look.** A firm whose cap is 3 or more (a profit of more than 0.2% of the world's GDP) looks for a site
     at every yearly turn; a firm at the floor looks every second year. In 1836 only the East India Company looks
     every year. Before the doubling, the yearly look began at a profit of 0.4%.
773. **How it works.** The Abroad paragraph of the Private Actors window's How it works reads "one for each 0.1% of
     the world's GDP that its yearly profit makes up, rounded up. Every firm may hold at least 2", and later "A large
     firm branches out once its holdings at home are all at their ceilings. A firm is large when it may hold 3 or more
     concessions." Each figure shows as a number, not 0 or a raw key (the floor and the line are read through the
     player, as the step is).

### Byzantium feedback F3: Favor rests at 20 and keeps for ten years (items 774 to 779; 2026-12-07)

The owner's play-test of 2026-12-07 found Favor faded too fast to be saved for a request
(`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md` § F3). Now Favor of 20 or less never fades; above
it, 5% of the excess fades a year, and none fades within ten years of the government earning or spending Favor with the
firm or organization (`te_pa_fv_touch`). A loss of Favor ends the wait; Favored's yearly point does not restart it
(`private_actors.md` § Favor).

774. **The rest and the share.** On a save from before the change (no firm has a stamp, so none is in its grace), a
     firm at Favor 60 holds 58 a turn later, one at 30 holds 29.5, and one at 20 or less holds what it had. The row's
     hover and the Favor bar's "faded" line give the same figure.
775. **An earn starts the wait.** Meet a firm's petition, or earn Favor with it by a law it wanted: at its next turns
     nothing fades for ten years, and the row's Favor hover ends "Its Favor won't fade before <year>", ten years after
     the earn. Spend Favor with it (Ease the Cartel, say): the year moves to ten years after the spend.
776. **A loss ends it.** Refuse a petition of a firm in its grace: the hover's "won't fade before" line goes, and at its
     next turn its Favor above 20 fades again.
777. **Favored's point doesn't count.** Favor a firm with no stamp and Favor under 20: each year it gains 1, and the
     hover shows no "won't fade before" line.
778. **Organizations.** The same three readings on a Moderate organization (the Union's Favor hover on the
     organization's row), with its own earns, a request (a spend) and a refusal.
779. **The rule off and back on.** Switch the Private Actors rule off for two years and on again with a firm in its
     grace: its "won't fade before" year moves on by the two years, as its other month stamps do.

### Byzantium feedback F6: a laboratory's research whatever the goal (items 780 to 786; 2026-12-07)

The owner's play-test of 2026-12-07 found a laboratory did nothing for research outside A Technical Lead, and nothing in
game said what a firm's research was (`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md` § F6). Now a
firm with a laboratory funds a quarter of a grant at every turn whose goal is not A Technical Lead, paid by a year of its
laboratory's upkeep with Funds making up the rest; the concept Firm Research says what the research is; the laboratory's
card and the firm's page say what it last funded; the overview totals the year (`private_actors.md` § Technology, "The
laboratory's quarter grant").

780. **The quarter grant.** A firm with a laboratory and another goal (Cheaper Inputs, say) writes ledger line 80 at
     its yearly turn, "funds research on <technology>, +N progress", N about a quarter of what a firm of A Technical
     Lead with the same laboratory gets (two eighths of the base at a new laboratory, four at strength 100). The
     technology is your current research for a Favored firm or under State Intellectual Property, else one its sector
     uses, else (its sector's technologies all researched) your current research again. No theft follows from it. In a
     late save (the Byzantine one of 2020), say how many laboratories fund a line 80 a year against how many exist.
781. **Who pays.** A small firm's research spending (its page, Research in the year's spending) doesn't rise at the
     grant: its laboratory's upkeep covers the price. A large firm's rises by the price less a year of the upkeep.
     A firm whose laboratory went unpaid last quarter, or a retrenching one, funds nothing.
782. **The laboratory's card.** Under Research and Throughput: "Last funded: <technology>, +N progress, in <year>",
     matching the ledger line; before its first grant, "Last funded: none yet". The technology's name is a name, never
     a raw key or blank.
783. **The firm's page.** The Research figure's hover in the year's spending ends with the same line, for a firm
     without a laboratory too (one of A Technical Lead's).
784. **The overview.** "Firm Research: +N progress over the last year" under Investment Reduction, N the sum of the
     ledger's line 80 figures over the last twelve months; its hover gives how many firms funded it. A country whose
     firms funded nothing reads "none over the last year".
785. **The concept.** Firm Research's hover reads 25% and 100% as figures, and links from A Technical Lead's concept,
     the laboratory's hover and the Research figures.
786. **Under A Technical Lead.** A firm with a laboratory that seeks A Technical Lead funds the full grant (or half),
     never the quarter grant besides: one line 80 a turn.

### Byzantium feedback F5: the Concessions map shaded by strength (items 787 to 789; 2026-12-07)

The owner asked for the Map Room's Concessions map to show how strong concessions are
(`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md` § F5). Each of its three concession colors now
fades from a pale end of its hue at strength 5 to the full color at 100, by the strongest concession of that class in
the state (`journal_map_modes.md`, row 92). The home color is unchanged.

787. **Weak and strong.** On Concessions, a state with a new concession of yours (strength about 5) reads a pale blue,
     and one at 100 the full blue of before; a foreign firm's at 5 in your state a pale vermilion. Say whether the pale
     ends still read as blue, vermilion and violet against the map's empty grey and the home sage.
788. **Two in one state.** A state holding two concessions of one class takes the stronger's shade; one with yours and
     another country's reads yours (blue), shaded by yours.
789. **After a quarter.** A concession whose strength rises over a few quarters deepens on the map as the strength in
     its hover rises.

### Byzantium feedback F7.2: a loyal country holds organizations back (items 790 to 793; 2026-12-07)

The owner's Byzantine organization was Armed at 70 while its following was about 95% loyal
(`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md` § F7.2). Every organization's militancy now has a
nineteenth term, −35 × (the country's loyalists' share − its radicals' share), and from Militant up the organization's
page names the two terms that raise it most (`private_actors.md` § Organizations, Militancy).

790. **The Byzantine case.** An organization held back by exclusion and repression in a country mostly loyal reads
     Militant, not Armed, a quarter or two after loading (the term is written at its quarter, and a stage moves after
     two readings). Its militancy hover's "A loyal or radical country" line reads about −35 × (loyalists − radicals):
     compare it with the country's loyalist and radical shares in vanilla's Politics panel.
791. **The sentence.** From Militant up, the page reads "<stage>: X and Y drive it most", X and Y the two largest lines
     of its hover that raise it, never its kind; "despite a loyal country" follows the stage only where the hover's
     loyalty line is below −10. A Moderate organization shows no sentence. Say whether it reads well, and whether its
     kind should be named when it is the largest.
792. **A radical country.** In a country in turmoil, with more radicals than loyalists, the loyalty line is positive and
     the sentence may name "a radical country".
793. **The weight.** Whether 35 points either way feels right, and whether the country's mood stands in well for a
     movement's own following (a minority's movement in a loyal country is held back as much as the majority's).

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
795. **The concept's figures.** The Cultural Friction concept's hover lists the player's figures: Arrivals, Usual
     Arrivals, Unsettled Newcomers, Newcomer Acceptance, the change in standard of living and Friction. They read 0 in
     the first year, then match the player's `TE_FRICTION` line.
796. **A trickle of the like.** A country whose newcomers are mostly of its heritage group and language (British into
     the United States) reads friction under about 0.4; one taking as many newcomers of another heritage, language and
     religion reads much higher.
797. **The era.** After Civil Rights Movement, and again after Social Justice Movements, the same arrivals read lower
     (the heritage part counts three quarters, then half). A Cultural Plurality bloc member reads lower again.
798. **Cultural Friction, the modifier.** An incorporated state of a country with friction of 0.05 or more shows
     Cultural Friction, raising the cultural majority movement's support by 0.30 and the fascists' by 0.15 per point
     of friction. It is replaced, not stacked, at each yearly pulse.
799. **The two moods.** A country with more radicals than loyalists shows Radical Mood in its states, one with more
     loyalists Loyal Mood (each at the gap, at most half), never both. Compare the gap with vanilla's Politics panel.
800. **Hard Times.** A country whose primary cultures' standard of living falls below its level of recent years shows
     Hard Times in its states, a little more support for both movements per point of the fall, at most 5 points.
801. **The movements.** Over a decade of heavy arrivals, the cultural majority and fascist movements' support rises in
     the states that receive them. Say whether the rise is too slow, too fast or about right.
802. **The organizations' term.** A cultural majority or fascist organization's militancy hover shows a Cultural
     Friction line, 7 per point of the country's friction, at most 21; no other kind of organization shows it.
803. **The nativist event.** "The Man on the Platform" (`social_tensions_events.12`) can fire in a country with
     friction of 1 or more and a pop below half acceptance, even with no discriminatory law in force and the Rural
     Folk weak.
804. **A conquest.** A state just conquered or released counts no arrivals for its first year under its new owner:
     annexation is not immigration. A formation that makes the newcomers a primary culture logs a
     `TE_INFO friction_guard` line for each state where it moved more than a quarter of the people, and counts nothing
     there that year.
805. **The rule off.** Switched off in a running game, each country's figures and each state's four modifiers go at
     their next yearly pulse, and the organizations' term reads 0; switched back on, the readings start again and the
     first figures come a year later.

### Byzantium feedback F5, idea 2: one firm's holdings on the map (items 806 to 809; 2026-12-07)

The owner asked for idea 2 of F5's brainstorm (`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md`
§ F5): a firm's page in the Private Actors window has a map button right of its name, which opens the Map Room on Firm
Holdings for that firm (`journal_map_modes.md`, row 93). The map play-test's check 39 has the map itself.

806. **The button.** On one of our firms' pages, the round map button right of the firm's name; a long name elides
     before it. Its hover says it opens the Map Room on the firm's holdings. A click closes the window and opens the Map
     Room on the firm, paused too.
807. **What the map shows.** The firm's headquarters and seat crimson, each concession blue, laboratory teal, company
     town ochre, foundation violet and regional headquarters gold, compared with the page's holding cards: every card
     with a state has its state on the map, at the card's strength. A concession kept quietly against our orders
     (item 142) is not on the map.
808. **Another firm.** A second firm's button replaces the first on the map; the Map Room's own Firm Holdings pick
     shows the last firm chosen, and is greyed until one is.
809. **A firm gone.** A firm that disbands while its map is the pick: within a month the map is pale and its hover
     says no firm is chosen; the pick greys.

### Privileges and liabilities, package 1: the frame, the folded four and National Champion (items 810 to 829; 2026-12-07)

F2 of the Byzantium play-test feedback, built from `docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's
first package (`private_actors.md` § Privileges and Liabilities). A grant is a privilege or a liability on one actor,
stamped with its month; the frame reads the Charter, the Levy, Recognize and the ban, and adds National Champion, which
takes over the Favored posture's legal cartel under Dirigiste Policy and its immunity under National Champion
Exemption. Every figure is a first guess.

810. **The upkeep.** Under Dirigiste Policy, name a firm with a cartel a Champion from its Privileges and Liabilities
     card. From the next month the country holds Privilege Authority, 56.25 authority used (75, a quarter off), one
     copy in All Modifiers. A second champion the same month makes it 112.5, still one copy.
811. **The resentment.** Each champion takes 2 approval from the Petty Bourgeoisie, untimed (the group's approval hover
     names the modifier), up to 8; it goes when the last champion does.
812. **The legal cartel.** Under Dirigiste Policy a champion's cartel reads legal and proven at once; a Favored firm
     that is no champion has an illegal, unproven cartel, and Favoring or Restraining a firm changes neither.
813. **The immunity.** Under National Champion Exemption, Bring Suit is grayed for a champion's cartel and Bring Suits
     passes it by; a Favored firm that is no champion can be sued.
814. **The law gone.** Leave Dirigiste Policy with no National Champion Exemption: at the next month every champion
     ends (ledger line 483), at no cost, and the authority modifier and the resentment go.
815. **Revoking.** Revoke the Champion the month it was named: 3 Grievance, 30 Favor and 3 approval with the
     executive's group, as the button's hover says. A firm holding a charter too pays half as much again (the
     charter's Entrenchment, 2, over 4); the hover's figures match what is taken.
816. **Tenure.** On a save fifteen years after a grant (or with the month stamp set back by console), the card shows the
     years, the firm's Entrenchment for one champion is 2.5, and revoking costs twice the base.
817. **Boldness.** A firm's Boldness hover shows two new rows: Entrenchment (+5 at 1, +15 at 2) and Favor (a tenth of
     its Favor off, at most 10). A charter and a champion together make a firm visibly bolder.
818. **The resting level.** A firm with a charter (Entrenchment 2) settles at Favor 42: below it, its Favor rises 1 a
     year (2 if Favored too), with no "won't fade before" line; above it, the fade takes 5% of the excess over 42. The
     row's Favor hover names the level.
819. **The price term.** Ease the Cartel for a firm with Entrenchment 2 costs a fifth of its base more than for the same
     firm with none; an organization's requests read the same term.
820. **Burden.** Levy on Rents on a firm: its card shows Burden 1 and its Grievance rises 0.2 at its next turn beside the
     levy's own +1. Ban an organization: its militancy hover shows Burden +8 beside the ban's own +20.
821. **The levy at the cap.** A cartel firm at its Funds cap still pays the levy each quarter, the treasury receiving
     what its Funds lost (the ledger and the budget's income agree).
822. **A save from before.** Load a save made before this change in which a Favored firm holds a cartel under Dirigiste
     Policy: within a month it is a champion (ledger line 484) at no cost, its cartel still legal; its charter's and
     levy's years count from the load. Under any other law nothing changes.
823. **The AI.** In an unattended run, AI countries under Dirigiste Policy each name at most two champions, their
     largest Favored firms with a cartel and no charter, and none another within ten years of the first. Count the
     lawful cartels under Dirigiste Policy and the AI's actions against Favored firms before and after this change
     (the spec's observer run): the first should fall to the champions, the second rise from none.
824. **One privilege an actor.** An AI country's champion that petitions for a charter is stood aside from, reason 23
     in the ledger.
825. **A Favored rival.** While a firm is Favored, its country's other firms in its sector lose 2 Connections a quarter
     and keep their Standing; an organization of the other side loses Connections the same way.
826. **The rule off and on.** Switch the Private Actors rule off: at the next month the four country modifiers and the
     groups' resentment go. Back on two years later, the champions are still named, their years moved on by the two
     years off, and the modifiers come back at the month.
827. **A revolution.** A revolution's winner keeps the champions its companies carried over, and the modifiers come
     back at its first month.
828. **The names.** Before Corporate Management the champion reads Protected Enterprise, then National Champion, and
     after Computer Networks Strategic Enterprise, on the card and the ledger (the names of 2026-12-08).
829. **An organization's card.** A Moderate Union's page shows its Privileges and Liabilities card with Recognize and Ban
     It; Revoke's hover gives the scaled cost (2 Grievance and 30 Favor at first), and the ban shows as Proscription.

### Privileges and liabilities, package 2: Council Seat, Patronage Appointments and Guaranteed Procurement (items 830 to 845; 2026-12-07)

`docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's second package (`private_actors.md` § Privileges and
Liabilities): a council seat for a firm, its organizations' twin, patronage appointments, and a firm's guaranteed
procurement contract, which the treasury pays each week and the firm's Funds receive each quarter. Every figure is a
first guess.

830. **A seat's upkeep.** Grant a Council Seat to a firm under Laissez-Faire: from the next month Privilege Authority
     carries 93.75 (75, a quarter more); its card's line shows the same.
831. **A seat's effects.** With a seat, a firm whose goal is A Friendly Law presses its law three quarters as hard (the
     goals hover); its press and foundation ceilings' hovers show the seat's +10; its Connections grow 5 a year faster.
832. **A seat's resentment.** The groups hostile to business lose a point of approval for each seat (Resented
     Privileges), with the champions' points counted in for the Petty Bourgeoisie; it goes with the last seat.
833. **Anarchy.** Under Anarchy every seat and every patronage grant ends at the month (ledger lines 489 and 493), at no
     cost, and the grant buttons are grayed with the law named.
834. **The contract's payments.** Grant a Contract to a firm with 2% of the country's building levels: the budget's
     Privileges line rises by about GDP × 0.002 ÷ 52 a week (a tenth of its share; the 0.25% cap binds from 2.5%); at the next
     quarter the firm's Funds hover shows a State Payments line of what the treasury paid since the grant, and its
     Funds cap rises by as much.
835. **The contract's pressure.** A contracted firm's Survival and A Protected Market read half their pressure in the
     goals hover.
836. **Cancelling.** Cancel the Contract mid-quarter: the firm receives what the treasury paid since the last quarter at
     once, then pays 3 Grievance, 30 Favor and 3 approval with its executive's group (the button's hover); the weekly
     expense stops at the next month.
837. **Command Economy.** Enact Command Economy or Cooperative Ownership with a contract standing: it ends at the month
     (ledger 490), settled first, at no cost; the button is grayed with the law named.
838. **Procurement's law price.** Under the Ministry of War a contract's 25 authority reads 18.75; with Supply Chain
     Management researched too, 16.25. The weekly sum doesn't change.
839. **Patronage's figures.** Grant Patronage to a Militant organization: its militancy hover shows the grant's −15 at
     its next quarter, its ceilings' hovers +10 on the open body and −10 on the cells and armed wing, and its Connections
     grow 5 a year faster.
840. **The movement and the group.** With patronage, its movement shows Posts in the State (radicalism −10%) from the
     grant, kept at each quarter; its interest group shows Patronage (+1 approval, up to 3 for three organizations).
     Revoke it: both go.
841. **Patronage's price.** Under Elected Bureaucrats and Open Government a grant costs 6 legitimacy (Privilege
     Legitimacy); under Appointed Bureaucrats its bureaucracy and its 50 authority read three quarters of their base (37.5 authority).
842. **Patronage's resentment.** The governing groups that oppose the organization's Demand each lose a point of
     approval; a group that backs it or stands neutral does not.
843. **Banning.** Ban an organization holding patronage: the grant ends at once (ledger 493), and its movement's calm and
     its group's Patronage go at the next refresh. Revoke Patronage: its own group, not an executive's, loses approval.
844. **The AI.** In an unattended run, an AI government with no champion to name gives a Favored firm whose group governs
     a seat; at war, a Favored arms or shipbuilding firm a contract; and a Favored, Militant organization whose group
     governs patronage. One grant a quarter, none taking one actor's privileges past 3 in weight (until 2026-12-08:
     none to an actor that already held a privilege), none again to the same one within ten years.
845. **The names.** Before Corporate Management the three read Board of Trade Seat, Purveyance Charter and Sinecures
     and Prefectures; after it Sectoral Advisory Board, Standing State Contract and Civil-Service Quotas; after Computer
     Networks Policy Council Seat, Standing Procurement and Directorate Appointments, on the cards and in the ceilings'
     and militancy's hovers.

### Privileges and liabilities, package 3: Special Oversight and Golden Share (items 846 to 861; 2026-12-07)

`docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's third package (`private_actors.md` § Privileges and
Liabilities): the negotiated mode and its conversion event (te_pa.480), Special Oversight on a firm and on an
organization (covert under the liberal rights laws), and Golden Share. Every figure is a first guess.

846. **Oversight by agreement.** With 8 Favor or more held with a firm, Oversight by Agreement is open; under it the
     card's line reads "by agreement" with 8 Favor a year, its Burden is unchanged and it pays no Grievance. At its next
     turn its Favor falls by 8 with no Favor notice and no reset of the fade's grace.
847. **Imposing oversight.** Impose Oversight on a firm: Grievance +1, Favor's hostile action and approval lost with its
     executive's group (the button's hover lists them); its Burden rises by 1 and Privilege Authority gains 50.
848. **Oversight's effects.** A firm under oversight: its secret holdings' exposure chance rises with months held, up
     to +20 at a year (+30 while an inquiry is open, not 50); its captured regulator's ceiling hover shows −15; its open
     campaign money's cap is half what it was.
849. **The charge falls short.** Let a negotiated firm's Favor fall below 8: a player gets the notice that next year's
     charge is short; at its turn short of it, the next month brings te_pa.480 (one a month at most, the firm named).
     Let It Lapse ends the oversight free (ledger 504); Enforce It keeps it, now imposed, at the imposition's cost (503).
850. **The AI and te_pa.480.** In an unattended run an AI government never agrees a liability; given one by console, it
     lets the agreement lapse.
851. **Oversight's price.** Under the Ministry of Intelligence and Security a firm's bureaucracy reads three quarters
     of its base; with Central Archives researched too, about two thirds (0.65).
852. **An organization's oversight.** Impose Oversight on a Militant organization: Grievance +1, its own group's approval
     falls (no executive's), the hover names no firm; its militancy hover gains Burden's 3; its cells' ceiling hover
     shows −10; its exposure chance hover rises as a firm's does.
853. **Covert.** Under Guaranteed Liberties, its line shows on our own page with the covert note and not on another
     player's view of the organization. Over years with its exposure chance high, it comes out: Grievance +2, ledger
     515, and the Covert Measures Exposed scandal (−5 legitimacy; named Covert Surveillance Exposed before package 4) for five years; a second exposure extends it, not stacks.
854. **A ban.** Ban an organization under oversight: the oversight ends at once (ledger 517); its three oversight
     buttons are grayed while the ban stands, the two that impose it naming the ban.
855. **Golden Share.** Impose a Golden Share on a firm with Funds: at the next quarter, after the Levy, its Funds fall by
     a fifth of its earnings outside its cartel's rents, and the card's line shows the take; its Boldness hover shows
     −5.
856. **Golden Share's laws.** Under Laissez-Faire its bureaucracy reads 1.5 times its base; under Interventionism 0.75. Enact Command
     Economy: it ends at the month (ledger 516), and the buttons are grayed with the law named.
857. **Lifting.** Lift the Oversight and Give Up the Share cost nothing, in either mode (ledger 502, 507, 512); a
     negotiated one's yearly charge stops.
858. **The AI's oversight.** In an unattended run an AI government that has nothing else to grant puts its most powerful
     Restrained firm at the Market Power line under imposed oversight (ledger 501), none again to the same firm within
     ten years.
859. **The names.** Before Corporate Management the three read Resident Auditor, Police Surveillance and State
     Shareholding; after it Court-Appointed Monitor, Watch-List Designation and Golden Share; after Computer Networks
     Compliance Telemetry, Algorithmic Risk Flagging and Sovereign Equity Stake.
860. **Off and on.** Switch the rule off with oversight, a golden share and a scandal standing, and on again a year
     later: the years held read as before the switch, and the scandal's months left are what they were.
861. **Teardown.** Switch the rule off with a scandal standing: the modifier goes, and any pending ask is dropped.

### Privileges and liabilities, package 4: Compulsory IP Licensing and the media pair (items 862 to 875; 2026-12-08)

`docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's fourth package (`private_actors.md` § Privileges and
Liabilities): Compulsory IP Licensing on a firm with a laboratory, State Media Access and Targeted Throttling on an
organization (Throttling covert under the speech and assembly laws). Every figure is a first guess.

862. **Licensing by agreement.** Under Traditional or Strict IP Protection, with 8 Favor or more held with a firm that
     owns a laboratory, Licensing by Agreement is open; the card's line reads "by agreement" with 8 Favor a year, and
     the Industrialists' approval is unchanged. A firm without a laboratory, or under Minimal IP Protection, has the
     three buttons grayed with the reason named.
863. **Compelled licensing.** Compel Licensing on a firm: Grievance +1, Favor's hostile action and its executive's group's
     approval lost; the button's hover shows 75 authority (56 at war, 94 under Strict IP Protection with Laissez-Faire,
     56 under Antitrust Enforcement); the Industrialists' approval falls by 1 while it holds and not while it holds by
     agreement.
864. **Its research.** A licensed firm's laboratory works on the technology we are researching, whatever its posture,
     and its quarter's grant reads a quarter more than before; its laboratory's edge over rivals is half what it was.
865. **Its ceilings.** The laboratory's and the cartel's ceiling hovers each show the licensing's −10 on a line of their
     own; a Technical Lead goal weighs three-quarters of what it did.
866. **What ends it.** Enact Minimal IP Protection, or let the firm lose its last laboratory: the licensing ends at the month
     (ledger 525). A negotiated one short of its charge brings te_pa.480 naming Compulsory IP Licensing; Let It Lapse
     (524) and Enforce It (523) as for oversight.
867. **Media Access.** With Mass Communication researched, Grant Media Access to an organization: its movement shows the
     State Media Access modifier at once (+10% attraction before Mass Media, +15% after it, +20% after Social Media), its
     Standing's hover gains +10, and the authority hover 50.
868. **Media Access's laws.** Under Protected Speech the grant's authority reads 62.5 and it charges 2 legitimacy; under
     the Ministry of Propaganda, 37.5 and none.
869. **Revoking.** Revoke Media Access: the modifier goes at once; Grievance, Favor and approval as the button's hover
     says (ledger 527).
870. **Throttling.** Throttle an organization's outlets (Grievance +1, its own group's approval down): its movement shows
     Outlets Throttled at once, its open body's ceiling hover shows −10, and its militancy hover gains Burden's 3. The
     media buttons are grayed while it holds, and Throttling's while media access holds.
871. **Covert throttling.** Under Protected Speech or Net Neutrality, the throttling's line shows on our own page only;
     over years it may come out: Grievance +2, ledger 531, and the Covert Measures Exposed scandal (−5 legitimacy).
872. **A ban.** Ban an organization with media access or throttled: either ends at once (ledger 528 or 532) and both
     modifiers leave its movement.
873. **Off and on.** Switch the rule off with media access standing: the modifier leaves the movement; on again, the
     next quarter puts it back at the rung the country's technology gives.
874. **U1: Throttling slows a movement.** A throttled movement's support, over the years after the throttling, against
     its trend before it: it should grow more slowly, as a Rally's speeds it. If it does not, Throttling works through
     the organization alone (its ceiling and its dues).
875. **The names.** Before Corporate Management: Patent Override, Official Gazette Access and Stamp-Duty Harassment;
     after it Compulsory License, Public Broadcast Access and Broadcast Exclusion; after Computer Networks Open Licensing
     Mandate, Platform Priority and Shadow-Banning.

### Privileges and liabilities, package 5: the overmighty line (items 876 to 885; 2026-12-08)

`docs/superpowers/specs/2026-12-07-pa-privileges-design.md` § 14's fifth package (`private_actors.md` § Privileges and
Liabilities, "The overmighty line"): what an actor does at the line (`te_pa_pv_line`, the one place the figure lives,
4 since the owner's change of 2026-12-08), an organization's clout below it, and counter-polarization. Every figure is
a first guess, to be tuned only after item 885.

An organization's three privileges weigh 1 each and reach 3.75 at the most, so no organization is Entitled at a line of
4, and items 880 to 885 have nothing to show. To run them, set `te_pa_pv_line` to 3 for the
session (the GUI cards and every text follow it) or wait for the owner's call on the organizations' line.

876. **The line.** Name a firm a National Champion and give it a Procurement Contract: its card reads Entrenchment 4,
     the line, and, below it, Entitled in red, whose hover lists a firm's effects and prints the line. Revoke the
     contract: the line goes. A National Champion with only a council seat reads 3 and no Entitled line. An organization
     with Legal Recognition, Patronage Appointments and State Media Access reads 3 and no Entitled line either: its three
     privileges weigh 1 each, 3.75 at the most after 15 years, so no organization reaches the line.
877. **A firm's petitions.** An Entitled firm petitions for a law that a movement would rise against, which below the
     line it waits on. A Friendly Law's pressure on its goal hover reads half again what it read below the line.
878. **Refusing it.** Refuse an Entitled firm's petition: the hover has a second Grievance line, and its Grievance
     rises by half its Entrenchment, rounded (2 at the line, Entrenchment 4), on top of the 1. Revoking one of its privileges
     adds the same on top of the revocation's cost; revoking an organization's adds nothing.
879. **An organization's clout.** Grant an organization Legal Recognition: its open body's ceiling hover shows the
     privileges term 3 higher, each local's ceiling follows it, and its Connections grow 2 a year faster. With
     patronage as well, 6 and 4, beside patronage's own 10 and 5.
880. **The Demand's far end.** Make a minority's organization Entitled while its Demand is in citizenship or minority
     rights: at its next turn it asks for the widest law of that ladder its ideology does not oppose and the country
     can enact, not the next step; a paramilitary that ranks peoples asks for the narrowest. Its page and any petition
     show the new Demand. Bring it below the line: its next turn's Demand is the next step again.
881. **The talks.** In talks with an Entitled organization, the counter that drops its Demand says it will refuse.
     Take it: the organization does not accept that round, as for any counter it would not take.
882. **Counter-polarization.** With an Entitled organization whose Demand another movement of the country opposes,
     at the next quarter that movement shows An Entitled Rival among its modifiers: radicalism +0.05 times the
     organization's Entrenchment less 2, in quarter steps. Two Entitled organizations it opposes add their parts, up
     to 3 times. A movement indifferent to the law, or for it, shows nothing.
883. **The ledger and the notice.** The quarter a movement first shows it, the ledger has a line: on the rival's own
     line naming the Entitled organization's movement when the rival has an organization, else on the Entitled
     organization's line naming the rival. The first time in the game, a feed notice names both. Bring the
     organization below the line and back over: another ledger line, no second notice.
884. **Off and on.** Switch the rule off: An Entitled Rival leaves every movement; on again, the next quarter puts it
     back.
885. **Beside Cultural Friction.** An AI government lets an actor's privileges weigh at most 3, so in an observer run
     no actor crosses the line: confirm that no movement shows An Entitled Rival by 1900. Then, playing a country with high
     friction (the United States in the 1880s, say), make a cultural majority or fascist organization Entitled and
     watch the movements that oppose its Demand for a decade: their radicalism under An Entitled Rival while Cultural
     Friction strengthens the organization's own movement. Say whether the two together drive the country toward
     revolt too fast; the figures are tuned from this.

### The owner's notes of 2026-12-08: research against a year, and each grant a concept (items 886 to 893; 2026-12-08)

The owner, 2026-12-08: "Firm research - display relative to a year at current innovation, display with K/M when large
enough", and "In 'Firm gains a procurement contract' - procurement contract should be a concept. Same for others.
Nothing shows what many privileges do before you enact them now." (`private_actors.md` § Technology and § Privileges
and Liabilities, "Each grant a concept".)

886. **Research as a share.** A firm with a laboratory: its page's research line reads "Last funded: …, +N progress
     (X% of a year's innovation), in …", where X% is the progress over a year of the country's weekly innovation
     today. The overview's line reads "Firm Research: X% of a year's innovation (+N progress) over the last year".
     Check one figure by hand against the country's innovation hover.
887. **K and M.** With progress of 1,000 or more, the figure reads "1.2K" or the like, with no stray digits; under
     1,000, a whole number. The ledger's research lines read the same way.
888. **No innovation.** A country with no innovation shows a large share, not an error or a blank.
889. **The grant buttons.** Hover each grant, impose, revoke and lift button (Name a Champion, Grant a Seat, Grant a
     Contract, Patronage, State Media, the three agreed and imposed liabilities, Throttle, Charter, Levy, Recognize,
     Ban). The first line opens on the grant's name as a link and says what it is in plain words ("We give the firm a
     Procurement Contract, so the state becomes a standing buyer of its goods"), then its effects with figures, the
     terms the system defines (Connections, Funds, Favor, Standing, Ceiling, Boldness, the goals) linked. Below it,
     "The firm gains a …" links the same name. Say if a button shows no first line at all, and which.
890. **The concepts.** In each of those tooltips the grant's name (Procurement Contract, Council Seat, Special
     Oversight, …) is a link, and its hover gives what the grant does, its upkeep and its weight, with today's
     figures. No raw key, no "[GetPlayer…]".
891. **The ledger.** A firm's history after a grant reads "is given a Procurement Contract by the government" with the
     name linked.
892. **Privilege and Liability.** Their concepts link a few grants by name, and Liability's gives the 8 Favor a year
     of an agreed one.
893. **The contract's goals.** A firm with a contract: its Survival and A Protected Market pressures halve; its Cheaper
     Inputs pressure does not. The tooltips now name the first two (they named Cheaper Inputs before).

### Issue #2453: concepts for an organization's terms and a firm's holdings (items 894 to 899; 2026-12-08)

The owner's play-test note of 2026-12-08: a mod term that's only named, never explained, is as helpful as "we give the
firm a sproink". Eight terms the grant lines and concepts named now have concepts of their own: Militancy, Open Body,
Secret Network, Armed Wing, Captured Regulator, Press, Foundation and Laboratory (`private_actors.md` § Privileges and
Liabilities, "The terms they name").

894. **The concepts.** Hover each: what it is, what it does at full strength or how it scales, and its ceiling, with
     today's figures. No raw key, no "[GetPlayer…]", and the four holdings' names read as the cards print them.
895. **The grant lines.** In the Special Oversight, Patronage Appointments, Targeted Throttling, Council Seat and
     Compulsory IP Licensing buttons, their lines on the grants card and their concepts, and in the Recognize, Ban and
     Lift buttons, each of the eight a text names is a link where it is first named ("its cells' ceiling", "its press
     and foundation"), and its hover opens.
896. **The organization's page.** "Militancy: N" on the page and "Militancy N" on its row: the word is a link to
     Militancy, and hovering the rest of the cell still shows the breakdown of its terms. Say which hover shows when
     you hover the word itself.
897. **The holdings' hovers.** On an organization's page, hover each holding line: the hover names the holding as a
     link (open body, network, armed wing) and the secret network's and armed wing's link Militancy.
898. **The firm's cards.** On a firm's page, the Captured Regulator, Press, Laboratory and Foundation cards' names are
     links to their concepts. Hover the name: say whether the concept's hover or the card's own (strength and what it
     does) shows, as the Strength label beside it does today.
899. **An organization reaches no firm's goals.** From an organization's page, through Liability and Compulsory IP
     Licensing to Laboratory: Laboratory's hover links nothing further, so the firm goals' concepts don't open there.

Grants that pay Favor, the drift and the contract's size (issue #2455, the owner's play-test note of 2026-12-08):

900. **A new firm's contract.** Within a month of a firm appearing, before its first yearly turn, Grant it a Contract:
     its card's line reads a weekly sum above £0, near GDP × a tenth of its share of the country's building levels ÷ 52
     (item 834's figure), not £0 a week, and the budget's Privileges line rises by the same. Say whether the card read
     0 before the click: the fix reads the firm's levels as the contract is awarded, and the card before it is the
     grant's own hover, which names no sum.
901. **A grant pays Favor.** Grant a Council Seat to a firm holding Favor 0: its Favor reads 10 at once and the Earned
     line counts 10; a Contract or a Champion pays 20. Grant Patronage or Media Access to an organization: 10. Each
     button's hover says what it pays. The fade's grace restarts, as for any earn.
902. **Once in ten years.** Revoke the seat and grant it again within ten years: the second grant pays nothing, and the
     revocation cost more Favor than the grant paid; a different grant to the same actor pays at once; after ten years
     a grant pays again.
903. **No pay where none is due.** Load a save from before this change: a Favored firm the migration names a champion
     (ledger 484) gains no Favor. A Monopoly Charter pays 15 and Recognize 15, as before; liabilities pay none.
904. **The drift.** A firm holding one weight-1 privilege, with Favor 0 and its resting level 35, gains about 1.75 Favor at
     its turn (5% of the gap) and 5% of what is left the year after; a Favored firm gains its point as well. A firm
     holding two (level 42) gains 2.1 from 0, so more Entrenchment is a faster climb. A firm holding no privilege gains
     nothing from it. The turn's Earned hover counts it, and the grace is not restarted.
905. **Rests At.** The Favor section of a firm's page and of an organization's page prints Rests At with the level: 20
     holding no privilege, 35 with one weight-1 grant, rising at once with a grant. Its hover names the base level,
     Entrenchment, the fade and the drift.
906. **The authority upkeep.** Grant a Contract: Privilege Authority gains 25 (25 under no law's price, 18.75 under the
     Ministry of War), the Contract's does line says 25; a Seat or Champion 75, Patronage and Media Access 50.

### The owner's notes of 2026-12-08: the window at 1840, three columns, and dragging (items 907 to 912; 2026-12-08)

The owner, 2026-12-08: "I think we can fairly size for at least 1920x1080, so I'd suggest making the window have three
columns instead of 2, so 1900 ... if it is draggable, you can drag it out of the way of something else you are looking
at." (`private_actors.md` § The Window, "Widths" and "Draggable"; `te_ui_popup`'s body is now a `window`, the shell's own
checks are in `charts-help-national-info-playtest.md`, "Draggable popups".) Nothing here has been seen in game.

907. **Size.** Open the window on a 1920 × 1080 screen at UI scale 1.0 (or note your scale and resolution). It is about
     1840 wide, 90% of the screen high, inside the screen with a margin on each side, the list at the left and the page
     filling the rest. Say if it is cut off at either edge, or leaves a gap at the foot of the page's scroll box.
908. **Three columns.** A firm's page draws three columns of equal width with a gap between (the second pass of
     2026-12-08, items 957 to 965, and the order of 2026-12-09, items 985 to 990): the head, currencies and holdings;
     the petition, Requests, The State's Actions, the interest-group ties, goals, Boldness and Market Power;
     Privileges and Liabilities, property and recent lines.
     Nothing overlaps or is cut at the right of the third, and no horizontal scrollbar. Say which column runs longest
     on a firm with three holdings and on one with all seven, closed and open, and whether any section looks in the
     wrong column; moving a section is one line in `te_pa_actor_page`.
909. **A movement's page.** Open a movement actor (a Union or other organization): three columns as well, who it is,
     its currencies, holdings and Locals; its petition, requests, actions, Political Ties, Aims and Militancy (the
     order of 2026-12-09); its Privileges and Liabilities and recent lines.
910. **Drag.** Press on the window's header and drag. It moves with the mouse and the dim behind it stays put. Try a
     bare part of the body too, and a button, a scroll bar and the list (they should keep their own click). Drag it so
     it is partly off the screen, then let go: it stays there. Say if nothing moves, if the dim moves with it, or if the
     body jumps on the first drag.
911. **Close and reopen.** Escape closes it after a move; the click outside closes it; opening it again, by the arrow on
     a roster row, shows it where it was left or centered (say which). If it reopens off the screen with no way to grab
     it, say so (the fix is `allow_outside` off in the shell's `popup_movable`).
912. **The rest of the shell.** Open a Help page (the "?" on a tab) and a chart viewer: they drag too and still close
     with Escape and the click outside. The Fleets window and a picker over it (Destination): the picker draws over the
     window, and closing the picker leaves the Fleets window open, still where it was.

### The grant picker: tiles on the card and a popup on each (items 913 to 932; 2026-12-08)

`docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md`. The Privileges and Liabilities card's lines and buttons
gave way to a grid of tiles; a tile opens a popup with what the grant does under our laws, and its buttons. The icons
were checked as vanilla placeholders and painted afterwards (`docs/systems/private_actors_gui_icons.md` § The grant
picker; item 932).

913. **The grid.** Open a firm's page: under Entrenchment and Burden, a row of four privilege tiles (Monopoly Charter,
     National Champion, Council Seat, Procurement Contract) and a row of four liability tiles (Special Oversight, Golden
     Share, Compulsory IP Licensing, Cartel Rent Levy), each name whole on at most two lines. An organization's page (from
     its stage): three and three (Legal Recognition, Patronage Appointments, State Media Access; Special Oversight,
     Targeted Throttling, Proscription).
914. **Held and not.** A tile the actor holds is lit with a gold frame and says its years (Years: 3) or, for an oversight,
     share or licensing, Negotiated or Imposed. One it doesn't hold is dimmed and says Available when its button would
     work now, Unavailable when not. Grant one and the tile lights at the next refresh.
915. **The hovers.** A held tile's hover is the grant's line as the card printed it (its upkeep and what revoking it costs
     now); an unheld tile's is its name for this era, what it does and "Click to see…".
916. **Another country's firm.** Open a foreign firm's page (the arrow beside its name elsewhere): the tiles show what it
     holds, can't be clicked, and an unheld one says Not in force. A covert oversight or throttling on a foreign
     organization doesn't show as held.
917. **The popup opens over the window.** Click a tile: the popup draws over the window, the window stays up behind it,
     and its head shows the icon, the grant's name for this era, Privilege or Liability for the actor (by name) with its
     weight, and whether it is in force and for how long.
918. **A privilege not held.** Council Seat on a firm without one: On Granting gives the Favor it earns (or "None, since
     it was granted within ten years"), and Resented by; Each Year gives the authority upkeep, its hover the base, the
     multiplier and the laws that change it, the seat's three effects and the Favor the firm settles at today → with
     it; As It Ages gives Entrenchment today → with it, Boldness from Entrenchment today → with it, and what revoking it
     would cost at once, its hover the cost after fifteen years. Grant a Council Seat sits at the foot.
919. **The figures add up.** With the seat granted, the card's Entrenchment reads what the popup's "with it" read, and the
     firm's Rests At (Favor section) matches the popup's settles-at figure, to the rounding.
920. **A privilege held.** Click the held seat's tile: On Revoking gives the cost now (the same as the tile's hover),
     Each Year its upkeep as the row holds it, As It Ages its years, its part of Entrenchment now → at fifteen years and
     the cost of revoking it then. Revoke the Seat sits at the foot.
921. **Your laws.** National Champion's two law rows read "In force" for Dirigiste Policy or the National Champion
     Exemption you have, "Not in force here" for the other; enact or repeal one and reopen the popup. An organization's
     Special Oversight and Targeted Throttling say Covert or Open under the privacy and speech laws in force.
922. **The two modes.** Special Oversight on a firm: the bureaucracy upkeep above, then two columns, Negotiated (nothing
     at once, Favor a year, Burden unchanged, Oversight by Agreement) and Imposed (Grievance and Favor at once, the
     authority upkeep, Burden today → with it, its Grievance a year today → with it, Impose Oversight). The column heads
     are concept links; their hovers say when each applies.
923. **The one-mode liabilities.** The Levy, Throttling and the Ban show one Imposed column. The Ban's says its open
     body closes, and Militancy from Burden today → with it.
924. **A button acts and closes.** Click a button in the popup: it acts as the card's button did (the same hover first,
     with every cost), and the popup closes, leaving the window on the same page. A grayed button's hover gives its
     reasons.
925. **Closing.** Escape, a click outside the popup, its close button and Cancel each close the popup alone: the window
     stays open. Close the window, open another firm's page, switch firms in the window's list: no popup is left open.
926. **The look.** Rows don't overlap; long figures wrap inside the popup; nothing ends in "..."; the popup fits a
     1920 × 1080 screen at UI scale 1.0 and scrolls when a section is long.
927. **Why a tile is shut.** Hover an Unavailable tile: under its name and what it does, "It can't be put in place now,
     for these reasons:" and the reasons the button would give (a two-mode liability's under Negotiated and Imposed
     each). An Available tile's hover ends "Click to see…" with no reasons. With `debug.log` open, hover tiles on our
     own firm's page and on an organization's: no `does not contain a 'Country' data context` line.
928. **Who resents it.** Compulsory IP Licensing, not held: the Imposed column has Resented by, the Industrialists, and
     the Negotiated column doesn't. Held negotiated, the held popup has no Resented by; held imposed, it does. Monopoly
     Charter, not held: On Granting names the Petite Bourgeoisie's -2 approval, fading over five years.
929. **Upkeep at nothing.** A negotiated Special Oversight held: the held popup's Each Year shows no authority row (its
     authority upkeep is charged only imposed), not "Upkeep 0 authority".
930. **The Ban lifted.** A held Proscription's popup: On Lifting says it costs nothing, the Favor the first lifting in ten
     years earns, and that the ban's legitimacy cost ends.
931. **An organization's name.** Open an organization's page and leave it open a minute: its Name line reads the
     country's adjective and the name (a National organization's, no adjective), and `error.log` gains no
     `te_pa_org_page_name` line. Hover the organization's name in the roster row: the hover names it with the article
     alone ("The Labor Assembly", one space), and `error.log` gains no `does not contain a 'Country'` line.
932. **The icons.** A firm's page and an organization's: each tile draws its own painted icon (a gold key, a trophy,
     a red chair, a crate with coins; a magnifying glass, a cut coin, a broken padlock, a money box; a green shield, a
     chain of office, a microphone; an eye at a keyhole, a bound megaphone, chained doors), each telling its grant at
     44 px on the card's ground: whole on a held tile, and still made out on one not held, which the tile fades to 45%
     (in the session of 2026-12-08 the dark ones, the money box, the padlock and the chair, read weakest faded). Open a
     popup: its head draws the same icon at 64 px, unfaded.

### A small firm's contract and relief line, and the K/M figure (items 933 to 935; 2026-12-08)

The engine stores units of 1e-5, so a small firm's share of the country's levels times a tenth (the contract) or a fifth
(the relief line) was stored as 0 and its Procurement Contract read 0 a week. The year is now GDP over the country's
levels times the firm's levels times the factor, held to the cap in pounds, and the contract's weekly sum prints as K/M
(`te_pa_pvgen_proc_upk_exp_held_fig`, a switch that prints under 1,000 whole). Unit-tested in 1e-5 units
(`test_a_small_firms_contract_survives_the_engines_units`); the game shows the rest.

933. **A small firm's contract.** Late game, with GDP in the trillions, give a Procurement Contract to the smallest firm
     in the country (one with a few building levels): its tile's tooltip reads a nonzero sum a week (it read 0), and a
     large firm's, one with 2.5% or more of the country's levels, still reads a quarter of a percent of GDP a year over
     52. The Budget's expense line for the contract moves by the same sum, and the firm's Funds are credited it at the
     quarter.
934. **K/M, and the switch.** The same tooltip and the popup's upkeep row print the sum as 42M or 116M, not
     116226285: the £ icon, then the figure. In 1836 or on a tiny economy, where the sum is under 1,000 a week, it
     prints whole (`850`), not `0.85K`. Check the branch keys render inside the tile's tooltip (the guide's warning
     about a tooltip's datacontext): a raw `te_pa_pvgen_proc_upk_exp_held_fig` in the text means they do not, and the
     figure falls back to `|D0`.
935. **A small firm's relief line.** Petition for relief as the smallest failing firm: the line's quoted cost in the
     event and the Budget's relief line read a nonzero sum (they read 0), and a large firm's stay at half a percent of
     GDP a year at most.
936. **A small firm's Funds grow.** The Funds rate was the firm's share of the country's levels times the pool's yearly
     income; a share under 0.00001 was stored as 0, so the smallest firms accrued nothing. It is now the pool's income
     over the country's levels times the firm's levels (`te_pa_funds_year_firm`). Late game, a firm of a few levels:
     its Funds rise at the quarter (they sat at 0), its Funds bar's capacity is nonzero, and a large firm's rate is as
     before.
937. **Pounds read K/M across the pages.** The owner's rule of 2026-12-08, one pass: a firm's and an organization's
     Funds, dues, the Golden Share's take, the levy, the relief line's weekly sum and what it has paid, a concession's
     pay and upkeep, the ledger's relief sums, and the relief event's yearly cost and prepayment all print as `42M`,
     not `42000000`, and under 1,000 whole (`850`, not `0.85K`). A raw `te_pa_fig_` key in any of them means the
     switch's branches lost their data context there (the two script-printed event tooltips take plain `|K` for that
     reason).

### The grants' fixes: the popup's layout, era names, approval, bureaucracy's scale (items 938 to 944; 2026-12-08)

938. **The popup's layout.** Open a liability's popup, not held: the upkeep, yearly and ages rows sit in one
     full-width box headed Either Way; Negotiated and Imposed below it; and the two buttons in a row under both
     columns, their left edges 340 apart and level with each other however tall either column is. A privilege's popup
     and a held grant's keep their three parts, with the new button under them.
939. **Era-named buttons.** Each button reads a verb and the grant's era name (Grant Board of Trade Seat, Negotiate
     Resident Auditor, Impose Golden Share, Cancel Standing State Contract, Give Up Sovereign Equity Stake). The longest,
     at each era (Algorithmic Risk Flagging, Sinecures and Prefectures, Open Licensing Mandate), fits or shrinks and
     elides on the right, never past the button's edge.
940. **The approval row.** In an Imposed column: "Approval −N from the <group> for five years", the group a firm's
     executive's or an organization's own, N 1 to 4. Impose it: the group's approval breakdown shows the same N under
     the actions' modifier. A firm at Standing 30 or above reads "None, at its Standing", and imposing costs no approval.
     No cost line reads "some approval" (the Levy's included); Proscription's column has no Approval row.
941. **Bureaucracy scales.** Golden Share on a firm with about 2% of the buildings in a country of 10 million people
     in incorporated states: Privilege Bureaucracy rises by about 50 (a level's 100 × 50%); in one of 50 million, about
     250; in one of 500,000, 5 (the floor of 10 × 50%). A firm with 8% of the buildings takes double, one with 0.5% half.
     The upkeep row's hover gives the share, the level and the size. An organization's oversight follows its
     movement's support against 10%.
942. **The level for the player.** As the player, the level follows a month after incorporating a large state (a
     cached figure, `te_pa_pv_bur_unit`, filled monthly and at a grant), and doesn't lag a year behind as the AI's own
     vanilla cache would.
943. **The concepts.** The Golden Share's, Special Oversight's and Patronage's concepts and the oversight, share and
     patronage buttons' lines read the bureaucracy "for a firm (an organization, an actor) of middling size": the
     country's level times the share, never 0 and never half of it.
944. **The contract at weight 1.** Granting a contract pays 10 Favor (not 20); a firm with a charter and a contract is
     not Entitled at once (3), and reaches 3.75 at fifteen years; revoking costs 2 Grievance, 20 Favor and 2 approval at
     tenure 0.

### The AI's weight rule (items 945 to 947; 2026-12-08)

945. **More than one privilege, never Entitled.** An observer run to 1900: some AI-run firms hold two privileges (a
     seat and a contract, say), none of them a charter with a champion, and no actor's card ever reads Entitled. A
     firm's privileges never weigh more than 3 on its grants card.
946. **The charter petition.** An AI government answers a charter petition from a firm with a seat (weight 1) as its
     weights say; from a National Champion it stands aside with "its privileges already weigh as much as the
     government lets one firm hold" on the ledger line (reason 23).
947. **Recognition.** An AI government recognizes an organization only with room for it, which every organization has
     until organizations' weight-2 privileges exist.

### The four firm privileges (items 948 to 956; 2026-12-08)

948. **The grid.** A firm's card shows its privileges in two rows of four under one heading, then its liabilities;
     every tile's name sits inside its box ("Regulatory Autonomy", "Overseas Charter", "Limited Liability" on two
     lines at most, no word cut at the box's edge). An organization's card is unchanged. The four new tiles draw
     borrowed icons (a regulator, a concession, funds, Boldness) until their paint run.
949. **The charter at the start.** A new 1836 game: the East India, Hudson's Bay and Russian-American companies' cards
     hold an Overseas Charter from the first month, with a ledger line once the country's ledger exists, and the country
     paid no Favor for it. An older save: the same firms hold it after the first month, once (`te_pa_pv_v2`).
950. **The give-back.** Grant Regulatory Autonomy to a firm in a country with no other grant: the Budget's
     bureaucracy shows a line from the privileges' give-back, about 50% of an institution level times the firm's size,
     with a positive flag icon; the popup's held upkeep row reads a negative bureaucracy figure and its hover says it
     is given back. Add Golden Share on another firm (50%): the give-back nets to about nothing and neither modifier
     line shows a stray 0. Revoke it: the give-back line goes the same month.
951. **Self-governance's limits.** With Regulatory Autonomy held, Audit the Regulator is greyed out with its reason,
     Special Oversight's buttons say they can't stand beside it, and the captured regulator's ceiling hover shows +20
     on its own line. Switch to an antitrust law without a regulator: the grant ends at the month (ledger 552).
952. **The charter abroad.** A firm with a concession and the charter: the concession's ceiling hover shows +20 on a
     charter line, Trouble at half what it was, one concession more allowed, and the Boldness hover a Charters row of
     +10. Lose the last concession (and no country of its own): the charter ends at the month (555).
953. **The exemption's money.** Grant a Tax Exemption: the Budget's privileges line rises by about half the firm's
     weekly Funds growth; at the quarter the firm's State Payments line takes what the treasury paid since the grant,
     and its Funds cap room grows by as much. Revoke mid-quarter: the payments so far are credited at once.
954. **Cheaper Inputs without tariffs.** A firm whose Cheaper Inputs comes from an import tariff on an input: with the
     exemption, that pressure is gone from its goals hover.
955. **Limited Liability.** Boldness +20 on the Charters row (with an Overseas Charter, +30); a firm looking for
     concessions looks again after half its usual wait; a failing firm under it cuts one thing every two quarters.
956. **The laws.** Under Command Economy or Cooperative Ownership the exemption's and limited liability's buttons say
     why they are closed, and enacting either law ends both at the month (559, 562); the exemption settles first.

### The owner's notes of 2026-12-08: closed sections, and a movement's page to match a firm's (items 957 to 965; 2026-12-08)

The owner, 2026-12-08: each currency and each holding closes to one line, holdings move to the left column, every
holding has a concept, a firm's and a movement's pages share their columns, a movement gains Aims, Militancy and
Political Ties, the grant tiles' words take color, and the header's icon shows it is a button (`private_actors.md`
§ The Window). Nothing here has been seen in game.

957. **Currencies closed.** A firm's page opens with Funds, Connections, Standing and Favor each on one line: a
     drop-down arrow at the left, the name and figure, the bar. No breakdown shows. Click an arrow: it turns and what
     moved that currency opens beneath; click again and it closes. The bar stops short of the right edge and the
     arrow does not overlap the name. An opened currency stays open on the next firm's page; a movement's page has its
     own four, closed until opened there.
958. **Holding cards closed.** A firm with several holdings: each card is one line, the arrow, the icon, the name, the
     strength, and a red word at the right while one applies (Contested, Troubled, Above Ceiling, Unpaid). Every card it
     holds shows, with no Show All. Click the arrow: the bar, its effects, its price and upkeep, its lines and its
     buttons open below; each card opens alone, and stays open as the order moves it.
959. **The head line's widest.** A firm with Captured Regulator at strength 100 and Above Ceiling, and one with a dozen
     company towns or concessions ("Company Town ×12", "Strongest 100"): nothing overlaps or elides on the line, and the
     strength figures of the cards start at one column.
960. **Concepts.** Hover the names on the Cartel, Company Town and Concessions cards and an organization's Locals: each
     is a concept link, drawn as Laboratory's and Press's are; its description gives figures (no blank, raw bracket or
     stray 0 where a number belongs).
961. **Requests and The State's Actions** sit in a firm's middle column, under the petition, each under its own heading,
     the requests first, as on a movement's page. Their buttons work as before.
962. **A movement's Aims.** An organization past its first turn: Aims shows a bar for each aim its kind weighs, the
     held one ticked, the same aim the header names. Hover a row: its pressure, weight and chance. Before its first
     turn on this build: "Not read yet".
963. **A movement's Militancy.** A row for each term at work, signed and colored as Boldness's, none for a term at 0;
     the total matches the militancy on its row in the tab, with its lines up and down a stage marked. Hover a row:
     the whole table.
964. **A movement's Political Ties.** Its Group, its voice's group (or that it has no voice), its law while it has a
     Demand, and under Its Patronage the line naming the group its open money goes to. The header no longer names its
     group. (Since items 976 to 981 that line shows only while its money has given none; with some, its figures.)
965. **Tiles and the header's icon.** On our own page a grant tile reads Available in green or Unavailable in red. The
     icon at the head of a firm's and a movement's page shows a small arrow at its lower right; a click anywhere on it,
     arrow included, closes the window and opens the company or the movement, as before.

### The four firm liabilities (items 966 to 975; 2026-12-08)

966. **The grid.** A firm's liabilities fill two rows of four; "Investment Screening", "Public Utility", "Labor
     Consent Decree" and "Political Activity Bar" each sit inside the tile's name box, on two lines at most. The four new
     tiles draw borrowed icons (abroad, power, labor, law) until their paint run.
967. **Screening.** Negotiate Investment Screening for a firm with concessions: the concession's ceiling hover shows
     −15 on a "privileges and liabilities" line, Security of Its Assets Abroad's pressure in the goals hover halves,
     the firm opens no new concession (no look, no diversifying, no state request for one) and asks no protection abroad,
     even after a newly independent country nationalizes its concession. The Overseas Charter's button says it can't
     stand beside it, and Screening's says the same of a held charter.
968. **A public utility.** Only a firm in infrastructure or power gets open buttons, and none under Laissez-Faire (the
     hover names both gates). Imposed: the cartel's ceiling hover shows a negative term that holds the ceiling at 20,
     and Dominance's pressure halves. Agreed: Survival's pressure halves as well. Upkeep falls a quarter under Regulated
     Utilities or Interventionism (the law's own tooltip shows the line). Enact Laissez-Faire: it ends at the month (573).
969. **The decree's towns.** Impose a Labor Consent Decree on a firm with a harsh company town: at the town's next
     quarter it turns mild with ledger 582 and the state's harsh-town modifier goes. A strike broken before the decree,
     exposed after it, founds no harsh town and hardens no mild one.
970. **No strikebreaking.** Under the decree the firm breaks no strike, open or secret, and the Industrialists'
     approval falls while it is imposed (not while it is agreed).
971. **The bar.** Impose a Political Activity Bar on a firm running a campaign for a law: the campaign ends at its next
     turn and no new one begins; it gives no campaign money (Back This Law gives only its speed, and Back the Groups in
     Government names the bar as its reason) and petitions for no law or tariff. A Friendly Law's pressure halves. The
     Council Seat's button says it can't stand beside the bar, and the bar's says the same of a seat.
972. **The ask.** With the government's Favor with a firm under 8, at the firm's turn an agreed Screening, designation or
     decree goes to An Agreement Comes Due with its own description; Let It Lapse ends it (567, 572, 578), Enforce It
     makes it imposed (566, 571, 577) at an imposition's cost.
973. **Lifting.** Each Lift button ends its liability at no cost (565, 570, 576, 581) and the upkeep lines go the same
     month.
974. **Private ownership ending.** Enact Command Economy: a decree ends at the month (579), and its buttons say why they
     are closed.
975. **The AI.** In an observer run, no AI government imposes any of the four.

### A movement's patronage by group (items 976 to 981; 2026-12-09)

The owner, 2026-12-08: "Movements should probably get a political ties and patronage section to match firms". Each
organization now keeps what its open money gave each group, as a firm does, and its page's Its Patronage shows up to
three groups with figures (`private_actors.md` § The Window, "Political Ties"). A plain build serves: a country whose
Electoral Finance law allows open money, a Union past Moderate with Funds, and a firm that patronizes the same group;
let a few quarters pass outside an election. Nothing here has been seen in game.

976. **The lines.** After the organization's first patronage spend, Its Patronage on its page shows its group, "<group>:
     +x% political strength", in place of the line naming where its money goes. Hover it: the organization's share of
     all the group's patronage, the group's whole figure from patronage and the organization's part, which equals the
     share times the whole, and "because it is the group the organization speaks for". The whole figure matches the
     group's row in the tab's Politics section, and the share matches that row's hover line for "Movements'
     organizations" when it is the only organization giving to the group.
977. **Two and three groups.** Ask the organization to Back the Groups in Government, and later to Back This Law, each
     outside an election, so its money reaches other groups: up to three lines, the largest first. The newest line's
     hover says the government asked it to back the groups in government (or the law being enacted); an older group's
     says its patronage comes from earlier money and is fading.
978. **It fades with the totals.** Once its money stops reaching a group (its Funds run dry, or it gives elsewhere):
     each quarter its figures there fall with the group's whole figure, its share staying put while no one else gives,
     and the line goes once the group's patronage is gone; "Its open money gives no patronage now" and the group it would go to come back. A
     firm's lines for the same group fall alike, and the firm's and the organization's shares never add to more than
     the whole.
979. **Secret money stays hidden.** A Militant organization under Donation Limits gives in secret: the group's whole
     figure rises, the organization's part does not, and the Politics section still counts it under "Given in secret".
980. **Disbanding and re-forming.** Let the organization's movement disband, then re-form: the new page reads "Its open
     money gives no patronage now" until it spends again, while the group's whole figure keeps its earlier patronage,
     fading. The same after a displacement from an identity slot, and after an uprising of the movement wins.
981. **The rule off and on.** Switch the rule off and on again in the same quarter: the lines come back with their
     figures, which have not faded while it was off (neither has the group's whole figure).

### Era names on the tiles, and bureaucracy given (items 982 to 984; 2026-12-09)

982. **The tile's name.** A firm's grant picker in 1836: each tile reads the grant's first-era name (Purveyance Charter,
     Trade Self-Regulation, Overseas Company Charter), the same name its popup's buttons give. After the era technology,
     the later name (Standing State Contract, then Standing Procurement). Nothing is cut with "..." where it could
     shrink instead.
983. **The longest names.** "Special Economic Zone Charter", "Extraterritorial Concession", "Workplace Compliance
     Monitor" and "Bar on Political Subscriptions" fit the tile's box on two lines, in a smaller type; no word overruns
     the tile's edge, and the status word beneath stays clear.
984. **Gives.** Regulatory Self-Governance's popup shows its bureaucracy row as "Gives 12 bureaucracy" (a positive
     figure), both before the grant and once held; its hover says it gives bureaucracy rather than taking it, at 10% of
     a level. The grant's line hover and its concept say "gives", with no negative upkeep anywhere.

### The owner's notes of 2026-12-09: Goals, Market Power and Boldness closed, the middle column reordered (items 985 to 990; 2026-12-09)

The owner, 2026-12-09: "make Goals/Aims, Market Power, and Boldness/Militancy collapsible and collapsed by default
too"; the middle column's order "the actions you can take ... Next should be political ties and patronage. Then should
be Goals/Aims, then Boldness/Militancy, then Market Power for firms"; and "moving the middle and right column down, so
they start at the same vertical position as 'Posture' is on the left" (`private_actors.md` § The Window, "The page" and
"Movement actors"). Nothing here has been seen in game.

985. **The middle column's order.** A firm's page, top to bottom: the petition box while its petition runs, Requests,
     The State's Actions, Political Ties, Goals, Boldness, Market Power. An organization's: its petition, Requests,
     The State's Actions, Political Ties, Aims, Militancy.
986. **The columns start at the posture.** On a firm's page and an organization's, the first heading of the middle
     column and of the right column sit level with the posture's row at the left (the firm's "Posture:" and its three
     buttons; an organization's posture line), under the name and its rule. Say if either sits a few pixels high or
     low.
987. **Goals closed.** A firm's Goals open closed: a drop-down arrow at the heading's left, "Goals" beside it, "Score"
     at the right, and one row beneath, the goal the firm holds, ticked, with its score. Position and the other seven
     goals are hidden. Click the arrow: the other goals and the Position lines open beneath; click again and they
     close. A firm before its first turn on this build shows the heading alone. Hover the arrow: what it opens.
988. **Market Power and Boldness closed.** Market Power closes to its heading and its headline line (its figure and
     points), with "Not read yet" under it before the firm's first turn on this build; open, Hold, Reach and Reach's
     parts (or the line for a good that cannot be traded). Boldness closes to its
     heading and its Total bar with the ladder's three lines; open, its terms. On both headings the icon sits right of
     the arrow and the name right of the icon, with nothing overlapping; the concept links still hover.
989. **Aims and Militancy closed.** An organization's Aims close to the held aim's row ("Not read yet" before its first
     turn); open, every aim its kind weighs. Its Militancy closes to its total with the lines up and down a stage;
     open, its terms. Neither heading's arrow overlaps its name, and Militancy's heading still gives the whole table on
     hover.
990. **The flags are shared, a firm's apart from a movement's.** Open Goals on one firm's page, then click another
     firm: its Goals are open too. An organization's Aims stay closed until opened there, and Boldness, Market Power
     and Militancy each keep their own state.

### The five organization privileges (items 991 to 1002; 2026-12-09)

991. **The grid.** A recognized organization's privileges fill two rows of four; "Sole Recognized Body", "Grant-in-Aid",
     "Special Constabulary", "Communal Self-Administration" and "Reserved Seats" (in 1836) each sit inside the tile's
     name box, on two lines at most. The five new tiles draw borrowed icons until their paint run.
992. **Exclusive Representation.** Grant it to the one recognized organization backing its group: its open body's
     ceiling hover shows +20, its dues line in the Funds hover rises by half, its militancy hover shows −5 on the
     privileges line, and it earns 20 Favor. A second organization backing the same group: its open body's ceiling
     hover shows −15, and Recognize (and talks' recognition term) is closed with a line naming the rival's grant.
     Recognize two organizations of one group first: Exclusive Representation's button is closed for both and says why.
993. **Corporatized Unions.** Under it the Exclusive Representation line in the law's tooltip shows its authority
     upkeep a quarter lower, and the grant's popup reads the lower figure.
994. **Public Funding.** Grant it to a Moderate organization: the Budget breakdown's Privileges line grows by half its
     dues a week; at its quarter its Funds hover shows the payment on the "other" line, and its militancy −5. Revoke it
     mid-quarter: the weeks already paid are credited before it ends (587). Let it go Underground: it lapses (588) at
     once, its last payment credited.
995. **Auxiliary Deputization.** Grant it to a Moderate organization below the armed wing's stage: its armed wing opens
     (and shows) at once, its ceiling hover +20, and Prosecute its leaders is closed with a line naming the grant. Every
     other organization of the country shows −10 on its cells' and armed wing's ceilings; two holders show it on each
     other. Enact Anarchy: it lapses at the month (591).
996. **Delegated Administration.** Grant it to a recognized organization: the bureaucracy row reads "Gives" with a
     positive figure (15% of a level), the open body's ceiling hover +15, Connections +5 a year more, Standing's
     anchor +10 and militancy −10. Revoke its recognition: it lapses at once (594), and the bureaucracy given goes the
     same month.
997. **Guaranteed Representation.** Grant it to an organization whose group is out of government: its militancy
     hover's lockout term goes and the share-of-power term reads as for a governing group; Standing's government term
     the same; its group's clout rises by a tenth (the group's hover names the modifier). Two of the group's
     organizations holding it give one modifier, not two. Refuse its petition: it waits half as long to petition again,
     and the Refuse button's hover says so.
998. **The line.** Hold two weight-2 privileges on one organization (say Exclusive Representation and Delegated
     Administration): the card reads Entitled the day the second is held, and § 8.2's Demand far end, its talks
     refusal and counter-polarization (items 880 to 885) can now be checked on an organization.
999. **Ban.** Ban an organization holding Public Funding, Deputization and Guaranteed Representation: all three end at
     once with their ledger lines (588, 591, 597), and their buttons say why they are closed.
1000. **Revoking.** Each Revoke button costs Grievance, Favor and its group's approval at the table's figures (3, −30,
      −3 for a weight-2 grant; 2, −20, −2 for Public Funding), each × the tenure factor, with ledger 584, 587, 590, 593,
      596.
1001. **Era names.** After the era technologies, each tile and popup button reads the later name (Exclusive
      Representation then Designated Social Partner; State Subsidy then Core Public Funding; Auxiliary Police then
      Volunteer Security Auxiliary; Delegated Administration then Devolved Service Delivery; Functional Representation
      then Guaranteed Representation).
1002. **The AI.** In an observer run, no AI government grants any of the five.

### The five organization liabilities (items 1003 to 1013; 2026-12-09)

1003. **The grid.** An organization's liabilities fill two rows of four; "Disqualification from Office", "Prohibition
      of Drilling", "Sequestration of Funds", "Combination Injunction" and "Non-Political Charter" (in 1836) each sit
      inside the tile's name box, on two lines at most. The five new tiles draw borrowed icons until their paint run.
1004. **Public-Office Ban.** Impose it on an organization whose group governs: its militancy hover gains the lockout
      term and the share-of-power term reads as for a group out of government; Standing's government term goes; its
      Connections hover shows a quarter of the year's growth. Patronage Appointments and Guaranteed Representation are
      closed with a line naming the ban, and the ban's own button is closed on an organization holding either (598).
1005. **Assembly and Uniform Restrictions.** Impose it on a Militant paramilitary with an open militia: the militia
      goes hidden at once and its armed wing stands only from Armed; Rally, March and Street Fight are closed with a
      line naming it; its open body's ceiling hover shows −10. Under Right of Assembly the popup's authority figure is
      half as much again. Auxiliary Deputization's button is closed while it stands, and the reverse (601).
1006. **Asset Freeze.** Impose it: the Funds hover's dues line halves, and the price of each holding (the open body, a
      local, the cells, the armed wing) reads 50% higher where it is built. Public Funding's button is closed while it stands. Ban the organization: the
      freeze stays, with no ledger line, and can still be imposed and lifted on a banned organization (604, 605).
1007. **Direct-Action Injunction, imposed.** Impose it on a Militant organization: Strike, Boycott, Disobedience,
      Parallel Administration and a concession's Boycott are each closed with a line naming it. A parallel
      administration already running serves out its two years (607).
1008. **The injunction by agreement.** With 8 Favor or more, Agree to it: no Grievance, no Burden, and 8 Favor charged
      at the organization's turn. Spend Favor below a year's charge: te_pa.480 names the injunction; Enforce It turns
      it coerced at the imposition's cost (609), Let It Lapse ends it (610).
1009. **Political Neutrality Covenant.** Impose it: Demand and recognition petitions, its Campaign, and the
      government's Back This Law and Back the Groups in Government requests are closed with a line naming it; Standing's
      hover shows its anchor −10. Agree to it instead: the same closures, but Standing's anchor is unchanged; te_pa.480
      names the covenant when Favor runs short (615, 616). Guaranteed Representation's button is closed while it
      stands, and the reverse.
1010. **Ban.** Ban an organization holding all five: the ban, the restrictions, the injunction and the covenant end at
      the month with their ledger lines (600, 603, 611, 617); the freeze stays. None of the four can be imposed while
      it is banned, and each button says why.
1011. **Lift.** Each Lift button ends its liability free (599, 602, 605, 608, 614), and the Burden on the card falls.
1012. **Era names.** After the era technologies, each tile and popup button reads the later name (Public-Office Ban then
      Security Clearance Denial; Political Uniforms Ban then Public Order Restrictions; Asset Freeze then Payment
      Debanking Order; No-Strike Order then Emergency Action Injunction; Charitable-Status Covenant then Electoral
      Activity Bar).
1013. **The AI.** In an observer run, no AI government imposes any of the five, and it lets an injunction or covenant
      lapse at te_pa.480.

### The Reform league (items 1014 to 1023; 2026-12-09)

Organizations slice D (`private_actors.md` § Organizations, "The Reform league"). Britain on the 1836 fixture has
abolitionist and liberal movements; push one past 3% with the console where it is not.

1014. **Forming and names.** A reform movement at 3% support forms a league named for its country and cause ("British
      Abolitionist Society" and its kin); its row and page show it, the page's Kind line links the Reform league
      concept, and the concept's founding figure renders as 3%. Its armed wing, once Armed, is a Defense Corps.
1015. **Holdings.** The open body reads "League branches". In its first quarter at Moderate the Press line shows 5
      and grows; its hover lists the two full-strength effects with their figures and, below them, the ceiling's
      terms. Under Outlawed Dissent, or under Censorship with the league Restrained, the line reads that it has none.
1016. **Locals.** A league opens locals as a Union does, and Open a Local Here on a state card asks one; a minority
      rights league opens none and the button is not offered for it.
1017. **Boycott.** With a Militant league whose Demand is being enacted and a firm whose side money is against it,
      the league's turn writes line 444 naming that firm, and the firm's Standing and Connections fall. With no law
      in enactment, the league takes no Boycott.
1018. **Disobedience in the capital.** A Militant league takes Tax Refusal in the capital, with the notice "Tax
      Strike" and line 445, and not again for two years. A league aiming at Resistance writes 445, never the National
      organization's 436 or 437.
1019. **The press's effects.** At full strength, the league's campaign money shows 25% more. While its Demand is
      enacted, a firm spending against it shows the league's press in its exposure chance; no firm's press war picks
      the league's press.
1020. **The press closes.** Push the league Underground or ban it: the Press line reads none and its country's list
      of presses drops it. Bring it back to Moderate: no press for five years from the closing.
1021. **The Civil Rights entry.** While Civil Rights runs, the civil rights league's Demand is never Multicultural,
      Minority Rights Protection or Affirmative Action, and it takes no Rally.
1022. **Armed.** With Dynamite researched, an Armed league sabotages the firm with the strongest harsh company town
      and attacks the state with the most turmoil; both lines read as the Union's and the Vanguard's.
1023. **The AI.** In an observer run, an AI government whose group governs recognizes a league while it is Moderate,
      and not once it is Militant.

### The pan-religious movement and the Faith organization (items 1024 to 1033; 2026-12-09)

Organizations slice E (`private_actors.md` § Organizations, "The Faith flavor"; `social_movements.md` § The Mod's
Political Movements). The movement needs Pan-Nationalism and a faith of 10% at home and in two other countries: on the
1836 fixture, research Pan-Nationalism with the console in a country with a large Catholic, Sunni or Protestant share
(Austria, the Ottoman Empire, Prussia).

1024. **Forming.** Once Pan-Nationalism is researched, a Pan-Catholic (or Pan-Sunni, Pan-Protestant) Movement forms
      for a faith of 10% or more at home that two other countries hold at 10% or more; none forms for atheism or for a
      faith held by one other country only. `debug.log` holds `TE_SELF_CHECK OK org_pan_religious_forms home=1
      abroad=` with two or more.
1025. **Its support.** The movement's support hover lists the faith's poor, its clergy and low acceptance, and, while a
      country whose state religion is the faith is at war with this one or is its subject, "A Country of the Faith at
      War With Us or Our Subject" at x1.5.
1026. **Disbanding.** Push the faith below 5% of the country, or below 8% in all but one other country, with the
      console: the movement disbands, and its organization suspends as any other.
1027. **Its ideology.** The movement's ideology reads Pan-Religious: it approves Theocracy and State Religion, strongly
      approves Religious Schools, and strongly disapproves of Total Separation and State Atheism; every other law of
      the three groups reads neutral.
1028. **The organization and its names.** At 3% support it founds a National organization named for its faith: the
      Catholic Unity Congress, Solidarity Union or Assembly of the Faithful. Its page's Kind line links the National
      organization's concept, whose text names a faith across borders. Its armed wing, once Armed, is the Catholic
      Volunteers, or the Catholic Fighters from 1945. A second faith's movement in the same country takes a second
      slot and a second organization.
1029. **Its states.** Its Disobedience, Parallel Administration, Boycott, Sabotage and Attack land only in incorporated
      states where its faith is 10% or more of the pops, among the three with most turmoil there; in a country where
      no such state is left, those verbs pass to the next on its list.
1030. **Its reach.** With an outsider's concession in one of its states, an Armed Faith organization's Attack on that
      state cuts the concession's stronger slot by 20 times its wing's reach and gives it +20 Trouble for a year; the
      ledger shows the attack (419 or 420) and the concession's sabotage (441 or 442). An Attack on a state with no
      concession writes the attack's line alone.
1031. **The demand.** Its Demand names State Religion, Religious Schools or Theocracy where its country lacks one and
      can move to it, and its petitions name the same laws.
1032. **The rising.** Where the faith is the state religion, its movement's civil war is a revolution; where it is
      not, a secession of the states where it is 10% or more. Its organization joins it as any National
      organization's does, and it never kills civilians.
1033. **The base.** With the debug readings on, its militancy hover's base reads 17, and its lines read 30, 55 and 75.

### Actionable Secrecy: Unlocated holdings and the sole suspect (items 1034 to 1041; 2026-12-09)

Phase 0 of `docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md` (`private_actors.md`
§ Organizations, "Actionable Secrecy"). An organization's network and armed wing are always shown; they are Unlocated
until exposed. On the 1836 fixture, push a revolutionary-left movement's organization Underground and then Armed with
the console (its militancy), with a second organization of the same holding kind and without one.

1034. **The page.** An Underground organization's Holdings section shows the Secret Network's strength, ceiling and
      yearly change, then "Unlocated" in red. After an exposure (an Inquiry and a few turns, or a Sweep under Emergency
      Measures) it reads "Located for N more months" in green, N 36 at the exposure and falling a month at a time.
      A paramilitary's militia at Militant reads "in the open", and so does a deputized wing whatever its last exposure.
1035. **The roster chip.** Its row in the tab shows "Unlocated" in the chip slot while its network or wing is, "Banned,
      Unlocated" when banned, "Recognized, Unlocated" for a recognized one still holding a network left from
      Underground, and no Unlocated once both are Located. Both words fit the 88-pixel slot on two lines.
1036. **The spending.** The network's and wing's upkeep and points show in its Funds as open spending (they read as
      secret spending before this change); the armed verbs' own spending is still secret.
1037. **The sole suspect, in the ledger.** With no other organization holding an Unlocated network, a secret Strike or
      Drive line reads "Author unknown: a movement …. The government's intelligence officers suspect the <name>."
      With a second Underground organization holding one, the same act reads "Author unknown" alone. A second
      organization at Moderate with a network left over does not hide the suspect; an Armed one whose wing was
      convicted to 0 does hide an Attack's.
1038. **The sole suspect, in a notice.** An Armed organization's Attack, Sabotage of infrastructure or Expropriation,
      with its wing (or network) the only Unlocated one of its kind, posts the author-unknown notice with "Our
      intelligence officers believe the <name> is behind it." after "we do not know …". With a second suspect the
      sentence is absent; check two notices in a row, one each way, so a stale suspect would show.
1039. **Exposure names the lines.** After the network is exposed, its earlier secret lines name it, and a suspect line
      becomes a named line.
1040. **The gates.** Prosecute and Sweep stay greyed against an Underground revolutionary-left organization until a
      holding is Located (Sweep also under Emergency Measures), as before. Against an Underground or Armed
      paramilitary whose militia marches with any strength (no Assembly and Uniform Restrictions), both are open
      at once, and the hovers name the marching militia; with the militia at 0 they close again.
1041. **The texts.** The holding hovers, the Unlocated concept, the Chance of Exposure hover and the Sweep button say
      "Unlocated", and none says the network is secret spending or of unknown strength.
1042. **Acts and Campaigns on the Funds.** An organization's page, Funds opened, lists Campaigns and Acts under Points
      Bought and Upkeep. A Militant
      Union that ran a Drive shows its price there after its next turn; an Underground one with its network Unlocated
      shows 0 for the same Drive (its line has no author), and after its network is exposed its next Drive shows. A
      failed attempt on an executive shows its price; a successful one with the wing Unlocated does not. Its Funds still
      fall by the secret money: the page does not explain that drop, by design. Campaigns, between Upkeep and Acts,
      shows the open part of its campaign money: a Moderate organization's Back This Law shows its price there after its
      next turn.

### Phase 1: the container host (items 1043 to 1050; 2026-12-09)

Phase 1 of `docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md` (`private_actors.md`
§ The Container Host): actors whose record lives on a script container, kind 3. On `main` none exists (the debug type
is the only one hosted, `te_pa_ca_debug_on` 0), so item 1043 is the only reading on `main`; the rest need **the debug
host's build**, made and put back as pa6 S4's (items 445 to 453) with `te_pa_ca_debug_on` in
`common/script_values/te_pa_ca_values.txt` in place of `te_pa_ma_debug_on`, deployed for the session and never
committed. There is no self-check: the engine facts the host rests on (`set_parent` keeps a container alive past its
parent's death; a dead loser's lists still read at `on_civil_war_won`) were read in game on 2026-11-12.

1043. **Nothing on `main`.** With the rule on, a game on `main` shows no container section in the Private Actors tab or
      window, and no ledger line reads "is established" or "is dissolved" for anything but a firm. `error.log` and
      `debug.log` hold no line naming `te_pa_ca`.
1044. **The soak.** With the debug host's build, the 1836 fixture to 1846 with the rule on: after the first monthly pulse
      each country holds one Test Actor, made with no ledger line (a game's first month writes none); a save from
      before the build, loaded with it, gets "is established" in each country's ledger at its next pulse. No line in `error.log` or `debug.log` names `te_pa_ca`, a container's `owner`,
      or "Left side and right side during comparison were of different types" with `container` on either side.
      `timing` against a host-less run of the same span: within the band of chance (each actor is one turn a year
      and one quarter step).
1045. **The tab.** An "Other Actors" section after Movements shows the country's Test Actor: its name, "Income" (its own
      income over its last year) and four bars (Funds, Connections, Standing, Favor), with the arrow on one's own
      country only. The firms' and the movements' sections are as before. The ledger draws the actor's lines (700, and
      the AI's posture lines 14 to 16) with its own row and its name, and neither the firm's row nor the movement's
      draws them.
1046. **The window.** "Other Actors" is in the window's list between Movements and Firms; clicking the Test Actor (the
      arrow in the tab, or the list's button) opens its page. The focus key is `te_pa_ca:` and the actor's name through
      a custom loc on a container, given to `Concatenate`: the one reading here no test can make (if no page opens,
      the fallback is a key built from the type number). The page is read-only: the head (posture line and its hover,
      Grievance, the Favor meter, Resting Level 20), the four currencies closed by default and "Not read yet" before
      its first turn, and Recent (its own lines; "None" while it has none, a count read through the actor's parent in
      a GUI value). No grants card and no buttons. Clicking a firm and a movement after it opens theirs.
1047. **The money.** After four quarters the actor's Funds have risen by about the country's GDP × 0.00025 (the row's
      own income over its last year), and its turn count is 1 or 2; nothing it does spends.
1048. **The rule off and on.** Switch the rule off mid-game: the container section and its rows go; the actor's record
      stays (`te_pa_cas` still lists it in the console's variable view). Switch it on six months later: the rows come
      back at the next pulse, its Favor's last-touch month has moved on by the months off, and no "is established"
      line is written again.
1049. **A revolution.** With the debug host's build, start a revolution (the console) and let the revolutionaries win:
      the winner holds the nation's Test Actor with the Funds and turns it had, the uprising held none while its war
      ran, and its row is back at the winner's next pulse. No line names `te_pa_ca` or `set_parent`.
1050. **Switched off.** Put `main` back (`te_pa_ca_debug_on` 0) and load the soak's last save: at each country's next
      pulse its Test Actor ends with "is dissolved", the line still names it, and the section hides.

### The grants row copy by kind, and two public-tab texts (items 1051 and 1052; 2026-12-10)

#2499: every firm's row sync read every grant's values on the company, Public Funding's upkeep among them, which reads
a movement's support and `is_being_suppressed`. The row copy now reads a grant only on an actor of its kind. #2500: two
texts the public tab shows said "our" and "we".

1051. **The grants card, and the log.** With the rule on, a firm's and an organization's grants cards read as before
      (a held grant's years, upkeep and revocation cost; Entrenchment, Burden and Favor's resting level). After a few
      months, no line in `error.log` or `debug.log` names `is_being_suppressed` or `political_movement_support`.
1052. **The public tab's texts.** On one's own ledger and another country's, a sole-suspect line reads "Author
      unknown: a movement …. The government's intelligence officers suspect the <name>." with the name drawn and no
      `Country` line in `error.log`; the roster chip's hover gives "Unlocated: it has a secret network or armed wing
      that its government knows of but has not located."

### Phase 2 (a): Regional Blocs form (items 1053 to 1058; 2026-12-10)

Plan `docs/superpowers/plans/2026-12-10-pa-regional-blocs.md` slice (a) (`private_actors.md` § Regional Blocs). With the
rule on, every country with 14 incorporated states or more makes blocs; they have no effects yet.

1053. **The 1836 United States.** As USA, observer or played, a year in: three blocs on the Private Actors tab's Other
      Actors, named for their anchors, reading as the offline model (`scripts/analysis/rb_bloc_model.py USA
      --refreshes 12`): a northern bloc on New York, a southern one on South Carolina or Virginia, and a western one
      on Ohio. Florida in the southern; Michigan, Wisconsin and Iowa in the western.
1054. **The names and the focus key.** Each bloc's row and ledger line names it "The <anchor> Bloc", and clicking its
      row opens its own page (the window's focus key is the computed name: if two blocs open the same page, or none,
      the name is not reaching `GetCustom` and the key needs the anchor's id instead).
1055. **The page.** The head shows the map button and "States: N, P% of the country's weight"; the middle column lists
      the bloc's states, the anchor marked and unincorporated states starred.
1056. **The map.** The button opens the Map Room on Regional Blocs: each state in its bloc's color, no two bordering
      blocs alike, each anchor striped white, and a hover naming the bloc (and "Unincorporated" where it is).
1057. **A conquest.** A state taken by another country leaves its bloc at once (it hovers "In no regional bloc" until
      its new owner's next refresh, then joins one there). An anchor taken: the bloc takes its heaviest remaining state
      as anchor and its name follows.
1058. **The self-checks.** `rb_ring_fill`, `rb_no_orphans` and `rb_culture_key` read OK (Self-checks above), and
      `error.log` names no `te_rb_` line.

### Phase 2 (a2): the bloc's politics (items 1059 to 1062; 2026-12-10)

Slice (a2) (`private_actors.md` § Regional Blocs, "The politics view"): read-only cards on a bloc's page.

1059. **Politics.** On the 1836 USA's southern bloc: "Backs most" names a party and whether it governs, and the groups
      most over-represented include the Landowners; on the northern, the Industrialists or the Petty Bourgeoisie.
      Each group's name and figures draw (no raw key, no `InterestGroup` line in `error.log`).
1060. **What holds it together.** Cohesion reads 0 to 100; the southern bloc's traits include Slave-holding and
      Agrarian; the pull line gives four numbers, land the largest.
1061. **A state's hover.** In the States list, a member's hover gives its pull to this bloc and to its next best by
      term, the next best named; the anchor's says it stays with its bloc.
1062. **Swing states.** The swing list names the members nearest to leaving (in the model's 1836 US run: Maryland in
      the north, none in the south or west); on the Regional Blocs map their hover ends with the swing line.

### Phase 2 (b): Regional Diversity, the drag and the relief (items 1063 to 1068; 2026-12-10)

Slice (b) (`private_actors.md` § Regional Blocs, "Regional Diversity, the drag and the relief"): the first slice with
effects. The plan's soak (an 1836 observer run to 1936, the owner's go-ahead first) is still to run; the sizes are
first guesses until then.

1063. **The card.** On the Private Actors tab, under Other Actors, the Regional Diversity card: a score of 0 to 100,
      the law's share, the drag and the three states most unlike the rest. In 1836 the USA should read high (its
      slave states), Japan and China low, Austria and the Ottomans middling on their cultures.
1064. **The laws.** Each State Power law's tooltip lists "Regional Diversity Borne" (100%, 50%, 35%; none on
      Traditional Vassalage since 2026-12-11) and, on Federal System and Devolved Administration, "Relief from Cooperative Blocs" 80%.
1065. **The drag.** The country's modifiers list "Regional Diversity" with bureaucracy and radicalism at the card's
      drag; an outlying state lists "Outlier Region" on its modifiers.
1066. **The relief.** Under Federal System with blocs at Tolerated, Standing 50 or more and Grievance under 2, the card
      shows the relief, the drag falls, member states list "Cooperative Regional Bloc", the ledger says the bloc
      "cooperates with the government", and the bureaucracy panel's privilege line nets the give-back.
1067. **Feudal Contracts.** Switched to Traditional Vassalage by console, the drag or cohesion goes to none, every
      Outlier Region goes within a month, and the relief and give-back go (owner, 2026-12-11).
1068. **The rule off.** Private Actors switched off: the three modifiers go within a month, and come back a month
      after it is switched on.

### Phase 2 (c1): holdings, Leverage and aims (items 1069 to 1074; 2026-12-10)

Slice (c1) (`private_actors.md` § Regional Blocs, "Holdings, Leverage and aims"). Sizes are first guesses until the
soak.

1069. **The holdings.** A federal country's bloc page (the USA switched to Federal System by console) shows four
      holdings at 5 or more a quarter after the switch, climbing toward their ceilings (60, 50, 60, 40) as its Funds
      allow; a unitary country's (France, Russia once it forms blocs) shows only its Regional Caucus, at most 20.
1070. **The ceiling hover.** Each holding's hover lists Base and the state-power law, adding up to the ceiling; switching
      to Unitary State drops three to 0 and they wear away over the next years.
1071. **The state modifiers.** A member state lists "Regional Development Board" (migration pull) and, while its bloc
      cooperates (the page's Cooperation at 50% or more), "Regional State Guard" (turmoil effects).
1072. **Leverage.** The meter reads 0 to 100 and its hover's lines add up to it; a restrained bloc's Grievance raises
      it; under Traditional Vassalage the law's line reads +15, under Devolved Administration +5; a unitary lobby never
      passes 33.
1073. **Aims.** In 1836 USA the southern bloc's aim should read Policy Alignment (slavery kept) only where slavery is
      banned, and otherwise Fiscal Share or Jurisdictional Autonomy; the ledger says the bloc "now presses for" its aim
      when it changes.
1074. **Money.** A bloc's Funds section shows points bought and upkeep each year, and its Funds do not run to 0.

### Phase 2 (c2): verbs and the state's actions (items 1075 to 1080; 2026-12-10)

Slice (c2) (`private_actors.md` § Regional Blocs, "Verbs and the state's actions"). Sizes are first guesses until the
soak.

1075. **The buttons.** On one of the player's own blocs, the page's "Defiance and the Capital" section shows Favor,
      Tolerate and Restrain and three actions; each grayed one says why on hover; another country's bloc shows none.
1076. **Non-Compliance.** A restrained bloc of Leverage 50 or more pressing an aim (raise its Grievance by console)
      begins Non-Compliance at its next turn: the ledger says it refuses national law, its states list "Regional
      Non-Compliance", and the page counts down 24 months.
1077. **Federal Enforcement.** Enforce Federal Law ends it at once: the states' modifier goes within a month, the
      country lists "Federal Enforcement" for a year (larger against a strong State Guard), the bloc's Grievance rises.
1078. **A fiscal compact.** On a bloc pressing for a fiscal share with Leverage 30 or more, Fiscal Compact sets a
      60-month compact: its Leverage loses its aim's line, its states list "Regional Fiscal Compact".
1079. **The audit.** Audit Accounts lowers Administration and the Board by 10, costs authority for six months and grays
      for 24 months.
1080. **The AI.** In an observer run, AI governments enforce against Non-Compliance when they have the authority and
      offer compacts to blocs of Leverage 60; no AI country's authority goes negative over a century.

### Phase 2 (c3a): a bloc's privileges (items 1081 to 1085; 2026-12-10)

Slice (c3a) (`private_actors.md` § Regional Blocs, "Privileges"). Sizes are first guesses until the soak.

1081. **The picker.** On one of the player's own blocs, the page's Privileges section lists none; the grant picker's
      bloc popup offers all five under a federal law, and only the Regional Veto under a unitary one, the others
      grayed with the reason on hover.
1082. **Granting.** Granting Fiscal Autonomy costs authority as the tooltip says, the ledger records it, its states
      list "Regional Fiscal Autonomy" within a month, and its Regional Administration's ceiling rises by 15.
1083. **The aim.** A bloc pressing for a fiscal share loses its aim's Leverage line once granted Fiscal Autonomy.
1084. **Revoking and lapsing.** Revoking costs Grievance and Favor as shown. Switching to a unitary law makes every
      privilege but the Veto lapse at the bloc's next turn, each with a ledger line.
1085. **The AI.** In an observer run, AI governments grant blocs of Leverage 40 the privilege their aim names, no more
      than once in ten years a bloc, and never past the Entitled line.

### Phase 2 (c3b): a bloc's liabilities (items 1086 to 1089; 2026-12-10)

Slice (c3b) (`private_actors.md` § Regional Blocs, "Liabilities"). Sizes are first guesses until the soak.

1086. **The picker.** On one of the player's own blocs, the popup's Liabilities row offers all four under any law, a
      unitary lobby's too; Interstate Commerce Preemption grays beside a Regulatory Carve-Out and a Revenue Clawback
      beside Fiscal Autonomy, each saying why.
1087. **Imposing.** Imposing a Revenue Clawback raises the bloc's Grievance by 1, costs Favor, writes a ledger line, and
      its states list "Regional Revenue Clawback" within a month; the bloc's Grievance keeps rising a little each year.
1088. **Receivership.** Federal Receivership ends a running Non-Compliance at once; the bloc's holdings show ceiling 0
      and wear down, and its states lose the Development Board and State Guard modifiers within a month.
1089. **Conditional Grants.** A bloc under it with Leverage over 50 begins no Non-Compliance, and its Leverage shows
      the 10 it loses.

### Phase 2 (c3c): an Entitled bloc's demands (items 1090 to 1093; 2026-12-10)

Slice (c3c) (`private_actors.md` § Regional Blocs, "Entitled"). Sizes are first guesses until the soak.

1090. **The line.** Grant one bloc Fiscal Autonomy and the Regional Veto: its page's Privileges section shows Entitled,
      and the country lists "Entitled Regional Caucus" within a month, its size following the bloc's Caucus.
1091. **The demand.** At the bloc's next turn the event "A Region Asks for Its Due" opens, naming the bloc by its seat;
      the ledger records the demand.
1092. **Conceding and refusing.** Conceding shows "Fiscal settlement: permanent" on the page and the states list
      "Regional Fiscal Compact" for good; refusing raises Grievance by 2 and costs 20 Favor. No second demand comes for
      ten years.
1093. **Receivership.** Imposing Federal Receivership on a bloc with a settlement removes the page's line and the
      states' compact modifier within a month.


### Phase 2: historical bloc seats and one page a bloc (items 1094 to 1096; 2026-12-10)

The owner, 2026-12-10: the 1836 US blocs sat on Connecticut, New Jersey and West Virginia, and the window drew every
bloc on one page.

1094. **The 1836 seats.** A new game, a month in: the United States' blocs are the New York, Virginia and Ohio Blocs;
      France's Ile-de-France and Languedoc; Austria's Austria and Lombardy; Spain's New Castile and Catalonia; Brazil's
      Rio de Janeiro and Pernambuco; Mexico's Mexico and Yucatan; China's Beijing, Nanjing, Guangdong and Sichuan; the
      Ottomans' Eastern Thrace, Bosnia, Ankara and Baghdad; Egypt's Lower Egypt and Syria; Russia's Moscow, Kiev and
      Kazan beside two more by score (`rb_weights.HISTORIC_SEEDS`). No unincorporated state is a seat.
1095. **The seats hold.** Ten years on, observer: the US seats are unchanged (a member needs twice a historical
      seat's weight to take it, `anchor_ratio_hist`). If New York's bloc is already on Connecticut a year in, the
      weights read 0 at the first refresh (`te_rb_w`), which would also explain the old seats: report it.
1096. **One page a bloc.** Click each bloc's row on the tab, then each in the window's list: each opens its own page
      alone, and Recent shows only that bloc's lines (the focus key is the seat, `te_pa_r_seat`; a line written
      before this build shows in no bloc's Recent).
1097. **The first refresh waits for its inputs.** `debug.log` holds `TE_SELF_CHECK OK rb_inputs_ready` once, with
      `waited=` the months the first refresh waited; with item 1094's seats right, and no state of a bloc country
      reading `te_rb_w` 0 at the first refresh.


### Phase 2: one page a bloc, again (items 1098 to 1100; 2026-12-11)

The owner, 2026-12-11: after #2513 the window still stacked every bloc's page under "Choose an actor at the left."
The first lines of `error.log` showed why: `Invalid promote 'Var'(1) for '...Var('te_pa_r_seat').GetState.GetIDString',
requires non const promote`, then `Malformed token` and `failed reading callback`. A state read out of a variable is
const, and `State.GetIDString` wants a non-const one, so every binding on the key was dropped: no click set the focus,
and each page's `visible` fell back to shown. The key is now the seat's `GetNameNoFormatting`, as a firm's is its
company's.

1098. **One page a bloc.** Click each bloc in the window's list, then each bloc's row on the tab: each opens its own
      page alone, its list button greys, and "Choose an actor at the left." goes. With nothing picked, no bloc's page
      shows. Recent shows only that bloc's lines.
1099. **Clean load.** The first lines of `error.log` after a launch hold no `requires non const promote`, `Malformed
      token` or `failed reading` line for `gui/te_pa_ca.gui`, `gui/te_pa_grants.gui` or `gui/te_pa_window.gui`.
1100. **The party line.** A bloc page's Politics section reads "Backs most: <party>" with governing or opposition,
      a year into a game with parties (the line read the party through a group before, which the engine refused at
      load). If the name is blank, `Var('te_pa_r_rb_party').GetParty.GetName` is refused too: report it.

### Phase 2: what a bloc's people share (items 1101 to 1104; 2026-12-11)

The owner, 2026-12-11: a bloc's page names the culture and the faith its people share where they set it apart from the
rest of the country (`te_rb_pol_heritage`), a label derived from the data, read by no mechanic. Then, the same day:
faith counts in heritage too. A bloc's faith is, of its anchor's faiths, the one whose share of the bloc's people most
exceeds its share of the rest of the country's (`te_rb_profile_religion`, re-read after each yearly assignment); a
state holding it at 40% or more adds 8 to its heritage pull, at 20% 4 (culture: 15 and 8).

1101. **The Ottoman Baghdad bloc.** In an 1836 Ottoman game, a year in, the Baghdad bloc's page under What Holds It
      Together reads "Its people:" with an Arab culture (Mashriqi) and "Its faith: Shia" (the offline model's pick:
      Shia, though its anchor holds more Sunni, who are as common across the empire), each with a share well above the
      rest of the country's. The names draw (no raw key, no blank, no `GetCulture` or `GetReligion` line in
      `error.log`).
1102. **Where nothing sets a bloc apart.** A bloc whose culture and faith are as common in the rest of the country (the
      1836 USA's western bloc: Yankee and Protestant) shows neither line. The southern bloc may show its people (Dixie).
1103. **A united Germany.** In a later game with a formed Germany, a southern bloc anchored in Bavaria or Baden shows
      "Its faith: Catholic" with the rest of the country's share lower.
1104. **Faith draws states.** The model's 1836 runs with the faith term against without it: the USA's three blocs are
      unchanged; China's Sichuan bloc gives Formosa to the Beijing bloc and reads Mahayana; Russia's Mogilev moves from
      the Vitebsk bloc (Catholic) to the Kiev bloc (Orthodox). A state's hover in a bloc's list gives a heritage figure
      that includes its faith (a Shia state beside the Baghdad bloc reads 4 or 8 more than a Sunni one).
      `rb_religion_key` and `rb_heritage_shares` read OK (Self-checks above).

### Phase 2: heritage weighs how alike peoples and faiths are (item 1105; 2026-12-11)

The owner, 2026-12-11: heritage gave credit for the bloc's own culture and faith alone. Now a state's people count by
how alike their culture or faith is to the bloc's, from the traits they share (`te_rb_kin_culture`, `te_rb_kin_faith`;
a shared heritage trait 0.15, language trait 0.15 or group 0.05, tradition 0.05, at most 0.35; a faith of the same
heritage 0.25), and the pull rises with the share instead of in two steps (15 at 40%, in proportion below).

1105. **Kin count in part.** The model's 1836 runs against exact matches only: the USA's three blocs hold (Kentucky
      moves to the southern bloc); China's Guangdong bloc takes Fujian; Russia's Belarusian and Lithuanian states join
      the Kiev bloc, leaving Vitebsk alone until the floor ends it, and by the twelfth year a Tatar bloc stands at Kazan;
      Spain keeps its Catalan bloc (the Balearics leave it); Ottoman Macedonia joins the Thrace bloc. In game, a state's hover in a bloc's list gives a heritage figure between the
      whole and nothing for a kin people (a Bedouin state beside the Baghdad bloc reads more than a Turkish one).
      `rb_kin_traits` reads OK (Self-checks above).

### Phase 2: no bloc of nothing, no bloc overseas (items 1106 to 1108; 2026-12-11)

The owner, 2026-12-11: a new 1836 game showed a Russian bloc of two states, Russian Dobrudja (its anchor) and
Sakhalin. A seed was any incorporated state far from the seats, however light, and the seed's score (its weight times
its distance and unlikeness from every seat) let a sliver of the Danube delta win; an unincorporated state that no bloc
reached over land still joined the bloc nearest it in profile. Now a seed weighs at least `seed_min_share` (1%) of its
country (`te_rb_seed_ok`), and an unincorporated state scores only the blocs whose rings reach it over its country's
land (`te_rb_score`): one that none reaches joins none.

1106. **Russia's blocs.** A new game, a month in, Russia's page: no bloc is anchored on Russian Dobrudja or any state
      under 1% of Russia's weight, and no bloc's States list is its anchor and an unincorporated state alone. Report
      Russia's five blocs (anchor and state count), so the offline model (`rb_bloc_model.py RUS --refreshes 1`) can be
      set against them.
1107. **Overseas colonies join no bloc.** The Regional Blocs map: Sakhalin (if Russia holds it), and an overseas
      unincorporated state of any bloc country (Britain's or France's colonies, if either forms blocs), shows no bloc
      color and its hover names no anchor; an unincorporated state that borders a bloc over its country's land (the
      US plains, Siberia) still joins one.
1108. **Clean refresh.** `error.log` names no `te_rb_` line from the refresh, and `TE_SELF_CHECK OK rb_no_orphans`
      still reads OK (a state with no bloc is slot 0, not an orphan).

### Outstanding petitions shown on the actors' rows (items 1109 to 1111; 2026-12-11)

An organization's petition marks its row, as a firm's always has, and its alert opens its page
(`te_pa_ma_row`, `te_pa_ma_switch_row`, `te_alert_click_pa_org`; `test_pa_movement_actor.py`,
`test_alert_clicks.py`).

1109. **The marks.** With an organization's petition under way (`te_pa_move_org` set), the petition icon shows at the
      right of its row in the tab's Movements section, beside the arrow, and at the right of its name in the
      Private Actors window's list, each with its hover; no other movement's row has one, and both go the day the
      petition is answered, early or at its event. `error.log` and `gui.log` hold no line from either.
1110. **The row still fits.** An organization's row with its petition mark: "In the Uprising" and "Underground" fit the
      condition's cell (now 116), its chips ("Recognized," the widest) fit their 88 without touching the mark, and
      the bars sit just left of the firms' bars.
1111. **The alert opens its page.** Click An Organization's Petition (and its red Falls Due): the Private Actors window
      opens on that organization's page, which shows the petition and its three answers; the hover's action reads
      "window on the organization's page". With a popup open the first click only closes it, as for the firms'.

### Law pledges: five years, one rule, a journal entry each (items 1112 to 1117; 2026-12-11)

The owner, 2026-12-11: law pledges to actors run five years (vanilla's interest group petition), firms and
organizations keep one rule (kept once the law is in force; broken once the deadline passes with the law neither in
force nor being enacted; an enactment under way at the deadline is waited for), and each pledge has a journal entry,
`je_te_pa_pledge_<N>`, with vanilla's Announce Delay (private_actors.md § Politics at Home, "The law pledge's rule",
"The pledge's journal entry").

1112. **The entry appears.** Take up a firm's petition for a law (console `event te_pa.4` while one is due, or wait for
      one): within a month an entry "Pledge: Promised Enactment" appears under Internal Affairs, naming the firm and
      the law, with about 60 months left. The firm's page reads "in force within 60 months".
1113. **An organization's pledge.** Grant a Union's Demand: an entry appears naming the organization by its own name
      (not a raw key) and its law. With a culture's or a faith's organization, the name reads "<movement>'s
      organization".
1114. **Begun.** Enact the pledged law: the entry's text turns to "We are enacting ...". Cancel the enactment: the
      text returns to the months left, and the pledge is not kept (no Favor line).
1115. **Kept and broken.** Pass the law: the entry concludes as completed (gold), the firm's Favor line (205) is in
      the ledger. With a second pledge left to its deadline unenacted, the entry concludes as failed and the broken
      notice fires.
1116. **Announce Delay.** Press it: the months left rise by 36 at once, the button greys with "No delay has been
      announced for this pledge yet" unmet, and a kept pledge's Favor line is half the one before the delay.
1117. **Slots.** With six pledges running, a seventh gets no entry until one concludes, and then gets one within a
      month or two; `error.log` names no `je_te_pa_pledge` or `te_pa_pje` line, and switching the Private Actors rule
      off ends every entry, which come back a month or two after it is on again.

### Open a Local Here, one line an organization (2026-12-11)

1118. **Two leagues.** In a country with a Union and two Reform leagues (or two leagues), the state card of one of
      your states shows an Open a Local Here line for each, with its movement's icon and "Our <organization>", the
      movement's name on the name's hover. Click the second league's line: that league's Favor drops by the price its
      hover named and its local opens there; the other organizations' Favor is untouched.
1119. **Greyed per line.** With one league Underground and the other Moderate, only the Underground league's line
      greys, with "Moderate or Militant and lawful" unmet; a country with no Union and no league that opens locals
      shows no line and no gap at the card's foot. `error.log` names no `te_pa_lc_rq` or `te_state_pa_lc` line.

### Regional bloc names (items 1120 to 1123; 2026-12-11)

The names come from the bloc's yearly count (`te_rb_name_all`): a new game shows "The <anchor> Bloc" until each
country's first count, a few months in.

1120. **The names.** As the 1836 USA after its first count: three names of the form "The <word> State Coalition", or
      "The <faith or people> Coalition", none the same; on the row, the page's head, the window's list and new ledger
      lines alike. Older ledger lines keep the name they had. `error.log` names no `te_rb_nm` or `te_pa_ca_name` key.
1121. **The country's word.** France shows "Department", Russia "Governorate", the Ottoman Empire "Vilayet"; a
      country not on the list under Unitary State shows "Province" and "League". Enact Federal System in such a
      country: within a month its blocs read "State" and "Coalition".
1122. **What holds it most.** The page's What Holds It Together card shows "What holds it most" with way of life,
      land and heritage; the name follows the largest of the three (a trait, a compass point, a faith or people).
1123. **Hovers name the seat.** The Regional Blocs map's hover and a state's next-best line read "the bloc seated in
      <state>"; the Entitled demand event reads "the regional bloc seated in <state>".

### Regional bloc grants, eight a side (items 1124 to 1128; 2026-12-11)

1124. **The picker.** A bloc's grant picker shows eight privileges and eight liabilities; the seven new tiles draw
      placeholder icons (copies, awaiting paint) and their hovers name each effect with its figure. `error.log` names
      no `te_pa_pv_*_hrc`, `_sez`, `_min`, `_rap`, `_apg`, `_gfd` or `_ufm` key.
1125. **A lobby's charter.** Under Unitary State, grant a lobby a Home Rule Charter: its Regional Administration
      leaves 0 for about a third of a federal bloc's base, and the Regional Diversity card's relief rises above 0.
      Grant a Special Economic Zone in the same country: the button is greyed with the lobby line.
1126. **The zone.** In a federal country, grant a Special Economic Zone: within a month each member state shows
      "Regional Special Economic Zone", +10% construction.
1127. **The ministry and the governors.** Grant a Regional Affairs Ministry: the bloc's cooperation reads 0.15 higher
      at the next refresh. Impose Appointed Governors on another bloc: its Administration ceiling falls by 15 and its
      cooperation loses the Administration part; the Home Rule Charter button is greyed beside it.
1128. **Mandates and the Guard.** Impose Unfunded Mandates: the bloc's income halves at its next turn and the
      country's bureaucracy rises by the give-back. Impose Guard Federalization, then Enforce Federal Law against a
      Non-Compliance with a strong Guard: the cost is the base 100 authority.

### What a regional bloc does to us (items 1129 to 1131; 2026-12-11)

1129. **The card.** A bloc's page shows What It Does to Us under its currencies: tax capacity in its states always,
      its hover listing five parts that add up to the line; each other line only while its figure is not 0. Grant
      Block Grants: a weekly cost appears within a month and matches the treasury's line. `error.log` names no
      `te_pa_ca_rb_fx` key.
1130. **The holdings.** Under each held holding a note says what it does now; a non-cooperating bloc's Guard reads
      "Keeps no order for us".
1131. **The risk line and the name.** With no Non-Compliance running, Defiance and the Capital reads "Non-Compliance:
      none. It may begin at Regional Leverage 50 (now N)". The Leverage card's head and hover say Regional Leverage, and
      the National Politics tab's diversity rows say "cooperative regional blocs".

### Regional Diversity: a neutral point at 50, a breakdown and why each state stands out (items 1132 to 1137; 2026-12-11)

`private_actors.md` § Regional Blocs, "Regional Diversity, the drag and the relief": 50 now costs nothing, below it
Regional Cohesion, above it the drag, uncapped at 100. Sizes rest on the offline model's 1836 figures (the PR's table),
which reads class shares from building levels; the census may read the states differently.

1132. **The score's breakdown.** Hover the card's score: Farming, Industry, Towns, Slaves, Other cultures and Other
      faiths, each a figure, adding up (within rounding) to the score, and the neutral point named. The United States in 1836 should
      show most of its figure under Slaves.
1133. **Cohesion.** A country under 50 (Prussia, Britain, Japan in 1836): the effect line reads "Cohesion", its hover
      shows the sum ((figure − 50) / 50 × the law's share), and the country's modifiers list "Regional Cohesion" with
      bureaucracy up and radicalism down by the card's figure. No "Regional Diversity" modifier at the same time.
1134. **The drag past 100.** A country over 50 reads "Drag" and lists "Regional Diversity"; by console, a country of
      very unlike states (a large slave share in some states only, or incorporated states of other cultures) can read
      over 100 and a drag over 100%.
1135. **The outlying states.** The card lists up to three states, each with its score and its largest difference
      ("more slaves", "less farming", "other cultures", "other faiths"); each hover sets its four shares against the nation's and adds
      the culture and faith lines where they apply. The Ottoman Empire's Balkan states should show a faith term. Only states scoring over 50 list "Outlier Region".
1136. **The National Politics card.** The By Law rows read "Drag or Cohesion by State-Power Law"; each bar is the
      size, the figure signed (negative for cohesion). The modifier list at the bottom shows whichever of the two
      modifiers the country carries.
1137. **Relief only lifts a drag.** Under Federal System with cooperative blocs and a figure under 50, the cohesion is
      half Unitary State's and the relief changes nothing; over 50, the relief cuts the drag as before.

### A regional bloc's public money (items 1138 to 1140; 2026-12-11)

1138. **The card.** A bloc's page shows Public Money after What It Does to Us: Pays in, Gets back and the ratio. In the
      1836 USA the bloc seated in New York reads above 1 and the bloc seated in Ohio below 1 (the offline 1836 figures:
      about 1.4 and 0.5). The shares across the country's blocs add up to 100% or less (unincorporated states outside
      any bloc hold the rest). `error.log` names no `te_pa_ca_rb_pm` key.
1139. **Recent building.** Build a University in one of a bloc's states; at its country's next yearly refresh Gets
      back's hover shows that bloc's recent building share up and the others' down. Annex a state: it adds no recent
      building to its new bloc.
1140. **Each state's money.** Hover a state under States: its last two lines show taxes collected and government
      spending a week, matching the Budget panel's State tab for that state.

### Actor modifiers off the state's modifier icons (items 1141 to 1146; 2026-12-11)

The owner, 2026-12-11: the regional blocs' and the private actors' state modifiers are shown in the state's panels, so
the state's modifier icons should leave them out. Both icon rows in `states_panel.gui` now hide an organization's local
and the firms' holdings the state card lists (a foundation, a company town, a concession, a trading post, the relief
works) and the bloc and Regional Diversity modifiers, which a new Regional Bloc tile on the Overview lists
(`test_hidden_state_modifiers.py`). A firm holding is matched by the one name its state's type variable picks,
`Localize(Concatenate('te_pa_mn_<family>_', ToString_int32(...)))`: `ToString_int32` is new to the mod, and if it
doesn't render the number the holding simply stays among the icons (no log line expected).

1141. **A foundation, a company town and a concession leave the icons.** On a state with a firm's foundation or company
      town (or a foreign firm's concession), the modifier icons over the state's picture and the condensed view's box
      no longer show it, while the Firms card at the foot of the Overview lists it; hovering the state's education
      access or throughput still names it. A trading post on a colony state and a firm's relief works likewise.
1142. **A local leaves the icons.** On a state with an organization's local, "Local: <movement>" is gone from the
      icons and the state card's local line shows it.
1143. **The Regional Bloc tile.** In a country with blocs (the 1836 USA), a member state's Overview has a Regional Bloc
      tile in the right column: "In the regional bloc seated in New York" (or its seat), then the bloc modifiers the state
      carries (Development Board, State Guard, Non-Compliance, a fiscal compact, Fiscal Autonomy, a Special Economic
      Zone, a Revenue Clawback, Member Relief), each with its icon and its own hover; none of them is among the icons. A state of high divergence in no
      bloc shows the tile with "In no bloc" and its outlier modifier.
1144. **Nothing else went.** The icons still show everything else: tourism's absence aside, an event's timed modifier,
      an organization's strike or sabotage mark (te_pa_org_*, which no card lists and which keep their time left),
      strikebreaking (te_pa_strikebreak).
1145. **No log noise.** `error.log` and `debug.log` name no `te_pa_mn_`, `ToString_int32`, `te_pa_gui_st_` or
      `te_rb_anchor_st` line after a minute with the state panel open on a state with a foundation and a bloc.
1146. **German.** In German the same holdings leave the icons (the alias keys resolve to the translated names).

### Phase 3 step 1: Criminal Networks form and show (items 1147 to 1152; 2026-12-11)

Plan `docs/superpowers/plans/2026-12-11-pa-criminal-networks.md` step 1 (`private_actors.md` § Criminal Networks): a
network forms from Opportunity against Enforcement and shows, with no effects yet. Sizes are first guesses until an
observer run.

1147. **Who has one by 1840.** An observer run from 1836 to 1840. Expected: closed or high-tariff countries with weak
      policing and real cities (the Canton System, Sakoku, Mercantilism) form one, most as Smuggling Rings; countries
      under Free Trade with Dedicated Police do not; most of the world holds none. Report the countries that hold one
      in 1840 with their kind, and the `crim_terms` line.
1148. **Self-checks.** `TE_SELF_CHECK OK crim_ban_read` (once a country bans opium) and the `crim_terms` line in
      `debug.log`; no `te_crim_` line in `error.log`.
1149. **The page.** Open a network from the tab's Other Actors row: the head says its kind and how many states it
      operates in; Why It Exists gives Opportunity, Enforcement and the net, each term on hover, and the net's hover
      the forming and dissolving rule with real numbers (not 0); Where It Operates lists its states, the seat first.
1150. **The focus key.** A network seated in the anchor state of a Regional Bloc (likely in a large country): the
      bloc's row opens the bloc's page and the network's row the network's, never the same page for both.
1151. **The ledger.** The tab's ledger reads "The <seat> <kind> forms" (860) and, later, a kind or seat change (862,
      863) by name; after it dissolves (861) its old lines still name it.
1152. **Structural levers.** As a forming country, enact Dedicated Police and lower tariffs: within three refreshes
      Enforcement leads and the network dissolves (861).

### The global warming hooks (items 1153 and 1154; 2026-12-11)

1153. **Warming radicalizes the Environmental organization.** In a game past 1 °C of felt warming, an Environmental
      Movement organization's militancy hover shows a Global warming row of 6 a degree from 0.5 °C (at most 24); no
      other organization shows it.
1154. **The AI's climate will reads the actors.** `event te_debug_gw.1` option l, then read `te_pa_ps_ai_<policy>` on an AI
      country with fossil firms and an Environmental organization: Carbon Tax's sum is below 0 where the fossil firms
      outweigh the organization, every sum lies in −1..1, and the variables are gone after the rule is switched off.

### A regional bloc's public money, what it does (items 1155 to 1158; 2026-12-11)

1155. **Fiscal Balance.** The Regional Leverage hover lists "Fiscal balance" and the terms still add up to the meter. In
      the 1836 USA the bloc seated in New York reads a negative term and the bloc seated in Ohio a positive one (offline:
      about −6 and +9). A bloc under 5% of GDP reads 0, and its Fiscal Balance hover says so.
1156. **Favor from building.** Build two Universities in one bloc's states; at the country's next yearly refresh the
      ledger shows "welcomes new public building in its states" with the percent, the bloc's Favor rises by that much
      (at most 15), and the card's Recent Building hover shows it under Last year.
1157. **Cuts and neglect.** Downsize a bloc's Government Administrations by a third: the next refresh writes "resents
      cuts" and +1 Grievance at most. Build only in one bloc for several years: the others write "feels passed over"
      (+0.5 Grievance a year) once the country's recent building reaches 10%.
1158. **The aims.** A net contributor's Fiscal Share pressure on the aim hover rises with how far its ratio is under 1;
      a bloc pressing Regional Development sees its pressure fall as its recent building nears 20%.

### Phase 3 step 2: the network's holdings, Heat and stage (items 1159 to 1165; 2026-12-11)

Plan step 2 (`private_actors.md` § Criminal Networks, "Holdings", "Effects", "Stage, Heat and aim"). Sizes are first
guesses until an observer run.

1159. **Holdings grow.** A network a few years old: its page's Holdings show Rackets above 5 and at least one of the
      Pipeline or Bought Officials (hidden) growing; each line's hover gives the ceiling's three terms, adding up to
      the ceiling. Report a network's four figures and its Funds after five years.
1160. **The state modifiers.** A state it works: its modifiers list Criminal Rackets (tax capacity down), and once
      Heat is above 0 Turf War; a coastal one Smuggling. A state it stops working loses them within a month.
1161. **Unexplained Leakage.** The country's modifiers list Unexplained Leakage (bureaucracy down) once the network
      buys officials, with no network named in it; the page shows "Bought Officials: hidden until exposed".
1162. **The stage ladder.** Over an observer run, at least one network grows Organized (ledger "grows organized")
      and some reach Armed only with Heat (Militarized Police or Enforcers); the How It Operates hovers give capacity's
      and Heat's terms. Report how many networks sit at each stage in 1860 and 1900.
1163. **Aims.** A network's aim changes when its country's terms shift (a ban lifted, Militarized Police enacted), with
      a ledger line ("turns to ..."), and its aim's holding grows first.
1164. **The State Card.** A state it works shows a line "The <seat> <kind>" with the cell chip, "Rackets (Unlocated)",
      a strength and bar, and the hover's three figures matching the state's modifiers.
1165. **Rule off.** Switch the Private Actors rule off: within a month the three state modifiers and Unexplained
      Leakage are gone.

### The character buttons and the Year in Brief (items 1166 to 1170; 2026-12-11)

1166. **The character buttons.** On a firm's page an arrow follows "Executive: …", and on an organization's page one
      follows "Voice: …"; each opens that character's panel and closes the Private Actors window. With no executive
      or voice the arrow is gone, and on another country's firm's read-only page it still opens the character.
1167. **The first brief.** Start a game with the rule on: the tab's Year in Brief, above the Ledger, reads "The first
      brief is drawn up in January" until the first January's pulse, then one line a kind that happened (or "None of
      the deeds the brief counts took place"), under a line naming the months covered (12 after the first).
1168. **Leaders and unknown authors.** With an armed organization attacking or a union striking, the line names it
      with its own organization name ("The most, N, by the …", or "All by …" when it did every one), and a line with a
      secret deed adds "N by authors still unknown". A firm that leads Spent on Campaigns names the firm, in money.
1169. **Revenue lost.** With a Tax Refusal or Parallel Administration standing on a state through a January, the tax
      line gives a figure of about a month's tax on that state's GDP share times 15% or 25% for each month it stood,
      and no `error.log` line names `te_pa_brief` or `te_pa_br_`.
1170. **Rollover.** At the next January the old lines go and the new year's take their place, in the same order
      (attacks, attempts on a life, street fights, tax, strikes, boycotts, robbery, politics, regional refusals).

### A regional bloc's directives (items 1171 to 1175; 2026-12-11)

1171. **Issue and withdraw.** On your own bloc's page, The Capital's Directive card: Patronage is enabled with 50
      authority free and its hover says it holds 50 Authority. Issue it: the ledger reads "is placed under Federal
      Patronage", the line reads "Directive: Federal Patronage", no decree appears in the seat's decree list (none of
      the four is in any state's decree list), and the Authority breakdown shows "Regional Bloc Directives" at 50 at
      once. Issue a Garrison on a second bloc: the one line reads 150. Withdraw one: the line drops by its cost and the
      ledger writes "sees the capital's directive withdrawn". The other three buttons are disabled while one is held.
1172. **Its effects show.** Under Development Priority the bloc's states show the Regional Development Priority
      modifier on the Regional Bloc tile (not among the state's icons) with +10% construction; under a Regional
      Commissioner the Regional Leverage hover's "The capital's directive" row reads −15, the Regional Administration
      ceiling hover −20 under "Its grants and the capital's directive", and the states +5% tax capacity.
1173. **It lapses.** Issue a Federal Garrison on a bloc at 30 Leverage or more, then let its Leverage fall below 30 with
      no Non-Compliance: at the bloc's next quarter the ledger reads "sees the capital's directive lapse", and the
      Authority line falls by 100 by the next month. Grant Appointed Governors to a bloc under a Regional
      Commissioner: the same.
1174. **It follows the seat.** Under a directive, let the bloc's seat move (723): the bloc keeps its directive, with
      no lapse line and no change in Authority. Lose the seat in a war: it lapses.
1175. **The AI uses it.** Observer run to 1860 with the rule on: some AI countries' blocs hold directives (their bloc
      pages, and "Regional Bloc Directives" in their Authority breakdown), mostly Garrisons during Non-Compliance and
      Patronage on aggrieved blocs, and they end once the reason is gone (no Garrison outlives its Non-Compliance by
      more than a quarter).
1175a. **An older save.** Load a save made before 2026-12-13 with a directive standing: the bloc's page still shows
      it, and by the first month's end "Regional Bloc Directives" holds its cost. Switch the rule off: the line goes.

### Phase 3 step 3a: the state against a network (items 1176 to 1181; 2026-12-11)

1176. **The section.** A network's page shows The State Against It: Exposure with its terms on hover, "Unlocated: no
      task force", "Search for officials: N of 100", and the three posture and four action buttons, which another
      country's network does not show. `error.log` names no `te_crim_` or `te_pa_ca_crim_` key.
1177. **Task Force.** Press Open a Task Force: the ledger reads "has a task force opened against it", the line reads
      "Located: task force, 36 months left", the country's modifiers list Criminal Task Force, the State Card reads
      "Rackets (Located)", and Prosecute is no longer grayed. After 36 months the ledger reads "is no longer under a
      task force".
1178. **Prosecute and Raid.** Each button's hover gives the share it would take; pressing it cuts the holdings by
      that share, writes its ledger line and grays the button with its wait. A raid on a Located Organized network
      reads "falls back to a loose ring".
1179. **Purge and the search.** Purge a network whose officials are unknown: Unexplained Leakage shrinks and the
      search moves 50. Once the search reaches 100 (or under Open Government and a Ministry of Intelligence within a
      few years) the ledger reads "is found to have bought officials" and Holdings show them.
1180. **The AI.** In an observer run to 1880, AI governments open task forces and prosecute; report how many of each
      the ledgers show, and whether any network is raided over and over.
1181. **Criminal justice.** Enact Rehabilitation-Focused Criminal Justice: Why It Exists shows "Criminal justice: -5"
      at the next refresh.

### The colonial hooks, step 1 (items 1182 to 1184; 2026-12-11)

1182. **The bar's lines.** As an empire with colonies (Britain or France about 1900) and Private Actors on, hover the
      Colonial Empire's stability bar: it lists Independence organizations and The colonial interest with their counts,
      and the panel's Why Stability Is Moving has a Private actors row whose figure is their sum.
1183. **The actors' lines.** A National organization whose people live in one of the colonies shows "Colonial Empire:
      −0.xx stability a month" on its page once Militant; a reactionary or cultural majority organization shows a
      positive line; a firm headquartered or seated in a colony shows one on its summary and details while it holds
      Favor. The figures match the bar's within a quarter.
1184. **Off and on.** Switch Private Actors off: at the next month both bar lines read 0. Back on: they return at the
      next quarter.

### Phase 3 step 3b: the network's own moves and its rare events (items 1185 to 1190; 2026-12-11)

1185. **The verbs.** Over ten years with a network, its ledger shows a line a year for its aim: "smuggles in a surge of
      contraband" (Expand the Market), "skims money from firms in its states" (Extort and Infiltrate). Bribes and
      laundering write no line the player sees; the debug ledger (or the AI probe's secret count) shows 879 and 881.
1186. **Skim Firms.** A firm headquartered in one of the network's states loses about 2% of its Funds in the year the
      network skims, and its Funds tally counts it as other spending; a firm elsewhere loses nothing.
1187. **Intimidate.** With a task force open on an Organized network at Heat 40 or more, the ledger reads "intimidates
      the task force's investigators" and the task force's months left drop by 6.
1188. **A Judge Killed.** With `set_variable` on an Armed, Located network (Heat 60, Enforcers), at its next turn the
      ledger reads "murders a judge", the Criminal Task Force modifier is gone, and te_crim.3 opens a day later with
      its picture. Reopen: a new task force opens and Court Under Guard is on the country. Let it rest: Cowed Courts.
1189. **The Ring Exposed and Power Vacuum.** `event te_crim.2` and `event te_crim.1` on a country with a network: both
      pictures show, the seat's name reads in Power Vacuum, and each option's tooltip gives its figures. Burying the
      report hides the Bought Officials again and the search reads 0 of 100.
1190. **The guard.** A second raid that breaks the network within ten years fires no second Power Vacuum.

### A firm's main building type (items 1191 to 1194; issue #2490, 2026-12-11)

`private_actors.md` § The Firm Record, "The main building type". The margin (`te_pa_main_margin`, 1.25) is a first
guess.

1191. **The page.** A firm's page shows "Main Building Type: <type>, making <good>" under its share; the hover names
      the same, and the concept's hover gives the margin as 25%.
1192. **Airbus.** A late game where Airbus owns more Aerospace Industry levels than Motor Industry: after its turn, its
      page reads Aerospace Industry, making Aeroplanes, and its Reach and Standing hovers read that good's tariff and
      price. A firm with no levels of its types yet (a newly founded one) reads its company's fixed
      type, Motor Industry for Airbus.
1193. **The goal keeps its goods.** A firm on Cheaper Inputs whose main type moves (build it another type's levels
      until it has a quarter more) keeps its goal's two inputs on its row until it changes goal; its page's main
      type moves at once.
1194. **The charter keeps its type.** Grant a firm a monopoly charter, then let its main type move: the company keeps
      the monopoly it was granted (the company's panel), and a law that forbids monopolies takes that one.

### The colonial hooks, step 2 (items 1195 to 1197; 2026-12-11)

1195. **The programmes' tooltips.** With colonies and Private Actors on, hover each programme row in the Colonial
      Empire panel: Investment names colonial firms for it; Assimilation names independence organizations against it;
      Garrison names colonial firms for it while an independence organization is Underground or Armed and against it
      otherwise, and independence organizations against it, then says each level adds 5 to their chance of Exposure. Investment's adds the faster Grievance fade.
1196. **The actors' side.** Raise Assimilation to 2: at the next turn of a Militant independence organization its
      Policies line shows the programme at about −1.33 and its Grievance rises. A colonial firm's Policies line shows
      Investment at +0.67 at level 1. The organization's Colonial Empire hover gives the Garrison's Exposure (5 a level)
      and Investment's fade at the levels running now, and its Exposure hover's figure moves by 5 a Garrison level.
1197. **The Garrison's switch.** In a country whose independence organization goes Underground, a colonial firm's
      Garrison stance turns from negative to positive (±1 × level / 3) within a quarter.

### The colonial hooks, step 2b (items 1198 to 1199; 2026-12-12)

1198. **The law tooltip.** As an empire with a firm headquartered in a colony, hover Colonial Exploitation and No
      Colonial Affairs in the law panel: the Firms block names that firm for the first and against the second; a
      firm based at home appears in neither.
1199. **An old save.** Load a save from before this change with a law petition or pledge running: it keeps its law
      (the numbering only appended laws 57 to 62), and the ledger names the same law.

### Phase 3 step 4a: a Criminal Network's eight privileges (items 1200 to 1208; 2026-12-11)

Numbered from 1200 to leave 1198 and 1199 to the colonial programmes' second list (PR 2548).

1200. **The Deals section.** A network's page shows Deals with eight tiles, each "Off" with its icon; hovering a tile
      shows its era name and figures; the popup's grant button names its upkeep and the Favor it earns. No raw key.
1201. **Grant and revoke.** Grant an Informal Truce: authority upkeep +50 on the country's breakdown, the tile reads
      "Covert", the ledger reads it, the network's Heat hover has a line "Our deals with it" at −20, and Rackets'
      ceiling hover a +10 line. Revoke: Grievance +3, Favor −30, the lines gone at its next turn.
1202. **Gates.** Hired Muscle greys out on a Loose Ring with the Organized line in its tooltip; Deniable Asset greys out
      without the Ministry of Intelligence. Grant each, then drop the stage or the law: at the network's next turn
      each lapses with its ledger line (908, 909).
1203. **Exposure.** Under Open Government (10%), with all eight held, within a few years at least one deal comes to
      light: its tile reads exposed, the ledger names it, and Scandal (legitimacy −5) is on the country until the
      date the modifier shows. An Informant Network's scandal ends sooner.
1204. **Informant Network.** With an Armed or Underground organization up, grant it: that organization's Grievance rises
      by 1 and its exposure hover shows the informants' line at +10 (+20 with the Ministry of Intelligence).
1205. **Political Machine Deal and Hired Muscle.** The country's modifiers list the machine's legitimacy (about one point
      per 10 Connections, at most 10) and Hired Muscle's Trade Unions' clout −10%; both are gone a month after revoking.
1206. **Leniency's upkeep.** Under Rehabilitation-Focused Criminal Justice the Leniency tile's upkeep reads 25, not 50.
1207. **The AI.** In an observer run, an AI country with an Organized network at Heat 60 or more grants it an Informal
      Truce, and none again within ten years; `error.log` names no `te_crim_pv` or `te_pa_pv_*_trc` key.
1208. **Across a rule-off.** Open a task force, switch Private Actors off for a year and back on: the page's months left
      read what they did when it went off, not a year less.

### The colonial hooks, step 3a: the neocolonial exit (items 1209 to 1211; 2026-12-12)

1209. **A release under Neocolonialism.** With Private Actors on, as an empire under Neocolonialism with a firm
      headquartered in a colony, release that colony from the Colonial Empire panel. The new country signs a
      neocolonial treaty with you (investment rights and trade privileges, 25 years); your ledger and the new
      country's read "keeps its property in <state> as a concession when the colony goes free", and the Abroad
      section shows the concession at strength 30 with basis Investment rights.
1210. **Without Neocolonialism.** The same release under Colonial Exploitation: the concession opens with no basis
      (no treaty is signed) and wears down over the following years; the firm's home holding ends at its next quarter.
1211. **A war of independence lost.** Lose a war of independence: no concession opens and no treaty is signed.

### Phase 3 step 4b: a Criminal Network's eight liabilities (items 1212 to 1218; 2026-12-12)

Numbered from 1212 to leave 1209 to 1211 to the colonial hooks' step 3a (PR 2550).

1212. **Imposing.** On a network's page, impose a Special Task Force: the Liabilities row's tile turns on, the ledger
      reads 910, Grievance rises by 1 and Favor falls; its upkeep reads 50 authority (25 under Intrusive Surveillance,
      75 under Strong Privacy Rights), and its Exposure hover lists "Its privileges and liabilities" at +15.
1213. **Burden.** With three liabilities imposed, the card's Burden reads their weight, and at the network's next turn
      its Grievance rises by the Burden line shown on the Grievance hover. Lifting one writes 918 to 925.
1214. **Exclusions.** With an Informal Truce granted, Militarized Crackdown greys out with its tooltip naming the truce;
      with a Protected Smuggling Corridor, Customs Inspection Regime greys out; and the reverse for both.
1215. **State modifiers.** Impose a Militarized Crackdown and a Customs Inspection Regime: within a month each state the
      network works carries "Militarized Crackdown" (turmoil effects +10%), and its coastal ones "Customs Inspection
      Regime" (port throughput −10%); both go a month after lifting.
1216. **Ceilings.** The Holdings hovers show the crackdown on Enforcers (−25), customs (−25) and the mandate (−10) on the
      Pipeline, and the commission (−20) on Bought Officials.
1217. **Prosecution.** With Witness Protection and a Conspiracy Statute imposed, Prosecute's tooltip shows a larger cut
      than without, and the network does not intimidate the task force; with the statute and known Bought Officials, a
      prosecution cuts them too.
1218. **Income.** Asset Forfeiture and the Anti-Money-Laundering Mandate together bring the income line to about
      0.64 of itself; a network lying low earns no Connections from laundering under the mandate, half under forfeiture.

### Phase 3 step 4c1: a Criminal Network's stall and Entitled's demand (items 1219 to 1222; 2026-12-12)

1219. **The stall.** With a network holding 15 or more Bought Officials, start enacting Dedicated Police (from Local
      Police): within a quarter the enactment takes a setback, and the network's Bought Officials fall by 5. While its
      officials are unknown the ledger shows no line; once known, the line reads "stalls <law> through officials it has
      bought". No second setback from it within a year.
1220. **Entitled's demand.** Grant an Informal Truce and a Political Machine Deal (Entrenchment 4): at the network's next
      turn "A Truce for Good" opens. Refuse: its Grievance +2 and Favor −20 on its page.
1221. **A permanent truce.** Concede instead: the Truce's Revoke greys out with its tooltip naming the permanent truce;
      the ledger reads "wins a permanent truce". Raid the network: the ledger reads "has its permanent truce broken by a
      raid" and the Truce ends.
1222. **No second demand.** After refusing, no new demand comes for ten years; `error.log` names no `te_crim.4` key.

### Phase 3 step 5: a Criminal Network and the regional blocs (items 1223 to 1226; 2026-12-12)

1223. **Wet states.** With a network working a state in a bloc that begins Non-Compliance, at the network's next quarter
      the Rackets and Pipeline ceiling hovers show "States under a regional bloc's Non-Compliance" above 0; after
      Federal Enforcement ends it, the line returns to 0 at the next quarter.
1224. **Local Police Control.** Grant Local Police Control to a bloc holding one of the network's states: the Bought
      Officials ceiling hover (once they are known) shows the regional blocs' line above 0.
1225. **Shield and allies.** A bloc of Standing under 30 holding one of its states lowers the Exposure hover's regional
      blocs line below 0; open a task force and at the next turn it reads 0 or above. A cooperative bloc of Standing
      60 or more raises it above 0, and the Raid button's cut grows.
1226. **No blocs.** In a country with no regional blocs all four lines read 0 and
      `error.log` names no `te_crim_bl` or `te_rb_b` key.

### The colonial hooks, step 3b: the war of independence (items 1227 to 1230; 2026-12-12)

1227. **The pool.** With Private Actors on, an empire under bar 40 with an Armed independence organization: the Colonial
      Empire bar's Private actors hover says an Armed one makes a declaration more likely; over an observer run such
      empires see declarations about twice as often (two Armed organizations at most count).
1228. **The pick.** With two colonies that could declare, the one in the Armed organization's homeland declares first.
1229. **Joining.** Fight the declaration: within a month the organization's ledger reads "joins its people's war of
      independence", its page shows In the Uprising, and the rebels carry Armed Wings at Our Side (+2.5% to +5% offense
      and defense for one organization).
1230. **The end.** Win the war: the organization is driven underground (line 447). Lose it, or let the talks end
      it: the organization stands down to Moderate with no armed wing and Grievance 0 (line 448).

### The cross-system plan, covert step: the Domestic Investigation (items 1231 to 1235; 2026-12-12)

1231. **Investigate.** On one of your firms' pages press Investigate: the page reads "Under our Domestic Investigation
      at priority 1", the hover's figure is 10 × your capacity × Tradecraft factors, and no ledger line is written.
      Press Investigate on an organization's page: the firm's line goes and the organization's comes, at the same
      priority.
1232. **Exposure.** On an organization under investigation, the Chance of Exposure hover's total rises by the page's
      figure (within the cap); on a criminal network, the Exposure hover shows an "Our Domestic Investigation" line
      after its next yearly turn.
1233. **Slots.** With the Covert Warfare entry running, Investigate fills one Operation Slot; Raise Priority fills one
      more and the investigation's row there shows priority 2. Without a free slot either button is grayed and says
      why; the step to 3 needs an Established agency. Lower Priority frees the slot at once. (2026-12-13: priority 1
      is no longer free.)
1234. **No agency.** Before the Covert Warfare entry opens, Investigate is grayed ("Our Covert Warfare journal entry is
      running"). If the entry ends with investigations running, the next month calls them all off.
1235. **AI.** In an observer run, an AI country with an Armed or Underground organization, or an Organized criminal
      network, shows an investigation on it (the country's `te_pa_di_p1` list) within a quarter.

### The cross-system plan, nukes step 1: the Anti-War organization and arms firms (items 1236 to 1240; 2026-12-12)

1236. **Stances.** With Private Actors on and an Anti-War Movement organization, run a funded program at High Alert:
      its page's Policies line lists Nuclear Weapons Program Funding −1, Holding Nuclear Weapons −1 and Nuclear Forces
      on High Alert −2, and its Grievance rises by 0.2 at its next yearly turn. An arms firm's Policies line shows the
      funding at +1.
1237. **System side.** The funding buttons' hover, the High Alert target's hover, No First Use's adoption, Dismantle's
      hover, the freeze article's effects and the ban treaty's terms each end with a "Private actors:" line naming the
      Anti-War organizations (and arms firms on the funding).
1238. **A strike.** Launch a first strike: the organization's Grievance rises by 2, its militancy hover's outrage term by
      10, and its ledger reads "is outraged by its government's nuclear strike". An answer to their strike gives half,
      with "condemns its government's nuclear answer to a strike".
1239. **An ultimatum.** Issue a public ultimatum, or make a private warning public: +1 Grievance, +5 outrage, the
      ledger's "protests its government's nuclear ultimatum", and the confirmation's hover says so. A private warning
      changes nothing.
1240. **The brief.** The next January's Year in Brief has a "Protests at nuclear strikes and ultimatums" line with
      the count.

### The cross-system plan, nukes step 2: UN ballots and domestic pressure (items 1241 to 1244; 2026-12-12)

1241. **A ballot.** With Private Actors on and an Anti-War organization, vote for a ceasefire resolution: the ballot's
      hover has a "Private actors:" line naming it as for, and it gains 6 Favor with the ledger line for a vote it
      wanted. Vote against an arms embargo instead: it gains 0.5 Grievance and the line for a vote it opposed.
1242. **Firms.** A fossil-fuel firm gains Grievance when you vote for a climate resolution; a colonial firm when you
      vote for decolonization. A veto counts as a vote against.
1243. **The lean.** The chamber's position hover for your lean has an "our private actors at home" term on a topic your actors
      care about (up to ±20), and the Recorded Ballot's reasons count it. With the rule off the term is absent or 0.
1244. **The brief.** The next January's Year in Brief has a "Reactions to the government's votes at the United Nations" line with the count.

### The cross-system plan, nukes step 3: UN sanctions and concessions (items 1245 to 1247; 2026-12-12)

1245. **Trouble.** With Private Actors on, have a firm hold a concession in a country the UN then sanctions: its
      Trouble rises by 20 at the next quarter (10 if a veto left only voluntary measures), and falls back once the
      sanctions are lifted. Both countries' ledgers read "has its concession in <state> troubled by UN sanctions".
1246. **The lean.** Before the vote, the chamber's "our private actors at home" term for the firm's country reads −5 for
      each such concession, at most −20. The target's notice says foreign concessions in its states face more Trouble.
1247. **The brief.** The next January's Year in Brief has a "Concessions troubled by UN sanctions" line with the count.

### Multilingual Federalism weakens the culture term (items 1248 to 1250; 2026-12-12)

The owner, 2026-12-12: the law was too weak, so a state of other cultures adds half as much to Regional Diversity under
it (`div_cult_multilingual` 0.5). The faith term and the economic profile are untouched.

1248. **The law's tooltip.** Multilingual Federalism's tooltip lists "Regional Diversity from Other Cultures −50%", in
      green, beside its other lines; no other law shows it.
1249. **The figure moves within the month.** In a country with incorporated states of other cultures (Austria in
      1836), enact Multilingual Federalism by console: by the next month's tick the card's Other cultures term is
      halved and its line reads "(N less under Multilingual Federalism)", the score falls by N and the drag follows.
      Repeal it: within the month the term returns and the note is gone.
1250. **Outlying states.** A state that was over 50 mostly through the culture term (0.4 of it) can drop out of the
      outlying states, and the three most unlike states' hovers show a culture line of 20, not 40.

### The cross-system plan, nukes step 4: loose-warhead plots carried by actors (items 1251 to 1253; 2026-12-12)

1251. **The gate.** With Private Actors on and warheads loose, a country with an Armed Vanguard organization or an Armed
      Criminal Network can draw a nuclear terror plot; one without either never does. That actor's page shows "Could
      carry a loose-warhead plot" with its hover.
1252. **The foil.** Put the carrier under the Domestic Investigation (or Locate the network with a Task Force): the
      seizure chance rises by 25 (at most 75).
1253. **The record.** After a plot, the carrier's ledger reads "sets off a stolen nuclear device" or "has its stolen
      nuclear device seized by the security services", and the next Year in Brief counts it under "Loose-warhead plots
      carried by private actors".

### The cross-system plan, foreign backing PR 1: Fund a Foreign Organization (items 1254 to 1259; 2026-12-12)

1254. **Launch from the lens.** With Private Actors and Covert Warfare on and the covert entry open, "Covert: Fund a
      Foreign Organization" on a country that holds an organization launches; the Covert tab's row reads "Funding:
      the organization of the <movement>" (the best-aligned one: a movement your political model raises abroad
      first). A country with no organization greys the action with its reason.
1255. **Choose Organization.** On the row, Choose Organization opens Organizations Abroad on the target; Fund on
      another organization there names it and the operation is Preparatory again (replaced Another Organization's
      cycle, 2026-12-13).
1256. **The money.** Once Establishing, the funded organization's Funds take money from abroad at its next quarter
      (about 0.025% of its country's GDP a year at priority 1), its militancy hover shows "Money from abroad" (+3 at
      priority 1 establishing, at most +12), and its page (played as the host) reads "Unexplained income".
1257. **Caught and watched.** As the host, catch the operation and let it run: the organization's page names the backer
      ("Funded by <country>") and its ledger reads "is found to be funded by <country>".
1258. **Exposed.** Burn the operation (or let the host expose it): the host's ledger reads "is exposed as funded by
      <country>", the page notes "Exposed as foreign-backed, for 120 more months", and the money and the militancy term
      are gone by the next quarter.
1259. **The AI.** In an observer game with both rules on, an AI at war with or rivaling a country that holds an
      aligned organization launches the operation now and then; the target's organization shows the unexplained income.

### The cross-system plan, foreign backing PR 2: Undermine a Foreign Organization (items 1260 to 1265; 2026-12-12)

1260. **Launch from the lens.** "Covert: Undermine a Foreign Organization" on a country that holds an organization
      launches; the row reads "Undermining: the organization of the <movement>" (one your political model stands
      against, or an independence organization in your own subject, first). An organization you fund is never named,
      and Fund a Foreign Organization never names one you undermine.
1261. **Choose Organization.** As for funding: Undermine on another organization there, Preparatory again.
1262. **The drain and the pressure.** Once Establishing, the organization's Funds fall at its next quarter (about
      0.025% of its country's GDP a year at priority 1, never below 0), its open body (or its network, once
      Underground) shows 5 more rivals' pressure a quarter at priority 1, and as the host its page reads "Unexplained
      losses".
1263. **Exposure chance.** While it runs, the organization's secrets are found more often (its exposure chance is
      5 higher at priority 1 establishing, at most 20).
1264. **Caught.** As the host, catch and watch it: the page reads "Undermined by <country>" and the ledger "finds
      <country> working against it". Expose it instead: the ledger reads "catches <country> working against it", the
      organization's outrage is 10 higher and its Grievance 1 higher, and the drain stops by the next quarter.
1265. **The AI.** In an observer game, an overlord with an independence organization in its subject, or a rival of a
      country whose movement its model stands against, launches it now and then.

### The cross-system plan, foreign backing PR 3: the hegemon's open backing and Bar Foreign Funding (items 1266 to 1271; 2026-12-12)

1266. **The programme.** With the Private Actors rule on and the Ministry of Culture, the Cultural Hegemony panel shows
      a fifth row, "Sponsor Kindred Organizations", with Begin and End; its hover counts the organizations backed. With
      the rule off it can't begin, and a running one stops costing money.
1267. **Open backing.** As the leading cultural power running it, at a trailing country's next quarter each of its
      organizations whose movement your political model raises gains Funds (about 0.0125% of that country's GDP a
      year per benchmark step); its page reads "Backed openly by <country>: <amount> a year". Lose first place or end
      the programme, and the line goes at the next quarter.
1268. **Not for the banned.** An organization under Proscription or Asset Freeze shows no open backing.
1269. **Bar Foreign Funding.** As the host, the button sits after Prosecute while the line shows. Pressing it: the line
      goes, the page notes the bar's years left, legitimacy is 5 lower and fades over two years, each Reform league
      organization's Grievance is 1 higher, relations with the hegemon drop by 10, and the ledger names the hegemon.
      No open backing returns for ten years.
1270. **Rule off and on.** Switch Private Actors off and on: the backlash modifier is gone, and the bar has as many
      years left as before.
1271. **The AI.** In an observer game, the leading cultural power with a surplus begins the programme, and ends it
      once it loses first place.

### The cross-system plan, foreign backing PR 4: the mark's costs, the AI host and the Year in Brief (items 1272 to 1276; 2026-12-12)

1272. **A cheaper ban.** Expose a Fund a Foreign Organization against your own organization (or use the console to
      mark it), then Proscribe it: the hover says it costs half; its group's approval, its Favor and the ban's
      legitimacy each show half of an unmarked ban's.
1273. **A cheaper freeze.** Impose an Asset Freeze on a marked organization: Grievance +0.5, half the Favor loss and
      half the approval.
1274. **Ending open backing by force.** Proscribe or freeze an organization with "Backed openly by <country>": the
      line goes at once, and the cost matches Bar Foreign Funding's (legitimacy, Reform league grievance,
      relations), with no ten-year bar.
1275. **The AI host.** In an observer game, an AI with a Militant marked organization of a marginal group bans it;
      one whose rival leads world culture with Sponsor Kindred Organizations bars that backing of a Militant
      organization.
1276. **The Year in Brief.** After a January in which a backing was exposed, caught or barred, the brief has a line
      "Foreign backing of organizations found or barred: N".

### The tab redesign, PR 1: one theme a column (items 1277 to 1279; 2026-12-12)

1277. **The columns.** Full screen, column 1 reads the overview, the petition box (while one runs), What Our Firms
      Want, the Year in Brief and Standing Orders; column 2 Firms, then Movements and Other Actors while each has a
      row; column 3 Politics, Abroad and the Ledger. Side panel, the same order in one column.
1278. **What Our Firms Want.** Hidden while no firm wants anything; its header and count appear once one does.
1279. **Regional Diversity.** No card on the Private Actors tab; the National Politics tab's card still shows the
      score, the outlying states, each law's figure, the relief and the drag.

### The tab redesign, PR 2: the compact rows (items 1280 to 1283; 2026-12-12)

1280. **A firm's row.** Its name reads in full on one line (Hudson's Bay Company shrinks rather than elides); the
      posture's icon and word over "Favor N"; the power icon and Market Power (a dash before its first turn); the
      goal over one line of holding icons; no currency bars. Each hover reads, the goal cell's with the reason.
1281. **An organization's row.** Its name on one line with Banned, Recognized or Pledge under it while one stands;
      posture over Favor in the same column as the firms'; stage over militancy ("In the Uprising" shrinks, not
      elides); its aim over its holdings' icons, each hover the holding's strength.
1282. **A bare movement's row** (the debug host): its condition over its dues in the wide cell.
1283. **National Info.** Another country's rows draw with every hover and no line that speaks as "we".

### The tab redesign, PR 3: the expanded cards and one switch (items 1284 to 1287; 2026-12-12)

1284. **One switch.** Expanded at the Firms heading turns the Movements section to cards too, and Compact turns both
      back; the choice holds while the game runs.
1285. **A firm's card.** The name on one line of 270 beside the posture's icon (its word on the hover) and Favor;
      Market Power, Boldness and Grievance ("None" at 0) on the strip under it; the goal and its reason on two lines,
      or the goal alone while it has none; Funds in money with no bar, Connections and Standing over slim bars; no
      "No Holdings" line for a firm without holdings.
1286. **An organization's card.** The same head; stage, militancy, support and Grievance; "Aim:" with its concept
      link; its holdings as chips with their strength. A bare movement shows its condition and dues in the strip.
1287. **National Info.** Another country's cards draw with every hover and no line that speaks as "we".

### The tab redesign, PR 4: the overview for every actor (items 1288 to 1290; 2026-12-12)

1288. **Organizations.** With an organization founded, the overview's line reads "Organizations: N, the furthest
      <stage>, Militancy up to M", the stage in its row's color, matching the highest stage and militancy in the
      Movements rows; it is absent in a country with none.
1289. **No firm yet.** A country with movements but no firm shows the movement line under the "no firm" note.
1290. **Other actors.** The debug container host's line counts its actors; National Info shows both lines with
      their hovers.

### The tab redesign, PR 5: the quiet third column (items 1291 to 1293; 2026-12-12)

1291. **Politics, idle.** Early in a game with no law being enacted, no petition and no firm money in politics, the
      section is its heading and one line; enacting a law brings the full section back that month.
1292. **Abroad, idle.** With no concession either way, the section is its heading ("0 here, 0 abroad") and one line;
      the first concession brings the two lists back after the quarter's refresh.
1293. **National Info.** Another country's quiet sections read the same, with their hovers.

### The polish brief, PR 1: sorted, foldable rosters (items 1294 to 1296; 2026-12-12)

1294. **Order.** After a monthly pulse the Firms list runs from the highest Market Power down (two at the same Market
      Power, the richer first), Movements from the highest support down, and Other Actors from the bloc with the
      largest share of the weight down; a firm founded mid-month sits last until the next pulse.
1295. **Folding.** The arrow at each of the three headings folds its list to the heading and opens it again, in both
      views; Show All stays hidden while its list is folded, and the other lists are left as they were.
1296. **Expanded.** With Expanded on and Firms folded, Movements and Other Actors follow straight under the Firms
      heading.

### The polish brief, PR 2: Regional Blocs on the tab (items 1297 to 1301; 2026-12-12)

1297. **Sections.** With blocs, the tab shows "Regional Blocs" and its count; with a criminal network, a separate
      "Criminal Networks" section after it. No "Other Actors" heading remains, and the debug actor shows in neither.
1298. **A bloc's row.** Compact: the name over two lines, the posture icon and word over "Favor: N", "Regional Leverage:
      N" over "Weight: N%", the aim with its law under it in grey when it names one; every cell has a hover, and there
      are no unlabeled bars.
1299. **A network's row.** Its stage over "Heat: N", and its aim.
1300. **Expanded.** The Expanded switch turns both sections to cards (head, strip, aim, Funds, Connections and
      Standing), and Compact turns them back.
1301. **Overview.** The overview's last lines read "Regional Blocs: N (highest Leverage: X)", X matching the highest
      bloc row, and "Criminal networks: N" while a network exists.

### The polish brief, PR 3: names and aims that fit (items 1302 to 1304; 2026-12-12)

1302. **Firm names.** A long firm name ("Paper Corporation of Eastern Thrace") wraps to two lines in the compact row
      with no word cut, and the row stays 44 tall.
1303. **Organization names.** An organization with no chips wraps its name to two lines; one with chips (Banned,
      Recognized, ...) keeps its name on one line over them.
1304. **Aims.** An organization pressing a law reads "Demand: <Law>" in its row, the law legible (shrunk, not cut, for
      most laws); "Demand" opens the aim's concept.

### The polish brief, PR 4: What Our Actors Want (items 1305 to 1307; 2026-12-12)

1305. **Heading.** The column-1 section reads "What Our Actors Want", its count the firms that want something plus
      the organizations and blocs pressing an aim; it shows while any of them does, even with no firm wanting anything.
1306. **Organizations and blocs.** Under the firms, each organization pressing an aim other than Defend Its Own, then
      each bloc pressing an aim, appears by its own name with an arrow to its page and its "Aim:" line, its hover saying
      where it is answered.
1307. **National Info.** The section stays on our own tab only.

### The polish brief, PR 5: one name for each actor (items 1308 to 1311; 2026-12-13)

1308. **Bloc names.** In a country with several blocs (the 1836 USA, Brazil, Russia), no two blocs share a name on the
      tab, the window's list or their pages, the year of the first redraw and after; a lighter bloc whose name a heavier
      one took is named for its seat.
1309. **Organization in the window.** A movement whose organization has formed is listed at the window's left by the
      organization's name, and its page's header names the organization, its hover saying which movement it speaks for.
1310. **Movement link.** Under that header, "Movement: <name>" opens the movement's own panel; the Organization
      section no longer repeats the name.
1311. **Ledger and demands.** The ledger's lines and What Our Actors Want name the organization the same way.

### The polish brief, PR 6: the window's order and no Favor in the headers (items 1312 to 1315; 2026-12-13)

1312. **Order.** The window's left list reads Firms, then Organizations ("Organizations" and its count on one line),
      then Regional Blocs, then Criminal Networks, each heading only while the country has one of its kind.
1313. **Blocs and networks apart.** A criminal network is listed under Criminal Networks alone, a bloc under Regional
      Blocs alone, and each still opens its own page.
1314. **Firm summary.** A firm page's summary starts with its cartel line; Favor is in its currencies only.
1315. **Organization and bloc headers.** Neither header shows a Favor meter; the organization's Requests heading still
      reads "Favor: X", and each page's currencies show Favor in full.

### The polish brief, PR 7: the bloc page in three columns (items 1316 to 1322; 2026-12-13)

1316. **Columns.** A bloc's page reads: left, its name, then Favor, Tolerate and Restrain under it, Currencies,
      Holdings and What It Does to Us; middle, Defiance and the Capital (its three actions) and the directive at the
      top, then Regional Leverage and aim, Public Money, Politics, What Holds It Together and States; right,
      Privileges and Liabilities and Recent. Nothing overlaps at 1920 × 1080 and the middle and right start level.
1317. **Posture buttons.** They set the posture as before, grayed for the one in force, and are hidden on a foreign
      country's bloc and for an observer.
1318. **States table.** The heading folds; the columns State, Weight, Pays/Gets, Pull and Turmoil line up under their
      heads; the anchor reads "(anchor)"; the heaviest state is first; Weight adds up to about 100% over the rows.
1319. **Figures.** Pays/Gets matches the state's taxes less its government spending on the state's own Budget, signed;
      Pull is the sum of the four terms on the row's hover; Turmoil matches the state panel's, a month behind at most.
1320. **Rows.** A click opens the state, hovering highlights it on the map, a right click opens its menu.
1321. **Old save.** On a save from before this change, Weight and Pull read 0 until the next yearly redraw and
      Turmoil until the next month; nothing errors.
1322. **Single-state bloc.** A bloc of one state shows "Single-state bloc" under What Holds It Together, with its
      hover, in place of "Its states' pull" and "What holds it most"; Public Money has no note under it.

### The final polish, PR A: column 1's order and the wants list (items 1323 to 1325; 2026-12-13)

1323. **Order.** Column 1 reads the overview, the petition box, the Year in Brief, Standing Orders, then What Our
      Actors Want; opening a long wants list leaves the brief and Standing Orders where they were.
1324. **No Ask.** A firm's line in What Our Actors Want has its arrow alone; the state card's Ask a Firm section still
      asks for holdings.
1325. **Icons.** Each line shows its actor's small icon: a firm its company type's, an organization its movement's
      picture, a bloc a placeholder icon (the art pass replaces it); the names still wrap to two lines.

### The final polish, PR B: the overview's cross-actor 2 x 2 (items 1326 to 1329; 2026-12-13)

1326. **Boxes.** The overview shows Firms (count, Prospering, Failing), Market Power (the concept link, "Top: N,
      <firm>", "Goal: <goal>"), Organizations (count and furthest stage, Militancy) and Regional Blocs (count, Top
      Leverage), two to a row, nothing elided at 1920 × 1080 but a long firm name, which shrinks first.
1327. **Hovers.** Each box's hover says what it counts; Market Power's gives the firm's and the goal's both.
1328. **Lines.** Investment Reduction and Firm Research stay under the boxes; a criminal network's line shows while
      the country has one.
1329. **No firms.** A country with organizations or blocs but no firm shows the grid (Firms: 0) without the two firm
      lines; a country with no actor at all shows "No firms."

### The final polish, PR C: rows that fit, rosters in order (items 1330 to 1334; 2026-12-13)

1330. **Bloc rows.** A bloc's compact row reads "Leverage: N" over its weight, the number whole, and its aim short
      ("Autonomy", "Development", "Alignment", "Fiscal Share") over the law; the expanded card reads "Leverage: N" too.
      The page and the hovers keep "Regional Leverage" and the aims' full names.
1331. **Organization rows.** An organization demanding a law reads "Demand" with its holdings' icons beside it, and the
      law under it at full size; any other aim reads as before over its holdings. Four holdings at once still fit.
1332. **Order after a month.** Load a save, let one month pass: Firms run highest Market Power first (ties by Funds),
      Organizations by support, Regional Blocs by weight, each descending.
1333. **Self-check.** `debug.log` carries `TE_SELF_CHECK OK pa_rows_sort` once a game (see Self-checks).
1334. **A new actor.** A firm or bloc that appears mid-month joins the end of its roster and takes its place at the
      next month.

### Five rows a section (final polish, PR D)

1335. **Firms capped.** With six or more firms, Compact and Expanded each show five, with **Show All (N)** under them,
      N the firm count; it opens the rest and reads Show Fewer. With five or fewer there is no button.
1336. **Organizations.** The same with six or more organizations, the button reading **Show All (N)**.
1337. **Fold.** Folding a section hides its Show All too; unfolding brings back the state it had.

### Several Domestic Investigations at once (items 1338 to 1342; 2026-12-13)

1338. **Two at once.** Investigate a firm, then an organization: both pages read "Under our Domestic Investigation at
      priority 1", each fills one Operation Slot, and each figure is what it would be alone (the spread's divisor is
      1 for now). Investigate's hover gives no spread warning.
1339. **The Covert tab.** The Operations section lists both under "Domestic Investigations: 2 running", each with its
      figure (the page's hover on it), its priority steps and Call Off. Raise one to 2: Operation Slots fills one more, the
      heading's slot count reads 3.
1340. **The picker.** Add an Investigation lists every firm, organization and criminal network of yours not under
      investigation (no bare movement, no regional bloc); Investigate on one adds it, and it leaves the list.
1341. **Call Off.** Calling one off from either place frees its slots within the click; the other's figure is unchanged.
1342. **Old save.** Load a save made before this build with an investigation running: after the first month it shows
      in the Covert tab at its old priority.

### Organizations Abroad: Fund and Undermine from a foreign organization (items 1343 to 1347; 2026-12-13)

1343. **The way in.** With Covert Warfare and Private Actors on, open a rival's National Info, its Private Actors tab:
      each organization's row (compact and expanded) shows the covert icon where our own rows have the arrow; a bare
      movement's row shows none. The click opens Organizations Abroad on that country, the organization's line marked.
1344. **Fund.** Press Fund on one: its hover lists the operation's requirements and its upkeep, as the diplomacy
      lens's Fund a Foreign Organization does. A Fund a Foreign Organization operation appears in the Covert tab
      naming that organization, Preparatory, and the line reads "We fund it". Influence falls by the pact's cost.
1345. **Switch.** Press Fund on another organization there: the operation names it and is Preparatory again; the
      first's line loses "We fund it". Fund on the one already funded is greyed and says why.
1346. **Undermine.** Undermine on an organization we fund is greyed; on another, it starts Undermine a Foreign
      Organization there, and the line reads "We undermine it".
1347. **From the Covert tab.** Choose Organization on either operation's row opens the same list for its target.

### The protection pledge and pledge entries for every promise (items 1348 to 1362; 2026-12-13)

Back in a country now pledges the firm a Corporate Concessions treaty within five years; the article protects its
concessions; investment-rights and protection pledges get journal entries like the law pledge
(`docs/superpowers/specs/2026-12-13-pa-pledges-abroad-design.md`; private_actors.md § Pulled Abroad, "The protection
pledge", and § Politics at Home, "The pledge's journal entry").

1348. **Back's gate.** With a country that has not researched Corporate Charters, a petition for protection in a
      country shows Back greyed with the reason; on the frontier it is not greyed. `te_pa.140`'s description states
      Back's terms (Involvement, Trouble, relations, the treaty within five years).
1349. **The entry.** Back a firm: within a month "Pledge: A Protected Concession" appears, naming the firm, the state,
      the country to sign the treaty and the months left (about 60), with Announce Delay and Demand the Treaty. Check
      that both buttons show (vanilla's `je_law_imposition` lists two, `00_impose_law.txt`; this row checks ours).
      The title's kind renders for each kind (law, investment rights, protection), and `error.log` holds no burst of
      `te_pa_pje_kind_name` lines (a custom-loc title like the Banking Cycle's; fallback: a fixed title).
1350. **Kept by a treaty.** Propose the Corporate Concessions article naming the firm to the grantor in the treaty
      screen; once it is in force, the entry concludes Kept within a month, both ledgers have line 135, the firm's
      Connections and Favor rise.
1351. **The grantor without Corporate Charters.** Propose the article to a country that has not researched Corporate
      Charters (we have it). Say whether the treaty screen offers and ratifies it. If it doesn't, Back must also be
      greyed where the grantor lacks it (spec § 12's fallback): file it.
1352. **Demand the Treaty.** Press it: a play against the grantor whose primary demand is the article for the firm
      starts (self-check `cc_demand_play`); the article's war goal shows its infamy halved. Say whether vanilla's
      money-transfer goal sits beside it. The next month both ledgers have line 151, and a player grantor gets the
      notice naming who pressed and why. The button greys with "No demand of ours for this pledge is already under way" unmet
      until the next month, and with its reasons while either side is at war or in another play.
1353. **The deadline passes.** Let the five years run out with no treaty: `te_pa.143` ("A Pledge Falls Due") fires,
      naming the entry; the entry's text turns to the 24 months to move against the grantor. Six months before, the
      notice "Protection Pledged to … Falls Due" came once.
1354. **Expelled, driven out, nationalized.** For each, with a pledge running: `te_pa.143`'s description and flavor
      match the cause; for a drive-out its first option names a humiliation of the rival firm's home and the
      halved infamy, otherwise a play for the article.
1355. **Honored.** Press a play in the avenge clock and lose it or settle without the treaty: line 151 and the play
      notice naming who pressed and against whom, the entry reads that the play is under way, and at its end the entry
      concludes Honored (white), line 136, no Favor.
1356. **Broken.** Let the avenge clock run out: "Broken Pledge Abroad", every firm's Connections −5, the notice, the
      entry concludes failed, line 152.
1357. **Lapsed.** With a pledge in its treaty clock, the state changes hands (a war or a release): the entry ends
      without an outcome, line 137, no cost.
1358. **The treaty protects.** As the grantor, with the article in force for a foreign firm: Expel is greyed naming the
      treaty; a rival's contest takes half and leaves the concession standing. An expulsion declared before signing
      ends at the next month (line 132).
1359. **Investment rights.** Grant a firm's petition for investment rights: "Pledge: Investment Rights" appears with the
      state, the grantor and the months left; Announce Delay moves it 36 months and halves the Connections and Favor
      a kept pledge gives.
1360. **A subject host.** Back a concession in a puppet's state: the entry names the puppet's overlord as the country to
      sign; an article from the overlord keeps it.
1361. **AI homes.** In a long game, AI governments back protection petitions only with Corporate Charters and where they
      can sign or would press; an AI home with an AI host signs the article from script (line 135 follows a month later).
1362. **Old save.** Load a save made before this build with a redress running: it is dropped without error, and
      `error.log` names none of its old variables.

### The protection pledge's follow-ups (items 1363 to 1366; 2026-12-13)

1363. **A subject expels.** Back a concession in a puppet's state, then have the puppet expel it: `te_pa.143` reads
      "<puppet> has expelled …" and names the overlord as the country our claim lies with; the entry, Press and Demand
      the Treaty all deal with the overlord, and the play's war goal is the overlord's Corporate Concessions article at
      half infamy. The same for a nationalization by the puppet.
1364. **Kept after a drive-out.** Let a rival firm drive a pledged concession out, then get the Corporate Concessions
      article from the state's owner: line 135 is in our ledger and the owner's, not the rival's home's.
1365. **The taker annexed.** Move against the taker (phase 3) and annex it in that war: the pledge ends Honored (136
      in our ledger only), not lapsed. A taker annexed by a third country before we move still lapses (137).
1366. **Favored without Corporate Charters.** With a firm Favored and Corporate Charters not yet researched, let a
      protection petition in a country run to its default: the default's tooltip says we favor the firm but stand
      aside, and the firm stands aside.

### Directed Privatization (items 1367 to 1372; 2026-12-14)

1367. **The popup.** On a domestic firm's page, click Privatize: a popup over the window lists each building of the
      firm's types where the government owns levels, with its icon, the state and the government's levels; none with a
      level queued, none under Cooperative Ownership. Picking a row lights it and shows the terms, the levels and the
      preview; Cancel, Escape and a click outside close it, and the window's own close buttons hide meanwhile.
1368. **Sell.** On a firm with Funds above its year's upkeep, pick a site, Sell, a number of levels, and Confirm: the
      popup closes, the government's count falls by that number and the firm's rises by it, the level, staff and
      production method stay; the treasury and the firm's Funds move by the preview's sum, which its page shows under
      Buildings; ledger line 260 names the building, the state and the levels.
1369. **Discount and Grant.** The same at half the price (line 261) and at no price (line 262); Favor rises by the
      preview's figure, and Grant's by at most 30. The - and + change the levels (shift five, ctrl to an end) and the
      preview follows.
1370. **Short of Funds.** With Funds below a level's price above the reserve, Sell and Discount allow 0 levels and
      Confirm grays with the reason; Grant still works.
1371. **A shared building.** Privatize part of a building the government shares with another owner: the other owner's
      levels are untouched, and `TE_SELF_CHECK OK pa_privatize_transfer` comes with the first transfer.
1372. **The cap and the treasury's limit.** A building with 100 or more levels in domestic private hands is not
      offered. With the treasury at its gold reserve limit, the preview shows the investment pool's part, and the pool
      rises by it after Confirm.
1380. **A Grant, and the days after** (the owner's crash of 2026-12-15). Grant every government level of a building
      the firm holds none of, then a second building, and unpause for a week: Favor rises at once, the ledger gains a
      262 line, the list drops the building, and the game runs on. Where another government owns levels in one of our
      states, those levels are not offered; a `TE_PA_PZ_NO_BLOCK` line in `debug.log` means a list offered levels our
      government had no block for (nothing moved, one level left to the government): note the building.
1381. **Price, buttons and Favor against the Funds cap** (the owner, 2026-12-15). The popup's footer reads Cancel, then
      Confirm on the right. A Power Plants level (400 construction points) is priced at £100K (250 a point), in any year.
      Grant levels worth a firm's whole Funds cap (its page's Funds hover): the preview and the Favor earned are about 30;
      Discount on the same levels earns half. Two grants of 6 levels earn what one of 12 does. A large firm late in the
      game earns little a level; a small early one much more.
1382. **Several buildings, All, and the terms kept** (the owner, 2026-12-15). Click two rows: both light, each shows
      ", handing over N"; click one again and it drops. Choose All lights every row and becomes Clear All. On Sell with
      Funds for only some levels, the levels fill the rows in list order and stop where the Funds do; the preview's
      total matches the rows'. Confirm: each building's ledger line, the Funds and treasury moved by the preview's sums,
      and the list made again once. Pick Grant, close, open the popup again and pick a building: Grant is still chosen
      (or the first terms the firm can afford, if Grant is not open).
1383. **Blocked buildings shown** (the owner, 2026-12-15). A building of the firm's types with a level queued for
      construction is listed grayed, its row ending "can't be offered", and its hover names the queued levels; it
      can't be picked and Choose All skips it. When the queue empties and the list is opened again, it can be picked.

### Build Works (items 1373 to 1379; 2026-12-14)

1373. **A works begins.** With a Dominance firm holding Funds above its upkeep and the pool full, wait for its turn: ledger
      line 263 names the building, the state, the cost and the months; its Funds fell by a tenth of the cost and the pool
      by nine tenths (no more than half the pool); its page shows "Works under way" with the months left.
1374. **The headquarters' purchase.** Under Free Market Construction, open the headquarters: "Works: Construction Bought"
      and "Works: Investment Returned"; its construction input and its Works Investment output, priced so its profit
      moves by little; `TE_SELF_CHECK pa_works_hq_input` a month on. The construction good's market shows the demand.
1375. **The level stands.** At the works' end: line 264, one more level of the building, the firm's own (its
      headquarters' count up one), the rest of the building's owners unchanged; `TE_SELF_CHECK OK pa_works_place`.
1376. **Abroad.** A firm seeking Security Abroad builds only in its concessions' states; the level is its own, its home's
      investors counted.
1377. **A stop.** Let the works' state change hands (release it, or lose it in a war): line 265 with the sum back, the
      Funds and the pool up by the unspent share, the headquarters' modifiers gone.
1378. **Rule off.** Switch the rule off with works under way: each stops (265), the money back; switched on, the firm's wait
      is what it was.
1379. **Direct construction.** With Free Market Construction off, the works run with no headquarters modifiers and place the
      level at the end.

### Creative firms and the Intellectual Property laws (items 1380 to 1383; 2026-12-16)

1380. **The creative sector.** In a country with Disney, Universal or a generic entertainment company, enact Minimal IP
      Protection: the firm's law at stake becomes an Intellectual Property law (its stance on Minimal −2), and its
      page's Politics section names Strict IP Protection as the law it wants once that law is open.
1381. **The throughput lines.** Under Strict IP Protection an art academy's and a media headquarters' throughput
      breakdown shows the law at +10%; Traditional +5%, Creative Commons −5%, Minimal IP Protection −10%.
1382. **Creative Commons.** Its tooltip lists cultural pull +10% and education access +5%, no art academy bonus; Cultural
      Hegemony's breakdown shows the pull multiplier. A firm with a laboratory keeps its laboratory modifier under it.
1383. **Open Source Innovation.** A laboratory's modifier shows nothing, and a creative firm without a laboratory holds
      no stance on it.

### Entitlement counts size (items 1384 to 1386; 2026-12-16)

The owner, 2026-12-16: a weak firm and one that dominates the economy should not act equally entitled. The Entitled line
now reads Entitlement, Entrenchment times the actor's size (`te_pa_pv_entitle_value`; size `te_pa_pv_size_factor_value`,
a firm's share of the country's building levels over 2%, an organization's support over 10%, held to 0.5-2).

1384. **A dominant firm.** Take the firm with the largest share of a country's buildings (4% or more: size 2) and give it a
      single weight-2 privilege (a Charter or a National Champion naming). Its card reads Entrenchment 2 and, below it,
      Entitled in red; the Entrenchment hover prints its size as 2.00. Before the grant, the picker's popup for that
      privilege shows the Entitled row.
1385. **A small firm.** A firm under 1% of the buildings (size 0.5) holding two weight-2 privileges reads Entrenchment 4
      and no Entitled line, and the picker shows no Entitled row for a third grant.
1386. **The AI.** In an AI country after a few decades, no firm or organization shows the Entitled line, and its largest
      firms hold at most one weight-1 privilege each (the AI's cap is 3 divided by size).

### The grant popup restyled (items 1387 to 1390; 2026-12-17)

The owner, 2026-12-17: the Privileges and Liabilities popup should read more like vanilla's confirmation popups.

1387. **Headers.** Open any privilege's popup: its parts read On Grant, While in Force and Over Time (a held one's, On Revoke;
      a liability's, On Lift and In Either Case). No raw key.
1388. **Signed figures.** Legal Recognition, not held: Militancy reads a green -15, Open body ceiling a green +10 and
      Target Standing a green +15, with no "higher" or "lower" left. Limited Liability's Boldness reads a red +20.
1389. **Revoke cost.** On an organization whose interest group would lose no approval, the Revoke cost row reads its
      Grievance in red, its Favor in red and "0 approval" uncolored.
1390. **Buttons.** Cancel sits to the left of the Grant (Revoke, Lift) button, plain beside the gold-framed one, and
      closes the popup; nothing is left at the foot of the popup. On another country's actor, or as an observer, Cancel
      shows alone, centred.

### Who resents a grant, named (items 1391 to 1394; 2026-12-17)

The owner, 2026-12-17: the popup's Resented by row should name the groups, not describe them. Where the resenters are
found live (an organization's Demand's opponents in government; the groups hostile to business), the row lists each
group by name through `te_pa_resent_<dem|biz>_<ig|any>_sgui`, read-only scripted GUIs never executed. Not yet seen in
game: an `IsShown` with an interest group added as a saved scope (`InterestGroup.MakeScope`), and a trigger's `$MV$`
given as `te_pa_row.var:te_pa_r_firm`.

1391. **An organization's privilege.** Core Public Funding for an organization whose Demand some governing group
      opposes: Resented by lists each such governing group, one a line, and its hover says the rule. A group out of
      government that opposes it is not listed.
1392. **None.** The same with no governing group opposed: the row reads None at present.
1393. **A firm's privilege.** Council Seat: the row lists the Trade Unions and any group led by a socialist leader.
1394. **Funds.** Core Public Funding's Funds row reads a green +50% and, in brackets, the same weekly sum as the
      Payments to it row.

## Privatizing more than 50 levels a building (2026-12-17)

1395. **Over 50 at once.** Pick a building where our government owns more than 50 levels and choose Grant: the amount
      opens at all of them, Shift-click moves it by 10, Alt-click by 100, Ctrl-click to 1 and back to the most.
      Confirm: the building keeps its level, the firm holds the levels the preview named, and the ledger line agrees.

## Grant window, round two (2026-12-17)

1396. **Upkeep.** Patronage's Upkeep rows: "Upkeep" shows once on the left, each kind on its own line, Authority and
      Bureaucracy with their icons before the concept, money with the money icon. Hold the privilege and reopen: the
      label still shows once on the first row shown.
1397. **Ceilings.** Patronage shows "Ceilings" once, one holding a line, each with its holding icon (an icon box or
      a blank space means a texticon name in `gui/zzz_te_pa_texticons.gui` is wrong).
1398. **Blocked.** Neutrality Clause reads a red Blocked for Petitions, not a gray None.
1399. **Grievance.** Hover Grievance on an organization's, a bloc's and a network's grant window: the concept opens.
1400. **Numbers.** Reserved Seats shows -50% for the wait after a refused demand; the multiplier rows (Excluded
      dues, Victory tax and the like) read a signed percent that matches the old multiplier.

## The organization and its movement (items 1401 to 1405; 2026-12-17)

1401. **Mobilization lifts a quiet movement.** A Moderate organization with an open body near 50 whose movement sits under
      10% activism: after its next quarter its movement panel's activism breakdown lists Organized Mobilization, and over
      the following months activism climbs to about 15% and settles there, not far past it (the term overshoots for a
      quarter or two, then shrinks). The organization's page shows the activism with "from its organizing".
1402. **Restraint holds a hot movement back, but not past cause.** A Moderate organization whose movement is above 45%:
      Organization's Restraint shows in the breakdown, at most 14 points. Enact a law the movement opposes: activism still
      rises past the ceiling.
1403. **Armed pushes toward 80%.** An Armed organization at high militancy: its movement's activism settles near 0.4 +
      0.4 × militancy / 100 and no restraint shows; at militancy 100 it does not reach a civil war by itself.
1404. **The recruitment drive.** An organization in the open with Funds above a year's dues: each quarter its Funds fall by
      a part of a quarter's dues, Recruitment Drive shows in the movement's attraction breakdown, and the page shows the
      drive's figure; below a year's dues, none.
1405. **Volunteers.** Compare the open body's next point price (its strength hover) on a movement at 0% and one at 50%
      activism: 1.25 and 0.75 times the base, all else equal.

## Imposition approval with no interest group (2026-12-18)

1401. **No group.** Impose Public Order Restrictions on an organization whose page reads "Its Group: none": the
      Approval row reads "None, as it speaks for no interest group", not "Politically Unaligned". With a group, it
      names the group as before.

## The GUI pass: the setting in force, and the screenshots' finds (2026-12-18)

Seen in game on 2026-12-18 (the 1998 Ottoman save): items 1 to 7, and the Privatize popup's rows. The mark was
first a child of its disabled button and came out gray and striped, so it is now a stand-in button that shows in
the real one's place (`te_pa_current_mark`). Still to see: item 8, the works line in a firm's Recent (it needs a
firm to start new works: "begins works on a level of Nuclear Plant", a real cost and months), and the same
pressed look on the charts' 1 / 5 / 20 year buttons and the Grand Monuments Full / Short / Collapsed buttons
(the view in use pressed, none gray).

1. **The mark.** A firm's page: the button of the posture in force is drawn pressed inside the cream selection frame,
   its word readable, and the other two are plain. The same on Follow Orders / Exempt, on an organization's and a
   bloc's posture, a crime network's, and the tab's Standing Orders. If the mark is tinted gray by its disabled
   button, or the frame is too heavy on a 28-high button, say so (`te_pa_current_mark`).
2. **The posture row.** An organization's and a Regional Bloc's page: "Posture: Tolerated" with its icon at the left
   and the three buttons at its right on one row, as a firm's; no second "Posture:" line above it.
3. **The lists.** The window's left list: the open actor's row is as bright as the rest and framed; a click on
   another row moves the frame. The roster's Compact / Expanded: the view in use is pressed, neither is gray.
4. **Tiles.** A grant we could make now is at full brightness with "Available" in green; one we can't is dim with
   the red word; a held one is framed.
5. **Names.** The page's actor name, the roster's and "What Our Actors Want"'s names and the grant popup's are white
   and bold; section headings stay gray.
6. **Bars.** "Cartel: 20 of 45" beside the bar while its ceiling is read; under Boldness's Total a line names the
   three lines' figures. Boldness's terms: a positive one red, a negative one green.
7. **The expanded card.** Each figure stands straight after its label ("Market Power 95", "Funds £1.68B"), and
   Grievance's figure is whole at the card's right edge.
8. **The popup.** National Champion on a firm whose resting Favor is at its cap: no "Resting Favor 44 → 44" row.
9. **Property.** Recent stands above Property; Property, opened, has "Levels" over its figures.
10. **The works line.** A firm that begins works after this build: its Recent line names the building, the money and
    the months, not "a building type ... £0.00K over 0 months". Lines written before stay as they were.
11. **Zero halves.** "Policies: +0.20 Grievance a year" where no Favor is earned; "Campaign Money: £1.87B in all"
    while it backs no side of a law being enacted.
12. **Privatize.** The popup's rows end short of the scrollbar and "£1.25M a level" is whole.
