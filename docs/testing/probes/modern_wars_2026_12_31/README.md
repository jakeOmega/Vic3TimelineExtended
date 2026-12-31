# Modern wars: an even one and a lopsided one, side by side

One launch, about 50 minutes: the 1946 start as Sweden, where Argentina and Brazil are about equal and the United States and Mexico are not.
All four are run by the AI. Argentina, Brazil and the United States get the modern weapon technologies, Mexico does not. Not run yet. It
answers what the owner asked for (2026-12-31): an even modern war lasts, and an overwhelming attack is over quickly because the loser's
war support collapses (`docs/systems/mod_systems/war.md`, "Modern Wars").

**Before:** the owner's word for this launch, no other game open, and a test copy of this branch: no
deploy to the installed mod is needed. `scripts/analysis/qa_build_variant.py` writes the copy as a variant folder, which `start` loads over
the installed mod with `--add-mod`, and a copy of the 1946 start's folder goes in with a second `--add-mod`. Read
`.claude/skills/game-qa/SKILL.md` first. **Give all three setups at `start`:** one added to a running game has frozen it.

## Run

    P=docs/testing/probes/modern_wars_2026_12_31
    # with `start` as for any check in the 1946 start, as Sweden:
    --add-mod '<variant folder>' --add-mod '<1946 start folder>' \
    --setup mw_setup=$P/mw_setup.txt --setup mw_war=$P/mw_war.txt --setup mw_list=$P/mw_list.txt

1. `run-setup mw_setup`, `advance 35`, `run-setup mw_list`: the armies before the war. Note the battalions.
2. `run-setup mw_war`, `advance 7`, `run-setup mw_list`. The log says who attacks whom. If a third country joined, note it.
3. Eight times: `advance 28`, `run-setup mw_list`. Stop early once Mexico is at peace and three months have passed.
4. `selfchecks`, `stop`, the log triage.

Four weeks a step, because Mexico may fall in two months.

## Read

Search every `debug.log` generation for `TE_QA_MW`, `mw_home_soil` and `mob_amendment`.

| Line | Right | Otherwise |
|---|---|---|
| `mw_home_soil` | OK | BROKEN: `is_target_of_wargoal` or the play's initiator doesn't answer in a war. Fallback: give the line to the play's target alone |
| Brazil, the first months | "defends its own soil", `home` near 1.5, war support falling slowly or not at all | See above |
| Brazil and Argentina after eight months | Both still at war, neither past about a quarter occupied | One overran the other: compare the battalions first. If they were about equal, drones' +50% is too little |
| Mexico | `occupied` rising past 0.5 within three months, `collapse` below 0, war support at 25 or less within about two months of that, then peace | It holds out while overrun: raise `te_mw_collapse_full`. The front never moves: read whether the United States sent an army at all before changing a number |
| "general mobilization" | Brazil or Argentina within a few months of having the smaller army or losing land; `mob_amendment` OK; the battalions grow after it | Never: read `te_mob_ai_wants` for them |
| `ground_air_defense` | Rises for Brazil or Argentina if they are bombed and can pay | Nothing ordered in eight months: read `te_aw_ai_can_afford_battery` |

**The owner's numbers to judge here:** +50% defense for drones, +1.5 for home soil, −4 for collapse.
