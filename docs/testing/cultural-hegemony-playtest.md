# Cultural Hegemony play-test checklist

What the next play-test should look at for the Cultural Hegemony panels after the 2026-10-27 GUI and localization audit
(CH-1 to CH-15, `docs/audits/gui_audit/hegemony_covert.md`). In-game checks do not gate a merge (CLAUDE.md, "In-game
checks: self-checks and the play-test list"): the branch landed on the offline gate, and these are the things only the
game can show. Strike a fixed item through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Console harness:** `event te_debug_ch.1` (Ministry of Culture, a funding cap and three programs running; us at rank
  1; us outside the top ten; an empty slot 5; the Ministry repealed). Each helper rebuilds the board
  (`ch_board_rebuild`), so the table follows at once.
- **Board rows:** the board fills at the first recount after the update (about six months, or the end of a war). On an
  older save, the table is replaced by "The board fills at the next recount." until then.
- **Logs.** Read `debug.log`, not `error.log`. Search `TE_SELF_CHECK` for the self-check below, and `Failed to fetch
  variable` and `Data error in loc string` for anything the panel's new reads get wrong.

## Self-checks

| Line | Means | Fallback if BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK ch_board_rows` | At the first recount with a leader, the board store (`ch_board_store`) holds the leader's row and its capital. | — |
| `TE_SELF_CHECK BROKEN ch_board_rows` | A leader with a capital is ranked, but the store lists no row for it, so the table draws nothing. | Restore the ten fixed rows of before (`ch_board_row_sgui` and `ch_board_row_N`, in git history before CH-2) and keep the head; or write the rows on each player's country instead of a parentless store, as `ch_leaders_display_write` writes the seats. |

## The Top Cultural Powers board (CH-2, CH-7)

| Check | Expect | If it fails |
|---|---|---|
| **The table.** Open the Hegemony tab of the Society panel and the journal entry. | A head (#, Country, Share, Change, Model), then one line per country: rank, a small flag, the name, its share, an arrow and a signed change, and a colored swatch. The columns line up under the head. | A blank flag or name: `ScriptContainer.MakeScope.Var('ch_board_capital').GetState.GetCountry` does not resolve inside this datamodel; compare the covert network rows, which read the same chain. The first head blank or drawn `##`: `je_ch_board_head_rank` is written `##` since #266 (a literal hash, as vanilla's `BUILDING_RANK` writes it); put the single `#` back with a `# REVIEWED` on the line. |
| **Hovers.** Hover a flag, a swatch, a row and the Change and Model heads. | The flag names the country and opens it on click. The swatch names the model and its laws. The row lists that country's pull components at the recount, only the ones that are not zero, and they add up to its Raw Score with the Pull Multiplier. The heads explain the column. | An empty row hover: a `ch_board_tt_*` fragment did not render through `SelectLocalization` in a datamodel tooltip (gotcha #24); show every line instead. |
| **Us.** With `te_debug_ch.1` put us at rank 1, then outside the top ten. | The arrow marks our row at rank 1. Outside the top ten no row is marked and "Our Rank: 14 of 168" follows the table. | No arrow: the marker's comparison of `ch_board_rank` with `ch_rank_self_display` failed. |
| **A gone country.** Empty slot 5 with the harness, or annex a ranked country between recounts. | Row 5 is gone and the others keep their places; an annexed country's row reads "A country that no longer exists" within a month, with no flag. | |
| **Change.** Let two recounts pass. | Each country's change is against its own share at the recount before (a newcomer to the top ten shows its own change, not the difference from the previous occupant of its rank). | |

## Overview and breakdown

| Check | Expect | If it fails |
|---|---|---|
| **The programs cell (CH-9).** Look under the share pie and the Leading Powers. | One Banking-style box: the Ministry of Culture icon, "Programs", "2 of 4 Running" and "Funding 2 / 5". Without the law: the icon dimmed and "No Ministry" in red. Hover: each program Running or Idle and the funding cost, or the Ministry requirement. | A box drawn at the wrong size or font: `te_banking_ov_cell` from `banking_dashboard_widget.gui` did not reach this file; copy it under a `te_ch_` name. |
| **The Hegemony Bonus (2026-11-03).** Look beside the programs cell on the Society panel's Hegemony tab, the Timeline Extended window's tab, another country's National Info and the journal entry; then hover it. Compare with the Cultural Hegemony icon in the entry's modifier strip. | Two cells side by side, neither cut off, the row centred under the pie. With a share of 1% or more: the modifier's icon, "Hegemony Bonus", "Active" and "Strength ×12.3" (the share at the last monthly update). Hover: the eight effects at that strength, each green and signed ("+3.1%", "+1.2"), the same figures as the modifier strip's tooltip up to its rounding (the engine shows migration attraction to 0 decimals). Under 1%: the icon dimmed, "None" and "From 1% Share". Another country's tab shows that country's bonus. | Figures off from the strip's: a `ch_bonus_unit_*` differs from the static modifier (the test should have caught it). A blank or zero hover while the strip shows the modifier: `je:je_cultural_hegemony ?= { has_modifier = … }` failed inside `ch_bonus_strength_display` from a GUI read; read `var:ch_effect_mult_cached` alone and zero it in the pulse's `else`. Logged `Data error in loc string`: the `SelectLocalization` on `GreaterThan_CFixedPoint` in `je_ch_ov_bonus_tt`; gate it on a scripted GUI instead. |
| **Type sizes (CH-15).** Read every section at the new sizes. | Rows and values at 17, subheadings at 20, the overview at 16. Nothing ends in "...", the first row's four cells fit side by side, and a long country name in the board wraps rather than elides. | Widen the cell, then re-budget it in `test_cultural_hegemony_layout.LabelBudgetTest`. |
| **The tier hover (CH-5).** Hover the tier icon. | Its full name and blurb, then "Next: Significant from 10% share" (the next tier and its threshold), or "The highest tier." at Hegemon. | |
| **The breakdown (CH-1, CH-3).** With Prestige and a Pull Multiplier, as a major power below the world average standard of living. | The Pull Multiplier closes the components ("+25%", green), then the rule, then Raw Score alone. The Standard of Living row shows a red negative value, and its hover says "Counted at ×0.50 for our rank". | |
| **The funding level (CH-4).** Hover "2 / 5" beside Program Funding. | Funding Level, the maximum, the Ministry of Culture institution and the two technologies that raise it, and the breakdown of where the cap comes from now. | A blank breakdown: `GetValueWithBreakdownFor` failed here; the sentence above it still says how to raise it. |
| **The history legend (CH-12).** Look under the History chart. | Two columns of short names ("Mixed", "Theocratic"), each with its full name and laws on hover, as in the models legend above. | |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`ch_board_rows` OK (`ranked=70`).

## Milestones tried only where they could pass (#1724)

The entry's monthly pulse tries `cultural_hegemony.8` once the cached share (`var:ch_total`) reaches 5, and `.9` only for the leaderboard's #1. Both events still check the live share.

| Check | Expect | If it fails |
|---|---|---|
| **The 10% milestone.** A game where a country's share passes 10% (or read `has_variable = ch_total` and `var:ch_total` on a country above 10). | `cultural_hegemony.8` within two months of the share passing 10%. | No event while `var:ch_total` reads 10 or more: the gate's `var:ch_total >= 5` isn't evaluated as written; read it with `read "var:ch_total"` on that country. |
| **The 25% milestone.** The leaderboard's #1 at 25% or more. | `cultural_hegemony.9` within a month. | No event: read `THIS = global_var:ch_rank_1` on that country; the gate in the pulse holds the same three conditions as the event's trigger. |

## The Technocratic Movement (2026-12-04)

The movement and its creation weight: `cultural_hegemony.md` § The Technocratic Movement. Each check reads a figure the console prints; none needs the harness.

| Check | Expect | If it fails |
|---|---|---|
| **The weight with no technocratic power.** In an ordinary game after the first recount, `read te_tcm_creation_weight` in a country with Central Archives, and `read global_var:ch_ideology_technocratic_share`. | At 5% share or less: 5, ×1.25 for each of Philosophical Pragmatism, Modern Management Techniques and Computing Machines (8.75 with all three). Above 5%: 5 + 5 × (the share − 5), times the same. | 0 or an error: the global's name or scope; the census writes it in `ch_finish_model_bucket`. |
| **The weight under a technocratic leader.** Enact Technocracy in the leading cultural power (`global_var:ch_rank_1`), wait for the next recount, then read the weight in a country that carries the Foreign Cultural Benchmark. | The share term above, plus 100 × that country's `var:ch_benchmark_applied`; several times 100 for a country well behind the leader. | No benchmark term: `global_var:ch_rank_1_ideology` is not 13 for the leader (read it), or `ch_trails_hegemon` fails there. |
| **It forms.** Same game, a few years on, in countries with Central Archives and many engineers, academics and bureaucrats. | Technocratic Movements appear in several of them; each wants Technocracy, its leaders are positivists, and its icon is the Technocratic ideology's. | None anywhere: the weight picks it but pop support stays under 2.5%. Raise the professions' figures in its `pop_support_weight` or `te_tcm_pop_example_mult`. |
| **The pop support hover.** Hover the movement's support, once with the model at 5% of world culture or less and once above. | A line "Technocratic Model's Share of World Culture": ×0.6 at 5% or less, ×1 at 25%, ×1.1 at 30%. No `Data error` or `Failed to fetch` line in `debug.log` naming `te_tcm_pop_example_mult`. | No line, or an error: `owner.te_tcm_pop_example_mult` does not resolve in a pop's scope there. Compute it inline from `global_var:ch_ideology_technocratic_share` instead. |
| **How rare without a technocratic power.** An observer run to 1950 in which no major power enacts Technocracy (read `global_var:ch_ideology_technocratic_share`, 5 or less throughout). Switch the movements probe on (`te_mv_probe_on = 1`, `docs/testing/movements-probe.md`) and count living `movement_technocratic` movements at 1900 and at 1950: the `TE_MV_LONG formed` lines with `type=46`, less the `disbanded` lines with `type=46`. | A handful at most in 1900 and few in 1950, fewer than the positivists in Catholic countries; the movement is a soft cap, so some may form. | Many in 1900: the cap is too soft. Lower `te_tcm_pop_floor` (0.6) first, then `te_tcm_base_weight`. None at all by 1950 even under a later technocratic power: raise them. |
| **Agitators.** Read the movement's possible agitators. | Positivists, and Intelligentsia and Industrialists characters. No `debug.log` error naming `scope:interest_group` in `character_support_trigger`. | An error: drop the `scope:interest_group` branch and keep the positivists. |
| **It disbands.** Enact Technocracy (or Algorithmic Governance) in a country with the movement. | The movement disbands within the engine's next movement update and does not reform while the law holds. | It lingers: `has_law_or_variant` did not match; use `has_law` on both laws. |
| **The hegemon's push.** Under a technocratic leader with 15% or more of world culture, open a Technocratic Movement abroad. | Its activism shows the Technocratic model pressure (`ch_hegemon_model_pressure`), and the positivists or the transhumanists get it only where this movement is absent. | The push lands on the positivists while this movement exists: `ch_apply_hegemon_movement_pressure`'s Technocratic branch. |
| **Hereditary Bureaucrats.** A country under Hereditary Bureaucrats with the movement. | Its activism has a line "Has Hereditary Bureaucrats", +0.1. | |

## Art exports, the Audience and reach (2026-12-18)

Slice 1 of `docs/superpowers/specs/2026-12-18-cultural-hegemony-specialties-design.md`. Built offline; none of it has
been seen in game, and it has no self-check line yet.

| Check | Expect | If it fails |
|---|---|---|
| **Exports are read.** As a country that exports fine art, hover the Art row. | "Fine art made" and "Fine art exported" lines, the exports and the world's exports both above zero, and the two "This gives" figures adding up to the row's value before the art multiplier. | Exports at 0 for an exporter: `market_goods_exports` under `mg:fine_art` does not read from a script value; fall back to `market_goods_sell_orders` less consumption, or weight production alone. |
| **How much art crosses borders.** In a late observer save, compare the world's fine art exports with its production (the same hover on a few countries). | Enough trade that the leading exporters' export term is limited by their share, not by the absolute figure. | Very little art traded: lower the export weight or give the export term a floor (spec § 9). |
| **A shared market.** As a customs-union member that makes little of the market's art, hover Art. | Its exports are a small slice of the market's, not all of them. | |
| **The Audience.** Hover the Pull Multiplier as Great Britain, as Spain and as Japan. | An Audience line: large for Britain and Spain once the Americas are independent, near zero for Japan. It changes only at a recount. | Zero everywhere: `ch_population_share` (`multiply = total_population_share`) read 0 inside `change_local_variable`; store the share in a variable first. |
| **Reach.** As a country that shares its benchmark power's language, and as one with no ties, hover the Benchmark icon. | "Reach of that power here" near ×1.1 and ×0.6, and the legitimacy loss in the same proportion. | The same reach everywhere: one of the tie triggers does not take `global_var:ch_rank_1` as its target; save the leader as a scope in the pulse and read `scope:`. |
| **The lingua franca.** Let ten years pass under one leader, then read `ch_lf_progress` (the Lingua Franca concept's figures; the Benchmark hover's reach rises with it). | About 10 points, +0.1 reach for that leader everywhere. | |
| **Who leads.** In an observer game to 1936, note the leader's share and how many countries hold 10% or more, against a game from before this change. | The spec's § 12 targets: usually under 30%, three or more countries at 10%. | Tune the two art weights and the Audience's size first. |

## Specialties (2026-12-18)

Slice 2 of the same spec. Built offline; none of it has been seen in game, and it has no self-check line yet. Force a
recount with `event te_debug_ch.1`, option F.

| Check | Expect | If it fails |
|---|---|---|
| **The section draws.** With the Ministry of Culture, open the Cultural Hegemony tab. | A Specialties section under Cultural Programs: a slots line, "Our Specialties" (empty at first) and "On Offer" with a "Would win" figure and a Choose button on each row. Without the Ministry, one line saying it is needed. | No rows on offer after a recount: `ch_sp_<k>_state` reads 0, so `ch_sp_<k>_would` was never set; check the census ran (`ch_sp_prize` in the slots line above 0). |
| **Field figures read.** Hover each row on offer as a large industrial country. | "Our scale" above 0% for Art, Cuisine, Science, Finance, Commerce, Fashion, Industry, Martial, Prosperity, Sport, Language and Tourism. | A scale of 0% where the country plainly has the buildings or goods: that field's value (`ch_sp_<k>_field`) reads 0; `every_scope_building`'s `level` and `sg:<good>`'s `state_goods_production` are the two idioms used. |
| **Choosing.** Choose a specialty, force a recount twice. | It moves to "Our Specialties" at once with "Wins 0.0"; after each recount the figure rises as establishment gains 10 points; the Specialties row in Where Our Pull Comes From and the raw score rise by the same amount; the country's modifiers list "Specialty: <name>". | |
| **The prize's size.** Read the slots line in an early and a late save. | About 3% of the world total the Raw Score hover gives. | |
| **Slots.** Research Film, Mass Media, Television. | The slots line's total rises by one each. | |
| **Removing and re-choosing.** Remove a specialty after several recounts; choose it again two recounts later. | Its establishment in the hover has fallen by about 7 points, not to zero. | |
| **The Signature.** As a country under 2% share with two specialties, hover a row's Signature button, then press it. | The hover compares what the specialties win now with what the Signature would; a red line if it is less. Pressed: the other specialty leaves, the row reads "Signature" with an End button, Choose and Cultural Protectionism are grayed out with the reason. | |
| **Repeal.** Repeal the Ministry. | Every slot empties at the next monthly update. | |
| **The AI.** In an observer game, ten years after the first Ministries, check several countries' tabs. | Slots filled, different countries holding different specialties, small countries with a Signature. | Everyone in the same few: the "would win" figure favors scale too much; raise the weight of specialization. |
| **The leader's share.** Compare the leader's share before and after this slice in the same save. | Lower with specialties: the prizes it does not hold go to others. | Higher: the leader's six cuts outweigh the rest; lower `ch_sp_prize_share` or the slot count. |
| **Cost of the census.** Watch for a hitch at a recount in a late save. | None noticeable. | Eighteen passes over the countries, some walking buildings: compute the field figures on a rotating subset each recount. |

## Soft Power and placed institutes (2026-12-18)

Slice 3 of the same spec. Built offline; none of it has been seen in game.

| Check | Expect | If it fails |
|---|---|---|
| **The stock.** With the Ministry of Culture, open the tab and let two months pass. | A Soft Power section: "Soft Power: N of M, +X a month", N rising by X each month and stopping at M. | Stuck at 0: `ch_soft_power_monthly` is not reached from `ch_monthly_country_update`. |
| **Opening an institute.** Open another country's diplomatic actions. | "Open a Cultural Institute" with its conditions listed; on confirming, Soft Power falls by 100 / reach, influence in use rises by 50 (100 for a great power, as for every pact), the panel reads "Cultural Institutes abroad: 1 of 2", and the country's modifiers list "Cultural Institutes Abroad". | The count stays 0: `first_country = prev` does not hold in `ch_institute_count_value` where the panel reads it; cache the count in a variable from the monthly update. |
| **Whose institute.** As the host of someone else's institute, read your own count and the cost of an act aimed at the opener. | Count 0, and no 25% discount. | A count or a discount: `has_diplomatic_pact` is true from the target's side too; add the first-country test to `ch_reach_into_target` and the cost values. |
| **Closing.** Declare war on the host, or have the host enact Cultural Protectionism. | The pact breaks and the count falls. | |
| **An act's cost.** Hover Charm Offensive on a country that shares your language and on one with no ties. | The gate line shows the stock; the act costs about 136 and 250 (150 / 1.1 and 150 / 0.6). | The same cost everywhere: `ch_reach_into_target`'s `root` is not the acting country in `possible`. |
| **Acts.** Run each of the four acts abroad and the three at home. | Each takes its cost, shows as running in the panel (abroad: "Charm Offensive: France"), cannot be started again, and frees up after five years. Rehabilitation removes 10% of infamy at once. | An act that can be repeated at once: the timed `set_variable` with `days = ch_act_days` did not take a bare script value here; write 1825. |
| **Champion a Movement.** Use it on a country with movements. | The movement your model raises there shows "Championed from Abroad" for five years. | No modifier: `scope:cultural_hegemon` saved in `accept_effect` did not reach the helper. |
| **Court a Bloc Member.** As a bloc leader, use it on a country outside the bloc. | Leverage over it rises by 100 at once. | |
| **The AI.** In an observer game, some years after the first Ministries. | Institutes among the pacts of the leading cultural powers, mostly in countries that share their language; no country with influence below zero because of them. | |
| **Icons.** Look at the five new actions in the diplomatic lens bar. | Each has an icon. They are stand-ins copied from Humanitarian Aid, Diplomatic Alignment and Force Cultural Acceptance until an icon pass draws their own; the actions' own pictures are vanilla's. | |
| **The benchmark power.** In a game where two of the top five powers speak different languages (Britain and France, say), hover the Benchmark icon as a small country sharing the second power's language, and as one with no ties. | The first names the second power as its benchmark power with that power's share; the second names the leader. The world's leader shows no Benchmark icon. The line changes only at a recount. | No "Benchmark Power" line anywhere: `exists = var:ch_benchmark_power` or the country stored by `set_variable = { value = scope:ch_reach_src }` does not read back; store the candidate's rank (1 to 5) and read `global_var:ch_rank_N`. The same power for everyone: `scope:ch_reach_src` is not visible inside the script value; pass the reach through a local variable computed in the candidate's own `if`. |
| **The benchmark power's model.** In that small country, open the political movements a year after the recount. | The movement matching the second power's model carries the weaker Hegemon Model Pressure; a country measured against the leader carries the leader's as before. | |
| **World Events: the first call.** Start a game with the journal entry open and wait six months. | The World Events section shows the World's Fair counting down to its call, then "bids are open"; the Games and the Cup say which technology they wait for. With 100 Soft Power the call event arrives with a chance on each affordable bid. | No countdown: the monthly on-action never took `ch_we_tick_lock` (a timed global variable with `value = yes`); set it with a number. |
| **The draw.** In an observer game, note the hosts of the first ten events. | Mostly large cultural powers, not always the same one, and no country twice within twenty years more often than chance allows. | The same host every time, or uniformly random hosts: `weight = { base = 1 modifier = { add = var:ch_we_<e>_w } }` does not read the variable; fall back to a ladder of `modifier = { trigger = { var:… >= N } add = N }` bands. |
| **Winning.** Bid lavishly as the leader and win. | The treasury drops at once, "Building for the …" shows among the country's modifiers for 45 months with a weekly expense, the status line names the host and counts down. | Expense of 0: `add_modifier`'s `multiplier = ch_we_weekly_cost` read `gdp` as 0 in that scope. |
| **Losing.** Lose a bid. | Half the Soft Power returns, and the award event says so. | |
| **The year.** Reach the host's year. | One event (triumph, scandal, protest or empty stands); raw pull rises by the spike (the section's "from events hosted" line), "Host of a World Event" for twelve months, Soft Power income up by 2. The line falls by 2 at each recount. | The event's title reads "World's Fair" for the Games: `var:ch_we_event_code` was read after another event overwrote it. |
| **The event's name.** Read the award and build events for the Games and the Cup. | Titles and text name the right event. | |
| **A boycott.** As a rival of a host, press Call in the Call a Boycott row. | 10 Soft Power and 20 relations go; the status line says "(boycotted)"; bloc members on poor terms with the host follow; the host's spike is lower in its year. | The row never shows: `IsShown` with an `op` scope did not reach `is_shown`; give each event its own shown-gate scripted GUI. |
| **Standing instruction.** Press Change on an event's row. | Ask Me, Modest Bid, Never in turn. Under Never no call event comes; under Modest Bid a bid is placed without one. | |
| **Another country's tab.** Open the Cultural Hegemony tab of another country. | The World Events section shows its statuses with no buttons to press. | |
