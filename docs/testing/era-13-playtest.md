# Era 13 play-test checklist

What the next play-test of the era 13 technology tree should look at
(`docs/superpowers/specs/2026-10-31-era-13-technology-tree-design.md`). In-game
checks don't gate the merge (CLAUDE.md, "In-game checks"); this list collects
what only the game can show. Phases 1 (the split) and 2 (the AI wave) are in.
Phase 3's items add their own checks here as they land.

The old-save repair (`TE_ERA13_TECH_REPAIR`) was retired in the vanilla 1.15 migration: saves from 1.14.5 don't carry over.

## Gate: the observer runs (spec § 4.1)

Phase 1 ends with an AI-observer run on main before this change and one after,
each read with `scripts/analysis/save_world_report.py` at intervals to 2136.
Record, for the three leading great powers, the year each enters eras 11, 12
and 13 and finishes era 13. Record the early eras' entry years too (spec § 8:
the lag around eras 6 and 7). The pacing target is a leading great power
finishing era 13 by about 2136. Phase 2 shipped § 4.2's proposed innovation
budget before the runs, so the "after" run should be made with phase 2 in.
The budget is then sized to land the target: trimmed if the leaders still run
ahead, raised if they fall short.

| Run | Eras 6, 7 entered | Era 11 entered | Era 12 entered | Era 13 entered | Era 13 finished |
|---|---|---|---|---|---|
| Before (main at 6b71e07) | | | | | |
| After (phases 1 and 2) | | | | | |

## Phase 3: Automation Policy

7. **The observer run** (spec § 7.1 sizes the magnitudes from it): for the
   leading great powers, the share at eras 11, 12 and 13, which Automation
   Policy law each holds, and its tax income and lower-strata standard of
   living beside a country under Unrestricted Automation. Also, from the same
   run (2026-12-18): which AI countries hold Human Labor Quotas and their
   automated share the month before they took it (the AI guard,
   `te_ap_ai_quotas_weight`, should keep it to countries near 0), and each
   great power's Displaced Workers pool (`te_ap_disp_pool`) at those eras, to
   size `TE_AP_DISP_UNEMP_FULL` and the drain.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … automation_marker` | once a game: the first monthly count of a country with a building on one of three sample methods (Robotic Assembly Lines in a Tooling Workshop, Robotic Service Providers in an Urban Center, Autonomous Logistics in a Trade Center), once every one of those levels or none reads the marker; a count in between waits a month | `marked` equals `sample`: a method's `unscaled` script-only building line reaches its building's `modifier:` read, so `te_ap_runs_automated_method` counts the buildings that run one | `marked=0`: no building reads the line, so the automated share is 0 everywhere and Robot Tax, the Dividend and Displaced Workers do nothing | First check `debug.log` for `Unknown modifier type: building_robotic_or_ai_managed_bool` (the type didn't load). Otherwise restore the method list in `te_ap_runs_automated_method` (the trigger as it was before this change, one `is_building_type` and `has_active_production_method` block per group, with Autonomous Logistics on `building_trade_center` added), keep the marker for its tooltip line, and have `test_automation_policy.py` hold the list to the marked methods |

No `automation_marker` line after a few years of Industrial Robotics means no
country runs a sample method; put a Tooling Workshop on Robotic Assembly Lines.

## Phase 3: Morphological Freedom and Bodily Autonomy

3. **The laws' lines** (rebalanced 2026-11-24: four destinations with a cost
   each, sized for the late game).
   - A country whose assimilation sum is below −100% (one with few
     assimilation bonuses under Morphological Freedom, most countries under
     Clade Citizenship's −300%) shows no assimilation at all, and no pop
     changes culture the wrong way. Record what the state's assimilation hover
     shows.
4. **The acceptance hook.** Under Universal Citizenship and Affirmative
   Action with Social Justice Movements researched, enact Morphological
   Freedom and read a pop's acceptance breakdown three ways: a culture that
   shares a heritage trait with a primary culture, one that shares only a
   heritage group, and one that shares neither. The third shows +10 from the
   law. If it now reads higher than the first, the engine does not give a
   shared-trait pop the higher no-shared figure, and the hook inverts heritage
   under Affirmative Action. Record which.
## Phase 3: Liquid Democracy

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … liquid_democracy_elections` | once a game: OK at the first election campaign that starts under the law (`on_election_campaign_start`); BROKEN at the yearly pulse of a country that has held it six years, if no campaign has started under it anywhere | The engine holds elections under a mod Distribution of Power law with Universal Suffrage's voting power | It doesn't: no campaign in six years under the law, more than a four-year cycle and its campaign | Check what the engine keys elections on (the party emergence the law's `on_activate` runs, or a list of vanilla laws). If nothing a mod law can carry starts them, remake the law as a variant of Universal Suffrage (`parent = law_universal_suffrage`, shown only with the technology), which takes its stances and passes every `has_law_or_variant` check for it |

No line after a few years means no country has held the law long enough; enact it in a test game.

## Phase 3: Geoengineering

Stratospheric Aerosol Injection, the climate policy Geoengineering unlocks
(`docs/systems/mod_systems/global_warming.md` § Geoengineering). `event
te_debug_gw.1` reaches every state below in minutes: **c** or **d** for the
warming, **j** to adopt everything (Aerosol Injection included), **n** to run a
year of the mask (`GW_AEROSOL` in `debug.log`), **k** then **n** for termination
shock.

6. **Objection.** On adopting, countries in the monsoon regions and those whose
   will is a band short (the `l` option's `aerosol=` figure below 45) lose 10
   relations with us; each January while it runs, 5 more. No relations change
   with ourselves, and no `Attempted to create relations between a country and
   itself` assertion in `error.log`.
9. **AI.** In an observer run past 3 °C, some AIs adopt it (laissez-faire
   exporters first), none adopts while in default, none adopts once the mask
   is at its 2 °C ceiling, and a deployer doesn't drop it once its mask works.
   Record when the first AI deploys and whether a termination shock happens.
10. **Civil war.** A revolution that wins in a deploying country keeps the
    policy (the row stays lit within a month) and its cost.
11. **The haze's goods.** With Aerosol Injection flying, the capital's Seat of
    Government buys 8 sulfur, 8 oil, 1 aeroplane and 2 engines for each of
    `gw_aerosol_sets_wanted` (option **n**'s `our_sets=`), and nothing a month
    after the policy ends. Note the aeroplane price before and a year after:
    if a great power's haze doubles it, move aeroplanes to engines in the set.

## Phase 3: Terraforming

The Terraforming colony module (`docs/systems/mod_systems/space_race.md` §
Colony modules), under Simple or Full Colonies. The work is the world's (the
owner, 2026-11-28): Mars's five sites are one world, the Moon's six another, and
each world has a difficulty (Mars 1, Callisto and Ganymede 2, Titan, Europa and
the Moon 3, Venus 4, Mercury 5) that multiplies its job and its cap.
`event te_debug_space_race.4` logs every colony's modules and its world's work
(**a**, `TE_SR_MODULES … mars_terraformed=N/4500 months`), fills the stock
(**b**), queues one of each module the first colony allows (**c**), lands
shipments now (**e**) and runs ten years of terraforming at this month's pace
at every colony of ours (**i**).

6. **The work is the world's.** Cede a terraforming colony (Cede Colony): the new
   holder's row shows the same +N% and the work goes on, even without the
   technology. Take a Terraforming level down on the colony's page: the room
   stays where it was. Release a world with work done, found it again: its room
   starts at the terraformed figure.
8. **The AI.** In an observer run to the late game, an AI with the technology
   queues Terraforming at a colony on a world that takes it whose people fill
   half its room, within its crews (option **a**, run as its tag, lists the
   levels).
10. **Self-check.** The marker is read as the drive markers are, so
   `TE_SELF_CHECK OK drive_marker` covers it; no check of its own.

## Phase 3: Self-Directed Evolution

5. **Colonies** (Simple or Full Colonies). A colony of ours grows by about 0.3%
   a month under Clade Citizenship, against 0.2% without it, technology or
   not (its people, month on month, on the Colonies section's People view); a
   free colony stays at 0.2%.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … clade_heritage_parity` | once a game, the month after a country's parity first closed a gap of at least 1 point; or at once if all three heritage figures read 0 under the law | The country's `modifier:` reads of the three heritage figures carry its laws', technologies' and the parity's own lines, so the lifts land and all three read the same | The three still differ a month on (the lifts never landed, or a read misses a line), or they read 0 (the read returns nothing). A Citizenship law or heritage line that changed in that same month also reads BROKEN, which its numbers show | Drop the parity modifiers and give the law a static line on all three figures, +10 each over Morphological Freedom's, which ranks heritage as the Citizenship law does and never inverts it |

No line after a few years means no country has held the law: its own +10 for
no shared heritage leaves a gap to close under every Citizenship law, so enact
it in a test game.
