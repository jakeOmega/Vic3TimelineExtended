# Cease-fire lines play-test checklist

`docs/systems/mod_systems/cease_fire_lines.md`. **Off** (`te_cease_fire_on = always = no`): set it to `yes` in the test copy only.
In-game checks do not gate a merge.

## Self-checks

Each logs to `debug.log` at every armistice.

| Self-check | OK means | BROKEN means | Fallback |
|---|---|---|---|
| `cfl_war_stopped` | (never logged OK) | the two were still at war the day after `end_play` | drop every war goal first, as the companion's Vietnam armistice does |
| `cfl_land_moved` | a signer has a state it took | the marks or `set_state_owner` failed | mark state regions instead of states |
| `cfl_rival_government` | the new country exists | `create_dynamic_country` made nothing | release an existing tag of that culture |

## To look at

1. **An armistice between two countries with allies.** Each ally keeps what it held. No capital changes hands. The claims are on
   the right states. No state is left with an owner of nothing.
2. **A split state.** An armistice where the taker already owns part of the state region: the two parts merge, and the merged
   state carries Taken at the Armistice.
3. **The rival government.** It is a puppet of the taker, has the loser's culture and a name that reads as a country, and the
   line runs between it and the loser. The taker's own entry is gone within a month.
4. **Reunification with the player as the smaller half.** The player goes on as the larger.
5. **A revolution on one side.** If the rebels win, both entries name the winner within a month.
6. **What the AI does.** In an unattended run, count armistices each decade. A few in a century of long wars is the aim. None in
   fifty years, or one in every war, means `te_cfl_w_base` needs tuning. Then count how the lines end.
7. **The switch, turned off mid-game**: both entries, the bar and all three modifiers are gone within a month.
