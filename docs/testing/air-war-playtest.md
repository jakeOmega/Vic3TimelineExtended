# Strategic air war play-test checklist

`docs/systems/mod_systems/air_war.md`. Off by default: turn on *Strategic Air War* in the game rules.
In-game checks do not gate a merge.

## Self-checks

Logged once a game to `debug.log`.

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `aw_losses` | the second month of a country's raids | a barracks carries the extra aeroplanes bought for losses | the building doesn't read a script-added `goods_input_aeroplanes_mult` | drop `te_aw_losses_modifier` and add its cost to `te_aw_sortie_price` |

## To look at

1. **Losses reach the market.** With OK logged, compare a barracks' aeroplanes bought a week before the raids and two
   months into them at effort 3. The modifier can sit on the building without changing what it buys.
2. **Reach across water.** As Britain at war with Germany alone, before jets: which German states can be hit. None means
   `has_strategic_adjacency` doesn't count a sea, and Britain needs an ally on the continent.
3. **What the AI does.** Over a few wars after 1940 in an unattended run, count the orders. All Home Defense means the
   thresholds in `te_aw_ai_choose` are too strict.
4. **War support in a long campaign.** The line on the bombed country turns from negative to positive in about the ninth month.
5. **The end.** After the peace, and after switching the rule off mid-war: no entry, no Bombers Away, no barracks with
   Aircraft Lost. Damaged states recover within about a year, at once with the rule off.
6. **Speed.** Month ticks in a world war with most great powers bombing, against the same save with the rule off.
7. **The dead.** At effort 3 against a strong defense, the entry's count of our own dead rises each month, and soldiers and
   officers in the Air Base states fall by about as many. An Air Base is never emptied for long: it hires a tenth of its
   jobs a week.
8. **The AI's bases.** In an unattended run with the rule on, AI countries with aircraft hold about one level for each ten
   battalions in peace, and stop there.
