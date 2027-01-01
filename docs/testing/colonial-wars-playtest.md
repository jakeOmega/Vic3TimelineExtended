# Colonial wars play-test checklist

What the next play-test should look at for the colony test and the wars of independence (2026-10-24,
`docs/superpowers/archive/specs/2026-10-24-colonial-criteria-and-independence-wars-design.md`; `mod_systems/decolonization.md` § What a Colony
Is and § Wars of Independence). In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the
play-test list"): both landed on the offline gate, and this list holds what only the game can show. Add new sections
newest last, and strike through a fixed item with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **The census.** `event te_debug_colonial_empire.4` re-runs the separation pass and writes `TE_CE_CENSUS` lines to
  `debug.log`: one per country holding a non-homeland state of 100,000 people or more, one per such state with each
  part of the colony test as 1 or 0 (`separated`, `distinct`, `settled`, `unincorporated`, `indigenous`, `disparity`,
  `eligible`, `colony`). Option b runs it for us only.
- **A war.** A 1950s save of an empire with a colony below bar 40 whose people are severely unaccepted: France with
  Algeria, Portugal with Angola. `event te_debug_colonial_empire.1` (option d, Crumbling 30) puts the bar below 40;
  `event decolonization_events.70` fires a declaration for the territory most likely to rise.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `TE_SELF_CHECK`, `TE_CE_CENSUS`, `TE_DECOL_IW`,
  `dp_te_colonial_war`, `te_colonial_reconquest`, `decol_iw_`, `Failed to fetch` and `decolonization_events.7`.

## Self-checks

Each is a once-a-game `debug_log` line, `TE_SELF_CHECK OK|BROKEN <name>` with the numbers, logged only once the case
has happened (a declaration fought, talks concluded), so OK cannot be a false pass.

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `decol_iw_play_created` (marker `_v2`, 2027-01-01) | four days after a Fight whose war has not been seen; no line is normal, since the war should be | the rebels' `dp_te_independence_war` against us exists, though not yet a war | neither the war nor the play exists: we were in another play, or the engine refused it | open it with its type's goal alone (no `add_war_goal`) to find which part it refuses |
| `decol_iw_war_started` (marker `_v3`, 2027-01-01) | the first war of a territory's rebels to begin (OK), or one of three BROKEN cases, `reason=` naming it | the rebels' play, opened with `war = yes` the day after they form, is a war | `still_a_play`: 60 days after Fight it is still a play (the record keeps waiting). `won_unfought`: the rebels were annexed back and no settle saw a war, so they backed down. `no_play_no_war`: an AI metropole's play ended with no war and the rebels free: it backed down, or the rebels did without conceding our demand | the play no longer waits, so look at what refused the war: `decol_iw_play_created`, and whether either side was in another play |
| `decol_iw_rebels_armed` (marker `_v2`, 2027-01-01) | two months into a territory's rebels' first war | the rebels have an army (`any_military_formation = { is_army = yes }`) | `decol_iw_arm_rebels` raised none: a unit type they can't field, or no Barracks came with it | raise irregular infantry only, or create the Barracks first |
| `decol_iw_rose_with_kept` (2026-11-13) | the first Order Restored (`.72`) whose rebels formed with more than their capital | `back=` of `sent=` states that rose with the territory are ours again and still marked (`decol_iw_rose_with`), so the option quiets them for ten years; fewer than sent if a third party took some during the war | none came back marked: a state's variables did not survive the release and the annexation back (or a third party took them all) | mark the `state_region` at the Fight instead, and quiet our states in a marked region |
| `decol_iw_talks_peace` | when a war ends after the accords (OK), or six months after the accords with the war still on (BROKEN) | a dropped goal (`decol_iw_conceded` makes `te_colonial_reconquest` invalid) lets the war end in a peace | the war went on after our goal was dropped. Since 2026-10-25 the rebels hold `te_colonial_independence`, a significant demand with no effect, so this may also mean an AI metropole will not concede it in a peace | `is_significant_demand = no` on the rebels' goal (it gives up the guard against an AI metropole backing down from the play); else talks end the war only by the player's peace offer, and an AI's talks just lower the drain (`decol_iw_bar_drain_per_war_in_talks`) |
| `decol_uprising_play` (#1455) | the first `.3.b` (Hold the line) whose colony `can_start_play_against_overlord` | the colony's `dp_te_colonial_uprising` against us exists once `.3.b` has created it from the colony's scope | the engine refused the play | open it from the overlord's scope with the colony's `independence` as an added goal (`add_war_goal = { holder = <colony> type = independence target_country = <overlord> primary_demand = yes }`), as vanilla's Polish uprising does (`je_congress_poland`) |
| `decol_stake_sent` (2026-12-19) | the first backer's stake to settle (`decolonization_events.24`, the month its payments stop) | the monthly payment counted what was sent (`sent=`, `scale=`) | `sent=0`: `decol_iw_stake_sent` never grew, so every stake settles at the floor scale (0.1) | count it in `decol_iw_begin_arming`'s first payment as well, or read `decol_iw_arms_sum` at the end |
| `decol_backstab_scopes` (#287) | the first subject in the game to turn on the overlord it was fighting beside (`on_diplo_play_subject_backstab_overlord`) | `scope:actor` and `scope:overlord` arrive in the mod's sub-action, and the actor is still the overlord's subject | a scope is missing, or the subject is already free, so `decolonization_events.90` / `.91` don't open | free already: test and address the former overlord instead of `is_subject_of`; missing: read the play's initiator and target from ROOT |
| `decol_leave_plays` (#1455) | the first country the mod frees (`decol_mark_freed_from`) while it still fights beside that overlord (`on_become_independent`) | `before=` the wars it shared with the former overlord (so `make_independent` alone does not leave them: prep doc C21), `after=0`: `leave_plays_supporting` took it out | still beside the former overlord after the effect | read its wars a week later first (the change may show only after the day); if it is still in them, call `leave_plays_supporting` from a hidden event a day after independence. No OK or BROKEN line in a game where a colony was freed mid-war means `make_independent` already leaves the plays, and the effect is a harmless no-op |

**2026-11-12: `decol_iw_rebels_armed` read OK** (a 1.15.1 game, launch of 21:13, 1932.4.14): the rebels had an army two
months into their war, so the seeding fallback isn't needed. The line's `rebels=` printed blank, as a saved scope
does in `debug_log`; the branch that fired is the answer. Since #1729 (2026-11-27) this line and both
`decol_iw_talks_peace` lines print the rebels from inside their own scope (`THIS`); the metropole in the latter
is still a saved scope's name and may print blank.

**2026-12-27: BROKEN once** (Ryukyu, 30 June 1954, in a game from 1946). A territory of some 584,000 people with no
Barracks had no army two months in, where larger ones have. Left alone: it is one tiny country, and no script here or in
vanilla seeds an army in a region known only at run time. If it comes back for a larger territory, seed as above.

**2027-01-01: both BROKEN in one game from 1946, both real, both fixed.** North Borneo (September 1960): Britain chose Fight,
and sixteen days later the rebels had backed down from their play (`won_unfought`). North Cameroon (May 1962): at war for
two months with no army and no Barracks (read in the July 1 save), then annexed. The rebels now raise a first army in
their capital and the play opens as a war. Vanilla does raise an army in a region known only at run time
(`assign_taiping_states`: `hq_region = scope:<state>.region`, `state_region = scope:<state>.state_region`), so the
December 27 note above was wrong on that.

**Readings.** 2026-10-24, the owner's game on `dd43038d`: `decol_iw_war_started` logged **BROKEN** on July 28, 1969, and no OK line in any generation. No secession began in the month before, so it was a territory's Fight (record kind 1), not a secession's record, and an AI empire's: the player (Byzantium) chose no Fight, and none of the 38 decolonized countries in the game's 1978 save names Byzantium as its former overlord. The play created the day after the rebels formed never became a war in 30 days, and nothing in `debug.log` or `error.log` names `create_diplomatic_play`, `dp_te_colonial_war` or `te_colonial_reconquest`. The blank `metropole=` and `rebels=` are the known blank of a saved scope's name in `debug_log` (`scripting_best_practices.md`), not a finding. The fallback was built on 2026-10-25: the rebels open the play against us, at escalation 80, with our reconquest as our primary demand, and the check is re-armed (`_v2`) with a `reason=` for each way it can fail.

## Wars of independence (2026-10-24)

| Check | Expect | If it fails |
|---|---|---|
| **The AI lands.** A fast AI run with an AI France facing an Algerian declaration it fights. | The AI sends an army across the sea. | It never lands: give the AI's Fight a lean to concede when its navy cannot reach (a script value of the colony's sea access). |
| **A great power arms the rebels.** With an anti-colonial great power. | `.74` for it; Arm moves a monthly sum from its treasury to the rebels' and gives them Foreign Arms; the row's Backers counts it. | No payment: `decol_iw_backer_monthly` (the backer's `decol_iw_arming`). |
| **A revolution mid-war.** A revolution wins while a war runs. | The winner keeps the war's row and the home front's modifier at once. | The modifier gone for a month: `decol_iw_repair_after_civil_war`. A record that settles as a loss: the winner is not at war with the rebels (expected, per the design). |
