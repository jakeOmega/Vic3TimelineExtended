# Performance fixes play-test checklist

What the next play-test should look at in the changes made for speed (`docs/audits/late_game_performance.md`). In-game
checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline
gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck
through with the commit that fixed it.

## Strategic Reserve: who the AI founds one for (2026-11-12)

The AI's founding tier (`st_res_ai_hub_gdp_tier`) needs 100 million GDP from a minor inside another country's market,
and 10 million from a great or major power or a market leader, as before. For a minor below it the decision's
`ai_chance` and the hub's `ai_value` read 0. Read in an AI observer run from 1836 to about 1930, or in any new game
played that long; a save from before the change keeps its hubs. Each founding through the decision logs
`TE_ST_RES: founded class=… country=TAG date=…` in `debug.log`, with the class it held that day: `major` (by rank),
`leader` or `minor` (the tier held), `player` (a human outside both), or `zero_weight` (an AI whose `ai_chance` read 0).

| Check | Expect | If it fails |
|---|---|---|
| Who founds a hub | Count the `TE_ST_RES: founded` lines by class. No `zero_weight` line, and `minor` lines few. Holders of `je_strategic_reserve` today may include poorer minors without anything being wrong: a country that founded as a major or a market leader and later lost the rank or joined another's market keeps its hub, and so does a secession that took a hub state and won. Fewer holders than the 55 of the game measured; about 25 by 1931 is the fewest to expect, not the most | A `zero_weight` line: the AI took a decision whose `ai_chance` is 0, against vanilla's `000_decisions_help.txt`. Report it before choosing a fix: a gate in `possible` would bind players too |

## Solar and antimatter slot gates (2026-11-23, #1964, #1965)

The antimatter rows are obsolete: the Engine and Warhead Plant lost their slots when antimatter became a traded good (2026-12; `antimatter-playtest.md`). Check the receiver only.

The Solar Power Receiver's, Antimatter Engine's and Antimatter Warhead Plant's `possible` reads only the slot modifier
(a slot no built level takes); the exact count, which subtracts queued levels and walks the owner's states, is their
`can_build_government`. An existing Engine or Warhead Plant can no longer be expanded without a slot, and each of their
built levels takes a whole slot whether staffed or not. Nothing here has been seen in game. Use a late save with Orbital
Solar Collector or Antimatter Containment Facility levels.

| Check | Expect | If it fails |
|---|---|---|
| AI uptake | AI governments with slots still build receivers and Engines | None queued over ten years with slots free: the AI's planner skips a building whose `can_build_government` holds a walk, or needs `ai_value`; compare with the mine |
## Batched private investment (2026-11-27)

Once a country's investors place 800 levels at home in a month with the private queue at the engine's 1,000, each level
they queue at home gets a batch of the same building beside it (100 levels a pick at most, to a tenth of its size
queued; 10 and a fiftieth for a local good's), so the engine's weekly investment pass makes far fewer decisions
(`docs/systems/mod_systems/construction.md` § Batched Private Investment; `docs/audits/late_game_performance_2050.md`,
proposal 4). **One harness session has run** (2026-11-27, `20261127T082220Z`: batching forced on for the USA by a
setup, 25 days; `construction.md` § the first run): the rows it answered are struck through below. It ran the first
batch rule (a hundred as the most a building could have queued); the rule as it stands, a country switching on by
itself, ownership, payment and a long game are still to see. **A second set of sessions** (2026-12-06, the owner's Logothesion of April 2043 and January 2044, batching on by itself for 34 and 44 months; `docs/audits/late_game_performance_2044.md`, finding 5) timed the rule as it stood and found most picks single levels of buildings past their tenth: the rule past the tenth dates from it. Use the
2050 USA copy (`te_qa_copy_iua2050_20261126`) and the report's method (`profile start`, `advance`, `weekest.py`). A
country is watched at its first monthly pulse after the load and batches from the second. The save is of 6 February
2050, so the USA is watched on 1 March, `TE_BI on` prints on 1 April, the weeks to time are April's, and
`batch_invest_month` reads on 1 May: advance about 90 days. The rule (Batched Private Investment) switches between the
two in one save, and switching it off and on re-arms a trip.

**The first batch** queues construction from inside the engine's own construction hook, which nothing in the mod had
done before. `TE_SELF_CHECK START batch_invest_queue` prints just before it. In the session of 2026-11-27 it went
through: 19 batches, 1,448 levels, none refused. If a game ever crashes or hangs in a week with that line the last
`batch_invest` line in `debug.log`, switch the rule off in that save and report.

### Self-checks

In `debug.log`, each after a `TE_SELF_CHECK START` line of the same name. The fallbacks are written out in
`te_batch_investment_effects.txt` above each check.

| Line | When it reads | OK means | BROKEN means, and the fallback |
|---|---|---|---|
| ~~`batch_invest_hook`~~ (OK 2026-11-27: 597 picks seen at home, 1 unseen) | A watched country's monthly pulse. OK once a game; BROKEN once for each country | Ten picks or more seen at home in a month, and the queue's unseen growth no more than twenty times that: the hook runs as investors queue levels | That country's sixth month at the engine's limit, the pool paying, without that: the hook runs after the pass, or not for private levels. The country never batches. Fallback: batch from a weekly pulse over buildings under construction, with the ceiling above 1,000 (the owner's call: it builds more) |
| ~~`batch_invest_queue`~~ (OK 2026-11-27: asked 99, queued 99) | Once a game: START before the first batch of two levels or more, the verdict after | `queued` = `asked` | The effect was refused from the hook (`queued` under `asked`), or queues nothing there (0). Fallback for 0: the weekly pulse, as above |
| `batch_invest_reentry` (NO_VERDICT 2026-11-27, and it will stay so: script's levels do not come back through the hook) | The same batch | The batch's own levels came back through the hook with the level already counted | The hook runs before its level is counted, so each pick is read one call late; fallback: batch the previous call's building. `NO_VERDICT`: none came back while the batch ran; `batch_invest_month` then decides |
| ~~`batch_invest_month`~~ (OK 2026-11-27, forced on: 19 batches, 1,448 levels, `maxq` 1,000) | The end of each country's first whole month of batching | The batches queued more levels than were refused | They did not. `noroom` near `picks_home`: every pick came with the queue at the ceiling, so the hook runs after the pass has filled it (the pulse fallback). Otherwise `small`, `capped`, `unknown`, `short` say why |
| `batch_invest_limit` | Never, if all is well | — | The engine queued a level for a batching country with more than 1,000 queued: it does not count script's levels, the pass is no shorter, and the first batching pass left up to 900 levels too many in the queue (they get built). Batching is off everywhere until the rule is switched off and on. Fallback: hold the queue above the limit instead (the owner's call) |
| `batch_invest_runaway` | Never, if all is well | — | A batch queued more than it asked for. Batching is off everywhere until the rule is switched off and on; report the line |
| `batch_invest_flag` | Never, if all is well | — | A batch ended without clearing its flag; cleared at the pulse. Report the line |

### Checks

| Check | Expect | If it fails |
|---|---|---|
| ~~Whose queue a level abroad is in~~ (read by script 2026-11-27: 4 countries held 805 more queued levels in their states than in their queues, 7 held 999 more in their queues than in their states, 74 the same; the panel not looked at) | The USA's private queue lists its investors' levels in other countries' states, and no other country's investors' levels in the USA's states | Foreign investors' levels sit in the host's queue: a watched host then takes each for its own investors' and batches it. Switch the rule off and report; the hook needs another way to tell them apart |
| Who owns a batch | After a batched building's levels finish, its ownership tooltip gives the new levels to private owners (Financial Districts, Manor Houses, its own workers), as the engine's levels | The government's share rose by the batch: script's private levels are not privately owned. Switch the rule off and report |
| Who pays | The investment pool's weekly spending is about what it was, and the treasury's construction spending did not rise | The treasury pays for the batches: switch the rule off and report |
| The rule, off | Switched to Batched Investment Disabled from the change-country screen: the next weekly pass takes 22 s again, and no `TE_BI` line follows the next month start | Batches go on: `has_game_rule` reads a save's old setting until reload; say which |
| A long AI run | An observer run to 2050 with the rule on against one with it off: the twenty largest economies' GDP growth by year about the same | The giants grow slower with it on: batches overshoot (read which buildings stand under-staffed), or the lost investment abroad mattered; lower `te_bi_share` or raise the reserve |

## The ship construction in use, copied once a week (2026-12-23)

The box under the date shows used/total again, the used figure from a copy taken once a week
(`te_ship_construction_sguis.txt`; `docs/audits/late_game_performance_2050.md`, finding 5).

| Check | Expect | If it fails |
|---|---|---|
| A late save with thousands of supply ships in progress, a few weeks at full speed, against the box reading the total alone | A week takes about as long either way (one evaluation, about 0.15 s), and the used figure changes about once a week, not daily | Slower by seconds a week: the widget's `on_finish` is worked out before it fires, or the state fires over and over. Put the total alone back |
