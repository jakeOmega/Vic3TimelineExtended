# Global Commons play-test checklist

What the next play-test of the Global Commons (`docs/superpowers/archive/specs/2026-10-16-global-commons-design.md`) should look at. In-game checks don't gate the merge (CLAUDE.md, "In-game checks"): where the build rests on an engine fact nobody has verified, it ships the preferred version with a `TE_SELF_CHECK OK|BROKEN <name>` line in `debug.log` and names its fallback below. Grep `debug.log` for `TE_SELF_CHECK` first.

The seabed and the UN layer need the Global Commons rule (on by default in a new game; a save from before the rule existed has it off until it is switched on). Launch windows and orbital debris follow the Space Race rule.

## Deep-Sea Mine rebalance and Extraplanetary Base logistics (§ 1)

What the next play-test should look at for spec § 1 (`docs/superpowers/archive/specs/2026-10-16-global-commons-design.md`).
The offline gate is `test_deep_sea_rebalance.py` (orderings at base prices, read from the files); these rows are
what only the game can show.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … logistics_input_cut` | once a game: armed on the first monthly pulse of a country with an Extraplanetary Base of level 3 or more on Tethered Launch or Fusion Tugs (a random one if it has several), the verdict a month later on that building (re-armed if it no longer qualifies) | `goods_input_launch_capacity_mult` reads −0.3 per upgrade the building runs (−0.65 to −0.25): the mod-registered type is known to the engine and an `unscaled` building modifier counts once per building | about 0: the type is unknown to the engine (look for `Unknown modifier type` in `debug.log`) or the block isn't summed, so the upgrades do nothing. About −0.3 × `upgrades` × `level`: `unscaled` is read per level, and a large base buys no Launch Capacity. | for 0, fix the registration in `common/modifier_type_definitions/mod_entity_modifier_types.txt`; for a per-level sum, move the cut to a static modifier on the building applied from a yearly pulse (the Strategic Reserve hub's `goods_input_<good>_mult` pattern) |

### In the building panel

3. AI: in an observer run past 2100, AI Extraplanetary Bases take each upgrade within a few years of its technology and
   don't switch back. A base flipping between the two methods of a group means the default `most_profitable` scores
   them by something other than profit; give the groups `ai_selection = most_productive` and an `ai_value` ladder
   (`pmg_emissions_control`'s pattern).
## Seabed licences (§ 2)

Spec: `docs/superpowers/archive/specs/2026-10-16-global-commons-design.md` § 2, and for the claims, the
holding fee, Sponsor's protection, the policy lock and the panel
`docs/superpowers/archive/specs/2026-10-17-seabed-claims-and-panel-design.md` (phase 1). System doc:
`docs/systems/mod_systems/global_commons.md` § Global Commons. The offline gate is `test_seabed_basins.py`,
`test_seabed_allocation.py` (the model), `test_seabed_script.py`, `test_seabed_loc.py` and
`test_seabed_layout.py`; this list is what only the game can show.

### Self-checks (every game with `global_commons_rule` on)

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … seabed_cap` | each yearly sharing after the first (the global monthly pulse of a new year), after every participant has recorded. OK logs once a game, and only with licences recorded somewhere; BROKEN every year it fails | every basin's records are within last year's ceiling (its pool, or its grandfathered records if more) plus what has been recorded against no share since (`slack` ≥ 0 for all five); no monthly recording grandfathered a state that carries a stamp (`stamped_noshare=0`); no participant leaves a level unlicensed while it still holds unbuilt share (`escaped=0`). `pending` counts levels waiting for a licence because their owner queued past its room (the gate's under-construction branch): expected, not BROKEN | `stamped_noshare` above 0: a stamped state's levels went against no share, the review's H1 leak (a level a month through the gate's second branch), which the no-share count in `slack` would absorb. `escaped` above 0: a level escaped recording although its owner had share (a state without a basin variable, or a building the walk can't see). A negative `slack`: a basin's records grew past its ceiling some other way | read the basin's states in the variable inspector: which states hold records beyond their levels, and whose shares went negative. The model (`scripts/analysis/seabed_model.py`) is the reference; reproduce the case there first (`UnderConstructionBranchTest` is the H1 case) |
| `TE_SELF_CHECK START/OK/BROKEN seabed_licence_follows_state` | once a game: `START` when the first state that held licences at a recording changes owner (inside `on_state_owner_change`), the verdict at the first global monthly pulse a month or more later | the state's `te_seabed_lic_*` and `te_seabed_holder` read back inside the hook and again a month later: a state keeps its variables when it changes owner (the engine fact § 2.4 rests on; Grand Monuments relies on it too) | `BROKEN` at once: the hook found a watched state with no records or no stamp, so the variables were gone before the hook ran. `BROKEN` a month later: they read back in the hook but were gone after | keep the records in **global variables per coastal state region**, with the holder stamp beside them: `gen_seabed_basins.py` emits, per coastal region, a branch that reads and writes `te_seabed_lic_<basin>_<REGION>` and `te_seabed_holder_<REGION>` (an `if` chain on `state_region = s:STATE_X`, as the basin effect is), and the state steps of `te_seabed_record_country` and `te_seabed_on_state_owner_change` call it in place of the state variables. A region split between two owners then shares one record, charged to the larger part's owner. Not implemented |
| `TE_SELF_CHECK … seabed_floor_fits` | after each sharing in which a Sponsor Contractors floor protected something (`protected` above 0 in some basin); OK once a game, BROKEN every sharing it fails | every basin's entitlements stay within its pool, or its holdings if more, after the floors are fitted (`te_seabed_fit_floors` scaled the protected parts down where they didn't fit) | `over` above 0: a basin's unbuilt claims exceed what its pool leaves beyond its licences, so a floor pushed shares past the pool | reproduce the basin in the model (`FloorTest.test_floors_scale_down_to_fit`); read each participant's `te_seabed_fz_<basin>` and `te_seabed_floor_<basin>` in the variable inspector |
| `TE_SELF_CHECK … seabed_lease_entry` | a day after a Lease Seabed Claims article comes into force (`te_seabed.1`); OK once a game, BROKEN each time it fails | the start event found the in-force article naming the lessee, read its lessor and quantity (`n`), and moved up to that many of the lessor's own claims (`moved`) | no such article a day after entry: the lessee's `every_scope_treaty` walk, the article's `target_country` test or `input_quantity` doesn't read as assumed (or the treaty ended within the day) | read the quantity in the hook instead (`scope:article_options.input_quantity`, unproven), or start the lease at the next sharing, whose walk reads the same article (`te_seabed_lease_shift_basin`) |
| `TE_SELF_CHECK … seabed_pact_read` | a day after an overlord takes Administer Seabed Claims (`te_seabed.2`); OK once a game, BROKEN each time it fails | the subject sees the pact from its own side (`has_diplomatic_pact`), as every sharing reads it (`te_seabed_pact_stands`) | the pact isn't seen from the subject's side, or the overlord ended it within the day: then no sharing passes claims or counts the licences built on them as the subject's | read the pact from the overlord's side (iterate its `every_direct_subject` in `te_seabed_pass_subject_claims` and `te_seabed_lease_shift_held`) |
| `TE_SELF_CHECK INFO/OK/BROKEN seabed_power_projection` | once a game, at the end of the first sharing with a claimant that has a navy (`navy_size` > 0) | `naval_power_projection` reads as a number in a script value (`te_seabed_navy_effective`, `te_seabed_npp_disp`) for at least one of them. Each `INFO` line gives a claimant's `npp`, `navy_size` and their `ratio` | every claimant with a navy reads 0: the read isn't a value (vanilla only ever compares it), so the claim weight's navy term is 0 for everyone | BROKEN: revert `te_seabed_navy_effective` to `navy_size` (no scale) and the hovers' "naval power projection" to "navy". OK: before a release, set `te_seabed_power_projection_scale` to the median `ratio` of the `INFO` lines, so a typical fleet's term stays near its flotilla count; a scale left too low lets navies swamp the coast and port terms |
| `TE_SELF_CHECK OK/BROKEN seabed_claimant_list` | once a game, at the first sharing where a player's list for some basin should hold 2 to 40 other claimants (audit SEA-3, 2026-10-27) | the list (`te_seabed_rk_list_<basin>`) holds every other claimant with a share there (`listed` = `claimants`): `ordered_country` with `min = 0`, `max = 40`, `check_range_bounds = no` walked the whole field | `listed` differs: the walk stopped short or went past | go back to the six fixed seats, each filled at one `ordered_country` position with its count checked first, and their scripted lines (git history before SEA-3's later step) |

The checks exclude the degenerate case: `seabed_cap` waits for a previous sharing (the ceilings) and
logs OK only with records in the world; `seabed_licence_follows_state` watches only states the
monthly recording saw holding licences (a global list kept apart from the states' own variables);
`seabed_floor_fits` runs only after a sharing in which some floor protected a claim; `seabed_pact_read`
gives no verdict for a country no longer a subject; `seabed_power_projection` reads only claimants with a
navy, and says BROKEN only when all of them read 0; `seabed_claimant_list` waits for two or more claimants.

`seabed_power_projection` first fired on 2026-10-17 with `OK … claimants=5 reading=4`, but none of
its `INFO` lines printed: they named the country with a bare `[THIS.GetNameNoFormatting]`, which
drops the whole line (so would the lease and pact lines have). Fixed and re-armed
(`te_seabed_npp_check_done_v2`): the first sharing on a build with the fix logs the whole set again,
even in that save, and the scale comes from those lines.

### Play-test list

9. **The AI's policy.** Over a few decades of an observer game past era 11: AI claimants move to
   Sponsor Contractors once the Deep-Sea Mine's metals (Structural, Conductive and Tech-Critical,
   weighted by its sales) sell above base price at home; Unilateral Licensing
   is rare, held mostly by great powers with poor UN standing or a rival claimant, and never by one
   with Exemplary standing; no AI flips policy every year.
10. **Old saves and the rule switched on mid-game.** Load a save from before the rule with Deep-Sea
    Mines built (the rule reads as off: nothing changes). Switch the rule on: at the first monthly
    pulse every standing level is recorded against no share (grandfathered), and at the next global
    monthly pulse the sharing runs. The same after switching the rule off and on again in a running
    game: levels built while it was off are grandfathered (the stamps are cleared when it comes back
    on), not left waiting. A country holding more than its new share has room 0; a basin
    whose old levels exceed its pool gives no one room until levels go.
11. **Revolution.** A claimant's revolution wins: the winner keeps the nation's policy (the
    variable is never seeded on the rebels, and the AI writes none for a revolution's side) and its
    influence modifier comes back at its first monthly pulse; the conquered and rebel-held states'
    records stay with the states. The month after the war ends a sharing runs (`on_civil_war_won`),
    so the winner's unbuilt shares are the nation's again, not the rebel claimant's.
19. **AI holding fees, observer run.** Over a few decades of an observer game past era 11, read the
    AI countries' Seabed Holding Fee (budget, or `te_seabed_fee_cached`): it should stay small. The
    engine's builder knows nothing of the fee, so if AIs queue far ahead of their construction and pay
    much, lower the rate or lengthen the grace, never add an `is_ai` rule (spec § 8).
21. **A lease at entry and at the sharing.** Sign a treaty with Lease Pacific Seabed Claims for 20
    claims to us: a day later our Pacific claims rise by up to 20 and the lessor's fall as much, and
    the overview's claims hover says how many are leased. Queue levels past our own claims: the
    leased count falls and the licences hover counts those built on the lease. At the next sharing
    the lease is topped back up to 20 less what we built on it, from the lessor's new share, and the
    lessor's own share is short by those licences, not ours.
26. **AI leases and pacts, observer run.** Over a few decades past era 11, AIs lease out claims they
    aren't using and ask for them when short; a lessor shouldn't lease away claims it then needs
    (if it does, raise `te_seabed_ai_lease_margin`). AI overlords take Administer Seabed Claims on
    content subjects and end it as liberty desire climbs. Watch for an AI overlord taking and
    returning it on the same subject year after year (will_propose below 25 liberty desire,
    will_break at 50): it should now cost a third party nothing, but it churns. Watch, too, AIs
    leasing out almost all their claims as soon as they have the technology (nothing queued yet).
28. **A blockade cuts the Deep-Sea Mine** (seabed claims spec § 6.2). The building is now
    `city_type = port`, the field every blockade-affected vanilla building shares (fishing wharf,
    whaling station, shipyard, port, the naval buildings); nothing documents that it is the switch.
    (a) Blockade an enemy state with Deep-Sea Mine levels and read the building's throughput
    breakdown: a blockade line up to −75% at blockade level 1 (`BLOCKADE_THROUGHPUT_IMPACT_SCALING`
    = 0.75), as the state's fishing wharf shows. The state should also need more blockade strength
    (`BLOCKADE_TARGET_STRENGTH_PER_PRODUCED_UNIT`). (b) The state's map look: port meshes, or
    nothing new (`levels_per_mesh = -1`), on a coastal state are fine; a mesh out at sea or on an
    inland city is not. **Fallback** if (a) shows no blockade line: put the field back to
    `city_type = city` and add a unit state modifier `te_seabed_blockaded`
    (`building_ocean_mine_throughput_add = -0.75`, already a registered type) applied from
    `on_monthly_pulse_state` with `multiplier = blockade_level`, its one refresh site.
    `blockade_level` is documented only as a comparison trigger, so if it can't be read as a value
    step the multiplier through an `if` chain (`blockade_level >= 0.25`, `0.5`, `0.75`, `1`).
    If (b) fails alone, keep the port and look for a mesh-free `city_type`.
### Engine facts the build assumes, unverified

- Answered 2026-11-22 (the owner's USA of 2024, `docs/audits/late_game_performance.md` § "The USA of
  2024"): the room walk was not affordable in `possible`, which the weekly private investment pass read
  306,315 times in a week, 779 s of the week's tick. The gate is now the mine's `can_build_government`,
  read once in eight days there, and its room walks read only the coastal states with a mine, by `b:`.
  The Solar Power Receiver's and the antimatter buildings' slot counts moved the same way on
  2026-11-23 (#1964): their `possible` keeps one modifier read, the count is in `can_build_government`
  (`docs/testing/perf-fixes-playtest.md`, "Solar and antimatter slot gates").
- Whether a failing gate halts construction already under way (item 2): it decides whether
  the gate's second branch is needed at all, the local gate's under Build only on local claims too
  (item 32). If it never halts, both second branches can go, and the setting then lets no level take a
  distant license (the model: none); if it halts, the local room's distant term halts construction in a
  basin whose states hold more distant licenses than its claims, and the fallback is to count only
  unrecorded levels in the second branch's room, which leaks one long-haul level a month while a
  construction runs there (`test_seabed_local_only.py`'s plain-count control).
## The UN layer: the Law of the Sea, the Antarctic Treaty and the anti-satellite moratorium (§ 3, § 4, § 6.5)

The UN's part of the Global Commons (`docs/superpowers/archive/specs/2026-10-16-global-commons-design.md`
§3, §4, §6.5; `docs/systems/mod_systems/global_commons.md` § Global Commons: the UN layer). In-game checks
don't gate the merge (CLAUDE.md, "In-game checks"); the play-test before a release works through
this list.

### How to run

- A late-game save with the UN founded (`event te_debug_un.1`, first option, founds it and seats
  the powers), Space Exploration researched, and, for §3, Abyssal Plain Mining somewhere.
- The seabed allocation calls `te_seabed_un_update_regime` once a year. To see
  a regime change without waiting, research Abyssal Plain Mining and wait for the yearly pass, or
  pass the Convention on the Law of the Sea from the chamber.
- The anti-satellite strike calls `te_asat_un_on_strike`. Without a war, the
  docket item can be seen by striking in a test war.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … antarctic_policy_grant` | once a game: `START` the first month a country becomes an Antarctic Treaty party (its monthly pulse adds `un_antarctic_policy_modifier`), the verdict a week later (`te_global_commons_un.1`) | the country's `country_un_authority_target_add` rose by the treaty's 0.25 (`added` ≈ `expected`): a script-only type added by `add_modifier` reaches the modifier read the Policy pillar sums (un_redesign_design.md §0.10's checklist, never yet seen in game) | `added` 0: the Policy pillar sees no modifier grant added by script, the treaty's and the nuclear doctrines' alike. A whole-step gap is a law change in the week (the line prints both figures) | grant the 0.25 through a script value the pillar adds directly (`un_policy_contribution` + a party term), and check the doctrine grants the same way |

No `antarctic_policy_grant` line means nobody ratified an Antarctic Treaty: open a station (the
decision), wait for the docket's item, and vote the treaty through. A `START` with no verdict means
the country left the treaty within the week; the check re-arms for the next party.

Nothing else here rests on an unverified engine fact: the royalty is billed as dues are
(`multiplier = var:` from the country pulse), the station's and the treaty's modifiers are vanilla
types, and every trigger, docket item and vote follows a pattern already seen in game.

### The Law of the Sea and the seabed

- [ ] With the World Development Fund standing, its pot (the chamber's Fund row) grows by the
      royalties; without it, the UN budget does.
- [ ] A revolution's winner that was a party pays royalties again the month after the war, and
      keeps a defection's cooldown.

### The Deep Seabed Conservation Convention (deep sea mining, item 3)

- [ ] With the convention in force and a basin over 5% fishing cost, a party's unused claims in that
      basin go at the next sharing and its built levels keep their licences (the hidden weight and
      floor; nothing on screen fails if the bar is missed but the January loss figure).
- [ ] An observer run where a basin passes 5%: the docket raises it (`un_events.44`), and coastal
      fishing nations vote for it while licence holders vote against (the AI lean).

### The Antarctic research station and the Antarctic Treaty

- [ ] The AI opens stations: great and major powers with the surplus, smaller powers only with a
      coast south of the tropics or as treaty parties, none in default. About thirty countries is the
      target (the real number); far more means the weights in `te_decision_open_antarctic_station`
      need lowering.

## Launch windows (§ 5)

What the next play-test should look at for Solar System Colonization's launch windows (spec
`docs/superpowers/archive/specs/2026-10-16-global-commons-design.md` § 5 and § 8). In-game checks do not gate a merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): the change lands on the offline gate (`test_launch_windows.py`, the
audits) and this is what only the game can show. A fixed item is struck through with the commit that fixed it.

### How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work". Space Race rule on.
- **Reach Solar System Colonization**: a great or major power with the Moon Base and Mars Landing done, Cislunar Infrastructure
  and the Solar Colonization method on its Space Program. `event te_debug_space_race.1` option b finishes running milestones;
  research the rest from the console.
- **Console.** `event te_debug_launch_windows.1`: a stages two and a half colony fleets (the bar at 2.5 × the goal); b writes
  every body's cached window, the date's own answer, the premium and our cost to `debug.log` (`TE_LAUNCH_WINDOWS` lines); c lets
  the self-checks log again.
- **Logs.** Read `debug.log`; grep `TE_SELF_CHECK` and `TE_LAUNCH_WINDOWS`. The self-check lines name the body by its number (`body=1` is Mars; the line spells out the key), because a debug line can't print a script parameter; `TE_LAUNCH_WINDOWS` lines name it.
- **Reference.** `docs/engine/launch_windows_report.md` lists every body's premium curve, the Mars windows of 2030–2060 and the
  historical launches the method is checked against. Mars windows: 2030.12–2031.02, 2033.02–2033.04, 2035.06–2035.08,
  2037.07–2037.09, 2039.08–2039.10, 2041.09–2041.11, 2043.10–2043.12, 2045.11–2046.01, 2048.01–2048.03.

### Self-checks

Logged once a game each. Nothing logged means the premise never came up (no chemical-only colony founded, or nothing ever waited).

| Line | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK OK/BROKEN window_gate` | the first colony founded by a country with neither Asteroid Mining nor Muon-Catalyzed Fusion Reactors after a closed window has held its full bar at least once (OK), or any such colony founded while its body's window is closed (BROKEN) | closed windows held the bar and the fleet left in its window: the global cache (`sr_window_is_open_<body>`) agreed with the date's own answer (`sr_window_open_<body>`, the generated chain) and the draw read it | a colony was founded outside its window: the cache was stale or wrong (`cache_month` against `month`, `cached_wait` against `months_to_next`), or a site's draw trigger didn't hold | if `cache_month` lags `month`, the global pulse reads last month's index: make `sr_launch_window_cache_current` the only path (refresh from the entry's pulse every month) or compare against `te_history_month_index` directly in `sr_launch_departs_free`; if the cache is current, read the site's `trigger` in `sr_establish_colony_effect` |
| `TE_SELF_CHECK OK window_gate_paid` | the first off-window launch by a country with Asteroid Mining | `premium_cached` = `premium_date`, and `spent` = `goal` × (1 + premium); both are the nuclear thermal curve's for a country with Nuclear Thermal Propulsion (lunar colonization design § 9) | the two premiums differ (stale cache) or `spent` is another figure | as above for the cache; for `spent`, `sr_launch_fleet_cost` is read before the colony effect in `sr_launch_month` |

### Checklist

6. **Stage change with fleets staged.** Let a rival take the stage's last world while fleets are staged: the staged progress
   carries into the next stage, whose goal is higher, and leaves in that stage's windows. When the last of the 34 worlds goes,
   any staged progress is gone and the entry finishes.
   **A programme with no colony that stops while fleets are staged** (review L2): with 2.5 fleets staged and no colony held,
   switch the Space Program off Solar Colonization (the entry fails) and back on. The entry reopens with an empty bar; on its
   first running month the bar holds 2 goals (the half-built colony is gone). The same after a revolution's winner inherits
   the programme, and after dropping below major power and back.
8. **The AI.** An AI power in the top three running colonization founds colonies only in windows before Asteroid Mining (check
   its colony months against option b's log or the report); its funding doesn't drop to zero while a bar waits.
## Orbital debris and the anti-satellite strike (§ 6)

Spec: `docs/superpowers/archive/specs/2026-10-16-global-commons-design.md` § 6.1–6.4 and § 7's
event `.31`. Systems doc: `docs/systems/mod_systems/space_race.md` → Space Race → *Orbital debris*.
In-game checks don't gate the merge (CLAUDE.md § "In-game checks"); the play-test before a
release works through this list. The console harness is `event te_debug_orbital_debris.1`:
it sets the pools to each tier, runs the month's step at once, fires a ribbon strike and puts
the Space Program on its best removal method, and every option writes a `TE_DEBRIS` line to
`debug.log`.

### Self-checks (every game, space race rule on)

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … debris_removal` | once a game: armed at the first global monthly pulse at which some country's Space Program runs a debris removal method at half staff or more, the verdict a month later on that country (re-armed if it no longer qualifies) | that country's `country_orbital_debris_removal_add` reads above 0 (`removal` > 0): a secondary method group's workforce-scaled country modifier reaches the country, and the registered type is read | `removal` 0: no country's removal counts, so debris is never cleared by anyone | compute the removal in script: `te_debris_removal_country` reads the Space Program's active method (`has_active_production_method`) times its `occupancy` times the method's rate (mirror values beside `te_debris_units_*`), and the UN's Delivery term reads that value in place of the modifier |

No line at all means no Space Program has yet run a removal method at half staff: take the
decision Begin Orbital Debris Removal and wait a month.

### Play-test items

2. **The penalty.** With the console at Hazardous (60): a country with a Space Program shows
   Orbital Debris in its modifiers at multiplier 60 (setback risk +60%, pace −18%), the
   panel's risk and pace move with it, and an Extraplanetary Base, Space Elevator, Orbital
   Battlestation and Solar Receiver each show −12% throughput. The Orbital Solar Collector
   itself must show no throughput change (deliberate: see mod_systems/space_race.md). Check the
   Battlestation's unit bonuses fall with its throughput (the mod's docs say workforce-scaled
   country modifiers scale with throughput; if they don't, the Battlestation's penalty only
   saves upkeep, and should move to a unit modifier instead). A country with none of those
   buildings has no Orbital Debris modifier.
7. **The Satellite Network** (`docs/systems/mod_systems/satellites.md`), from a save of 1974 or later:
   - *The order is bought.* With Extra Launches on and the network below its ceiling, the Seat of
     Government buys 100 Launch Capacity a week for each point ordered, and nothing in a country that
     orders none (a country that buys 1 unit has lost `te_seat_launch_purchase`).
   - *The AI.* In a war between space powers, an AI opens a campaign now and then, its bill stays within
     its means, it halts at 50 debris unless it is losing, and a struck AI launches replacements.
   - *The end.* After the peace, the striker stops buying within a month or two and the next war with the
     same enemy opens with a full strike.
   - *The rule switched off mid-game* takes the network, its modifier and the purchase away.
8. **The AI and removal (watch item).** In the same run, once the index reaches 25: AI orbit
   users take Begin Orbital Debris Removal. Watch whether the AI's own production-method
   choice then holds the method, flips it back to No Debris Removal (`ai_selection =
   most_productive` with cost-only methods is unobserved), or turns removal on by itself at
   a low index. Either flip-back or always-on is survivable; flip-back with re-taking every
   month is the one to fix (a `cooldown` on the decision, or `ai_value` on the methods).
11. **A revolution.** A country holding Orbital Debris and Orbital Cleanup loses a civil war
    to its rebels: the winner has both back after its next monthly pulse, and
    keeps its Satellite Network and its order for launches.
