# Vanilla 1.15 migration: play-test checklist

What the next play-test of the vanilla 1.15 migration should look at. In-game checks don't gate the merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): the migration lands on the offline gate, and what only the game
can show is listed here. Record each answer in `docs/audits/vanilla_1_15_prep.md` § 2 under its C-number (and in the
migration record that doc becomes), and an engine fact in `docs/guides/scripting_best_practices.md`.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **Logs.** Read `debug.log`, not `error.log`. It rolls over at 512 KB, so copy a once-a-game line out right after the
  run (log-triage skill, 2026-09-27).

## Answered by the first observer game (2026-11-05)

The `te_probe_115` journal entry answered C3, C5, C7, C19, C20 and C21's journal entry questions, and the copper
self-check read OK. So did `gm_world_base`, and `gm_world_gdp_1836` now holds that game's reading (404,100,000). The
answers are in the prep doc's § 2 and `scripting_best_practices.md` § "1.15 journal entries, scaling modifiers and
once-only events (probed)". The probe and the check are deleted (#1408). The load-time lines below were clean in that
game, in English.

## Not probed (needs a player or a save)

  Two once-a-game lines in `debug.log`:
  - `TE_SELF_CHECK OK|BROKEN scaling_live`: the Strategic Reserve's declared sales income reaches the country (needs a
    country with a staffed hub selling for two weeks with no panel change in between). BROKEN: put the weekly
    `add_modifier` back.
  - `TE_SELF_CHECK OK|BROKEN scaling_inherited`: 30 days after revolutionaries win a civil war, the winner's Covert
    Warfare funding cost is declared again (rebels who ran a Covert Warfare entry of their own don't count). BROKEN
    means every inherited entry has lost its declarations, which this change already relies on: Covert Warfare's five,
    Global Warming's fourteen (no restore effects: since #1466 all eleven policies, and the Colonial Empire's five
    bands, come back only through the declarations), and the revolution repairs PRs 3, 7 and 8 delete. Fallback: the
    design's § 5.
  Also look at: the Budget panel's Strategic Reserve Sales, Covert Actions and Nuclear Program rows still list their
  amounts (they read the modifiers' budget mirror fields); a converted modifier's tooltip names its entry as the
  source; and **Carbon Removal's forced coal subsidy**: `carbon_removal_modifier` carries
  `country_building_synthetics_plant_coal_require_subsidies_bool`, and no vanilla scaling modifier carries a `_bool`
  field. With the policy on, a synthetics plant on a coal method should show as subsidized and unable to drop it. If
  it doesn't, add that modifier to the entry by hand again (it is a flat 1).
- **C20**: whether a fired `fire_only_once` event stays fired across a save and load, and for a revolution's winner
  (save before and after, `scripts/analysis/save_country_probe.py`). Since #1404, 32 once-only events rely on it, and
  the canary `society_technology_events.1` (Women in the Workforce) logs `TE_SELF_CHECK BROKEN fire_only_once_kept` in
  `debug.log` if it fires twice for one nation in a game started after the change. It logs nothing while the record
  holds: read a game with saves, loads and a revolution won past the canary's ten-year modifier. Fallback if BROKEN:
  each event sets its variable in `immediate` again and its trigger reads it again
  (`NOT = { has_variable = <name> }`; the names are in `test_once_only_events.py`).
- **Power bloc mandates** (#1442). *Answered 2026-11-06* by the test console's Add and Remove options
  (`event te_debug_pb.1`): `add_power_bloc_mandate = -1` removes a mandate, both changes show straight after the
  click, and the `power_bloc.num_mandates` value link matched the trigger's count each time
  (`docs/systems/mod_systems/power_blocs.md` § "Mandates in Script (1.15)"). Still open: Remove with no mandates held
  (can the count go below 0?), and whether the panel's own mandate display moved with each click. The power bloc
  summit (te_pb_summit.1) depends on the answers; to check it:
    *Partly answered 2026-11-06* (Great Britain, Common Purpose): the bloc took Summit: Common Purpose (+10 under
    "Timed Modifiers" in the cohesion tooltip) and cohesion jumped 20, from about 43 to 63, then fell 1 a week
    toward the new target of 53. But the option's modifier line read " gets Summit: Common Purpose", with no
    subject. The bloc options now print their own line: check that Common Purpose, Recruitment Drive, Leverage
    Campaign, Open Borders Accord and Customs Harmonization each read "<bloc name> gets Summit: … for 10 years"
    with the modifier's lines indented under it. Take Common Purpose a second time while it runs: the Timed
    Modifiers line should still say +10, not +20. A +20 means `has_modifier` is false in bloc scope (the engine
    docs' description leaves power blocs out), so the remove-first never runs and the copies stack.
  - **The AI.** In an observer game, `debug.log` should carry `TE_PB_SUMMIT <kind> by=ai` lines once AI blocs hold two
    or more mandates, a few a decade per bloc, mostly `rally` and `leverage`. None at all after a decade of blocs
    holding mandates means the monthly roll never fires.
- **C21, formation mandates (#1458).** The four technologies that add a principle slot each carry
  `country_power_bloc_formation_mandates_add = 1`, which vanilla describes as more mandates to spend on principles
  when forming a bloc. One once-a-game line in `debug.log` when a bloc forms: `TE_SELF_CHECK OK|BROKEN
  formation_mandates`, with the new bloc's unspent mandates, its principle levels and the founder's grant. Principles
  taken at formation count: the founder spends the mandates there, so unspent mandates alone can read 0 when the
  modifier works. OK can't tell the extra mandates from vanilla's free formation picks, so found one bloc with the
  technologies and one without and compare the principles each could pick in the formation window. BROKEN: open the
  bloc's panel and count its principles and mandates; if the founder could pick no more than one without the
  technologies, grant them in the on-action with `add_power_bloc_mandate` and drop the technologies' lines. No line
  at all once a bloc has formed means `scope:country` is not set in `on_power_bloc_formed`. Whether `MAX_MANDATES`
  (5) caps the grant shows only if a founder carries more than 5.
  Under the Four principle slots rule, found a bloc with all four technologies and count the principles the
  formation window lets you pick: `te_pb_principle_slot_free` passes while the founder is not yet in a bloc, so the
  pick may exceed the rule's cap of four. If it does, gate the formation pick on the rule or drop the mandates under
  it.

## Panels and systems

What the migration changed that only a game shows, by area. Any game will do unless a line names a country or a
save. Load-time first: `debug.log` should carry no `Unexpected token` from a mod journal entry, progress bar or
mobilization group, no `Duplicated key` for `law_communal_administration`, `building_copper_mine`,
`building_copper_mine_throughput_add` or `goods_output_fine_art_mult`, no `Province crossing multiple state
regions`, and `grep -c "quote-escaping" debug.log` should be 0 (283 on the first launch), in English and in a German
or Spanish game.
- **Decentralized nations' starting laws** (2026-11-05): `debug.log` has `TE_SELF_CHECK OK decentralized_law_baseline`,
  and `error.log` has no `is not permitted to retain law` line for Violent Hostility, Penal Labor Camps, Total War,
  State Secrets or Intrusive Surveillance (the first new game after #1408 had 146–158 of each, every one a
  decentralized nation). In a save, a decentralized nation such as Patagonia holds Discrimination, Punishment-Focused
  Criminal Justice, Traditional Rules of War, Informal Government Secrecy and Minimal Privacy Protection. BROKEN: the
  `every_decentralized_country` block in `extra_history.txt` doesn't reach them in history either; the fallback is
  declaring each group's tech-free law first, which reorders the law panel (owner's call).

**Defines, treaties, the UN and ships**
- Devastation without the mod's overrides, and whether the UN docket's `un_docket_war_devastation` (0.3) is still
  reachable under per-battle devastation; the docket's 0.25 occupation threshold.
- The six one-off articles (Disband and Seize Company, Return Cultural Property, Surrender a Monument, Cede Colony,
  the population transfer) carry `is_one_time` (#1407): an AI that received mostly one-offs withdraws once the
  binding period ends, so it stops paying their upkeep. No vanilla article is both one-time and enforceable, and
  these six are. Watch an AI that won a war on mostly one-offs plus Forced Disarmament or a demilitarized zone: if it
  withdraws when the binding period ends, the restriction lifts with it. The loser could leave then anyway (neither
  article has a `can_withdraw`), so this matters only where the loser would have stayed.
**1.15 opportunities (#1445–#1452)**

From the prep doc's § 7.1 shortlist and § 4.11. Thresholds here are first guesses: note what each AI did, and tune.
- **World Climate (#1448).** Under the Global Warming rule, once the world reaches 0.1 °C a World Climate entry opens
  in every country's journal, lists every country as involved (decentralized nations too), and carries Climate
  Warming, named as the source in a country's modifier tooltip; Global Warming's own entry no longer lists it. One
  line in `debug.log`, once a game at 0.5 °C or more: `TE_SELF_CHECK OK|BROKEN gw_world_climate` (the largest
  economy's capital reads `state_harvest_condition_wildfire_duration_mult` at 0.5 a degree, and the country is
  involved). **First verdict: OK, 2026-11-17**, in the owner's 1.15.1 game (a 1929 save, launch of 14:46), 1 November 1949: the United States'
  capital read `wildfire_duration=0.25` against `expected=0.25`, `involved=1`. BROKEN: put the declaration back on `je_global_warming` and `gw_warming_felt` back on
  `has_journal_entry = je_global_warming` (the parent of #1448's commit). C21's involvement question is
  answered (a 1946 start, 2026-12-25): the engine doesn't involve a country created after activation on its own.
  Pakistan, created in June 1947, was added by the entry's monthly pulse on July 1 (`TE_GW_WORLD fallback_involved`,
  a line retired since). A revolution's winner carries Climate Warming within a month.
  The recurring climate events (coastal flooding, crop failures) still fire. The page's Involved Countries list and
  the entry's tooltip are long: say if either is a problem.
- **Losing a war (#1447).** A country a quarter of whose GDP sits in blockaded states, or whose enemies press it at
  0.5 or more (`enemy_pressure`), now counts as losing: its covert-operations AI, ASAT strikes and nuclear first use
  under Flexible First Use follow. Watch an armed AI under a naval blockade, and note `enemy_pressure` readings
  through a war if a probe is cheap. A war goal on a nuclear power's state that nobody advances or contests
  (`has_stalled_state_wargoal_against`) no longer counts as a threat to its core unless it is losing.
- **Military reach (#1450).** `te_military_reach_values.txt` holds the thresholds (0.4 reach for an army, 0.2 for a
  union's link, shipping as much army strength as the target's at once). Check: a great power across an ocean
  without a navy no longer intervenes for colonial rebels; a metropole whose army can't reach a colony fights its war
  of independence half as often; Voluntary Union and Integrate Decentralized Power are no longer offered between two
  coasts merely because both have one (note how far 0.2 reaches by sea); the AI rarely sends a peacekeeping contingent it can't reach; a Military Treaty
  bloc's 5× army bond needs the reach. Note any slowdown in an AI month: the reach reads sit in an AI loop (the
  absorption effect, the UN missions) and in Subjugate's `possible` (C21).
- **Regional warming (#1681). Retired 2026-12-09 by Unified Local Climate: skip this row; `docs/testing/local-climate-playtest.md` checks what replaced it.** Past 0.1 °C, a state between the tropics lists Tropical Warming among its modifiers and a state 55° or more from the equator (Sweden, Finland, the Baltic, Scotland, Russia from Moscow north, Siberia, Alaska, northern Canada) High-Latitude Warming, each at the world's anomaly (the Warming Penalty multiplier); a mid-latitude state (France, the American Midwest) carries neither. Check a tropical state's farm throughput breakdown shows both Climate Warming and Tropical Warming, and the Warming Penalty hover counts our states in each band. One line in `debug.log`, once a game after three months in a row at 0.5 °C or more (outside 0.8–1.2 °C): `TE_SELF_CHECK OK|BROKEN gw_regional` (states in each band, how many carry their modifier, and one tropical state's heatwave duration against its expected value). **First verdict: OK, 2026-11-17**, in the owner's 1.15.1 game (a 1929 save, launch of 14:46), 1 January 1950: `states=847 tropics=278 with_modifier=278 high_latitudes=66 with_modifier=66`, `heatwave_duration=0.38` against `expected=0.38`. BROKEN with tropics under 100 or over half the states: `in_tropics` misreads, so band the tropics by `te_climate_abs_latitude` under 23.5 in `gw_regional_band_value`; a band's `with_modifier` short of its count: the monthly refresh isn't reaching it; `heatwave_duration` off `expected`: the band's multiplier misreads its variable, so refresh from a hidden state event. With the Global Warming rule switched off mid-game, both modifiers leave every state within a month.
- **`list_scopes` (#1436).** C10's display half. The United Nations of Earth's requirements (formation, or the
  unification play) list the great powers under "at most one outside the bloc", "aligned" and "no friction", each
  passing or failing on its own line; with the UN rule off, see whether the bloc-unanimity line inside its
  `custom_tooltip` lists them too (that answers C10). The Imperial Federation Act and the Civilizing Mission Compact
  list the overseas colonies under their four-colonies line. If a list shows every country or every state, add a
  `filter` (UNE has one; the colony count doesn't), but only beside `percent` or `count = all`: the engine refuses
  `filter` with `count >= N` at load, so the four-colonies count can't take one as it stands. The logic is pinned
  offline (`test_une_formation_gates.py`), so a gate that passes or fails differently from before means the engine
  reads `filter`, `percent` or `count = all` otherwise than vanilla's tsar buttons suggest.
  **2026-11-12:** the supermajority line shipped as `filter` with `count >= <value>`, which the engine refused at every
  launch (`Filter should only be used if a percent or count = all is specified` and `PostValidate of trigger
  'any_country' returned false` at `formable_gating_triggers.txt` lines 293 and 305, in error.log and debug.log);
  what it did in play is unknown. It is now a share, `percent >=` half a great power below all but one. At the next
  launch, check that neither line comes back, then read the supermajority line in the tooltip: it should say a share
  of the other great powers and list them. Three once-a-game self-checks compare the gate with the count it replaced
  on a real bloc leader with two or more other great powers (`common/on_actions/te_une_selfcheck_on_actions.txt`):
  `TE_SELF_CHECK OK|BROKEN une_supermajority_pass` (at most one outside: both must pass), `une_supermajority_fail`
  (exactly two outside: both must fail) and `une_supermajority_fail_wide` (three or more outside: the gate must fail;
  this one fires in the first year of almost any game, the first two perhaps only near the endgame). A lone `_pass`
  OK is no verdict, since an always-true gate prints it too: the gate reads right when `_pass` and one of the `_fail`
  checks read OK, and `_fail_wide` OK alone already rules out an always-true gate. Any BROKEN: the engine reads
  `filter` with `percent`, or the share, otherwise than modelled; go back to the `NOT` form, which counts right and
  lists nothing. **2026-11-13 (log triage of a 1945 game):** the file loaded with neither line, and both fail checks
  read OK: `une_supermajority_fail_wide` (China, 28 July 1945) and `une_supermajority_fail` (Singapore, 25 November
  1945). A year later `une_supermajority_pass` read OK too (Singapore, 25 November 1946), so the gate reads right on
  both sides. The tooltip has not been read.

- **Treaty articles: `can_propose` and the lens (#1440).** In the treaty designer, add Extensive Modernization Aid
  before Modernization Aid, Joint Military Exercises before an alliance, and a Nuclear Guarantee before a Guarantee
  Independence: each draft accepts the article and the proposal goes through once the partner is in; without the
  partner the Propose button is greyed with the requirement's line. Also note whether an AI ever proposes one of the
  three, and whether the Budapest offer's guarantees (`nuclear_custody.11`) are still created (C21: whether
  `create_treaty` runs `can_propose`). The diplomatic lens's Treaty Articles tab lists the mod's articles with no
  input; with the Nuclear Weapons rule off, or the banking system on its simplified setting, their articles are absent.
- **Cessions and reparations as treaties (#1457).** One line each in `debug.log`, once a game:
  `TE_SELF_CHECK OK|BROKEN treaty_state_transfer` (three days after `irredentism.2.b` "Cede peacefully" or a
  complied UN court ruling, the state is the taker's) and `TE_SELF_CHECK OK|BROKEN treaty_reparations` (three days
  after `decolonization_events.6.a` "We acknowledge the debt" or a nuclear crisis's reparations, the Reparations
  article's `on_entry_into_force` paid). Either BROKEN leaves play correct (the check has already made the transfer
  directly); the line says which failure it was. `treaty=yes`: the treaty exists but its `on_entry_into_force` did
  not run for `is_draft = no` (C21), so put the direct `set_state_owner` / paired `add_treasury` back at the four
  call sites (the parent of #1457's commit) and drop the two helpers. `treaty=no`: `create_treaty` made nothing
  although `can_create_treaty` passed, so the treaty block is wrong (the `inputs` form, the binding period) rather
  than the hook: compare it with vanilla's 1.15 uses before dropping the helpers. A
  `TE_SELF_CHECK BROKEN treaty_reparations_gate` line means `can_create_treaty` refused the Reparations article with
  the payer's record just set (its `visible` / `possible` don't see the record, or `scope:other_country` is unbound
  there), so every reparation is paid directly and neither verdict above can appear: fix the article's gate. Since
  2026-12-25 it is logged only where the two countries could have a treaty at all; a pair that is not diplomatically
  relevant to each other, is at war or already holds the article logs `TE_PROBE treaty_reparations_gate refused` once
  and is paid directly, as meant. (A 1946 start read BROKEN on 1952.7.13, both names blank; the article itself had
  read OK in 2026-11's game, below, so an irrelevant pair is the likely cause, not proven.) Also check: the treaty shows in both countries' diplomacy panels, named and with the state or
  Reparations article; the treasuries move by the sum the option's tooltip showed, once; the state does not move
  back, and nothing is paid twice, if the treaty is later withdrawn.
  **2026-11-12: `treaty_reparations` read OK** (a 1.15.1 game, launch of 21:13, 1938.6.3, `paid=12267`): a
  Reparations treaty created in force runs its `on_entry_into_force`, so C21 is answered yes for `is_draft = no`.
  The payer's name printed blank and the engine logged the line twice as a data error: the string read
  `[ROOT.GetCountry…]`, which `debug_log` can't resolve. The five lines of the two checks now read `THIS` (the
  event's country). `treaty_state_transfer` has not fired yet.
- **`enact_law` on eight event options (#1443; C20's `enact_law` part).** `cultural_hegemony.16.a`,
  `extra_law_events.36.b`, `decolonization_events.75.a` and `.c`, `te_judiciary_events.5.a` and `te_peg.3.b` pass their
  law with `enact_law` through `te_enact_law_checked` (`common/scripted_effects/te_enact_law_effects.txt`) where they
  used `activate_law` (and, written for it, `te_demog_wave.11.a` and `.b`, #2234). What a player should see: the law passes the day the option is picked, as before, and now as a
  successful enactment, with the interest-group approval and the movement loyalists vanilla gives one (the engine
  docs' words: "with on_enact, movement loyalists and interest group approval"). A hidden check a day on
  (`te_enact_law.1`, or `.2` when an enactment was already running; both run `te_enact_law_check`; `.3`, for a country
  in a civil war at the call, only repairs) logs one line per
  verdict in `debug.log`, once a game: `TE_SELF_CHECK OK|BROKEN enact_law`, with the law, the country,
  `enacting_before` (1 if the country was enacting a law when the option was picked) and, on OK, `enacting_now`. Judged only for a country that did not already hold the
  law and is in no civil war, at the call or a day on (`te_enact_law_in_civil_war`: an uprising, or a country an
  uprising still stands against; #2301). **OK:** the law is in force; with `enacting_before=1`, `enacting_now=1` means the enactment already running
  survived and `enacting_now=0` means `enact_law` ended it. **BROKEN `started=yes`:** `enact_law` started an
  enactment rather than passing the law; the check cancelled it and activated the law. **BROKEN `started=no`:**
  `enact_law` did nothing, as it would if it reads the law's `can_enact`; the check activated the law. Either BROKEN
  leaves play as it was before #1443, a day late. Fallback for either: `activate_law` back at the six call sites (the
  parent of #1443's commit), and delete `te_enact_law_effects.txt`, `events/te_enact_law_events.txt`,
  `te_enact_law_triggers.txt` and `te_enact_law_values.txt`. Record the answer in `docs/audits/vanilla_1_15_prep.md` § 2, C20, and in
  `scripting_best_practices.md`. These options are rare (a hegemon's pressure, a backlash, a war of independence, a
  court-packing, a suspended peg), so the first verdict may take more than one game.
  **2026-12-02: BROKEN `started=no` on a degenerate input** (1.15.3, the owner's game, 23 January 2002):
  `law=Interventionism country=Aotearoan Uprising enacting_before=0`, from `extra_law_events.36.b` on New South
  Wales' secession on its first day (`TE_CIVIL_WAR: New South Wales faces an uprising` three seconds earlier). Vanilla
  refuses a country in a civil war an enactment (`LAW_IS_CIVIL_WAR`, "Cannot do this while in Civil War!"), so the
  line can't tell "`enact_law` does nothing" from "`enact_law` does nothing in a civil war", and the fallback does not
  follow from it. Excluded since (#2301): a country in a civil war gets the repair and no verdict, and the markers are
  `te_sc_enact_law_ok_v2` / `_broken_v2`, so a game that logged this line can still log a normal country's verdict.
  **Awaiting a normal country's verdict.** The same issue keeps the backlash `extra_law_events.36` (Societal Tremors)
  off uprisings: an uprising is given its origin's laws, each firing `on_law_activated`, and this one, risen from a
  single-party council republic (exempt), read an inherited Cooperative Ownership or Command Economy as its own and
  reversed it. The trigger's `is_revolutionary` / `is_secessionist` are taken to hold while those laws are copied, as
  vanilla's own law `on_activate` assumes (`00_distribution_of_power.txt`, "Revolter tags are handled a different
  way"). To check: when a revolution or secession rises from a country holding one of the five radical laws, no
  Societal Tremors reaches the rebels (play on as them, or read the rebels' laws in a save from that week: the origin's radical
  law is still in force, not Interventionism, Homesteading, Freedom of Conscience or Traditional Family Structure).
  **2026-12-02, a normal country, read directly** (1.15.3, harness run `20261203T014610Z`: a fresh 1836 game, France,
  no enactment under way; `docs/testing/game-qa-results-2026-12-02.md`): after options a and b of `te_demog_wave.11`,
  which pass their law through `te_enact_law_checked`, the law was in force at once, read straight after each pick.
  That run's own line, `BROKEN enact_law started=no law=Private Health Insurance country=France` (January 3, 1836),
  is the test's doing and no verdict: its setup put No Health System back by `activate_law` before the next option,
  so a day on the law was gone. **2026-12-02, a game's own line** (harness run `20261203T032200Z`, a copy of a
  2005 game on the owner's playset, 38 days played): `TE_SELF_CHECK OK enact_law law=Fiat Money country=Ivory Coast
  enacting_before=1 enacting_now=1`, dated August 10, 2005: the law in force a day after `enact_law`, and the
  enactment already running kept.

## 1.15.1 hotfix (2026-11-11)

What the 1.15.1 bump (`docs/audits/vanilla_1_15_1_migration.md`) leaves for the game. Any new 1.15.1 game will do
unless a line names a save.

- **AI subsidies (owner call 2 of the record).** Vanilla reworked them, and the mod's `should_remove` on power
  plants, railways and ports was last read on 1.14.5. A few years into a game, count AI power plants, railways and
  ports with `subsidized=yes` in a plain-text save, as `docs/testing/ai-economy-playtest.md` did. Near none: the
  setting still works, or vanilla's new logic does the job. To tell which, read the same counts in a game with
  `common/ai_strategies/te_ai_subsidy_strategies.txt` taken out: if they match, the file can go. If railways or
  ports that lose money and carry a state's infrastructure are now stripped where vanilla would keep them, the
  workaround has turned harmful.

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

1.15.1 hotfix, "Ports and railways": no country starts with a subsidized port or railway. `decentralized_law_baseline` OK again.

## 1.15.2 hotfix (2026-11-19)

What the 1.15.2 bump (`docs/audits/vanilla_1_15_2_migration.md`) leaves for the game. Any new 1.15.2 game will do
unless a line names a save.

- **Regime change carries the mod's law groups.** Win a Regime Change war (or a power bloc's forced regime change)
  against a country whose Judiciary or Privacy Rights law sits 50 or more progressiveness from yours, and whose
  Financial Regulation or Monetary Policy law sits 25 or more from yours (Unregulated Banking against Prudential
  Narrow Banking; Commodity Money against Digital Currency): the target takes your law in each of those groups.
  On Monetary Policy, a target taken off the Gold Standard loses its peg as by the law panel (record, owner call 3).
- **Single-Party State with a mod party in government (#1908).** The mod's twin of `single_party_state.8`,
  `te_single_party_state.1` ("The Sole Legal Party"), opens as a window when the enactment starts, and is sent
  monthly while it runs if the government changes.
  - *Only mod parties in government, twin left unanswered past a checkpoint*: "The Party-State" opens too, with no
    option it can offer. Note what the game shows (no button, a blank button, or nothing), and what happens when
    it runs out. Answer the twin; the law should then name its party. This is the one case the twin cannot keep
    vanilla's event from.

## 1.15.3 hotfix (2026-12-01)

What the 1.15.3 bump (`docs/audits/vanilla_1_15_3_migration.md`) leaves for the game. Any new 1.15.3 game will do.

- **Interest group strength by law (owner call 1 of the record).** 1.15.3 gives pop types a flat "Base Political
  Strength" by law in place of the officers' and soldiers' base multipliers. The mod's figures rest on reading
  vanilla's own conversions (an officer's base near 7, a farmer's near 2), which no patch note states yet:
  - Under *Private Military Contractors*, the Armed Forces' strength tooltip lists +20 base for officers and +1
    for soldiers. In one game, the Armed Forces' clout under it should be roughly four fifths of what Professional
    Army gives (switch with the console, wait a month). Far less means the add is worth more per pop than read.
  - Under *Contracted Administration* or *Automated Bureaucracy*, aristocrats and bureaucrats show +5 base, and
    bureaucrats still −25%. *Littoral Defense* shows −2.5% officers.
- **Guide pictures.** `global_warming_tab.png` and `strategic_reserve_tab.png` show the old six-tab strip: once
  the strip is confirmed, retake them (`game_qa capture --only global_warming_tab --only strategic_reserve_tab`).

## Infamy ported to `country_infamy_value`, and the naturalization amendment (#387, #1384)

| Check | Expect | If it fails |
|---|---|---|
| **Subjugate's infamy.** As a bloc leader, subjugate a member; read your infamy before and after, and `debug.log`. | `TE_SELF_CHECK OK force_subject_infamy`, and a rise of a fifth of the annexation figure the State Infamy map mode shows for the target (summed over its states), at most 25; half that for a Sovereign Empire. The action's preview shows the same figure. | `BROKEN` (0 infamy): `country_infamy_value` doesn't resolve in a diplomatic action. Sum `state_infamy_value` over the target's states with `every_scope_state` in a script value instead, after `save_temporary_scope_as = target_country` (vanilla's stake-colonial-claim action saves its state first). |
| **Language Requirement for Naturalization.** Under National Supremacy with the amendment and no other restrictiveness (no Migration Controls), hover the migration restrictiveness: 21. Find a culture sharing no language, heritage or tradition (acceptance 20). | It can't migrate in; under Cultural Exclusion (acceptance 40) it can. | It migrates under National Supremacy: restrictiveness isn't compared with the acceptance shown, or not strictly. Record what the tooltip shows. If the engine bars a pop *at* the threshold, 20 would do the same as 21. |

## Treaty length in the AI's answer

Play-test notes T1 (2026-12-04): every ongoing mod article weighs the treaty's binding period in its
`contextual_accept_score`, as vanilla 1.15's alliance, guarantee and money transfer do
(`docs/systems/mod_systems/treaties.md` § "Treaty Length and the AI"). Up to five years nothing changes. Draft the same
treaty with an AI twice, at 5 years and at 15, and read the AI's acceptance breakdown each time.

| Check | Expect | If it fails |
|---|---|---|
| **A commitment the AI gives.** As a smaller country, ask a higher-ranked AI with a Ministry of Science for Modernization Aid (the AI the donor), with nothing else in the treaty. | At 5 years no binding-period line. At 15 years vanilla's binding-period line reads −20 (two a year past five); at 30 years −50, the cap. Offered the other way (we the donor), the AI's line reads +10 at 15 years. | No line at 15 years: the mod's `contextual_accept_score` isn't read, or `scope:treaty.binding_period` doesn't resolve there. Add Guarantee Independence to the same draft: if vanilla's line shows and ours doesn't, check `debug.log` for the article. |
| **A commitment the target gives.** As a bloc leader in the United Nations, propose Require UN Membership to an AI outside it. | At 15 years the AI's line reads −20; the line is on the joining country's side. | +10 instead: the sides of `te_treaty_binding_period_target_commitment_acceptance` are reversed in game. Swap it to vanilla's value (pattern A) and move the two articles in `test_treaty_length_ai.py`. |

## The other party in a directed article's acceptance (#2359, 2026-12-18)

Eleven directed articles named their partner `scope:other_country` in `inherent_accept_score`: Education, Healthcare,
Security, Development and the two science aids, Crisis Resolution, Extend Influence, Currency Peg, Swap Line and Lender
of Last Resort. Vanilla's `treaty_articles.md` binds only `scope:source_country` and `scope:target_country` there, and
no vanilla directed article reads the other name, so the terms are taken never to have applied. Each block now saves the
other party as `scope:te_treaty_partner` and reads that. Nobody saw the old read fail in game: the evidence is the doc
and vanilla's usage.

| Check | Expect | If it fails |
|---|---|---|
| **A hostile donor.** As a country an AI great power is domineering, belligerent or antagonistic toward, in its power bloc, ask it for Education Aid. | The AI's breakdown carries "from hostile relations" at −1000 and it refuses. | No such line and nothing in `debug.log` naming `te_treaty_partner`: the saved scope doesn't resolve in the score, silently. Write the terms out per side under `scope:source_country ?= this` / `scope:target_country ?= this`, as vanilla's directed articles do. |

## Secular names for the Caliphate and Dar al-Islam (2026-12-17)

`change_power_bloc_name` (1.15) has no use in vanilla, and script can't read a bloc's name back, so only the game shows whether it works.

| Check | Expect | If it fails |
|---|---|---|
| **The Caliphate's secular name.** As the Caliphate (DAR) monarchy with a Turkish ruler, enact State Atheism or Total Separation. | The country becomes the Ottoman Commonwealth; back under a church-state law that keeps Islam official, the Ottoman Caliphate again. | Still the Caliphate: `scope:actor` doesn't resolve in the trigger, or `religion = { }` doesn't read the state religion there. Read `te_is_officially_islamic` in the console. |
| **Renaming a bloc.** As the leader of a religious bloc named Dar al-Islam under State Atheism, take Secularize the Bloc's Name. | The bloc panel and the map read Sublime Union (a Turkish leader) or Crescent Commonwealth. | The name doesn't change, or shows the raw key: `change_power_bloc_name` wants another form of key. Check `error.log` for the decision, and try the vanilla key form of `00_power_bloc_names.txt`. |
