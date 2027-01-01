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
| `TE_SELF_CHECK OK ch_board_rows` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z, January 2, 1836: `ranked=99`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | At the first recount with a leader, the board store (`ch_board_store`) holds the leader's row and its capital. | — |
| `TE_SELF_CHECK BROKEN ch_board_rows` | A leader with a capital is ranked, but the store lists no row for it, so the table draws nothing. | Restore the ten fixed rows of before (`ch_board_row_sgui` and `ch_board_row_N`, in git history before CH-2) and keep the head; or write the rows on each player's country instead of a parentless store, as `ch_leaders_display_write` writes the seats. |
| `TE_SELF_CHECK OK ch_art_market` | At the first census with two markets of different GDP, `ch_art_market_gdp` read in a country of another market than the census caller's is that country's own market's GDP (`got` = `own`). The fine-art import correction divides by the right market. | — |
| `TE_SELF_CHECK BROKEN ch_art_market` | It is not: `prev` in the value's `every_country` limit is not the country the value is read in. `got` = `caller` means it is the country that ran the census, as `root` was before 2026-12-18. | Compute the correction in the census instead: in the sweep, save the country (`save_temporary_scope_as`), sum its market's GDP into a country variable with an `every_country` matched on the saved scope, and have `country_fine_art_production` divide by that variable when it is set. |
| `TE_SELF_CHECK OK ch_sp_picker` | The first time the rows are written after the first recount (at that recount, or a click or monthly update after it), a player whose Cultural Hegemony entry is active holds eighteen specialty rows (`ch_spr_<k>` containers) in both of its lists: `ch_sp_picker`, sorted by what each would win, and `ch_sp_rows`, in code order. The picker and the World Specialties grid can draw. | — |
| `TE_SELF_CHECK BROKEN ch_sp_picker` | Fewer than eighteen are listed: a container made on the player's country did not keep, or `ordered_in_list` did not walk every element (until 2026-12-24 it named `max = 17` and walked seventeen, #2759). `ch_sp_rows` full and `ch_sp_picker` short means the sort. | The sort: list the rows in code order in `ch_sp_picker` too, as `ch_sp_rows` is, and give up the picker's sorting. The containers: write them on a parentless global store, as `ch_board_rebuild` does (`ch_board_rows`, OK in game), and read them through `GetGlobalVariable`. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`ch_board_rows` OK (`ranked=70`).

## Milestones tried only where they could pass (#1724)

The entry's monthly pulse tries `cultural_hegemony.8` once the cached share (`var:ch_total`) reaches 5, and `.9` only for the leaderboard's #1. Both events still check the live share.

| Check | Expect | If it fails |
|---|---|---|
| **The 10% milestone.** A game where a country's share passes 10% (or read `has_variable = ch_total` and `var:ch_total` on a country above 10). | `cultural_hegemony.8` within two months of the share passing 10%. | No event while `var:ch_total` reads 10 or more: the gate's `var:ch_total >= 5` isn't evaluated as written; read it with `read "var:ch_total"` on that country. |

## The Technocratic Movement (2026-12-04)

The movement and its creation weight: `cultural_hegemony.md` § The Technocratic Movement. Each check reads a figure the console prints; none needs the harness.

| Check | Expect | If it fails |
|---|---|---|
| **How rare without a technocratic power.** An observer run to 1950 in which no major power enacts Technocracy (read `global_var:ch_ideology_technocratic_share`, 5 or less throughout). Switch the movements probe on (`te_mv_probe_on = 1`, `docs/testing/movements-probe.md`) and count living `movement_technocratic` movements at 1900 and at 1950: the `TE_MV_LONG formed` lines with `type=46`, less the `disbanded` lines with `type=46`. | A handful at most in 1900 and few in 1950, fewer than the positivists in Catholic countries; the movement is a soft cap, so some may form. | Many in 1900: the cap is too soft. Lower `te_tcm_pop_floor` (0.6) first, then `te_tcm_base_weight`. None at all by 1950 even under a later technocratic power: raise them. |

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

Slice 2 of the same spec, and § 11.4's panel (the slot tiles, the picker and the World Specialties grid), built the
same day. Built offline; none of it has been seen in game. The rows the picker and the grid read have a self-check,
`ch_sp_picker`, above. Force a recount with `event te_debug_ch.1`, option F.

| Check | Expect | If it fails |
|---|---|---|
| **The section draws.** Open the Cultural Hegemony tab, then click the Choose tile. | Six tiles: one Choose, the rest dimmed with a technology's icon. After a recount, the World Specialties grid under them and, in the picker, eighteen rows with a "Would win" figure each, the largest first. Without the Ministry, the same, with one line above saying establishment rises at half speed. | Every row's win at 0 after a recount: `ch_sp_<k>_would` was never set; check the census ran (the picker's prize line above 0). |
| **Field figures read.** Open the picker as a large industrial country. | "Our share" above 0% for Art, Cuisine, Science, Finance, Commerce, Fashion, Industry, Martial, Prosperity, Sport, Language and Tourism. | A scale of 0% where the country plainly has the buildings or goods: that field's value (`ch_sp_<k>_field`) reads 0; `every_scope_building`'s `level` and `sg:<good>`'s `state_goods_production` are the two idioms used. |
| **Choosing.** Choose a specialty in the picker, force a recount twice. | Its tile appears at once, its hover "Not Counted Yet"; after each recount the figure rises as establishment gains 10 points; the Specialties row in Where Our Pull Comes From and the raw score rise by the same amount; the country's modifiers list "Specialty: <name>". | |
| **The prize's size.** Read the picker's prize line in an early and a late save. | About 3% of the world total the Raw Score hover gives. | |
| **Slots.** Research Film, Mass Media, Television. | A dimmed tile turns to Choose for each. | |
| **Replacing.** With every slot full, click a tile, then Replace on another row of the picker. | The clicked specialty leaves and the new one takes its tile; the others stay. Closing the picker instead changes nothing. | The new one is refused for want of a slot: the tile's click did not mark it (`ch_sp_replacing`), so `ch_sp_possible_slot` saw no free slot. |
| **Removing and re-choosing.** Remove a specialty after several recounts; choose it again two recounts later. | Its establishment in the hover has fallen by about 7 points, not to zero. | |
| **The Signature.** As a country under 2% share with two specialties, open the picker and hover a Declare button under the table, then press it. | The hover compares what the specialties win now with what the Signature would, and the button reads Declare Anyway when it is less. Pressed: the other specialty leaves, its tile turns gold with an × to end it, the other tiles read Held, and Cultural Protectionism is grayed out with the reason. | |
| **Repeal.** Repeal the Ministry. | Every slot empties at the next monthly update. | |
| **The AI.** In an observer game, ten years after the entry opens, check several countries' tabs. | Slots filled, different countries holding different specialties, small countries with a Signature. | Everyone in the same few: the "would win" figure favors scale too much; raise the weight of specialization. |
| **The leader's share.** Compare the leader's share before and after this slice in the same save. | Lower with specialties: the prizes it does not hold go to others. | Higher: the leader's six cuts outweigh the rest; lower `ch_sp_prize_share` or the slot count. |
| **Cost of the census.** Watch for a hitch at a recount in a late save. | None noticeable. | Eighteen passes over the countries, some walking buildings: compute the field figures on a rotating subset each recount. |

## Soft Power and placed institutes (2026-12-18)

Slice 3 of the same spec. Built offline; none of it has been seen in game.

| Check | Expect | If it fails |
|---|---|---|
| **The stock.** Open the tab and let two months pass. | A Soft Power section: "Soft Power: N of M, +X a month", N rising by X each month and stopping at M. | Stuck at 0: `ch_soft_power_monthly` is not reached from `ch_monthly_country_update`. |
| **Opening an institute.** Open another country's diplomatic actions. | "Open a Cultural Institute" with its conditions listed; on confirming, Soft Power falls by 100 / reach, influence in use rises by 50 (100 for a great power, as for every pact), the panel reads "Cultural Institutes abroad: 1 (2 without upkeep), upkeep 0.0 a month", and the country's modifiers list "Cultural Institutes Abroad". | The count stays 0: `first_country = prev` does not hold in `ch_institute_count_value` where the panel reads it; cache the count in a variable from the monthly update. |
| **Whose institute.** As the host of someone else's institute, read your own count and the cost of an act aimed at the opener. | Count 0, and no 25% discount. | A count or a discount: `has_diplomatic_pact` is true from the target's side too; add the first-country test to `ch_reach_into_target` and the cost values. |
| **Debt closes the newest.** As a player, open institutes past the free ones, in A and then B, until the income is negative, and set `var:ch_soft_power` to minus a year's income before upkeep. Let a month pass. | The Soft Power Debt penalty at its full size, the red alert, and B's institute closes with a notice. | A's closes: `every_in_list` does not walk `ch_institute_hosts` in the order it was filled; keep a counter instead. |
| **Closing.** Declare war on the host, or have the host enact Cultural Protectionism. | The pact breaks and the count falls. | |
| **An act's cost.** Hover Charm Offensive on a country that shares your language and on one with no ties. | The gate line shows the stock; the act costs about 136 and 250 (150 / 1.1 and 150 / 0.6). | The same cost everywhere: `ch_reach_into_target`'s `root` is not the acting country in `possible`. |
| **Acts.** Run each of the four acts abroad and the three at home. | Each takes its cost, shows as running in the panel (abroad: "Charm Offensive: France"), cannot be started again, and frees up after five years. Rehabilitation removes 10 infamy at once. | An act that can be repeated at once: the timed `set_variable` with `days = ch_act_days` did not take a bare script value here; write 1825. |
| **Champion a Movement.** Use it on a country with movements. | The movement your model raises there shows "Championed from Abroad" for five years. | No modifier: `scope:cultural_hegemon` saved in `accept_effect` did not reach the helper. |
| **Court a Bloc Member.** As a bloc leader, use it on a country outside the bloc. | Leverage over it rises by 100 at once. | |
| **The AI.** In an observer game, some years after the first Ministries. | Institutes among the pacts of the leading cultural powers, mostly in countries that share their language; no country with influence below zero because of them. | |
| **Icons.** Look at the five new actions in the diplomatic lens bar. | Each has an icon. They are stand-ins copied from Humanitarian Aid, Diplomatic Alignment and Force Cultural Acceptance until an icon pass draws their own; the actions' own pictures are vanilla's. | |

## The benchmark power and World Events (2026-12-18)

Slices 4 and 5 of the same spec. Built offline; none of it has been seen in game.

| Check | Expect | If it fails |
|---|---|---|
| **The benchmark power.** In a game where two of the top five powers speak different languages (Britain and France, say), hover the Benchmark icon as a small country sharing the second power's language, and as one with no ties. | The first names the second power as its benchmark power with that power's share; the second names the leader. The world's leader shows no Benchmark icon. The line changes only at a recount. | No "Benchmark Power" line anywhere: `exists = var:ch_benchmark_power` or the country stored by `set_variable = { value = scope:ch_reach_src }` does not read back; store the candidate's rank (1 to 5) and read `global_var:ch_rank_N`. The same power for everyone: `scope:ch_reach_src` is not visible inside the script value; pass the reach through a local variable computed in the candidate's own `if`. |
| **The benchmark power's model.** In that small country, open the political movements a year after the recount. | The movement matching the second power's model carries the weaker Hegemon Model Pressure; a country measured against the leader carries the leader's as before. | |
| **World Events: the first call.** Start a game with the journal entry open and wait six months. | The World Events section shows the World's Fair counting down to its call, then "bids are open"; the Games and the Cup say which technology they wait for. With 100 Soft Power the top bar shows Bids Open, and the World Events window gives a chance on each affordable bid. | No countdown: `te_we_month_on_action` did not run `ch_we_monthly`. |
| **The draw.** In an observer game, note the hosts of the first ten events. | Mostly large cultural powers, not always the same one, and no country twice within twenty years more often than chance allows. | The same host every time, or uniformly random hosts: `weight = { base = 1 modifier = { add = var:ch_we_<e>_w } }` does not read the variable; fall back to a ladder of `modifier = { trigger = { var:… >= N } add = N }` bands. |
| **Winning.** Bid lavishly as the leader and win. | The treasury drops at once, "Building for the …" shows among the country's modifiers for 45 months with a weekly expense, the status line names the host and counts down. | Expense of 0: `add_modifier`'s `multiplier = ch_we_weekly_cost` read `gdp` as 0 in that scope. |
| **Losing.** Lose a bid. | Half the Soft Power returns, and the award event says so. | |
| **The year.** Reach the host's year. | One event (triumph, scandal, protest or empty stands); raw pull rises by the spike (the section's "from events hosted" line), "Host of a World Event" for twelve months, Soft Power income up by 2. The line falls by 2 at each recount. The option's tooltip gives the gain, its part of the world's and the modifiers, with no blanks or zeros, and the total matches what the section's line rose by. | The event's title reads "World's Fair" for the Games: `var:ch_we_event_code` was read after another event overwrote it. |
| **Greece revives the Games.** As Greece with Organized Sports, take Revive the Olympic Games before anyone knows Mass Media. | Within a month a feed notice says we host in two years, with no weekly cost. The host's event comes two years on, then another country is named host about two months after that, and so on every four years. | No notice: `ch_we_greece_revived` does not read the decision's variable. No host after ours: a bid of 0 did not enter the draw (`ch_we_games_enter_all`). |
| **The event's name.** Read the award and build events for the Games and the Cup. | Titles and text name the right event. | |
| **A boycott.** As a rival of a host, press Call a Boycott on its card in the World Events window. | 10 Soft Power and 20 relations go; the status line says "(boycotted)"; bloc members on poor terms with the host follow; the host's spike is lower in its year. | The row never shows: `IsShown` with an `op` scope did not reach `is_shown`; give each event its own shown-gate scripted GUI. |
| **Standing instruction.** Set Never and Modest Bid on a card of the World Events window. | Under Never no alert comes; under Modest Bid a bid is placed without one. | |
| **Another country's tab.** Open the Cultural Hegemony tab of another country. | The World Events section shows its lines and no Open World Events button. | |

## The six Soft Power acts of 2026-12-27

| Check | Expect | If it fails |
|---|---|---|
| Offer Mediation between two AI countries at war, then let them make peace within two years | Both war support breakdowns show "Foreign mediation" at −0.5. In the month after the peace, "A Peace We Brokered", +100 Soft Power, and neither country keeps `ch_mediated_with` | Read `ch_soft_power_monthly`'s mediation block: `has_war_with = PREV.var:ch_mediation_foe` is the untried read |
| Institute as Cover, then get an operation there caught | The institute closes, both sides get a notice, and Soft Power falls by at most 200 | `covert_warfare.1`'s `after` |
| Watch the host's notice when cover begins | It speaks of staff at the institute, never of covert operations | Reword `ch_institute_cover_action_action_notification_desc` |

## Art as the price of the programmes (2026-12-31)

1. **The purchase follows the programmes.** With two funding steps, the capital's Seat of Government buys twice the
   tooltip's Art per Step (read the building's goods, not its modifier), and nothing a month after the last programme ends.
2. **One building, in the capital.** After a capital move, a civil war and an annexation: one Seat of Government a
   country within a month, none left elsewhere. A new one buys nothing until a programme runs.
3. **The AI's programmes.** In an unattended run past Mass Media: AI countries still fund them, and none pays over 2% of
   GDP a year for art.
4. **A world event's goods.** While a country that won a bid builds, its Seat of Government buys what the bid's tooltip
   said (6 steel, 5 glass, 10 services and 1 fine art a set, on top of its other purchases), and nothing a month after the
   year begins. AI countries still bid: a call nobody answers for decades means `ch_we_ai_bill_max` is too low.
5. **A station and shelters.** With an Antarctic station open, the Seat of Government buys 100 oil, 50 engines, 25 tools and
   25 electronic components more a week, and nothing for it a month after it closes. AI countries still keep stations.
