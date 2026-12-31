# Modern wars: an even one and a lopsided one, side by side

One launch, about 50 minutes: the 1946 start as Sweden, where Argentina and Brazil are about equal and the United States and Mexico are not.
All four are run by the AI. Argentina, Brazil and the United States get the modern weapon technologies, Mexico does not. Run three
times (below). It answers what the owner asked for (2026-12-31): an even modern war lasts, and an overwhelming attack is over quickly because the loser's
war support collapses (`docs/systems/mod_systems/war.md`, "Modern Wars").

**Before:** the owner's word for this launch, no other game open, and a test copy of this branch: no
deploy to the installed mod is needed. `scripts/analysis/qa_build_variant.py` writes the copy as a variant folder, which `start` loads over
the installed mod with `--add-mod`, and a copy of the 1946 start's folder goes in with a second `--add-mod`. Read
`.claude/skills/game-qa/SKILL.md` first. **Give all three setups at `start`:** one added to a running game has frozen it.

## Run

    P=docs/testing/probes/modern_wars_2026_12_31
    # with `start` as for any check in the 1946 start, as Sweden:
    --add-mod '<variant folder>' --add-mod '<1946 start folder>' \
    --setup mw_setup=$P/mw_setup.txt --setup mw_war=$P/mw_war.txt --setup mw_list=$P/mw_list.txt \
    --setup mw_war_state=$P/mw_war_state.txt

`start` can't make its own fresh save in the 1946 start (its run ends in January 1836) and `fixture --until` takes no `--add-mod`: make a
save of the first days of 1946 with an unattended run that loads the same variants, and name it in `--save`.

0. `advance` past January 10: until then the once-a-game check `conscription_term_read` takes the setup's technologies for a fault.
1. `run-setup mw_setup`, `advance 35`, `run-setup mw_list`: the armies before the war. Note the battalions.
2. `run-setup mw_war`, `advance 7`, `run-setup mw_list`. The log says who attacks whom. If a third country joined, note it. If the United States aren't at war,
   `run-setup mw_war_state`.
3. Eight times: `advance 28`, `run-setup mw_list`. Stop early once Mexico is at peace and three months have passed.
4. `selfchecks`, `stop`, the log triage.

Four weeks a step, because Mexico may fall in two months.

## First run (2026-12-31, on bdb134edf)

- **Even:** Argentina (22 battalions) and Brazil (24) were still at war after eight months, almost nothing occupied, two of three battles
  won by the defender. Brazil's war support stayed at 100, Argentina's fell to 75. Argentina called a General Mobilization in the first
  month. `mw_home_soil` and `mob_amendment` read OK.
- **Lopsided:** the United States sent 139 of 269 battalions against Mexico's 15 and its conscripts and won every battle on record, but
  held 6% of Mexico after four months and 15% after seven. The war ended then because the goal, Rio Grande, had been held long enough,
  with Mexico's war support still in the 60s. Collapse never began. That is why the odds count now, and why the goal is a regime change.
- **Batteries:** none built. The call was behind Bombing Aircraft, which neither country had. Now it isn't, and the setup gives both
  countries that technology and five Air Base levels, since batteries are built only against an enemy whose bombers reach.

## Second run (2026-12-31, on 80276286c, with the odds but no rout)

- **Even:** still at war after eight months, nothing occupied, war support 80 and 100. Argentina built 2 Military Bases and Brazil 3, and
  their ground air defense rose to 1.6 and 2.4. Brazil's treasury fell from £5.3M to £0.09M meanwhile: watch it.
- **Lopsided:** `overwhelmed` 1.00 and `breakthrough` 2.00 from the first month, and home soil 0. Mexico still held out about eight months:
  war support 100 in April, 92 in July, 42 on October 1, peace in October. The United States won 15 of 19 battles. Each state took two
  wins, against three in the first run: +200% ground made a win worth 350 of the 400 points a state needs. It is +300% since.

## Third run (2026-12-31, on e3b11b8f8, the numbers as they are)

- **Lopsided: over in four months.** First land lost in early May, peace about June 27, the regime change enforced. Mexico's war support
  stayed over 90 until then, 50 to 60 on May 28, 30 to 40 on June 13. Five significant battles instead of 19.
- **Even:** still at war in late October, Brazil 6% occupied, war support 83 and 96 on October 1. Argentina mobilized in March, Brazil in July.
- Brazil's treasury fell from £5.8M to £1.5M. `mw_home_soil` and `mob_amendment` read OK. No script errors.
- `rout` prints before any land is lost; the war support line applies only once some is.

## Read

Search every `debug.log` generation for `TE_QA_MW`, `mw_home_soil` and `mob_amendment`.

| Line | Right | Otherwise |
|---|---|---|
| `mw_home_soil` | OK | BROKEN: `is_target_of_wargoal` or the play's initiator doesn't answer in a war. Fallback: give the line to the play's target alone |
| Brazil, the first months | "defends its own soil", `home` near 1.5, war support falling slowly or not at all | See above |
| Brazil and Argentina after eight months | Both still at war, neither past about a quarter occupied | One overran the other: compare the battalions first. If they were about equal, drones' +50% is too little |
| The United States, Mexico | `breakthrough` near 3 for the one from the second month, `overwhelmed` near 1 and `home` near 0 for the other. Argentina and Brazil: 0 | 0 for all: compare the `power` figures. If the odds are under five to one there, lower `te_mw_odds_from` |
| Mexico | `occupied` rising past 0.5 within three months, `collapse` below 0, war support at 25 or less within about two months of that, then peace | It holds out while overrun: raise `te_mw_collapse_full`. The front never moves: read whether the United States sent an army at all before changing a number |
| "general mobilization" | Brazil or Argentina within a few months of having the smaller army or losing land; `mob_amendment` OK; the battalions grow after it | Never: read `te_mob_ai_wants` for them |
| `ground_air_defense` | Rises for Brazil or Argentina if they are bombed and can pay | Nothing built in eight months: read `te_aw_ai_can_afford_battery` |

**The owner's numbers to judge here:** +50% defense for drones, +1.5 for home soil, −4 for collapse, five to ten times the strength for overwhelming odds (three in all three runs; the United States was at 15.5 to 29 times Mexico's from March on in the third).
