# Cease-fire lines play-test checklist

`docs/systems/mod_systems/cease_fire_lines.md`. **Off** (`te_cease_fire_on = always = no`): set it to `yes` in the test copy only.
In-game checks do not gate a merge.

## Self-checks

The first logs once a game, the others at each armistice, to `debug.log`.

| Self-check | OK means | BROKEN means | Fallback |
|---|---|---|---|
| `cfl_controller_read` | a state of a country 40% occupied has an enemy as its controller, so the armistice can be offered | a country with five states, 70% occupied, has none: `controller` on a state reads the owner. (The first game's BROKEN, October 1946, came from an older test that a small country could fail) | count provinces (`gm_state_tr_holds_half`) |
| `cfl_war_stopped` | (never logged OK) | the two were still at war the day after `end_play` | drop every war goal first, as the companion's Vietnam armistice does |
| `cfl_land_moved` | a signer has a state it took | the marks or `set_state_owner` failed | transfer before `end_play`, as vanilla's Russian Civil War does |
| `cfl_rival_government` | the new country is the taker's puppet, three days on | `create_dynamic_country` made nothing, or the pact was refused | release an existing tag of that culture, or test the refused rule in `te_cfl_can_set_up_government` |
| `cfl_demand_opened` | a play stands two days after a cease-fire was broken | the truce ended for nothing | test what the play refused in `te_cfl_can_demand` |
| `cfl_entry_back` | (never logged OK) | `add_journal_entry` didn't bring the entry back for a later line, or for a revolution's winner | a second entry of the same shape, used in turn |

## To look at

1. **An armistice between two countries with allies.** The offer lists the states and the infamy, and just those change hands. No
   capital does, the claims are on the right states, everything of an ally's goes back, and each ally has a truce with each
   enemy.
2. **A split state.** An armistice where the taker already owns part of the state region: the two parts merge, and the merged
   state neither carries Taken at the Armistice nor goes to a rival government.
3. **The rival government.** It is a puppet of the taker, has the loser's culture and a name that reads as a country, and the
   line runs between it and the loser. The taker's own entry is gone within a month.
4. **Asking for the other half.** The protector gets the question. If it agrees, the two are one country and nobody is at war.
5. **A UN cease-fire order.** The attacker signs, keeps nothing of the victim's, and the order counts as kept.
6. **A revolution on one side.** If the rebels win, both entries name the winner within a month.
7. **An ally with a say.** Be a great power with a war goal in a war that a smaller ally began. If the two who began it agree, the
   question comes to us. Refuse once: the war goes on. In another game, leave the war while it is open: the question goes, and the
   armistice is signed within three days.
8. **What the AI does.** In an unattended run, count armistices each decade. A few in a century of long wars is the aim. None in
   fifty years, or one in every war, means `te_cfl_w_base` needs tuning. If allies refuse nearly every one, it is
   `te_cfl_w_ally`. Then count extended truces, pretexts and recognitions.
9. **The switch, turned off mid-game**: both entries, the bar and both modifiers are gone within a month.
10. **Breaking a line, with International Organizations on.** The other side has fellow members in an organization for defense that
    fought in the first war: they are called when the play opens, and those that answer are on its side.
