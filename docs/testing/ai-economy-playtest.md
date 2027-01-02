# AI economy play-test checklist

What the next play-test should look at in the AI's budgets and production-method choices. In-game checks do not gate a
merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what
only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the
commit that fixed it.

## How to run

- **The run.** The late game's subsidy bill needs the late technologies, so use the 4× fast run from
  `docs/superpowers/archive/specs/2026-10-12-demographics-fast-mode-revenue.md` §4: a new 1836 game, observed, `event
  te_debug_demog.1` option h on day 1, plain-text yearly autosaves (debug mode), to about calendar 1905. A normal-speed
  observer run reaches the same buildings between 1990 and 2030.
- **Reading a save.** Each record under `building_manager` carries `building=`, `production_methods={ … }`,
  `subsidized=yes` (the chosen flag only), `balance_subsidies=` and, while it retools, a `pm_retooling` timed modifier.
  Compare a building's `production_methods` between two yearly saves (the record id is stable) to count switches. The
  baseline below came from scratch scripts that did exactly that on Fast A's 1911 and 1912 saves
  (`/mnt/d/vic3te-data/vic3te-demog-fast4x-2026-10-10/`).

## Power plants pick their base method by output (#933)

`pmg_base_building_power_plant` takes `ai_selection = most_productive` (`common/production_method_groups/extra_pm_groups.txt`),
as vanilla gives the port and railway base groups. Baseline, Fast A before the change:

| Measure | 1912 save |
|---|---|
| Share of the world's `balance_subsidies` on power plants | 57% (railways 33%, ports 8%) |
| AI power plants carrying `pm_retooling` | 443 of 630 (70%); railways 38%, ports 29% |
| Retooling plants' share of the power-plant subsidy | 92% |
| Plants that changed a method from 1911 to 1912 | 147 of 623; the base group about 70 (both ways), automation about 28, carbon capture about 20 |
| Plants on Early Power Plant | 203 of 630 |
| Bankrupt countries (`declared_bankruptcy`) | 148 of 244 |

**Read 2026-10-18** in the owner's EU game, AI countries only (the EU is the player). The saves were 2033.12.21 and
2034.9.13 before the change, and 2036.5.20 to 2051.1.1 with this section's change and the next section's. Plants were
matched by building id. Other changes went into the same game in those years (#1037 and #1040 among them), so the late
budget figures aren't #933's alone. The full figures are in #933's comment of that date, and the binary tokens in
`scripting_best_practices.md` § "A Save's `subsidized=yes` Is Only the Chosen Flag".

| Check | Result |
|---|---|
| Base-group churn | **Passed.** AI base-group switches fell from 54 a year (2033.12 → 2034.9) to 11–16 a year (2045.12 → 2050.12). Downgrades fell from 30 a year to 2–3 a year from 2048. There were 12 a year in 2045–48, mostly Modern Oil-Fired to Modern Coal-Fired or Oil-Fired. AI plants on Early Power Plant fell from 135 of 310 to 39 of 330. |
| Retooling share | **Not met.** 71% of AI plants were retooling in 2034 and 60% in 2048–51, against 39% of railways and 37% of ports (25% and 24% in 2034). The fallback holds: the automation group carries the churn, both ways. World-wide from 2048.4 to 2051.1, 32 plants switched from Power Centralized Control Systems to Power Integrated Smart Systems and 30 switched back. Without a subsidy this churn costs the treasury nothing, but retooling still cuts the plants' output. |
| Subsidy bill | Power plants' share **passed**, by the next section's change: 57% before, 0% after. Bankrupt countries **didn't fall**: 80 of 113 before, 83 of 110 after. See the next section's Budgets. |
| Oil | **Mostly passed.** Most base-group switches go to Modern Oil-Fired. Moves from Modern Oil-Fired back to Modern Coal-Fired were 14 in 2045–48 and 1 in each window after. The oil price and shortage weren't read. |

## The AI doesn't subsidize coal and oil power plants (#933)

`building_power_plant = should_remove` (the coal and oil plant; nuclear, fusion and renewable plants are their own
buildings, which no strategy subsidizes) in every vanilla administrative strategy, by INJECT
(`common/ai_strategies/te_ai_subsidy_strategies.txt`; `test_ai_subsidy_strategies.py` keeps the list
complete). A strategy's value overrides the default's. The default strategy's own INJECT (`edited_default_strategy.txt`)
is inert: an INJECT can't change a key vanilla's `subsidies` block already holds, though it adds a new one
(`scripting_best_practices.md`). AI countries running no administrative strategy keep the default's `must_have`.

**How it was read.** A once-a-game self-check, removed once it had answered, logged the subsidized share of AI power plants
and railways (the `must_have` control) by the country's administrative strategy, in the owner's European Union game loaded
at 2034.9.13 and run to 2035.1.1 (2026-10-16):

| Round | Strategies with `should_remove` | Power plants subsidized | Railways subsidized |
|---|---|---|---|
| 1 | The three with no vanilla `subsidies` block | Those three: 1% of 54. The other four, reached only by the default's INJECT: 99% of 256 | 98% |
| 2 | All seven | The three: 1% of 54. The other four (a second `subsidies` block): 19% of 257 | 98% |

No load error named a strategy file in either round. The 19% of the second group still subsidized after 3½ months was
slow stripping: 3 of 313 AI plants were subsidized in 2036.5.20, and none from 2040 on (read 2026-10-18, below).

**Read 2026-10-18**, in the same saves as the section above.

| Check | Result |
|---|---|
| Subsidies | **Passed.** AI power plants subsidized: 308 of 310 in 2034.9, 3 of 313 in 2036.5, and none from 2040 (0 of 329 in 2051.1). Their summed `balance_subsidies` is 0 too. Railways stayed 98–100% subsidized and ports 100%. Every AI country but at most one runs an administrative strategy. |
| Plants without a subsidy | **Passed.** The plants shed staff: 957 workers a level in 2034, 259 in 2036 and 124 in 2051. 16,526 levels still stand (20,404 in 2034). Their sales per unit of electricity rose about a fifth (£22.2 to £27.2). AI electricity output fell 23% by 2036.5, but by 2051 it was 56% above 2034, as Renewable Energy Plants' output quadrupled. |
| Budgets | **Failed, though not as the fallback expected: the flag was the bill, and the bill moved.** AI subsidies (summed `balance_subsidies`) went from £90.5M a week in 2034.9, 57% of it on power plants, to £34.9M in 2036.5. They then rose to £94–124M from 2045 to 2049, and stood at £97.8M in 2051, paid on ports, railways and Renewable Energy Plants. Subsidies as a share of income (budget slot 8) went from 48% to 17%, then back to 30–44%. Bankrupt AI countries went from 80 to 81–83. |

Where the bill went in the Budgets result:
- **Ports:** India's cost £1.2M a week in 2034 and £43M by 2048, and India went bankrupt in 2050.
- **Railways:** most is Russia's, bankrupt throughout.
- **Renewable Energy Plants:** £18–29M a week. The mod's Renewable Energy Investment policy in the Global Warming entry forces their subsidy (`renewable_investment_modifier`, held by about 99 of the 110 AI countries).

#933 was closed as done for power plants (owner, 2026-10-18). The displaced bill is #1050.

## Unemployment as a share of the workforce (log triage 2026-10-17)

The engine's `state_unemployment_rate` reads the idle workforce over all the state's people, not over the workforce: in
Mecklenburg-Strelitz in January 1836 it read 0.048 where the pops held 0.195 of their workforce with no workplace
(Demographics' `unemployment_rate_read`, `docs/testing/demographics-playtest.md` § Log triage 2026-10-17). Owner's call:
fix it. Every mod reader outside the Demographics census now reads `te_state_unemployment_share`: the engine's figure,
read live, over the workforce's share of the state's people, which a yearly walk of each state's pops counts
(`common/script_values/te_unemployment_values.txt`; § Unemployment as a Share of the Workforce in `mod_systems/pops_and_migration.md`).
Their thresholds now mean a share of the workforce, so each bites at about a quarter of the unemployment it did. The
Settlement Authority's was raised from 5% to 10% as well (owner, 2026-10-17). The Demographics census stores the same
conversion at its walk (`te_dg_unemp`), which its youth bulge, event wave, pension AI and panel read (owner, 2026-10-17:
one source). Its own count beside it (`te_dg_unemp_walk`) went with its self-check, `unemployment_rate_read`, once both checks read OK (#1046).

| Reader | Threshold | Effect |
|---|---|---|
| Settlement Authority `ai_value` (`common/buildings/07_zz_te_resettlement.txt`) | any of the AI's states above 10% (5% until the owner raised it, 2026-10-17) | +300 on an open frontier |
| Greenest Grass Campaign `ai_weight` (`common/decrees/extra_decrees.txt`) | 10% or more | × 0 |
| Recruitment Drive `ai_weight` (the same file) | above 10% | +50 |
| `migration_attraction_script_value` (`common/script_values/extra_script_values.txt`), the mass-migration destination's order | above 10% | × 0 |
| Demographics, under the census: the youth bulge (full at 20%), the event wave's Youth Bulge, the pension AI (10% and 5%) and the panel's Youth row, through `te_dg_unemp` | their own | the census's stored figure, as before; only its source moved from the walk's count to the conversion |

**How much more often.** The 1898 observer autosave (2026-10-17, Full) holds the engine's figure, as the census stored
it then, and the walk's workforce share for 826 census states. The workforce was still a quarter of the people
(median 0.251, 0.18 to 0.50). Taking the figure over that share:

| | Old reading (the engine's figure) | Share of the workforce |
|---|---|---|
| States above 5% | 14% of states, 43% of people | 40% of states, 69% of people |
| States above 10% | 1% of states, almost no people | 31% of states, 62% of people |
| Countries with a state above 5% | 46 of 203 | 108 of 203 |
| Countries with a state above 10% | 8 of 203 | 88 of 203 |

China's and Bengal's large states carry most of the people: a fifth to a third of their workforce idle.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … unemployment_share_read` | any rule: once a game, the first state at its yearly walk (`te_unemp_share_yearly`) with a workforce of at least 10,000, at least 2% of it with no workplace and the engine's figure above 0 (it reads 0 in a game's first days, before the engine has computed unemployment: #1597), no sooner than 60 days after the game's first such walk (a 1946 start read `read=0.000 exact=0.092` in Louisiana on January 14, a false BROKEN) | `conv` (`te_state_unemployment_share`, read after the walk) is within a quarter below or a third above `exact` (the walk's workforce with no workplace over its workforce). Equivalently `read` ≈ `per_people`: the engine's figure is the idle workforce over all the state's people, so the conversion is the share the readers mean. `prev_wf_share` is the share readers held before the walk (0.25: none yet) | `conv` about 4 × `exact` (`read` ≈ `exact`): the figure is already per worker, and the conversion counts it four times. Any other ratio: the figure is something else again | about 4 ×: take the division out of `te_state_unemployment_share` (the figure as it is). Otherwise have it read `var:te_unemp_share_exact`, the walk's own count, up to a year old (`te_state_workforce_share`'s `has_variable` pattern), and correct the notes in `scripting_best_practices.md` § The op slots. Either way the census can go back to its own count at once: store `te_dg_unemp` from the census walk's own count in `te_demog_work_walk_store` (the workforce of pops with no workplace over all the workforce: restore the `te_dg_w_un` sum that `te_dg_unemp_walk` used before #1046) |

No line after a few years means no state with a workforce of 10,000 had 2% of it idle at its yearly walk; compare the
state panel's unemployed in a state with visibly idle workers.

| Check | Expect | If it fails |
|---|---|---|
| **Settlement Authorities.** An observer run with internal resettlement on: how many AI countries with an open frontier found one by 1870, against an earlier run. | More than before: the +300 now holds wherever one of the AI's states has a tenth of its workforce idle, which 1898 shows for 88 of 203 countries (the old 5% read held for 46). Still at most three new ones each. | Authorities in nearly every country with a frontier, or a frontier filled faster than its region can take, mean 10% is still too low a bar: the owner's call (raise it again, or count only states the Authority can recruit from). |

## Construction Cost Scaling: the slack part (#1034 follow-up)

The scaling is now the GDP part (+1,000% at £100 again) times the share of it that applies, which depends on slack, peasants plus unemployed over the workforce: all of it at 3% or less, none at 15% or more, moving a third of the remaining way each year. #1037's +100% cap is gone.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … construction_slack_read` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, January 21, 1837: `country=OZH slack=0.863 fresh=0.808 peasants=0.863 fresh_peasants=0.808 walked_wf=104037 fresh_wf=105603 target=0.000 factor=0.000 gdppc=0.27 gdp_part=0.000`) | any rule: once a game, the first country at its yearly pulse (`te_cc_yearly_update`) that had a reading at an earlier pulse (every state walked at least once), with a walked workforce of at least 100,000 and a stored slack between 2% and 98% | `slack` (the sum over the country's states of their last walks' counts, `te_country_slack_share`) is within 10 points of `fresh` (a walk of every pop in the country now, counted by the same rule, `te_unemp_count_pop`), and `fresh_peasants` is above 0. `peasants` against `fresh_peasants`, `walked_wf` against `fresh_wf` likewise; each state's count is up to a year old. The recount shares the walk's rule, so it can't catch a wrong rule except one that never counts a peasant | The stored counts or their sum aren't what the walk counted, or the peasant branch never matches: the share would follow the wrong slack | Compare `walked_wf` and `fresh_wf`: far apart means states lack their counts (the monthly fill in `te_unemployment_on_actions.txt`) or the `every_scope_state` sum drops them. Then have `te_cc_yearly_update` walk the country's pops itself, as the self-check does (once a year a country, costlier) |

**2026-10-25 (night):** BROKEN by a hair: Orta Zhuz in January 1837, `slack=0.862` against `fresh=0.809` (5.3 points, the bar is 5), `walked_wf=115832` against `fresh_wf=117442`. The states had their counts (the two workforces agree), so the gap is a year's drift in the peasant share, which the check allows for in its counts but not in its bar. `target=0.000 factor=0.000` at GDP per head 0.27. No change; a second game's line decides whether the bar should widen.

**2026-10-25 (late night):** the next new game logged the same line: Orta Zhuz, January 1837, `slack=0.862` against `fresh=0.809`, `walked_wf=115851` against `fresh_wf=117410`. A new game nominates the same country at the same pulse every time, so this is the same case again, not an independent sample: the check would read BROKEN in every new game. The gap is the first year's hiring, which moves peasants into the starting economy's jobs while each state's count waits up to a year for its walk. The bar is now 10 points. The failures it looks for are larger: a dropped state's count parts the two workforces and moves the slack by tens of points, and a peasant branch that never matches reads 0.

No line after a few years means no country with a workforce of 100,000 had between 2% and 98% slack at its pulse; check a large country's `te_cc_slack` with the console.

## Transport goods: Transportation inside a state, Merchant Marine between markets (#1050)

Industry's freight is now local Transportation (× 50/30), Merchant Marine is bought only by Trade Centers (and the engine's port connections and convoys), railway and port infrastructure counts per level, the passenger tiers take inputs worth about 40% of their output, and the AI stops subsidizing railways and ports (`common/ai_strategies/te_ai_subsidy_strategies.txt`). Design: `docs/superpowers/archive/specs/2026-10-21-transport-goods-design.md`; the #1050 baselines and save scripts are in `/mnt/d/vic3te-data/issue1050-2026-10-21/`. The owner's test is "nothing weird" in an observer run; the rows below are what weird would look like. Run into the 2040s, or load a late-game start, so the late tiers and the construction hubs are in play.

| Check | Expect | If it fails |
|---|---|---|
| **Subsidies.** AI railways' and ports' `subsidized` share and the AI's weekly subsidy bill on them, against the #1050 table (£24–55M a week on ports, £27–48M on railways). | Near none subsidized outside countries with no administrative strategy; the bill on the two near zero. Highways and airports are still forced subsidies under the construction-system laws (`common/laws/construction_system_law_injections.txt`) and now make far more Transportation, all of it sold locally: their share of the bill shouldn't grow much. | A share that stays high: find which countries and strategies keep it, as #933's read did. If the total AI subsidy bill hasn't fallen, rank `balance_subsidies` by building type to see where it went. |

## Public Housing (2026-10-31)

`building_public_housing` (`common/buildings/07_zz_te_government.txt`) raises its state's crowding threshold through Urban
Engineering. Its `ai_value` is 0 until the state's `migration_crowding_ratio` passes 0.1, then 300 + 2,000 × the
ratio, at most 4,300, and its group is `most_productive` with each method's `ai_value` double the last
(`docs/systems/mod_systems/pops_and_migration.md` § Public Housing). No self-check: the modifier is the one the
technologies already grant, and the tile's breakdown shows it.

| Check | Expect | If it fails |
|---|---|---|
| **The AI builds it.** Observer run to about 1900; count AI Public Housing levels in the states with the highest crowding ratio (`building="building_public_housing"` records under `building_manager` in a plain-text save). | Some levels in the most crowded states, none in states below their threshold. | None anywhere: the construction pass (`te_ai_build_pass_queue_public_housing`, since 2027-01-01) never reaches its last entry; move Public Housing up its order. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`unemployment_share_read` OK on 8 January in two sessions, and a false BROKEN on 4 January in the run that made the save, before the engine had computed unemployment (#1597). The check now arms only once the engine's figure is above 0.

## The private cap is learned from the bill (2026-12-16)

The private purchase's cap is now the private queue's levels times the points a level takes, learned weekly from the treasury's bill (`te_construction_market_calibrate_private_cap`; `docs/systems/mod_systems/construction.md`, "The private cap is learned from the bill"). Before, a full private queue was sized at the per-project progress cap, and what it could not use went to the government queue at the treasury's cost: £511M a week against a purchase of 1,000 points in the owner's 1994 save.

| Check | Expect | If it fails |
|---|---|---|
| **A country whose private queue is not full.** An AI economy early in a game. | No `te_cm_private_level_points` on it, or one that is dropped within weeks; private construction as before. **Failed in 1.8.0** (57 countries held one in February 1952 of a game from 1946), changed 2026-12-24: the private queue must also leave unused what was bought for it. Read it again in the next long run, with the investment pools, and the Ottoman case (1,000 levels queued) against `te_construction_market_bill_government`. | A figure that stays: the calibration is firing on a queue that is not full. |

**Is a figure right?** (2026-12-24) In the late-start project's next game, with the change above, the American figure no longer stuck at 5 but stood at 14.4 in January 1947 and 15.6 in January 1948, with 120 and 115 private levels queued, and the cap held the purchase (levels × figure is the points bought). It had gone by June 1948. Monthly saves can't say whether the queue really was full. `debug.log` can. **Its first lines (United States, 1947, 1948 and 1952) said it was not**, and a figure now needs several full-looking weeks running. In a game of 1946 to 1954 with that rule, one country wrote lines: British India in 1952, a false alarm from points that were never delivered, which no longer count. So most countries should write no line at all, and those that do should have a full queue. How it works: a country buying 500 private points or more a week writes a `TE_CM_PRIVATE_CAP` line the week it learns a figure and for the five weeks after, at most once a year.

- **Full queue, a right figure:** `used_private` stays level while `bought_private` rises above it, and `used_public` runs over `bought_public` by about the same amount.
- **Not full, a wrong one:** `used_private` rises with `bought_private` in the weeks after the figure was learned. The first line then says why it was learned: `used_private` + `used_public` far from the two purchases is a delivery fault; otherwise it was a run of swings.
- **The cap isn't what holds investment back** where `pool_wants` ÷ `price` is under `levels_now` × `level_points`.

## Construction Cost Scaling: the yearly cap and the small-economy rule (2026-11-13)

Two changes to Construction Cost Scaling (`docs/systems/mod_systems/construction.md`). The scaling's own factor now moves at most a tenth of itself at a yearly pulse, so a step in a rich country's share no longer moves its whole demand for the construction good on one day. And an optional game rule, Small-Economy Construction (off by default), makes construction and construction maintenance cheaper for a small economy: a tenth of the price with almost no GDP, the full price from a GDP of 10 million. Neither has been run in the game.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … small_economy_start` | the rule on, at any strength: once a game. At game start up to three countries whose factor is between the setting's minimum and 0.8 (a GDP above nothing and under 6 million at mild, 7.5 million at standard, 7.8 million at strong) each queue a hidden event two days on; the first to arrive writes the line | `modifier_total` (the country's whole construction-cost modifier, on the lever of the construction setting in force) is below 0 two days into the game and the country did not have to try again: a discount is in force, so `gdp` read on the first day and the modifier's multiplier resolved against the country. It does not prove the size: compare `modifier_total` with `stored`, and `factor` with `min` + (1 − `min`) × GDP ÷ 10 million, `min` being the setting's factor at no GDP the line prints (0.5, 0.2 or 0.1) | `modifier_total` is 0 or more (against a wrong ROOT the multiplier resolves to 1, the static modifier's +100%; or the modifier was never added), nothing was stored, or the country had to try again (`gdp` read 0 on the first day) | None needed for the retry: the weekly pass (`te_cc_weekly_new_country`) and the week-later retry are the fallback, at the cost of a first week at full price. A total of 0 or more: read `te_cc_small_factor`, `prior_construction_scaling` and the Nation tab's Construction row on a small country; the fix is where the game-start pass reaches the country (it must be a country event) |

No line in a new game with the rule on means the game-start pass reached no country (the hidden events from `on_game_started_after_lobby` did not run): every country then gets the factor at its first yearly pulse, up to a year on. With the rule off there is never a line.

## Construction Sites deliver the purchase (2026-11-13)

A Workshop report: in a market game the cost of construction ran into the millions on a purchase of 50,000 at "apparently random times", and the sites' throughput read 5,000%, 2,000% and 15,000% in three successive weeks. The script had a way to do that: each site was sized by its own staffing, a site under 10% staffed at ten times its share, and every value went through one country variable that all the sites re-read between pulses. #1770 gave every site one throughput, the purchase over the country's site levels, read no staffing (owner, 2026-11-13) and took a site to fill in its first week. The first game on it showed that a site hires one laborer in ten a week and that most sites are gone before they fill ("First verdict" below).

Since PR #1780, as the Free Market Construction mod does it: a site is placed with ten laborer jobs a level, takes the one laborer a level that a building may hire in a week, and its state then takes the Construction Site Crew modifier, which cuts the group's jobs there by 90%, to that laborer. The site is counted once a weekly pass after the cut finds it at 105% staffed or less, about three weeks after it was placed. The purchase is divided over the sites that have a crew, and only they carry the throughput. One site always stands in the capital and keeps its laborer, standing by at no throughput while another site has a crew and the capital builds nothing, so construction that moves to a new state does not wait for the new site's first hire (owner, 2026-11-14). A site that arrives with a state that changed hands is out of its new owner's count at once (`docs/systems/mod_systems/construction.md`, **Sizing the sites**). The first game on it ("Second verdict" below) showed the cut taking, a second laborer arriving after it, and the wait before a site is counted is the answer to that.

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … construction_site_crew` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z: `country=GBR`; OK in all 11 runs that read it, 7 fixtures since 2026-12-11) | market games: once a game. The first level-1 site cut while it held exactly one laborer of ten, when a weekly pass after the cut first finds it at 105% staffed or less | 90% staffed or more: the state's modifier cut the site's jobs to its laborer. **OK in its first game** (Germany, 23 January 1947) | 25% or less: the jobs were not cut. The site goes on hiring one laborer in ten a week, counted from its second week, so a country again gets a fraction of its purchase while its sites are young | Cut the jobs on the building instead: a building modifier with `building_employment_laborers_add = -9`, added by the same pass, or a second market method with one laborer that the pass activates |
| `TE_SELF_CHECK … construction_site_surplus` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T205322Z: `country=BIC`; OK in all 3 runs that read it, 1 fixtures since 2026-12-11) | market games: once a game. The first site cut while it held more laborers than the cut left jobs for (in a new game there may be none; a save from before this rule has many), when a weekly pass finds it at 90% to 105% staffed. A `TE_INFO construction_site_surplus weeks_over=` line beside it says how many weekly passes had found it still over | The engine let the surplus go. **OK on the second build** (Russia, February 1948, `weeks_over=0`) | Still over at the eighth weekly pass: it did not. The script has already answered: such a site loses the cut, keeps its ten jobs and is counted once it is at 105% or less on them. (The first build of this gave up after one pass and read BROKEN in Russia, 23 January 1947; the saves then showed the surplus going an update or two later) | None needed: the pass falls back by itself |
| `TE_SELF_CHECK … construction_site_delivery` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z: `country=USA bought=50.0 delivered=50.0 ratio=1.00 crewed_levels=1`; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) | market games: once a game. After a weekly sizing, an AI country with a purchase of at least 40 points and at least one crewed site stores the purchase and its crewed levels. At the next weekly pass, before the sizing, the line is written if the crewed levels are the same and every crewed site is at least 90% staffed (a week in which a crewed site went, or one is short of laborers, decides nothing, and the country stores again) | `delivered` (`modifier:country_construction_add`) is within a quarter of `bought`: fully staffed crewed sites deliver the purchase. **OK on the second build** (Russia, February 1948: 1599.5 of 1599.7, 13 crewed levels) | Far above `bought`: the sites are sized past the purchase. Far below: the levels' sum or the throughput is not what the values say, or the sites are short of the construction good, whose shortage cuts their throughput (read the good's balance in the country's market first) | Read `te_cm_capacity_mult` and the sites' levels against the values |
| `TE_SELF_CHECK … construction_site_unstaffed` | market games: the whole game since 2026-12-22 (#1787), at most one line in ten years. An AI country with a purchase of at least 40 points has no site with a crew at eight weekly sizings running, whether its sites don't hire or it has none (a new game's first crew takes up to four) | (no OK line; no line means no such country) | `country` has delivered nothing for eight weeks. `stalls` counts the countries that reached eight weeks since the last line, this one included; each stall counts once. One or two in ten years is a country that lost its laborer or moved its capital. Dozens are a fault. Read the sites in the country named: no site at all in the capital is `construction_capital_site_kept`'s question; a site with no laborer for two months is not hiring; sites cut and at two laborers of one for weeks don't settle | A site that never hires: the job is already at +500% attractiveness, so look at the state (no laborers free, or the site cannot pay). Sites that never settle: `construction_site_surplus` says whether the engine lets a surplus go. Many countries losing their one laborer: place sites with a hundred jobs and cut them to ten (`construction.md`, "One laborer of one, kept") |
| `TE_SELF_CHECK … construction_capital_site_kept` | market games: once a game, after 5,000 country-weeks of AI countries (about eight months). Each weekly pulse ends by placing a site in the capital if it has none; at the next pulse, where the capital is the same state, the check asks whether the site is still there (#1787) | No AI capital was without its site at three pulses running, so the AI's downsizing honours the site's `can_downsize`, which forbids it in a market game | `first` names the first country whose capital was without one at three pulses running. `lost` alone counts odd weeks, which the pulse mends: `lost=2 first=TRE` (Trieste) in a 1946 start read BROKEN until 2026-12-25. Before the fix, Peru's capital site was placed every week and gone by the next for at least 15 months of the owner's 2008 game. The AI's own downsizing ignores `can_downsize`, or something else removes a capital's site | Re-place the capital's site from a daily pass for AI countries whose capital has none, rather than only the weekly one, and read whether `first` is broke (a deficit) when its site goes |

No `construction_site_crew` line after a few months of a new market game means no level-1 site was cut while it held exactly one laborer; no `construction_site_delivery` line after a year means no AI country had a purchase of 40 points with the same fully staffed crewed sites two weeks running. The delivery check reads AI countries only (a player's purchase buttons size the sites again mid-week), so for a player's own country use the first row below.

### Second verdict: the cut takes, and a second laborer arrives after it (2026-11-14, the same game on the first build of the crew)

The owner loaded the January 1947 save on the first build of the crew cut (5300ab41d). Eight game days later, on 23 January:

- `TE_SELF_CHECK OK construction_site_crew country=GER`: a site cut at one laborer of ten was fully staffed at the next weekly pass. The state's modifier cuts a site's jobs on 1.15.1.
- `TE_SELF_CHECK BROKEN construction_site_surplus country=RUS`: a site cut while it held two to seven laborers was still over 105% staffed a week later. That build then took the cut off again.
- `TE_SELF_CHECK BROKEN construction_site_delivery country=RUS bought=2086.5 delivered=4173.2 ratio=2.00 crewed_levels=1`: Russia's one counted site delivered exactly twice the purchase.

The autosave of 1 April 1947, eleven weeks after the load, shows what happened. Level-1 sites placed since the load, by age in whole weeks, with their staffing as the save holds it (laborers over jobs) and whether they carried the shared throughput, −100% or none:

| Weeks old | What the sites looked like |
|---|---|
| 0 | 20 at one laborer of ten, no throughput modifier yet; 3 with no laborer |
| 1 | **10 at two laborers of one job, carrying the shared throughput** (and 1 at two of one at −100%); 1 at one of one; 7 at one of ten; 4 with no laborer |
| 2 | 3 at two of one, shared; 4 at one of one at −100% (seen over, now back, waiting to be counted); 1 at one of one, shared; 2 at one of ten; 3 with no laborer |
| 3 | 8 at one of one, shared; 2 at one of one and 2 at two of one, at −100%; 1 at one of ten; 3 with no laborer |
| 4 to 10 | 131 at one of one carrying the shared throughput and 1 at two of one; 14 at one of one at −100% (capital sites standing by, or waiting); 3 with one laborer of ten or none |

So a site cut at its first laborer takes **one more laborer at the engine's next weekly employment update**, although its jobs are already cut to one, and delivers twice its share while it holds two; the engine lets the surplus go an update or so later; and from its fourth week a site is steady at one laborer of one. That build counted a site in the pass that cut it, which is the week in which the second laborer arrives: Russia's 200%. Its inputs doubled with it (Saratov: 310.4 of the construction good where its neighbours used 155.2), so output does follow staffing past 100%.

The same save answers the surplus question. Of Russia's older sites, cut on the first pass while they held up to ten laborers, some were at one of one a week later and are cut and counted (Moscow, Kursk, Tambov), and others were still over, lost the cut under that build, and are counted on their ten jobs (Kazan, Kostroma, Nizhny Novgorod); Singapore's eight are all of the second kind, at five to ten laborers of ten. The engine does let a surplus go (owner, 2026-11-13), at an employment update that can be more than a week away.

What changed in answer (the same PR): a site is counted only once a weekly pass after its cut, with an employment update in between, finds it at 105% staffed or less, and carries −100% throughput until then; a site still over keeps waiting, eight weekly passes at most, instead of losing the cut after one; and a site that build left counted without a cut is cut again. A new site is therefore counted about three weeks after it is placed, which costs nothing, because the capital's site carries the purchase meanwhile.

### Third verdict: OK (2026-11-14, the same game on the second build)

The owner relaunched on the second build (25998e554) and loaded the save of 6 February 1948. The load was clean, and no script error named the construction files in the ten weeks played.

- `TE_SELF_CHECK OK construction_site_surplus country=RUS`, with `TE_INFO construction_site_surplus weeks_over=0`: a site cut while it held more laborers than the cut left jobs for was at one of one by the first weekly pass that read it.
- `TE_SELF_CHECK OK construction_site_delivery country=RUS bought=1599.7 delivered=1599.5 ratio=0.99 crewed_levels=13`.

The autosave of 1 April 1948, read as before, with each state's crew variables beside its site:

| | |
|---|---|
| Sites counted (carrying the shared throughput) | 419: 418 at one laborer of one, 1 that had just lost its laborer. None with more laborers than jobs, none part staffed |
| Sites at −100% | 48 at one of one (capital sites standing by, or waiting for the pass that counts them), 9 at two of one (the laborer that arrives after the cut, waited out), 4 others |
| Sites not yet cut | 24 at one laborer of ten, 20 with none |
| Countries with a counted site and a purchase | 216, of which 215 with every counted level staffed and 1 with the site that had just emptied. None above its purchase |
| Singapore (the player) | 8 of 8 counted, each at one of one. On the first build they were at five to ten of ten |
| Russia | 6 counted at one of one, 3 new |

Of the 255 countries with a site, 232 had a counted one. The other 23: thirteen whose one site carries no throughput modifier and no crew variable, ten of them as old as the game, so the weekly pass has never reached them (whether they are decentralized countries, which the pulse skips, was not checked; Georgia's is four years old with one laborer of ten); two whose old site was settling; seven whose only site was under two months old; and one site whose owner the scan could not name. The session's last two saves, 1 July and 20 September 1948, read the same for the counted sites (432 and 440, all at one of one), with 19 and 8 countries holding no counted site: #1787.

Against the first verdict's 43 to 91 countries under half their purchase and Russia at 18%, 19% and 0%: on this build a country gets what it buys once its sites have settled, and nothing over.

### First verdict: BROKEN, and why (2026-11-13, a 1945 market game loaded on the new sizing)

`TE_SELF_CHECK BROKEN construction_site_delivery country=RUS bought=932.5 delivered=396.2 ratio=0.42`, eleven game days after the save was loaded. Three autosaves of that game (1 April, 1 July and 1 October 1945) were read for every Construction Site's level, staffing and start date. The sites the check read are not in them (all ten of Russia's on 1 April were placed after 8 February), but they show what the check ran into:

- **A site hires one laborer a week, so it takes ten weeks to fill.** Level-1 sites under ten weeks old on 1 April, by age in whole weeks, and the laborers most of them held:

  | Weeks old | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
  |---|---|---|---|---|---|---|---|---|---|---|
  | Sites | 6 | 16 | 18 | 14 | 4 | 13 | 19 | 24 | 50 | 4 |
  | Of them, with as many laborers as weeks | 6 | 13 | 12 | 11 | 2 | 7 | 11 | 20 | 34 | 3 |

  Of the 168, 119 are on that line, 35 below it, 13 one laborer above it (a site older by part of a week), and one well above it (ten laborers in its fifth week). Other new buildings in the save hire on the same slope (a Government Administration: 8%, 19%, 28%, 60% and 75% staffed at 0, 1, 3, 5 and 8 weeks), which is the base game's `DEFAULT_MAX_HIRING_RATE`, 10% of a level's jobs a week. So neither the group's `min_hiring_rate = 1.0` / `max_hiring_rate = 1.0` nor the method's job attractiveness makes a site hire faster. Why the group's rates do nothing is not established.
- **Most sites are gone before they fill.** A site is removed when construction ends in its state: of the 168 sites under ten weeks old on 1 April, 99 were gone by 1 July (87 of 162 in the next quarter). Russia had ten sites one to four weeks old, then seven one to five weeks old, then one a week old.
- **So a country whose construction moves from state to state gets a fraction of what it buys.** The staffed share of a country's site levels, which is the share of the purchase the sizing delivers:

  | | 1 April | 1 July | 1 October |
  |---|---|---|---|
  | Russia | 18% | 19% | 0% |
  | Italy | 18% | 20% | 10% |
  | The North American Union (`UNA`) | 87% | 10% | 30% |
  | China (`ZHO`) | 86% | 78% | 39% |
  | Japan | 100% | 65% | 55% |
  | Great Britain | 54% | 84% | 100% |
  | Singapore (the player; eight sites, each over five years old) | 80% | 91% | 89% |
  | Countries under half, of all with a site | 43 of 269 | 91 of 266 | 48 of 258 |

- **A site that stands is not always full either.** Of the 170 sites in their owner's capital that were at least 14 weeks old on 1 April, 109 held all ten laborers, 19 held eight or nine, and 31 held five or fewer, 5 of them none. Over a quarter some standing sites lost laborers (nine to three, seven to two).

What was done about it (the same PR). Raising the job attractiveness could not help: the young sites sit on the hiring line, not under it, so the limit is the weekly hiring rate and not a lack of takers. A standing site in the capital carrying the whole purchase would take ten weeks to fill and is short of laborers in about a third of countries. The owner pointed to what the Free Market Construction mod does, which this copy had dropped on 2025-09-02: cut the site's jobs to its first week's hires. That is now in (the section above), with two changes from the other mod that these saves call for. A site cut while it holds more than its first hires, as every site in a save like this one does, is not counted until a weekly pass finds the surplus gone: the engine lets those laborers go (owner, 2026-11-13), but ten of them on one job for even a few days would deliver ten times the site's share. And only the sites counted in the divisor carry the throughput, where the other mod gives it to every site, so that a new site hiring in mid-week adds nothing to what the crewed ones already deliver.

Three more things the saves and the review turned up were closed in the same PR (owner, 2026-11-14; #1783):

- **A country whose only site moved built nothing for a week or two each time**, and 223 of the 269 countries on 1 April had exactly one site. One site now always stands in the capital and stands by while others work (the section above). What is left is up to a week after the last other site goes with its construction, since the capital's site comes off standby only at a weekly pass.
- **A crewed site that arrived with a conquered state kept its throughput** until its new owner's next weekly pass. `on_state_owner_change` now takes it out of the count at once.
- **A level-1 site kept through a switch back to the market** held a sector's staff on ten jobs. Every kept site is now made new.

And one reading from the same saves that looked like a fault and is not. A staffed Russian site's throughput read 125.7 where its multiplier gives 115.9, 8% more. Across the three saves the difference is exactly zero for the countries whose purchase and sites did not change (Singapore in all three, Japan in two), and for the others it has either sign and changes from save to save (Russia +8% then +37%; China −9%, −14%, then +10%): the figure a save holds for a building's throughput and the multiplier of its modifier are from different moments. Nothing multiplies a site's throughput beyond the modifier; other modifiers add about −0.01 to it (Singapore: 22,773.14 where the multiplier gives 22,773.16). No throughput type is registered for the site or its group, and the sizing measures none.

## AI law cadence (2026-11-15)

AI countries start law changes more often: every political agenda's own `change_law_chance` is vanilla's plus 39 (since 2026-11-16), so the seven common agendas roll 41.5–59% at each 50-day law update (vanilla 2.5–20; one point more if the default strategy's 1 adds to them, as vanilla's comment says), and seven agendas' `revolution_aversion` rises to keep civil wars near vanilla's rate (`docs/systems/mod_systems/ai.md` § Law-Change Cadence, which has the tables, including what each field reads under each thing the engine may do with an INJECT). The pass-chance floor is unchanged. From 2026-11-15 to 2026-11-16 the 39 was in the default strategy's field instead; the first verdict below read no rise there. Everything rests on one unread fact, that an INJECT reaches a political agenda's script-value field. The rate and the aversions are INJECTed into the same strategies, so they most likely take or fail together: if neither takes, the game plays as vanilla's.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ai_law_cadence` | once a game, the first global monthly pulse on or after 1890.1.1 that is also 36 months after this build first ran (so a save begun on the build before settles at the new rate first). Its latch and count are `te_alc2_*` from 2026-11-16, so a save that logged the first verdict logs again 36 months after it is loaded on this build (the 1925 save of the 2026-11-16 run would read in 1928). It counts AI countries that are not decentralized nations, conservatives (`has_strategy = ai_strategy_conservative_agenda`) apart from the rest, and logs a plain `TE_SELF_CHECK START ai_law_cadence` line before the verdict (a START alone means the engine dropped the templated line). NO_VERDICT: fewer than 40 conservatives, conservatives at 0.30–0.40, or conservatives under 0.30 with the rest at 0.55 or more (the rate looks in force; conservatives have nothing to start). No line yet: the game hasn't reached 1890, or 36 months since this build was first loaded | `cons` (enacting/counted=share) is 0.40 or more: the raised rate is in force, so an INJECT reaches a political agenda's `change_law_chance`. The build before read 0.06–0.26 from 1890 (20 saves of six games, counted as the check counts), and the first verdict 0.19, so 0.40 is three sampling errors above the highest. With the change working, conservatives should read 0.23–0.77 and the rest 0.47–0.79, by how often an AI has a law to start (`ai.md`) | conservatives under 0.30 and the rest under 0.55: nothing rose. Two causes fit, and BROKEN can't tell them apart: (a) the agendas' INJECT is ignored; (c) the AI countries have no law they would start, so a working change reads low. The first verdict's third cause, (b) the default's field not adding to an agenda's own, no longer applies: the 39 is in the agenda's own field | **not the REPLACE on BROKEN alone.** Tell (a) from (c) first, then the next step is per cause, each the owner's call (below) |

### First verdict: BROKEN, with the 39 in the default's field (2026-11-16)

An unattended AI-only game from 1836 to 1925 on the build with the 39 in `ai_strategy_default`'s field (`dab9335f1`) logged:

`TE_SELF_CHECK BROKEN ai_law_cadence cons=23/121=0.19 rest=21/98=0.21 date=January 1, 1890`

A second game the same day, on `main` at `81b947368` (the 39 still in the default's field), logged `TE_SELF_CHECK BROKEN ai_law_cadence cons=13/106=0.12 rest=19/90=0.21 date=January 1, 1890`.

The AI telemetry probe in the same run (`law_start` and `law_end` events) gave law starts per idle country-month by agenda, an idle month being one with no enactment under way, against a roll every 50 days at vanilla's chances and at vanilla's + 39 (the default's 1 counted):

| Agenda | Starts | Idle months | Read | Vanilla's chances predict | Vanilla's + 39 predicts |
|---|---|---|---|---|---|
| Conservative | 1,604 | 136,851 | 0.0117 | 0.0215 | 0.286 |
| Reactionary | 260 | 26,546 | 0.0098 | 0.0276 | 0.294 |
| Nationalist | 545 | 20,866 | 0.0261 | 0.0685 | 0.344 |
| Progressive | 297 | 11,138 | 0.0267 | 0.0685 | 0.344 |
| Egalitarian | 154 | 4,046 | 0.0381 | 0.1007 | 0.385 |

Every agenda sits at or below vanilla's own rate, and the agendas differ about as vanilla's chances do (progressive over conservative: 2.28 read, 3.19 by vanilla's chances, 1.20 by the raised ones). The rate falls with the time since the last enactment ended (conservatives 0.054 a month at 1–3 months, 0.008 at 49 months or more). Vanilla's own +7.5 for a conservative agenda with an insurrectionary interest group showed no effect (0.0094 over 24 starts, against 0.0118), which leans to (c). Step 3 of the list as it stood (test (b) with the 39 in the agenda's own field) was taken for every agenda at once, as the remedy itself: the 39 moved into the eleven agendas' fields and the default's `add = 39` was deleted, so the total is vanilla's + 39, or + 40 if the default adds (`ai.md` § Law-Change Cadence says why it wasn't kept in both).

### The faster read: the probe over ten game years

The self-check waits for 1890. The AI telemetry probe gives the same answer in a run of ten game years from any start: law starts per idle month by agenda, from its `law_start` and `law_end` events (`docs/testing/ai-probe-runbook.md`). Compare with the first verdict's run over the same years (its whole-run figures are above; conservatives read 0.015 in the game's first year).

| Agenda | Read 2026-11-16 (39 in the default) | In force, a law always available |
|---|---|---|
| Conservative | 0.012 | 0.28–0.29 |
| Reactionary | 0.010 | 0.29 |
| Nationalist | 0.026 | 0.34 |
| Progressive | 0.027 | 0.34 |
| Egalitarian | 0.038 | 0.38–0.39 |

The second column's range is without and with the default's 1. A working change reads below it wherever an AI has nothing to start: at the share of idle months the first verdict implies under vanilla's chances (0.36–0.54), about 0.10–0.15 a month. So:
- **Conservatives at 0.05 a month or more** (four times the first read), with the agendas' ratios narrowing toward the raised chances' (progressive over conservative toward 1.2, from 2.28): the rate is in force, and the first verdict's cause was (b). The self-check should read OK in 1890 or 36 months after loading.
- **Conservatives near 0.012 and the ratios near vanilla's**: no rise again. It is (a) or (c); take the steps below.
- **Clearly below the first read** (conservatives well under 0.01): the engine would be reading the default's field alone. The saves argue against it (`ai.md`: progressives were mid-enactment 42% of the time on the mod before, which a shared 1% could not give), but if it happens, put `add = 39` back in the default's field beside the agendas'.

**After a second BROKEN or a NO_VERDICT.**
1. Read the probe as above, or two or more saves of 1890 or later with `scripts/analysis/ai_law_cadence_report.py`. Its "self-check count" line gives the log line's figures, and its per-agenda "enacting" column shows which agendas moved (outside conservatives it counts the same countries as the self-check in an 1895 save, where all 75 decentralized nations held the conservative agenda). If the rest, or any agenda with 40 or more countries, is clearly above the build before's figure, the rate is in force, and conservatives low is cause (c). The build before, counted as the self-check counts: the rest at most 0.43 from 1890; nationalists 0.41, egalitarians 0.39, progressives 0.38 and reactionaries 0.22, pooled over four saves of 1895–2020.
2. **(c) Nothing to start.** There is nothing to fix in the strategy: the rate isn't the bottleneck. The next lever is what binds conservatives, their pass-chance floor (20) or `max_progressiveness` (50), or which laws the AI can weigh at all (the probe's `law_start` laws: the mod's own law groups took 42% of starts in the first run). Changing it is the owner's call.
3. **(a) The INJECT is ignored, or nothing rose anywhere.** The candidate is a REPLACE of each of the eleven political agendas, restating vanilla's strategy whole with 39 added to its `change_law_chance` and the new aversions. Try it as a test build first: no rise under it either means (c). The REPLACE overrides eleven whole vanilla strategies, and it would also wipe another AI mod's INJECTs into them (a REPLACE outlasts every INJECT), so their political tuning would be lost with that mod on.
4. Record what was read in `scripting_best_practices.md` § An `INJECT` can't change an AI strategy's subsidy priority (its pending-read paragraph). Only (a) speaks to the subsidy question (#1771).

With the third-party AI mod on (its `kai_political_strategies.txt` INJECTs the five common agendas' own rates, and sorts after this mod's file), OK can come from that mod alone.

| Check | Expect | If it fails |
|---|---|---|
| **Civil wars.** Count revolutionary countries in each save (the country flag `0x4386`, `save_country_probe.py`'s BINARY LAYOUT), and watch the outliner for revolutions over a run. | About as many as before: 0–10 at a time across the eleven saves (1864–2020), median 4. Those include secessions as well as revolutions over a law. | **Clearly more, regularly over 10.** Two causes, with different fixes. (a) The two civil-war gates share one boldness draw (the one-gate column in `ai.md`), so exposure is up to two thirds above vanilla for conservatives: raise each of the seven agendas' `add` lines so that its aversion totals the one-gate value in `ai.md`'s table, rounded to a whole number with halves up (conservative 91, reactionary 79, progressive 67, nationalist 57, egalitarian 43, consolidation 83, confrontation 39; not to the nearest 5, which would leave three of them below the value that holds exposure at vanilla's). (b) The rate took and the aversions didn't, though each agenda's two fields share one INJECT (unlikely; the self-check reads only the rate): raising the `add` lines then does nothing, so take step 3 above (the REPLACE) for the aversions, or lower the rate. No script reads an AI's aversion, so the two can't be told apart directly: take (a)'s one-line fix first, and (b)'s if civil wars stay high. **Far fewer, near none over a run.** Most likely the engine sums the INJECTed field with vanilla's (aversions 110–160 for four agendas: those AIs never pass a law a radical movement defends; the chances then read twice vanilla's plus 39, and the self-check reads OK). The fix is to make each INJECT carry only its rise, with no restated `value` or conditionals, in both fields. Otherwise the aversions took and the rate didn't, though they share one INJECT, and the AI is more timid than vanilla. |

### Second read: the rate in force, with the 39 in the agendas' fields (2026-11-16)

An unattended game from 1836 to 1850 on a test build with this change (`bdc33ca56`: `main` at `bddde7c65`, with #1866, #1867 and #1868 merged in; since `81b947368` only #1867 touched `common/ai_strategies/`), read by the probe against the two games on the 39-in-the-default build over the same months (the probe's first 168, to January 1, 1850). One game of each build; "the 20 largest" are the 20 largest AI economies at that cut, each ranked by its last report (the scorecard's table 3a, which takes each decade's 20 largest, reads conservatives at 0.0632):

| Law starts per idle month, 1836–1849 | `dab9335f1` | `81b947368` | `bdc33ca56` |
|---|---|---|---|
| Conservatives, the 20 largest economies | 0.0105 | 0.0198 | 0.0668 |
| Every agenda, the 20 largest economies | 0.0171 | 0.0246 | 0.0787 |
| Conservatives, every AI country | 0.0135 | 0.0115 | 0.0501 |
| Every agenda, every AI country | 0.0155 | 0.0138 | 0.0569 |
| Progressive over conservative, every AI country | 3.9 | 3.3 | 2.7 |
| Mid-enactment, 1840s readings: every AI country / the 20 largest | 14% / 18% | 13% / 32% | 35% / 48% |

- **In force.** Conservatives read 0.05 a month or more, the bar above: 3.4 times the build before among the 20 largest and 4.3 times over every AI country (6.4 and 3.7 times the first game's), so the INJECT reaches a political agenda's own `change_law_chance`, and the first verdict most likely read (b), the default's field not adding to the agenda's. The agendas' ratio narrowed (2.7 against 3.3 and 3.9 over the same years), not to the raised chances' 1.2.
- **Highest early.** In table 3a, conservatives among each decade's 20 largest read 0.082 before 1843 (33 starts in 402 idle months) and 0.0475 from 1843 (23 in 484); every AI country, 0.065 and 0.0355. Both later rates sit below the 0.10–0.15 this list expected at the first verdict's availability, so most idle months most likely have nothing an AI would start, and fewer as countries pass the laws they want: cause (c) now binds. The owner on the first verdict (2026-11-16): "Primogeniture ... is liked by conservative IGs, so maybe is evidence for the 'nothing they want to pass' option."
- **How enactments ended** (table 3b, every AI country): 248 of the 1,395 that ended were cancelled (18%), none failed and none were replaced; Primogeniture was 116 of the 248, then Unitary State (32) and Free Testation (21). The median chance to pass at a cancellation was 0.72 in 1836–1839, 0.08 in 1840–1844 and 0.00 in 1845–1849.
- **The self-check did not read on this build**: the run ended in 1850. **It read OK on `main` at `2d26c6b5a`** (run 4, a session that played run 1's world on from its 1925 save, `docs/testing/ai-probe-runbook.md` § The runs of 2026-11-16): `TE_SELF_CHECK OK ai_law_cadence cons=55/75=0.73 rest=77/113=0.68 date=January 1, 1928`, 36 months after the load, against at most 0.26 from 1890 on the build before. One game, whose first 89 years were the build before's.

## AI coverage of the mod's content (#1822, 2026-11-15)

The AI is told about the mod's own goods, institution laws and movements where vanilla tells it about the equivalent (`docs/systems/mod_systems/ai.md` § AI Coverage of the Mod's Content): five goods stances, a bureaucracy check on the 22 laws that can found an institution, and the four mod movements on four political agendas' lists. For buildings nothing scores higher than before: a country in default or under a declared bankruptcy starts no wonder and no megaproject site, and vanilla's Power Plant loses its first-plant bonus in a state that already has power. Three INJECT facts are unread: a new key in a strategy's `goods_stances` block, a restated `ai_value` on vanilla's power plant, and a list appended to an agenda's movement lists. If none takes, the game plays as before, except for the mod's own buildings and laws, which need no INJECT.

Baselines, from the owner's 2058 game (`te_bisect_2058_10_1.v3`, an October build, almost all AI):
- **Buildings**, from `scripts/analysis/save_world_report.py buildings <save> --top 400 --offline`: Power Plant 423 buildings, Renewable Energy Plant 495, Fusion Plant 451, Hydro Plant 149, Nuclear Plant 129; Railway 580, Highway 528, Network Infrastructure 522, Airport 464; University 239 buildings (4,571 levels), Government Administration 519 (15,987 levels); 16 of the 37 wonders; 12 Space Elevator sites and 5 Nanofabrication Center sites, no site of the other five megaprojects; Shipyard 188; 77 mines of the seven kinds that dig tech metals, 67 Consumer Appliances Industries.
- **States by Electricity maker**, counted from the save's building records by their `state` field (a scratch script, `/home/jakef/src/.vic3te-wave/scratch/ai1115-ai-coverage-1822/b_power_states.py <save>`, run from the repo root; it uses `save_world_report.World`): of 759 states with any building, 95 hold nothing that makes Electricity, 65 a Power Plant alone, 358 a Power Plant beside another maker (144 of those with the Power Plant at level 1 or under construction) and 241 other makers alone. That build had no Grid Transfer Station yet.
- **Laws**, from `scripts/analysis/save_country_probe.py <save> --law '^law_national_bank$'` (and the same with `law_ministry_of_the_environment`), counting the countries listed: 83 of 100 countries held the National Bank and 80 the Ministry of the Environment.
- **Warming at 2015** in the AI-only observer runs: 1.09 °C (run 1) and 1.31 °C (run 2); the owner's ruling is that about 1.1 °C is right.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ai_movement_lists` | each yearly pulse from 1970.1.1 (and two yearly pulses after this build first ran) that finds 20 or more of the mod's four movements under an AI government whose agenda lists them is a try; the movements come with era 7 and later technologies, so the first try may be in the 1980s or 1990s. A verdict (OK, REPLACED, BROKEN) is logged once and ends the check. Until then it logs NO_VERDICT at the first try and at the 30th, which ends it. Each line follows a plain `TE_SELF_CHECK START ai_movement_lists` line and gives `listed`, `as_listed`, `against_list`, `unlisted`, `unlisted_acted`, and the control `vanilla_listed`, `vanilla_as_listed` (three movements vanilla itself lists on each of the same lists). No line: the world has not yet held 20 listed movements at a yearly pulse | `as_listed` is 3 or more (pro movements bolstered, anti movements suppressed), `against_list` is under a tenth of `listed`, the listed share is above `unlisted_acted`'s, and `vanilla_as_listed` is 1 or more of 20 or more: the lists reached the agendas beside vanilla's and the AI acts on them. **REPLACED** is the same with `vanilla_as_listed` 0 of 20 or more: the INJECT replaced vanilla's lists instead of appending, so each agenda has lost vanilla's entries on that side | a tenth or more of the listed movements (at least 3) treated against their list, or `as_listed` 0 while `vanilla_as_listed` is 3 or more: the AI follows vanilla's lists and not the mod's entries, so the INJECT is ignored | **REPLACED:** fix at once, since vanilla's entries are gone from four lists: restate vanilla's whole list in each INJECT (`te_ai_movement_strategies.txt`; `scripts/analysis/ai_agenda_movement_alignment.py` holds a copy of vanilla's lists), or delete the file. **BROKEN:** nothing is lost in play (the AI is indifferent to the four movements, as before); the remedy would be a `REPLACE` of the four agendas, the owner's call (it would wipe another AI mod's INJECTs into them). **NO_VERDICT at the last try:** read the counts: nothing bolstered or suppressed anywhere means the lists don't drive either, and the file can stay or go |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **A. Shipyards make motor ships.** A save from the 1990s on: `save_world_report.py buildings <save> --type building_shipyard`, AI shipyards by base method. | Most shipyards of major powers with the technology on Diesel Shipbuilding or later, not on a steamer method. Before, steamers were a favored good and motor ships were not. | Still mostly steamer methods with motor ships short on the market: read the motor-ship price; if it is high and yards don't switch, the stance isn't the lever (retooling and the input mix are), and the INJECTed key may not have merged. |
| **B. No coal plant for the bonus.** Run the states-by-Electricity-maker count above on a save of about the same date. | Fewer than 144 of 759 states with a level-1 Power Plant beside another maker, and the 95 states with no maker not growing. With Grid Transfer Stations in the build, also count the states whose only maker is a station: they should not sit with no Electricity for years. | The level-1 count unchanged: the restated `ai_value` on vanilla's plant didn't take (the engine kept vanilla's field); nothing is lost. Coal plants built far more than before everywhere (well over 423 buildings): the engine summed the two fields, so vanilla's base and bonus doubled; remove the `ai_value` from `INJECT:building_power_plant` (`extra_buildings.txt`). States with only a station and no power: take `building_grid_transfer_station` out of `te_state_has_a_power_plant`. |
| **B. Wonders and what the builders gave up.** `save_world_report.py buildings` at a comparable date, and for each country that built a wonder since the last save, its University and Government Administration levels in both saves (each building record carries `building=`, `levels=` and its state, and each state record its owner). | About as many wonders as before (16 of 37 at 2058; the value is what they scored with none), none started by a country in default or under a declared bankruptcy, and the builders' University and Administration levels not falling behind other countries of their size (world baseline: 239 Universities, 519 Administrations). | Wonders started in default: `ai_value = 0` does not stop the queue; move the test into each wonder's `possible` for AI countries. Builders with no University: a wonder is still taking the one government slot at the base value; lower `te_ai_wonder_base_value` below 1000 or gate the value on the country having a University. |
| **C. Bureaucracy and institution laws.** With the AI telemetry probe, or `save_country_probe.py --laws` on a few dozen AI countries: each country's bureaucracy balance, and which of the 22 laws it enacted in the last ten years. Count the National Bank's and the Ministry of the Environment's holders with the command above, and read warming at 2015 from the save's global variable `greenhouse_gas_emissions` (÷ 10000 is °C). | Countries with a bureaucracy shortage did not enact a law that founded a new institution while short. Countries with a surplus still enact ministries. At a comparable date about as many countries hold the National Bank (83 of 100 at 2058) and the Ministry of the Environment (80 of 100) as before, and warming at 2015 stays near the baseline's 1.09 to 1.31 °C. | New institutions founded during a shortage: `cached_ai_incorporated_population` may read 0 inside a law's weight (it is unread there), which leaves the check asking only for 10 spare bureaucracy; log it for a few AI countries from a debug event, and if it is 0 go back to `total_population` in `te_ai_new_institution_bureaucracy`. Otherwise read whether the law was the National Bank or the Ministry of the Environment with its other terms (the two the weight can't hold), then raise `te_ai_unstaffed_institution_law_weight`. The National Bank arriving much later across the world: take the branch off `law_national_bank`. Clearly fewer environment ministries and warming above the baseline: take the branch off `law_ministry_of_the_environment`. |

## The AI's construction purchase fits its budget (2026-11-15)

In a market game script sets what an AI government buys of construction each week. Its floor was 10 points for every country, which was several times the whole income of most AI countries, so they borrowed to the engine's pause within months. The floor is now a twentieth of fixed income, never more than 10 points, paid from reserves (nothing with none) or, up to a tenth of it, from the surplus, and at least a fifth of fixed income while the country is short of bureaucracy; the purchase is no longer rounded to whole points. A government with no surplus, no reserves and no such shortage buys nothing, and its queued level waits (owner, 2026-11-16). A paused country buys nothing, whatever its bureaucracy: a purchase through the pause for a queued Government Administration was tried and removed on 2026-11-16 (*Verdict*, below). Checked offline: the script against a model and a week-by-week budget for the long run (`test_construction_market_ai_purchase.py`). In the game, one observer run on the build with that purchase (`main` at 81b947368, 1836 to October 1913) has been read for the pause alone; the rows below are still to be read.

**How to read it.** With the AI telemetry probe (PR #1848) in the build, an observer run's `debug.log` carries a row for each AI country once a year, a twelfth of the world each month: `python3 scripts/analysis/ai_probe_report.py parse <log> --out <dir>` writes them to `snapshots.jsonl`. The fields used below: `cm_public` (the purchase the pulse wrote, points a week), `cm_target` (the formula read on the day of the row), `cm_price` (the smoothed price it divides by), `income`, `fixed_income`, `net_fixed`, `expenses`, `fixed_expenses`, `gold_scaled` and `debt_scaled` (reserves and debt as shares of their limits), `paused`, `default`, `bankrupt`, `queue_gov`, `bur`, `tax_level`, `gov_wage`, the year's counts `n_built_gov`, `n_built_mil`, `n_built_infra` and `n_default`, and per country `con_used_gov`, `con_goods_gov` and `con_used_priv` (government construction points used and their cost that week, and private points used).

**Two things about the probe decide how far the rows below can be read.** The rows are written for the probe as it will be, and each names what to use where a run's log lacks a field.
- *Decimals.* In the first runs `cm_public` printed with no decimals and `cm_target` with one, so a purchase of 0.08 logged as 0. Since #1856 the probe prints both with three. In a log from before it, read the purchase off the bill instead: (`expenses` − `fixed_expenses`) ÷ `cm_price` is the construction billed that week in points at the smoothed price. It counts private construction too, which the investment pool repays (`income` − `fixed_income`), and it reads high while the price paid is above the smoothed one.
- *The construction-used fields.* `con_used_gov`, `con_goods_gov` and `con_used_priv` were printed for two countries a run in the first runs (Great Britain and the United States in one, the United States and the Ottoman Empire in the other: that build printed them for the highest ranks only). `main` prints them with every country's row since #1848's last commit.

The baseline is the build before: the probe's two short runs of February and March 1836 (`/mnt/d/vic3_qa_backups/runs/20261116T060341Z` and `20261116T061004Z`), a long run on `main` at 3a0e13409, and the owner's saves as the save study read them. The rule itself is arithmetic on values the probe logs for every country, and the rows below read it from those.

### Verdict: BROKEN, and the purchase through the pause removed (2026-11-16)

`TE_SELF_CHECK … construction_admin_while_paused` asked whether the engine builds a Government Administration, for an AI country short of bureaucracy, on construction bought while it reports construction paused. It read BROKEN in an observer game on the build that carried it (`main` at 81b947368, 1836 to October 1913; log `/mnt/d/vic3_qa_backups/runs/20261116T161511Z/fixture_debug.log`), in 1877:

`TE_SELF_CHECK BROKEN construction_admin_while_paused country=BIC weeks=14 bought=420.0 wasted_weeks=0 spent=842553 repaid=842553 (no Government Administration level finished on points worth four levels, bought while the engine reported construction paused: it does not build one through the pause)`

Its fallback was taken the same day (owner, 2026-11-16: "Let's do this."): the purchase through the pause and the self-check are out of the script, and a paused country buys nothing again. The row's second fallback, adding the level by script, is not built.

What the line meant. East India bought 30 points a week for 14 weeks. `spent` equal to `repaid` says all the construction billed in those weeks was the private queue's and the investment pool repaid it, so its treasury paid nothing. `wasted_weeks=0` says nothing: `has_wasted_construction` never reads yes while the engine reports the pause (0 of that game's 1,056 paused rows, 35 of them with `con_unused` above 0). The row here expected `wasted_weeks` near `weeks` for points left unspent, and had no case for what happened: the points went to the private queue and the pool paid for them. In no paused row of the game did the government queue use construction (`con_used_gov`, `con_goods_gov`), and in one of the 76 rows of a country buying through the pause the treasury did pay: Uruguay in 1909, 2,370 in the week, with its investment pool at 0. The counts are in `docs/systems/mod_systems/construction.md` § The AI's purchase, *Through the engine's pause*.

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The sites deliver a fraction of a point.** `con_used_gov` against `cm_public` for a small country with a level queued for some weeks. Where the row has no `con_used_gov`: (`expenses` − `fixed_expenses` − (`income` − `fixed_income`)) ÷ `cm_price`, the points billed to the treasury at the smoothed price. | About equal, and above 0 wherever `cm_public` is. A site at less than its full throughput is nothing new (a purchase of 0 already takes it to −100%, and private purchases are fractions), but one country buying a tenth of a point all year is. | `con_used_gov` 0, or no bill at all, where `cm_public` is 0.1 to 1 for weeks: fall back to buying whole points every so many weeks, or a least purchase of one point where the surplus over a few weeks pays for it; the owner's call. |
| **By hand: the construction rule switched.** Free Market Construction to Disabled and back, in a running game. | In the direct game no AI purchase is written; on the first weekly pulse after the switch back each AI country has one again, sized as above. | No purchase after the switch back: `te_construction_market_ai_update_buy` reads the smoothed price, which the pulse sets just before it. |

### Read 2026-11-16: the baseline game against `main`, to 1912

Two unattended AI-only games from 1836 under the owner's last lobby rules: the build before (dab9335f1, the 10-point floor; to 1925) and `main` at 81b947368 (this purchase; to October 1913, when the game crashed on the banking contagion, #1871, which this change does not touch). The probe's figures for the 20 largest AI economies of each decade, the baseline's before the arrow. One game of each build, so a difference counts only where it is large and steady (`docs/testing/ai-probe-runbook.md` § Judging a run, and comparing two).

| The 20 largest | 1830s | 1840s | 1870s | 1890s | 1910–1912 |
|---|---|---|---|---|---|
| Buying any construction, % of readings | 56 → 95 | 54 → 87 | 62 → 75 | 57 → 82 | 43 → 77 |
| Points a week where buying, median | 10.0 → 7.7 | 10.0 → 8.1 | 11.0 → 13.3 | 23.5 → 18.3 | 29.5 → 26.5 |
| Government points used a week, sum | 265 → 243 | 203 → 251 | 235 → 280 | 336 → 488 | 330 → 820 |
| All construction points used a week, sum | 460 → 435 | 550 → 605 | 1,231 → 1,301 | 2,217 → 1,914 | 3,396 → 3,610 |
| Tax, % of GDP, median | 23.7 → 24.2 | 22.7 → 24.5 | 19.0 → 21.3 | 17.5 → 20.9 | 17.7 → 19.1 |
| Construction paused, % of readings | 1 → 0 | 0 → 0 | 6 → 4 | 16 → 4 | 5 → 15 |
| Every other AI country: paused, % of readings | 76 → 0 | 69 → 2 | 61 → 7 | 75 → 11 | 69 → 10 |

- **Debt and pauses: fewer, outside the largest economies' last decades.** AI countries with debt at 40% of the ceiling or more, in single years: 43 → 0 in 1837, 50 → 2 in 1840, 74 → 16 in 1890, 57 → 19 in 1912; declared bankrupt 11 → 1, 30 → 25 and 26 → 7 in 1840, 1890 and 1912. Among the 20 largest the paused share and the share at 40% rose on `main` in 1900–1912 (12% and 15% paused against 10% and 5%; 12% at 40% in both stretches against 8% and 3%), which neither game explains.
- **Tax take** was 0.5 to 4.1 points of GDP higher on `main` among the 20 largest in every decade. That and governments' buying are the two measures the owner expects to carry the least noise between runs (the runbook).
- **What the comparison can say about private construction.** `main`'s private points were lower from the 1880s (the 20 largest, same tags: 1,351 → 1,138 a week in the 1880s, 1,647 → 1,115 in the 1890s), and a read of both games put that on the games' histories, not on this purchase or on the Light code's dividend levy (#1855). Twelve countries whose histories ran alike (Great Britain, the United States, Russia, the Ottoman Empire, the Netherlands, East India, Brazil, Mexico, the East Indies, Portugal, Korea, Awadh) built 26–57% more building levels on `main` in each decade from the 1870s to the 1890s, and 7% fewer in the 1900s. The summed gap came from law paths (China left Traditionalism in 1870 in the baseline and in 1908 on `main`; Japan in 1864 and 1886), lost territory (Austria, Spain, Belgium, the Philippines, Egypt) and a weaker France, and the timing of banking crashes (`main`'s cluster in 1889–1894 in Great Britain, France and Portugal; the baseline's in 1867–1868, 1872–1875, 1883 and 1900–1902). A private point cost the same or less on `main`, unused construction was about 0 in both, and private spending was a 24th of the pool in both. What it cannot say is whether China's law path, the largest single cause, was chance: one game of each build.
- **The lever it measured, not built:** leaving Traditionalism doubles a country's investment-pool income per unit of GDP (China about 6% to 12–13% in both games; Traditionalism is −50% pool efficiency for six strata), worth about 120–280 private points a week to `main`'s China in the 1900s. An AI enact weight for leaving it, for great and major powers or by GDP rank, is a proposal: an INJECT on a vanilla law's weight, the owner's call.

## Small-Economy Construction: three strengths (2026-11-16)

The rule's one "on" setting is now the strongest of three, so the owner can choose how far the rule goes: half the price (*mild*), a fifth (*standard*) or a tenth (*strong*, the old setting under its old name) for a country with almost no GDP, the full price from a GDP of 10 million under all three (`construction.md`, "How the strengths are sized"). Nothing has been run in the game. The self-check above covers every strength, and its line now prints `min`. The probe's fields (`scripts/analysis/ai_probe_key.json`; `docs/testing/ai-probe-runbook.md`) give most of what to read: `gdp`, `income`, `cm_price` (the smoothed price of a point, discount included), `cm_public` (the points the government buys a week), `con_used_gov` (the points its sites used) and `n_built_gov` (government buildings finished since the last snapshot). The factor a country should have is `min` + (1 − `min`) × `gdp` ÷ 10 million, at most 1. The purchase rows assume PR #1854's purchase (the AI buys what its surplus affords); before it, the 10-point floor sets an AI's purchase whatever the strength, and only `cm_price` and the bill follow the setting.

| Check | Expect | If it fails |
|---|---|---|
| **Observer runs, one per strength, ten years** (the overnight probe run with the rule set in the lobby). | Small AI countries (`income` under 5,000 a week at the start) buy more points the stronger the setting: `cm_public` at about the multiple the table in `construction.md` gives (twice off's under mild, five times under standard, nine to ten times under strong for the 1,000-a-week government), `n_built_gov` rising with it, and the 100-point building finished in roughly the years the table gives. Countries above 10 million GDP the same in every game. | Small AI economies growing implausibly fast, or a market's construction price pinned at its floor under strong: the owner's call between standard and mild as the setting to recommend. No difference between strengths: read `te_cc_small_factor` and `te_cc_small_min` on a small country |
| **A switch between strengths in a running game.** Strong, then mild a year later, then standard, then off. | After each switch the tooltip keeps the old factor and adds that the rule has been changed since the last yearly update; at each country's own next yearly pulse its factor moves to the new setting's and the note goes. No country's price moves on the day of the switch. | A price that moves on the day of the switch: a reader takes today's factor instead of the stored one. A country that never follows: its yearly pulse does not store `te_cc_small_min` |

## The Construction Sector's workforce: a third (2026-11-16)

Every Construction Sector tier hires a third of what it did, every automation method cuts the same third and takes about a third of its goods, and Wooden Buildings takes 30 wood instead of 40, so a level makes a margin at base price. One input on each of the next three tiers then sets an even climb (owner): a wage breakeven of 0.10 on Wooden Buildings, 0.16 on Iron-Frame, 0.25 on Steel-Frame, 0.40 on Arc-Welded and 0.63 on Reinforced Concrete, where it was 0.00, 0.04, 0.12, 0.12 and 0.21 (`construction.md` § The sector's workforce and margin). The Construction Site's direct tiers copy the sector's, so a direct game gets the same cut. Nothing has been run in the game.

The baseline is the unattended run on dab9335f1 (1836 to 1925), read for the 20 largest AI economies by GDP in each decade. The probe had no field for the sector's own staffing; the telemetry probe is gaining fields for the sector's occupancy, its levels under 80% staffed, its method and the construction good's price over base. Where a run's log lacks them, read the sectors in a save (`building_construction_sector` under `building_manager`: employment against jobs, and the method) for five or six of the largest economies.

| Check | Expect | If it fails |
|---|---|---|
| **Staffing.** The sector's occupancy and its levels under 80% staffed, for the 20 largest economies by decade. Baseline: their manufacturing levels under half staffed came to 0.91 of their sector levels (Great Britain in 1836, 80 against 82), so the sectors were very likely under half staffed all game. | Most sector levels above 80% staffed in the largest economies from the first decade, and manufacturing levels under half staffed well below the sector's count. | Still under 80% on Wooden Buildings: its margin is under its era's manufacturing (0.10 against a median of 0.15), so take a little more off its inputs; on Steel-Frame (0.25 against 0.34), the same. Under 80% with local wages below the tier's breakeven: the sector's pay is not what holds it back; read the state's unemployed and peasants. |

### First reading (2026-11-16): one game to 1849, the sectors still under-staffed

The test build of § AI law cadence's second read (`bdc33ca56`, with this change and the probe's version 2) ran unattended from 1836 to 1850. The probe read the sector itself (scorecard table 1f), the 20 largest AI economies of each five years, medians:

| Years | Under half staffed, % of levels | Under 80% staffed, % | Mean staffing, % | Subsidized, % | Wooden / Iron-Frame, % of levels | Price over base | Sell orders over buy orders |
|---|---|---|---|---|---|---|---|
| 1836–1839 | 93 | 100 | 32 | 0 | 61 / 39 | 1.30 | 0.53 |
| 1840–1844 | 81 | 97 | 37 | 0 | 60 / 40 | 1.26 | 0.56 |
| 1845–1849 | 81 | 92 | 36 | 0 | 60 / 40 | 1.23 | 0.59 |

- **Staffing: not met in these years.** Most levels sit under 80% staffed and about a third staffed on average, while the same countries' other manufacturing is almost all staffed (3–4% of levels under half, against 35–36% with the sectors counted, table 1c): the sector is what sits idle, as the baseline inferred, now read on the sector itself. Why is unread: the row's next step, local wages against the tier's breakeven, has not been taken.
- **The price: not near base.** 1.23 to 1.30 times base, with sell orders a little over half the buy orders. The baseline's smoothed price (`cm_price`, a different read) was 1.54 and 1.38 times base in the 1830s and 1840s.
- **Construction in the 1840s**, the 20 largest of each year, yearly means, against the two games on earlier builds (`dab9335f1` / `81b947368` / `bdc33ca56`): government points used a week 203 / 251 / 277, private 348 / 354 / 399; buying any construction 54 / 87 / 83% of readings; GDP in 1849 436 / 445 / 450 million, building levels 37,614 / 37,382 / 38,249. The third build differs from the second by this change, #1867's law cadence and the rest of the test build's PRs, so no single one is read here.
- **Not evidence for or against this change yet.** No version-1 field reads the sector's staffing, so neither earlier game can be set beside the table, and this is one game of fourteen years, all of it on Wooden and Iron-Frame Buildings: the middle tiers' row is unread.

## Investors and empty Construction Sectors (2027-01-02)

The sector's `ai_value` now falls with the share of the country's sector jobs filled, and twice as fast as before below base price (`construction.md`, "No sectors nobody works in"). Read it from any long AI run with the probe on: world totals of `bt_construction_sector` and `cs_staffed`, and `cs_price`. The game to compare with is the 2026 start's, January 2027 / 2029 / 2031: 7,016 / 14,315 / 17,965 levels, 87 / 63 / 54% staffed, price 0.92 / 0.84 / 0.83.

| Check | Expect | If it fails |
|---|---|---|
| **No more empty sectors.** Levels and staffing by year in the largest economies. | A country under 70% staffed adds few levels; the world's staffing settles around 80% or higher. | Levels still climb at 60% staffed: the engine's profit terms outweigh a score of 0, so let the value go negative there. |
| **Construction still grows.** `con_used` against the same game. | No lower than before, since the levels missing are the empty ones. | Construction falls and the price stays above base: start the fall lower (`TE_CONSTRUCTION_SECTOR_STAFFING_FULL`, `_NONE`). |

## The Construction Sector's method (2026-12-25)

The AI now picks the sector's method by profit, not output (`construction.md`, "The AI picks the sector's method by profit"). No self-check: a method group's rule can't be read from script.

| Check | Expect | If it fails |
|---|---|---|
| **Staffing by method.** From saves every ten years, AI `building_construction_sector` levels and staffed levels under each base method, for the 20 largest economies (`building_manager`: employment against jobs, and the method); the probe's table 1f gives staffing and the method mix apart. Against the 1946 start's China in January 1950: 41.5 of 84 levels staffed on Steel-Frame. | No method much worse staffed than the one before it in the same country. | Dearer methods still half empty: the AI's score isn't a level's profit as assumed; read a state's wage offer against its input prices. |
| **Not stuck.** The share of levels on the newest method the country has unlocked, five years after it could use it. | Most levels, wherever the good sells at or above base. | Old methods kept at good prices: lower the bar with an `ai_value` on the newer tiers, or put `most_productive` back. |

## The AI's reserve gate: 0.02 (#1877, 2026-11-16)

`NAI.CONSTRUCTION_RESERVES_NEW_CONSTRUCTIONS` is 0.02 in the mod's `extra_defines.txt` (vanilla 0.1): the engine's AI queues a new construction once its gold reserves stay at a fiftieth of their limit after the cost, not a tenth. Why, the table of what each value lets through and what the gate cannot reach (a country in debt holds no reserves): `docs/systems/mod_systems/ai.md` § AI Government Construction, *The reserve gate lowered to 0.02*. Nothing has been run in the game.

**The baseline** is the AI-only run of 2026-11-16 on `main` at 2d26c6b5a, January 1925 to March 1948 (log `/mnt/d/vic3_qa_backups/runs/20261117T000858Z/debug.log`; its yearly probe rows to 1947), read with `scripts/analysis/ai_probe_report.py`. "TOP20" is the 20 largest AI economies of each year, a set that moves. 1925–1929 still carries the build before's debts (a third of AI countries paused), so the figures to compare with are 1930–1947's. The probe fields: `queue_gov`, `gold_scaled`, `debt_scaled`, `net_fixed`, `fixed_income`, `paused`, `default`, `bt_university`, `bt_government_administration`, and `x.innovation` against `x.innovation_max`.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ai_reserve_gate` | any rule, once a game. Each month an AI country is watched for a month if its reserves are 0.03 to 0.08 of their limit, its government queue is empty, it wants a university (innovation under 90% of its cap), may build one (`academia`, at peace, not short of bureaucracy) and passes the budget AI's ratio test (a surplus of a sixth of fixed income, or 15,000); a watch counts only if reserves are still under 0.08 at the next read. The verdict comes at the first global monthly pulse with 3 universities counted, or with 120 watches ended. `uni` is universities queued over watches, `any` watches that ended with anything in the queue, `ctrl` the control, taken once at the verdict: AI countries holding a queued university over AI countries with a government queue | 3 or more governments under vanilla's 0.1 queued a university within a month: the two lowered defines let them. Then read the Checks below for what it cost | none in 120 watches while 3 or more AI countries hold a queued university: something other than the two reserve gates holds a should-have building at 0.1. `any` above 0 with `uni` at 0 says other kinds pass (the engine's must-haves pass with no reserves anyway). NO_VERDICT (1 or 2 universities, or under 3 in the control, so the read may be blind): read the probe rows below | BROKEN: delete the `MONEY_SPENDING_MIN_GOLD_RESERVE_FRACTION_TO_ADD_SHOULD_HAVE` line (vanilla's 0.1 again), since it buys nothing. If the solvency rows below go wrong: delete that line, then the reserve-gate line; the AI construction pass (the next section) already queues for a government the engine has left idle a month (`ai.md`, *Fallbacks*) |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **Solvency: what would show it has gone wrong.** Share of country-years `paused`, at `debt_scaled` 0.4 or more, in debt at all, in `default`, and default episodes a year (a default 12 months or more after the last ended), TOP20 and all AI, by period. | Within the baseline's range. 1930–1947, TOP20: paused 6% (0–9% by period), debt at 0.4 or more 7% (0–10%), in debt 35% (31–39%), in default 0%. All AI: paused 14% (10–16%), debt at 0.4 or more 13% (10–15%), in debt 61% (54–70%), in default 1% (0–2%), about 2 default episodes a year (38 in 1930–1947). GDP-weighted: paused 4.4%, debt at 0.4 or more 4.4%. | Above the range for two periods running, or TOP20 in debt well over 35%: the thinner buffer or the new buildings' upkeep is costing more than the gate saved. Delete the should-have line, then the reserve-gate line (vanilla's 0.1 again); the AI construction pass (the next section) asks the means the rate allows, a margin of its own (`ai.md`, *Fallbacks*). |
| **Research and schools** (#1877, 2026-12-23: the should-have gate at 0.02, a university behind the engine's queue, schools first under 90% literacy). `bt_university`, `innovation` over its cap, `in_schools` over `im_schools`, `bur` and `lit`, TOP20, from 1860. | Better than the run of 1836–1935 (`6e2ac79`): innovation 45–48% of its cap weighted by GDP; more than a third of AI GDP with no university; schools below their highest level in 50–58% of years. | No more universities: read `queue_gov` and `net_fixed` for what still holds them. Schools no higher: the score doesn't decide (or an INJECT of it doesn't reach), so drop it. More countries short of bureaucracy: lower `te_ai_schools_literacy_score`. |

## The AI's reserve and credit by interest rate, and the AI construction pass (#1877, 2026-11-16)

The owner's direction (2026-11-16): "If interest rates are high, requiring a reserve makes sense. If low, no need, and you could even allow spending in (small amounts of) debt." The AI's construction purchase now reads the rate a country pays over the world reference rate: over 4 points it holds part of the surplus back until the country keeps a reserve, up to a tenth of its limit at 7; under 4 it may borrow, up to a tenth of the debt ceiling at 2 and never more than a third of the surplus can carry at a high rate; a financial crisis reads as a high rate, and there is no credit at war or while bubble pressure is 50 or more. A monthly pass queues one level for an AI government the engine has left with nothing queued for a month, where the rate allows it the means, a government in debt among them: the first that applies of a Government Administration while net bureaucracy is under 2% of its usage; the country's first power plant while nothing of its makes Electricity and the grid's pass would not bring it a partner's power; a railway in the state most short of infrastructure, where one is short by more than 2% of its usage; a university while innovation is under nine-tenths of its cap; a highway, then an airport, in a state with a tenth of the country's manufacturing, under the building's level cap; a university, a highway or an airport only beside levels of its kind staffed to 80%; each only where the surplus pays for it within two years. The owner keeps the airport at a loss ("it provides state-level modifiers that make it worth it") and the first plant without a subsidy ("We'll see if that's good enough in practice with playtesting"), both 2026-11-17: the rows below decide. The owner keeps the credit (2026-11-16): a government holding its debt has no reserves, so the engine's own reserve gate queues nothing for it that it does not count critical, and only the pass queues for it. **What a test run must show is whether that keeps out what the engine would have built** (the lock-out rows below). The rule, the evidence and every number: `docs/systems/mod_systems/ai.md` § AI Government Construction, *The reserve and the credit by interest rate* and *The AI construction pass*. Nothing has been run in the game.

**The baseline** is the same run as the section above (1925–1947, `main` at 2d26c6b5a), which logged no rate; the rates to compare with are the January 1925 save's (the 20 largest AI economies: median 4.5, 10th to 90th percentile 2.8 to 9.3; all AI countries: median 12.3, 4.6 to 19.2; the reference rate 2.5). The probe's version 5 logs `rate`, `rate_base`, `cm_reserve`, `cm_credit`, `cm_pass`, `inf_short_states` and `inf_short` on its C2 line and `rail_sites` (the states the railway entry would act on: incorporated, short by more than 2%) at the end of B2, and version 4's P line the electrification fields (`pp_states`, `elec_made`, `elec_used`, `elec_price`, `q_power`) (`docs/testing/ai-probe-runbook.md`). The baseline's probe (version 3) has none of the electrification or infrastructure-shortfall fields: compare those with the start of the test run itself, and the baseline by `bt_power_plant`, `bg_power`, `bt_railway`, `bt_highway` and `bt_airport`.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ai_build_pass` | a market game, once a game. The cohort, closed: the first 36 levels the pass queues for a country in debt or with reserves under 0.02 when it queues (the governments the engine would not queue for), administrations aside. Each is read in the state it was queued in: `built` (the state holds more of the kind than when it queued), `lost` (unbuilt, and none of the kind queued there any more or the government queue empty) or, still queued after 18 months (24 for a railway, 36 for a highway or an airport), `waiting`; the pass queues nothing more for a country while its level is followed, so a re-queue cannot read as built. The verdict once every level of the cohort is read, or 38 months after it fills (`unread`: levels of countries gone meanwhile), on all kinds together; the line also prints built and lost by kind (`uni`, `rail`, `power`, `road`, `air`) and `down`, the pass's built levels of each kind (`uni/adm/rail/power/road/air`, any country) that their state lost again within two years. A START line comes first. No line at all: the pass never queued 36 such levels; read `cm_pass`. | 6 or more built, and lost a quarter or less of built and lost: the engine keeps what the pass queues. **Read OK `built=35 lost=1 waiting=0 unread=0` on August 1, 1981 in the owner's USA game (2026-11-19, 1.15.2): `uni=28/1 rail=3/0 power=3/0 road=1/0`, and `down` 4 university and 3 administration levels lost again within two years** | 6 or more built or lost, half or more of them lost: the engine's spending AI drops a construction queued by script for an AI the engine would not queue for (it cuts should-have spending under 1.05 times expenses with under 20 weeks of reserves). | Queue through the engine instead, lowering the gates that hold it (which cannot reach a country in debt), or place the level with `create_building` as the Strategic Reserve's decision does. NO_VERDICT: read the checks below. Mostly `waiting`: the purchase is not paying for the levels (a pause, or no surplus). |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **Highways and airports.** `bt_highway` and `bt_airport` in countries with Paved Roads or Commercial Aviation and `cm_pass` rising, their staffing, and the treasury's subsidy and `net_fixed` the year after one, read apart under Interventionism and Command Economy (`lw_economic_system`), where the law forces their subsidy, and under the rest. | Levels added in their largest industrial states up to the cap, after their universities reach the innovation cap, each staffed before the next (the pass adds none beside a level under 80% staffed). Under the two laws staffed and subsidized, the subsidy about an airport's 1,850 + 2,250 × the laborer's wage a week at base prices, and a highway's little or none; under the rest an airport at a loss empty, with no subsidy. | Under the two laws `net_fixed` falling well past that per level: prices far off base (aeroplanes dear, or the state's transportation flooded); the owner keeps the airport (2026-11-17), so record it for him. Many empty first levels under the other laws (one per major industrial state can stand empty): the owner's call on a country-wide staffing test. Levels lost (`road`, `air`): the cap read is wrong (a state region split between owners: accepted, a month a year), or the engine refuses the building. |
| **The lock-out.** Countries with `cm_credit` above 0, against the same countries in the baseline: the share of their years in debt (`debt_scaled` above 0); the share of their government levels built (`n_built_gov`) that the pass queued (`cm_pass`'s rise); and the levels of infrastructure, power and military built (`n_built_infra`, `n_built_power`, `n_built_mil`). | Years in debt higher than the baseline's (the credit's standing debt, two-thirds of `cm_credit`), and the pass's share of their government building well above none; infrastructure, power and military built about as before. | Infrastructure, power or military built clearly less than in the baseline while the pass's share is high: the standing debt shuts the engine's own choices out and the pass builds instead (the reviewer's point, 2026-11-16). The owner's call: a smaller credit (`CREDIT_MAX`, its switch), a pass that waits while the country holds debt, or more of what the engine builds on the pass's list (`ai.md`, the candidates). |

## The AI conscript refresh (#1877, 2026-11-18)

At most once a year (it looks monthly, and runs the first month its gate holds) an AI country at peace (no war, no diplomatic play, no army mobilized) removes every conscription center (its smallest first, alone, and the rest once that one is rebuilt current) that holds a battalion three or more eras behind a type of the same unit group it has unlocked, unless the state was cleared in the last five years, and the AI rebuilds the center in its formations' default types. Why, and the stale table: `docs/systems/mod_systems/ai.md` § AI Conscript Refresh.

**The baseline** is the owner's USA game (saves of 1946.2.26 and 1964.11.25, read 2026-11-18 by each battalion's building): among the 20 largest AI economies, Irregular Infantry was 1,406 of 3,953 conscript battalions (36%) in 1946 and 1,598 of 4,207 (38%) in 1964, against 4% of their barracks battalions in both; Japan's 100 conscripts were the same in both saves; Russia's Irregular conscripts grew from 272 to 424. In an observer run the probe's M1 line (`army_conscripts`, `army_tier`, `irregular`) and R1 line (each unit type's share of the army) give the same picture by year, conscripts and regulars together.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ai_conscript_refresh` | once a game: the first conscription center the pass removes, read three months later (`before` and `before_stale` are its battalions as it was removed) | The state has a conscription center again with at least one battalion (`after`) and none stale (`after_stale=0`): the AI rebuilds a removed center, in current types. | `no_center`: no center or no battalion there after three months, a miss as a stale one is since 2026-12-27 (Mongolia, May 1948, read BROKEN on its own), so BROKEN means five misses and no OK: the AI does not rebuild. `stale`: five cleared centers (`misses`) were read and every one came back stale, so the pass renews nothing in this game, or the removal does nothing: read a save. NO_VERDICT `stale`: one center came back stale, so that country's formation defaults are themselves out of date, which the trial catches; expected in the 1946 and 2026 starts, and re-armed for the next clear. NO_VERDICT without it: the state changed owner, it or its country is gone, or the country is at war; re-armed too. A build from before 2026-12-25's third fix calls the first stale center BROKEN: ignore it. | `no_center`: take the pass's line out of `te_ai_conscript_refresh_on_actions.txt` and take it to the owner. `stale`: the same. For one country, nothing more: since 2026-12-25 it clears one center a year as a trial, and the rest only after one comes back current. |
| `TE_SELF_CHECK … ai_conscript_refresh_rule` | once a game, before anything is cleared: the first month the gate holds for an AI country with Trench Works that has a center holding Irregular or Line Infantry. **No line at all** by the time AI countries at peace hold Trench Works (in an observer run, the 1900s) is a finding too: the gate never holds | The stale rule reads that center as stale: the gate holds and the rule's links (the battalion's owner, its technology) work. | The rule reads it as current: the pass clears nothing. No line: the gate never holds for such a country. | BROKEN: read `te_ai_conscript_unit_stale`'s `owner` and `has_technology_researched` links in the console on such a state. No line: read the gate's parts on a large AI country at peace (`is_diplomatic_play_undecided_participant`, an army's `is_mobilized`). |

**First verdicts (read 2026-11-26, from QA harness sessions of 2026-11-21 and 2026-11-22 on the owner's two USA saves; the 1964 one again on 2026-11-26's copies).** Each save was loaded several times and gave the same lines each time, so two games, not more.
- **1964.11.25 save:** `ai_conscript_refresh_rule` OK (Mewar, 1964.11.26); `ai_conscript_refresh` OK three months on (Mewar, `before=8 before_stale=8 after=1 after_stale=0`, 1965.2.1). The AI rebuilt the cleared center in current types, one battalion so far.
- **1946.2.26 save:** `ai_conscript_refresh_rule` OK (Nagpur, 1946.2.27). `ai_conscript_refresh` NO_VERDICT on 1946.5.1 (re-armed), then **BROKEN `stale`** on 1946.8.1: San Marco (`RSM`), `before=19 before_stale=6 after=32 after_stale=32`. Before and after differ, so the clear did happen. San Marco rebuilt the center larger, and every battalion in it is stale, including the 13 that were current before: its formation defaults are out of date, the Russia case below. The pass clears one center as a trial since 2026-12-25 because of this case.
- **1946 start with the late start companion mod (2026-12-24):** `ai_conscript_refresh_rule` OK (Hungary, 1946.1.8), then **BROKEN `stale`**: Hungary (`HUN`), `before=48 before_stale=48 after=48 after_stale=48`, 1946.4.1. The same case as San Marco: its formation defaults are the old types the start gave it. With equal counts the line alone can't show that the center was removed at all; San Marco's could.
- **The next 1946 game (2026-12-25):** `ai_conscript_refresh_rule` OK (Azerbaijan, `AZB`, 1946.1.8), then **BROKEN `stale`**: `before=11 before_stale=11 after=29 after_stale=11`, 1946.4.1. The stale count again came back exactly, beside 18 current battalions, which the next case explains.
- **2026 start of the Modern Day companion mod (2026-12-25):** `ai_conscript_refresh_rule` OK (Switzerland, `SWZ`, January 3), then **BROKEN `stale`** at `before=5 before_stale=5 after=5 after_stale=5` (April 1). Its saves show why. The start's script made Switzerland's one army without `default_unit_types`; by January 8 the army had them, set to Irregular Infantry and Hussars, not its best unlocked types, and they stayed so to April. So the conscripts come in stale and any rebuild is stale again, in the same number: the late start's fresh army gives the old defaults. (The saves don't show the removal itself: the last one before it, January 2, has no conscripts yet, and the five of January 8 stay to April.) San Marco shows that a normal game can hold such defaults too.
- **Azerbaijan's saves (2026-12-25):** its army's defaults were Irregular Infantry and Hussars on February 1 and March 1, 1946, and Trench Infantry and Lancers by April 1, so they caught up by themselves after the pass of January 8; the 11 Irregular Infantry stayed. Hungary's 26 Siege Artillery and 22 Mechanized Infantry of February were 13 Irregular Infantry, 7 Hussars and 4 Siege Artillery in April. The pass didn't do that: neither of its states carries `te_ai_conscript_cleared` (28 states elsewhere do). So something else, unread, also replaces conscripts with the formation's old defaults.
- **The 1946 game of 2026-12-25 with the trial in place (January 1946 to January 1948):** Azerbaijan again, `before=11 before_stale=11 after=11 after_stale=11`, 1946.4.1, logged BROKEN. By the trial's rule that country clears no other center that year (the log doesn't show it). The game before it read the same for `GUS`. The check now counts such a center as a miss and reads the next one cleared.

## AI law weights: schooling at the innovation cap, the mod's groups halved (#1877, 2026-11-28)

Two weights on which law an AI starts (`docs/systems/mod_systems/ai.md` § AI Law Weights: Literacy and the Mod's Groups). Public Schools, Compulsory Primary School and Restricted Child Labor (from Child Labor Allowed only) take +500, vanilla's No Schools figure, while an AI country's research sits at 0.9 of its innovation cap or more; each is an INJECT that restates vanilla's `ai_enact_weight_modifier` and adds the weight on one `add` line. And every law in the mod's 39 own law groups ends its weight with `multiply = te_ai_mod_law_group_factor` and `add = te_ai_mod_law_group_offset`: half its own terms and 100 off the engine's part while the country holds No Workers' Rights, Child Labor Allowed or No Health System. Nothing has been run in the game; the owner chose a self-check over separate runs.

**The baseline** is the AI-only run of 2026-11-16 (1925–1947, the same log as the reserve gate's baseline above), the 20 largest AI economies ("TOP20"): 1 education law and 3 children's rights laws among 193 law starts, 92 of the 193 in the mod's groups (inheritance 14, minority rights 13, judiciary 11, language 8, antitrust 8, IP 7); in 1945–1947 Child Labor Allowed held in 93% of their GDP, Compulsory Primary School in 7%, No Workers' Rights in 82%, No Health System in 71%; 52–66% of their GDP at 95% of the innovation cap or more, and the literacy of those at the cap barely moved (Britain 0.84 → 0.85, the United States 0.67 → 0.71, Russia 0.45 → 0.57). In the owner's USA game, 1964: Child Labor Allowed in 92% of the TOP20's GDP, and 70% of the laws enacted since 1946 and still in force in the mod's groups (#1877's comments).

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `ai_literacy_laws`, **retired 2026-12-23** | read BROKEN in the 1836–1935 run (August 1905: 3 of 40 against the control's 30 of 2,382) | the weight reaches the laws: 9.7% of law starts at the cap against 1.3% under it, over the whole run (`ai.md` § AI Law Weights) | its bar was an absolute tenth, not the control | none needed |

The `TE_INFO ai_mod_law_groups` line of the retired check gave trap 4's read (2026-12-23: 2,187 of 5,847 unreformed, 37%; 23 of 53 reformed): every AI law start since this build first ran, by whether the country held one of the three unreformed social laws (`unreformed`) or none (`reformed`), and the share of each that went to the mod's groups. It has no verdict: the two kinds of country differ in more than the halving. Compare `unreformed` with the TOP20's 92 of 193 before.

With Kuromi's AI (Workshop) in the playset, that mod's Public Schools weight stands and this one's is on the other two laws only (`ai.md`).

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The mod's groups.** The TOP20's law starts by group (the probe's `law_start` events, as #1877's trap 4 read them), and the `TE_INFO ai_mod_law_groups` line. | The mod's share of starts well under 92 of 193 (48%) while No Workers' Rights, Child Labor Allowed or No Health System hold, about a third; the freed starts in labour rights, health, welfare and children's rights. | Still near half: the engine's part of those laws' weight is larger than the offline count says, so lower `TE_AI_MOD_LAW_GROUP_CUT` to −150 or −200. Under a sixth: too strong, raise it to −50. The freed starts in other vanilla groups (taxation, trade, land reform) and not the social ones: the halving works and the social laws have no backers; that is a weight of their own, the owner's call. |
| **What the halving costs.** The TOP20's holdings of the mod's institution laws (a National Bank, the ministries) and of the Rules of War laws; AI countries at peace still holding Total War, and for how long after a war. | Fewer and later than before, none gone. Total War left after a war a little later than before. | A mod system the AI no longer takes up at all (no National Bank among the TOP20 by 1900, no ministry by 1950): exempt that group, two lines out of each of its laws and a line in the test. AI countries holding Total War for years at peace: exempt the Rules of War group the same way. |
| **Interest groups' bonuses** (2027-01-01, `ai.md` § AI Law Weights: Interest Groups' Bonuses). Over an AI-only year, above all from the 2026 start: laws AI countries start while a group that opposes them, the Trade Unions above all, stands at 5 or more, and how many lose the bonus that way (run 37 of the 2026 start: Germany, France, the Netherlands and Czechia, over inheritance laws). | Fewer than in run 37, not none: governments should still anger a group fairly often. | As many as before: lower `TE_AI_UNION_BONUS_LAW_CUT` (−40) and `TE_AI_IG_BONUS_LAW_FLOOR` (−80), but keep the floor above −100. Approval falls by more than the forecast: raise the two `SAFE_APPROVAL` values. None at all: raise the cut. |

## The AI electrification pass (#1877, 2026-11-28)

Monthly, an AI country with Electrical Generation treats each of its power grids, or a state off a grid, as one reach; switches a state's urban centers to electric street lights once its reach's plants could make a quarter of what the reach would use with them on, leaving for 180 days a state the AI put back; queues a batch of coal and oil plant levels (at most 10), sized to light every urban center the reach serves at a quarter, in the reach's largest plant state, one batch at a time a reach, or in the largest unlit city that no grid with plants borders, while it has under a year of government construction queued and fewer than 3 batches of the pass's waiting; and with Electrical Capacitors queues one Grid Transfer Station a month where it would carry the plants' power. Details: `docs/systems/mod_systems/ai.md` § AI Electrification Pass, with the test runs' figures.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ai_power_pass` | once a game: the first 40 batches queued, read once 36 of them are decided (all built, or ended with the government queue empty or after 36 months) | a quarter or fewer of the cohort's levels lost: the plants the pass queues are built | half or more lost: not built within 36 months, or gone from the queue. **BROKEN October 1895 and November 1883** (the runs of 2026-12-01 and 2026-12-23): mostly slow building in countries too small to pay for a plant, not drops; from 2026-12-23 a country queues only what it can finish in 36 months, so a BROKEN in a new game is news (`ai.md` § AI Electrification Pass, #2211) | create the batch at once with `create_building` and charge its cost to the treasury (the owner, 2026-11-28: "If that doesn't work ... you can explore other options") |
| `TE_SELF_CHECK … ai_power_lights` | once a game, when nine-tenths of the first switches are judged (`cohort=`: those of the 60 days from the first, 20 at least), each undone within 180 days or kept that long, so about eight months after the first switch. A revert is judged at once and a kept switch after 180 days, so builds from before 2026-12-28 read a false BROKEN early in a late start (31 of 31 judged in a 1946 one, 64 of 64 on March 1 in a 2026 one): ignore those | three-quarters or fewer undone within 180 days: enough lights stay on to give the first plants buyers (reverts are accepted: owner, 2026-11-28; the 1925 runs read 60% and 65%) | nine-tenths or more undone: hardly a light stays on | `ai_selection = most_productive` on the urban centers' lighting group (run G of 2026-11-21 lit 2,201 levels that way beside seeded plants), or a lock |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The government queue.** The share of the 20 largest with universities, administrations and railways waiting behind the pass's batches. | Batches take their turn; the other kinds still get built. | Universities starved for years: lower `TE_AI_POWER_MAX_BATCH`, or queue only while the government queue is under half a year. |

## Welfare under Universal Basic Income and Post-Scarcity (2026-12-25)

The AI's enactment weight for the two laws never reads the welfare bill: welfare per Social Security level is 1.0 of the Normal Wage under Universal Basic Income and 5.0 under Post-Scarcity. Nobody has measured what that is of GDP, so nothing was built (`common/laws/extra_laws.txt`; the review of AI choices of 2026-12-25).

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The bill.** For AI countries under each law, the year before enactment and one, three and five years after: `welfare` over `week_income` and over a week of GDP (the `TE_AIP X 2` lines, `ai-probe-runbook.md`), debt against the credit limit, and defaults. | Under about a tenth of income more than before, and no wave of defaults. | An affordability term in both laws' `ai_enact_weight_modifier`, on the Capture Standard's pattern (`gw_ai_capture_standard_cost`). |

## The AI chooses methods by profit (#1877, 2026-11-28)

`extra_defines.txt` sets `NAI.PRODUCTION_METHOD_PRODUCED_VALUE_FACTOR` and `PRODUCTION_METHOD_EMPLOYMENT_CHANGE_FACTOR` to 0. The owner, 2026-11-28: "include the defines change for now and check through the next long game how the AI does." What one five-year run showed, and what it can't: `docs/systems/mod_systems/construction.md`, "The AI chooses methods by profit". No self-check: the defines load or they don't, and the first row shows which.

### Checks

| Check | Expect | If it fails |
|---|---|---|
| **The defines bite.** AI industry and mines on No Automation, and plantations and mines on Road Carts, within a year of loading. | Rising at once: in the 1925 run half the automation-capable levels of 16 large AI economies were off after five years, against 22%. | Unchanged: the two lines aren't read (another mod's NAI block, a typo). |
| **The labor-short late game.** The same from era 6 on; AI states with no unemployed or peasants; AI use of the mod's own automation methods and Consumer Robotics. | Automation back wherever wages are high, since profit counts them. | Rich AI economies short of workers with automation off: restore part of the employment factor. |

## AI governments keep acts most of them don't oppose (2027-01-01)

An AI repeals an amendment only when most of its government, by clout, dislikes the parent law (`docs/systems/mod_systems/amendments.md`,
"When the AI Repeals an Amendment"). In the long 2026 game before it, 60 of 203 acts on central banks and schools went in one month. Nothing in
the log or the panels shows a rule that never lets go, or one that still lets go too easily.

| Measure | What to look for |
|---|---|
| Amendments of one kind in two AI-only saves ten years apart | most still there, and some gone: none gone at all means the clout sums read 0 (`te_ai_gov_against_<law>`) |
| A government that dropped one | its groups against the act's law hold over half of the government's clout |

## No subsidies in default (2027-01-01)

Airport and highway subsidies forced by law lapse in default, and the AI drops its others (`docs/systems/mod_systems/ai.md`,
"No subsidies in default").

| Self-check | When | BROKEN means | Fallback |
|---|---|---|---|
| `default_subsidies` | Once a game: an AI country that has been in default a month or more and owns an airport or highway | One is still subsidized: taking `te_law_transport_subsidies` off didn't end the forcing, or the AI put the subsidy back within the month | If the modifier: take the two lines out of the static modifier and set the subsidies per building. If the AI: drop them every week |

| Measure | What to look for |
|---|---|
| Countries bankrupt three times or more in five years, in a long 2026 game | well under the 47 of the game before it. About as many: the rest of their spending is the cause |

## Service costs under a million people (2027-01-01)

A level of an institution costs at least 1 bureaucracy, not vanilla's 10 (`NPolitics.MINIMUM_INVESTMENT_COST`;
`docs/systems/mod_systems/ai.md`, "Service costs follow the population under a million"). No self-check: script can't read
what a level costs.

| Measure | What to look for |
|---|---|
| Government Administration levels and bureaucracy balance of AI countries under 500,000 people after a year (2026: Tonga, Seychelles, Antigua, St. Lucia, Tuvalu) | Offices they no longer need are gone, and they are out of default. Offices kept with a large surplus: the budget AI doesn't close them, so an AI pass should |
| Their institution levels | About where they started. Raised until they need the offices again: the AI spends the saving, so consider 2 |
