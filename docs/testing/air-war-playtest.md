# Strategic air war play-test checklist

`docs/systems/mod_systems/air_war.md`. On by default since 2026-12-29 (the *Strategic Air War* game rule); a save from before may hold it off.
In-game checks do not gate a merge.

## Self-checks

Logged once a game to `debug.log`.

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `aw_base_goods` | a month after a country with new bases was told what they buy | an Air Base carries the extra aeroplanes of forming wings | the building doesn't read a script-added `goods_input_aeroplanes_mult` | bill wings by `add_treasury` from `te_aw_cost_week`, and drop the `te_aw_buys_*` modifiers |
| `aw_ai_bases` | three years after an AI country first ordered an Air Base | half the AI countries that ordered one have one | the level script builds and pays for doesn't stay, or a save from before 2026-12-31 still counts orders its queue dropped (12 of 26 then) | read in a save whether the level was made or taken down again |
| `shortage_readable` | up to three times a game, when an Air Base at least half staffed is short of a good | script can read how far a shortage cuts a building's output, through `state_te_aw_base_add`, so the Strategic Reserve could correct a withdrawal for it | a `TE_AW_SHORTAGE no cut read` line whose `panel penalty`, just before it, is above 0.05: script can't see the cut. At or near 0 the shortage was too mild to cut anything, which is no fault. (Five OK in two 1946 games on 2026-12-31, at penalties of 0.247 to 0.472, and one at 0.000 that read 3% over: the method works) | item 2 below: count a base's shortage from `market_goods_shortage_ratio` instead |
| `aw_devastation` | a week after the first raid that should leave 2 points or more | the state is at least a point more devastated | `add_devastation` ignores a computed value | five literal steps, as `te_aw_kill_people` has |

## To look at

1. **The bill reaches the market.** With OK logged, read an Air Base's goods while its wing forms (about 40 aeroplanes a
   week at full staff), when it stands by (4), and when it raids (27 ammunition, 29 oil). The modifier can sit on the
   building without changing what it buys.
2. **A shortage slows a base.** With aeroplanes short in the market, the panel's Supplied falls under 100% and wings form more
   slowly. If it never does, `state_te_aw_base_add` doesn't follow goods shortages.
3. **Reach across water.** As Britain at war with Germany alone, before jets, with an Air Base in a coastal state: which
   German states can be hit. None means `every_sea_node_adjacent_state` finds only coasts closer than that, and Britain
   needs a base on the continent.
4. **What the AI does.** Over a few wars after 1940 in an unattended run: wings for each ten battalions in peace, the
   orders given, where the bases stand (near rivals, not deep inland), the doctrine after jets, and the fuel the late bases burn. All Home Defense means the thresholds in
   `te_aw_ai_choose` are too strict.
5. **The end.** After the peace: wings kept, the Cities mission back at 0%, the others kept, and the entry gone from the journal while the tab stays. After switching the rule off mid-war: no entry, no wings, no
   Modern Aircraft; the bases' own modifiers gone in two months, damaged states at the next pulse.
6. **Speed.** Month ticks in a world war with most great powers bombing, against the same save with the rule off.
7. **The dead.** The entry's count of aircrew rises by about 300 a lost wing, and soldiers and officers in the Air Base
   states fall by about as many.
8. **The forecast.** Next Raid's After figures against the enemy states' damage on the entry's map (hover a state) just after the next raid. They
   should match, less what a change of technology or defense in that month did.
9. **A lost state.** A state with bases ceded in a peace takes its wings from the count at the next month.
10. **Several enemies.** In a war with two enemies in reach, Auto should change target when the first is badly damaged or
    well defended, and not every month. Two allies bombing one country: each panel's Bombers through should be higher than
    alone. With two separate wars, an ally from one should lose no interceptors to raids from the other. With many more
    bombers than the target has states for, "Then on to" names a second enemy, and its states are damaged the next month.
11. **An older save.** One saved mid-raid keeps its order: the whole old share on that mission, the others at 0%.
12. **The bases keep their staff** (2026-12-31). In an AI game of the 2026 start, `te_aw_supply_share` for China and France passes 0.9
   after three months and stays there; it fell back to 0.26 and 0.20 before the jobs were made attractive.
13. **A shut reactor.** With the order on and a plant in reach, the plant makes no electricity (its throughput reads 0 or less, bonuses
    aside), and it starts again within two months of the order's end.
