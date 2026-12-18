# Demographics play-test checklist

What the next play-test of the Demographics rule should look at. Since 2026-10-12 the owner's in-game checks no
longer gate a merge: a PR lands on the offline gate (CI, the audits, the golden tests, the harness), adds what only
the game can show here, and the play-test before a release works through the list. Where a build rests on an engine
fact nobody has verified, it ships the preferred version with a self-check line in `debug.log` and names its fallback
below; a BROKEN line means swap the fallback in.

Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`). Check the playset has no Workshop copy of
  the mod.
- **Rule.** The Demographics rule is chosen in the lobby: Full (the default since 2026-10-25),
  Display only, or Disabled (every release leaves the rule out and the census off). Each item names its setting.
- **Console.** Vic3's console has no `effect` command: the census's console is `event te_debug_demog.1`, on the
  player's country, with lettered options (the list is at the top of `events/te_debug_demog_events.txt`).
- **Logs.** Read `debug.log`, not `error.log`. Grep it for `TE_SELF_CHECK` first, then `TE_DEMOG`.

## Self-checks (every game; each row's When names the rule settings it runs under)

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … primogeniture_scaled` | once a game: `START` when the first state with a farm share between 0.1 and 0.9 takes Primogeniture's farm line fresh (a Primogeniture country's first yearly state pulse), the verdict a week later | the engine sums a script-only type on a state modifier scaled by its multiplier (`added` ≈ `expected`) | `added` reads 0.1 (the multiplier is ignored) or 0 (the type isn't summed): Primogeniture's farm births, and since phase 3 Forced Heirship's (outside Full), are wrong in every game | Plan B of `docs/superpowers/archive/plans/2026-10-11-demographics-late-marriage.md`, Task 9, for both modifiers |
| `TE_SELF_CHECK … workforce_amendment_type` | any rule, development builds only (a release comments the inputs out and turns the check off): once a game, a week after a country first holds Community Service or Mandatory Minimums on its criminal-justice law | the engine sums a script-only type from an amendment into a state's read (`read` = `expected`) | `read` = `laws_only`: the two amendments' moved working-adult lines are lost in every game, and since 2026-10-17 so is Undivided Farm Succession's Late Marriage line | revert both amendments' blocks (`common/amendments/extra_amendments.txt`) to `state_working_adult_ratio_add` at their old values, list them in `P.LIVE_WORKFORCE_LINES` and take them out of `TestWorkforceLinesMoved.BLOCKS` (phase 2 step 1 plan, D12); for Undivided Farm Succession, take its `state_late_marriage_farms_add` off the amendment and have `te_demog_pr_target_lm` (`gen_demographics.py`) add 0.15 × the farm share again where the owner has `te_inh_has_undivided_farms` |
| `TE_SELF_CHECK … workforce_ig_trait_type` | any rule, development builds only: once a game, a week after a country's Trade Unions are first loyal at the trait's plain size (clout neither marginal nor powerful) with no Ministry of Labour law | the engine sums a script-only type from an IG trait into a state's read (`read` = 0.014, the trait's size in the game's units since 2026-10-20), and the INJECT added to vanilla's trait block (`remainder` about 0) | `read` 0: the type isn't summed; `remainder` about −0.05: the INJECT replaced vanilla's block. Either way the Trade Unions' two loyal traits' lines are lost in every game | delete `common/interest_group_traits/te_demog_workforce_injections.txt` (vanilla's +0.05 comes back on the engine field), list the two traits in `P.LIVE_WORKFORCE_LINES`, take them out of `TestWorkforceLinesMoved` and accept their two `vanilla_parsed` carriers as live |
| `TE_SELF_CHECK … workforce_lines_net` | any rule, development builds only: once a game, a week after the first country's first monthly pulse, in its capital | the capital's working-adult field less the moved lines' pair is about 0: every vanilla carrier's INJECTed cancel nets out against its own line | `remainder` not 0: an INJECT replaced a vanilla block (a law, Woman Soldiers or a Trade Unions trait), so its cancel stands alone in every game (or the capital has Rosen's androids, which can't happen in 1836) | revert that carrier's INJECT and list it in `P.LIVE_WORKFORCE_LINES`; option l's `TE_DEMOG_MODS` lines show which carrier |
| `TE_SELF_CHECK … famine_reserves_absorbed` | any rule, development builds only: once a game, a week after the first country whose Landowners are powerful and whose capital has a subsistence-farm pop reading Famine Reserves at its farm (1836 India: the first monthly pulse), on one such pop (`te_debug_demog.40`). No line in a game's first weeks isn't BROKEN: it arms at the first monthly pulse and logs a week later | what the census absorbs for the pop (its owner's read of the agriculture mortality key) equals what the walk reads at its farm (`absorbed` = `walk`, both about −0.2: the trait's −0.1 doubled by the group's power) | `absorbed` 0: a `building_group_*` key reads 0 at country scope, so under Full the census absorbs nothing of the trait and India's deaths stay off. `walk` = `ratio` × `absorbed`, the ratio 2 or 0.5: the group's power reaches one read and not the other | absorbed 0: set `COUNTRY_ABSORBED_FROM_FARM = True` in `demographics_params.py` and regenerate (`gen_demographics.py`): the census absorbs the farm's own read on subsistence farms only, which holds no building-scope line, and commercial farms' workers keep the trait on top. A ratio: set `COUNTRY_ABSORBED_SCALE` to it and regenerate. Either way refit (the spec's §3) |
| `TE_SELF_CHECK … working_conditions_read` | any rule, development builds only: once a game, a week after the first country with a mine of `bg_mining` itself (not the mod's discoverable mines) where working conditions apply at half their size or more (`te_debug_demog.41`: 1 + the building's `building_working_conditions_mult` at least 0.5, so Workplace Safety below three) | the mine's read of working conditions' laborers line is the table's 0.1 × that scale (`read` ≈ `expected`; `scale` 1 in 1836): the group reads the walk takes working conditions through carry the table, so the walk counts it once. Built since 2026-10-17, when the first line read `read=0.100` at a Walloon mine and the walk still added the table on top (§ Log triage 2026-10-17) | `read` 0 against `expected` about 0.1: the read can't see the table there, so the walk misses working conditions | put the table back in `te_demog_pop_death_mult` (`gen_demographics.py`, `engine_rate_terms`) as each row × the workplace's 1 + `building_working_conditions_mult`, and regenerate |
| `TE_SELF_CHECK … malaria_trait_read` | any rule, development builds only: once a game, the first month a country with Quinine owns a state the map files give the mild malaria trait | `has_state_trait` still reads the trait there (`trait_read=1`, `level=1`), though Quinine has switched the trait's modifier off: the malaria factor lasts until Malaria Prevention, as built | `trait_read=0`: the trait test stops at Quinine, so the census's malaria factor ends with it in every game | set `MALARIA_READS_REGION_LIST = True` in `demographics_params.py` and regenerate: the census reads the level from the state regions the map files give the traits (`te_demog_malaria_level_listed`) |
| `TE_SELF_CHECK … pop_workforce_read` | Display only or Full: once a game, at the first country monthly pulse after a capital's walk | a pop's `workforce` reads as a value in the walk (`wf_engine` about 0.2-0.3) | `wf_engine` 0: the walk can't read the engine's workforce | nothing in step 1 uses it; step 2's stop rule (spec §1.8) needs another read of the engine's workforce before its fit |
| `TE_SELF_CHECK … primate_state_flag` | once a game, under Full: at the first census of a country of three census states or more (game start or its yearly census) | its largest city reads as primate (`self=1`) and no other of its states does (`states=1`): a state's `owner = var:te_dg_primate_of` compares its owner with the country the census stored | `self=0` (the comparison never holds: no state takes Primate City, all take Provincial Neglect) or `states` above 1 (it always holds) | compare by numbers instead: the census writes its year on the largest city (`te_dg_primate_year`) and `te_demog_up_is_primate` reads `var:te_dg_primate_year = owner.var:te_dg_census_year`, clearing the year from the country's other states as it clears the flag now (a state that changed hands within the year can read as its new owner's largest city until that owner's census) |
| `TE_SELF_CHECK … planned_capital_moved` | once a game, under Full: `START` when the first country (the AI's included) founds a planned capital, the verdict a week later (`te_debug_demog.60`) | the capital stands in the chosen site: the generated dispatcher's `set_capital = STATE_X` moved it. `penalty=` says whether the base game's Moved Capital Recently came with the move (1) or not (0); `at_once=` whether the capital had moved by the end of the option | the capital is still the old one and never moved (`at_once=0`): the move never happened. `NO_VERDICT` (the capital in neither state, moved at once and back again within the week, or a state changed hands in the week) re-arms the check | re-run `scripts/generators/gen_planned_capital.py` if the site's region is new; if the engine refuses the move, the decision instead marks the site and asks the player to move the capital there with the base game's Move Capital map interaction within a year, and the development modifier and the costs follow the move (an AI keeps its capital) |
| `TE_SELF_CHECK … measure_country_types` | once a game, under Full: `START` when the first measure that moves desired family size goes on in any country (Child Allowance, Honours, Parental Leave, Later Longer Fewer, Birth Limit, the Crash Campaign; the AI's included), the verdict a week later from the capital (`te_debug_demog.10`) | the capital's read of the script-only `state_desired_fertility_mult` rose by the measures' lines its owner gained (`added` ≈ `expected`): a script-only state type on a country static modifier reaches the states | `added` reads 0: the census sees none of the measures' types, so no measure moves births (step 3b's census reads them from the state); `NO_VERDICT` (the measure ended within the week) re-arms the check | put each measure's census types on a state modifier in each of the country's states, applied and removed with the country modifier and re-applied by the yearly state pulse (inheritance's rural modifiers' pattern), and keep the interest groups and upkeep on the country |
| `TE_SELF_CHECK … workforce_ratio_scale` | Display only or Full: once a game, at the first capital census step before any workforce term (a 1836 game: its first year) | the walk's `wf_engine` is nearer `per_people` (the set ratio as workforce over people: about 0.25 in 1836) than `per_dependents` (the same as workforce over dependents: about 0.20). The spec §1.8's stop rule, as built | `wf_engine` near `per_dependents`: the engine's ratio is workforce over dependents | re-derive the census's rates (in the game's units since 2026-10-20: `MEN_RATE` and the rest, which took the old `WORKFORCE_SCALE`) and W on that scale (spec §1.8) and refit with `demographics_harness.py workforce SAVE`. Offline the 1836 save already reads over people: 82% of the world's people hold exactly 0.250 (§ Phase 2 step 2) |
| `TE_SELF_CHECK … workforce_follows_target` | Full: once a game, at a capital's census once its workforce term has run five census years and the census's aim (`aim`, `te_demog_wf_engine_target`) stands at least 0.03 from the walk's engine figure when W landed (`engine_at_landing`) | the engine figure has covered at least half of that move (`engine_moved` ≥ `needed`, half of `to_aim`). Since W's lead (2026-11-07) the move is to the aim, not to the ratio the pops are set to (`set`), which runs `lead` past the aim while the figure trails; before, it read BROKEN against `set` (§ Log triage 2026-10-25 (night): 0.008 of a 0.030 move in five years), the verdict the lead answers. Not W's own move: W lands from the moved lines' pair, which the engine may not have reached, so a W falling back to the engine asks nothing of it (the 2026-10-17 line's false BROKEN, § Log triage 2026-10-17) | `engine_moved` under `needed`: even with the lead, a state's workers trail the census's figures for five years or more. Read it with `workforce_pull_births`'s line: if that one read slow, the pull isn't the births; if OK, the lead stood at its cap (`lead` = 0.20) the whole time | raise `WF_LEAD_CAP` (`demographics_params.py`, then `gen_demographics.py`) if the lead sat at its cap; if the pull isn't the births, the lead still speeds a pull that scales with the gap, so keep it unless `workforce_pull_births` read fast. No line at all after many years means no capital's aim moved 0.03 from its engine figure at the landing (option r shows the capital's `census_target=` and `engine=`) |
| `TE_SELF_CHECK … workforce_pull_births` | Full: once a game, at a capital's census a census year after its last step marked it (`since`), where the births predicted a move of at least 0.01 (`predicted`, from the ratio its pops were set to, `set_before`, the walk's figure then, `engine_before`, and its births per 1,000) | W's lead's engine fact (2026-11-07): the engine's figure moved by half to twice what the births predict (`ratio`, `moved` over `predicted`, 0.5 to 2). A pop's newborns join it at the ratio it is set to and its dead leave at its own, so its share moves b × (set − share) a year, b its births per head (the Paradox forum's "Workforce ratio drift: how fast?", 2024-08-30, which fits the saves' 4-6% of a gap a year in 1836); W's lead sizes itself on it to close half the gap to the aim each census year | slow (`ratio` under 0.5): the pull isn't the births, and the lead closes under a quarter of a gap a year. Fast (over 2): the pull outruns the births, and the lead's half becomes the whole gap and more, so the figure overshoots the aim and swings back | slow: none needed at once (the lead still speeds a pull that scales with the gap); bring the line and `workforce_follows_target`'s to the owner, and if the gap didn't close faster than before, set `WF_LEAD_CAP = 0` (`demographics_params.py`, then `gen_demographics.py`), today's behavior before the lead. Fast: halve `WF_LEAD_HALF` per doubling of `ratio` past 1 (at `ratio` 4, 0.125), or the cap to 0. **Read 2026-11-16**, two unattended games. On build `dab9335f1`, BROKEN slow: `engine=0.249 engine_before=0.252 moved=-0.0025 predicted=0.0108 ratio=-0.23` (March 5, 1838) in Pará, the capital of Grão-Pará, which vanilla's history puts at war with Brazil from 1 January 1836 (the Cabanagem War). A false alarm: a war likely moves a state's workforce figure by means the births leave out (its dead and its conscripts are workers, devastation moves people), and a figure that moved against its gap can't be the births' at all. On `main` at `81b947368`, OK: `ratio=1.28` (Hadiya, April 10, 1838), the engine fact's first clean read. Since then the mark and the read want a capital whose country is at peace, a war in the year clears the mark (the country's monthly pulse), and a read with `ratio` under 0 logs `TE_PROBE workforce_pull_births against` and reads the next year's mark instead, twice at most; the third read gives its verdict whatever its sign, so a pull too slow to see still reads slow |
| `TE_SELF_CHECK … conscription_term_read` | Full, while conscription's effect is on (`CONSCRIPTION_EFFECTS`: on since the migrant booking, 2026-10-12; step 4 shipped it held back, with no line): once a game, a week after the first state takes a fresh conscription pair (its term at least 0.01 either way) | the census's conscription pair reaches the state's conscription multiplier (`added` = `expected`, the term) | `added` 0: the pair doesn't reach the state's read. Another figure: a technology or law moved the field inside the week, which says nothing either way: read the state's conscription tooltip for "Census: Fighting-Age Men" | for `added` 0, put the term on `state_conscription_rate_add` as T × the state's own rate (`modifier:state_conscription_rate_add`, read in the refresh, ROOT the state). Whether the read moves the state's conscript battalions is item 2 of § Phase 2 step 4: no script reads them |
| `TE_SELF_CHECK … family_limitation_scaled` | Full: once a game, `START` when the first country's Family Limitation line goes on fresh at 0.02–0.3 (a neighbour of France gaining the practice, usually in the first few years), the verdict a week later from its capital (`te_debug_demog.90`) | the capital's `state_fertility_means_add` rose by the line (`added` ≈ `expected`): the engine scales a script-only state type on a country modifier by its multiplier, and the states read it. The type-on-a-country half is already seen in saves: France's states read history's 0.6 in their means | `added` about 0.6: the multiplier is ignored, so every country's line reads 0.6 once it has any; about 0: the type doesn't reach the states, so no country's practice counts. `NO_VERDICT` (the capital changed hands, or the line came off within the week) re-arms | put the line on a state modifier in each of the country's states, applied by `te_demog_fl_apply` beside the country one (the measures' fallback pattern); or, for an ignored multiplier only, a ladder of static modifiers at tenths of the line |
| `TE_SELF_CHECK … fl_neighbours_read` | Full: once a game, at the first Family Limitation step (the country's first yearly census) of a country the state-scope test says has a foreign neighbour | `every_neighbouring_state` from country scope returns the states across its borders (`foreign` above 0). `own` above 0 says it returns the country's own states too, which the step leaves out either way | `foreign=0`: the practice never spreads | walk the country's own states and each one's `every_neighbouring_state` in `te_demog_fl_step` (a border state then counts once per own state it touches) |
| `TE_SELF_CHECK … neighbouring_state_reads` | Full or Display only: once a game, at the first yearly country census | `every_neighbouring_state` from a state returns a land neighbour (Ulster sees Leinster): Late Marriage and Birth Spacing spread. `strait=1` says it crosses the Ulster–Lowlands strait too, so islands spread with their neighbours across the water; `strait=0`, only through their own conditions (the late-marriage spec 4.4 allows either) | `land=0`: the practices never spread | set `PRACTICE_SPREAD` to 0 in `demographics_params.py` and regenerate (`gen_demographics.py`), so the code says what the game does; with `strait=1`, run the harness's replays with `--straits` |
| `TE_SELF_CHECK … wave_timed_country_type` | Full: once a game, `START` when the first of the event wave's four census-line options is chosen (Missing Girls' ban or payments, `code=1`; The Last Generation?'s licences or payments, `code=2`), the verdict a week later from the capital (`te_debug_demog.81`) | the capital's sum of the type (`state_sex_ratio_at_birth_add` or `state_desired_fertility_mult`) rose by the option's line plus any change in the Family Policy measures' lines of that type (`added` ≈ `expected`): a script-only state type on a timed country modifier reaches the state | `added` 0: the census never sees those four options' lines, so they change no birth, nor the women's-work lines the Baby Boom's and the Greying's options carry on the same kind of modifier; `NO_VERDICT` (a measure offset the line within the week) re-arms the check | add each of the four modifiers (and the three women's-work ones) without `days` and store its end date on the country (`te_dg_wv_<modifier>_until`); `te_demog_wave_yearly` removes it when the date passes and puts it back for a revolution's winner that holds the date (the measures' pattern, `te_demog_ms_keep_all`) |
| `TE_SELF_CHECK … cause_deaths_estimate` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, January 4, 1837: `state=French Oran fit=0.965 deaths=1403 childbirth=12 war=0 killed=0 slices=1403`) | Display only or Full: once a game, at the first census step of a state with at least 1,000 deaths from natural causes and no late game (issue #1029) | the estimate the pie's shares come from, the four causes' rates over the bands last counted, matches the sweep's own deaths (`fit` 0.9–1.1; the model's states read 0.97–1.00), and the slices add up to the deaths, the war dead and the killed (`slices` = `deaths` + `war` + `killed`) | `fit` outside 0.9–1.1: the bands at the step's start aren't the people the sweep killed, so every pie leans; slices that don't add up: a slice read a stale figure | count deaths by cause in the sweep itself (issue #1029's method b): each age group's deaths split by its own causes' rates in `te_demog_sweep` (generated), summed into the eight slices, and drop the estimate and its fit (the late sweep already counts its own this way: `te_demog_lx_cause_deaths`) |
| `TE_SELF_CHECK … cause_tags_read` | Full: once a game, at the census's deaths term (`te_demog_rates_refresh`) of the first state whose engine lines on top of the census come to a tenth or more either way (a polluted, devastated or famine-struck state) (owner, 2026-10-22) | the five Causes of Death tags add up to those lines (`tags` ≈ `on_top`, within 0.03 and a twentieth): the engine scales each tag with the mortality line beside it, in pollution's and devastation's code static modifiers, under a multiplier and as an event modifier decays | `tags` well off `on_top`: a tag isn't scaled with its line (in a code static modifier the engine scales itself, most likely), or a line has no tag (another mod's, or one of the four `DEATH_CAUSE_UNTAGGED` vanilla lines). Either way the deaths that line adds spread over the census's own causes, not their own | a tag the engine doesn't scale: read that source in script instead (devastation is `devastation` × 1.0, pollution its `state_region.pollution_amount` through `P.POLLUTION_HEALTH_MORTALITY`) in `te_demog_on_top_start_part` and `te_demog_on_top_cause`, and drop its tag; a line with no tag: tag it in `DEATH_CAUSE_TAGS`. **Read 2026-11-16**, two unattended games. On build `dab9335f1`, BROKEN: `state=Umbria on_top=0.121 tags=0.000 devastation=0.000` (January 6, 1837). The line with no tag was an earthquake, then one of the untagged lines: Umbria lies in the Alpide belt, where vanilla's earthquake rolls 2 to 4 points of intensity, and its modifier's `state_mortality_mult = 0.05` is per point (0.05 × 2.42 = 0.121; no other untagged line exists in 1837, and the second game's first state read the subtractions true). So the design's "lines of at most 5%" was wrong for both harvest conditions: an earthquake adds 5% to 30% for half a year to a year (24 to 48 weeks). The fallback is built: `earthquake` and `tsunami` are tagged under accidents and violence (`DEATH_CAUSE_TAG_DATABASES` takes harvest conditions; `common/harvest_condition_types/te_demog_cause_tags_generated.txt`), read by `harvest_tags_read` below. On `main` at `81b947368`, OK: `state=Rio Grande do Sul on_top=0.270 tags=0.270 devastation=0.270` (February 23, 1837, the Ragamuffin War): devastation's tag scales with its line. Pollution's is still unread |
| `TE_SELF_CHECK … harvest_tags_read` | Full: once a game, beside `cause_tags_read`, at the deaths term of the first state whose region has an earthquake or a tsunami and whose lines on top or accidents and violence's tag (`accidents`) come to a tenth or more, two points of intensity (2026-11-16) | the tags add up to the lines on top as in `cause_tags_read`: the mod's first INJECT into a harvest condition's `modifier` block adds to vanilla's block, and its tag scales with the intensity as the line beside it does | short: the tags fall short of the lines, so the INJECT is ignored or its tag doesn't scale with the intensity; the earthquake's deaths spread over the census's causes, as before. Over: the tags exceed the lines, so the line has gone: the INJECT replaced vanilla's block, and earthquakes and tsunamis lost their own lines (mortality, infrastructure, throughput) | over, at once: put `earthquake` and `tsunami` back in `DEATH_CAUSE_UNTAGGED`, take `harvest_condition_types` out of `DEATH_CAUSE_TAG_DATABASES`, run `gen_demographics.py` and delete the generated file it no longer writes; or `REPLACE:` both conditions with vanilla's blocks restated, the owner's call (compatibility). Short: the same revert (nothing is lost but the label). No line means no earthquake or tsunami struck a census state at two points or more; an earthquake in the Alpide belt or on the Ring of Fire always does. **Read OK on 2026-11-16** in an observer game on this build: `state=Miranda on_top=0.100 tags=0.100 accidents=0.100 devastation=0.000 date=March 18, 1839`, so the INJECT adds to vanilla's block and its tag scales with the intensity; in the same game `cause_tags_read` read OK (Santa Catarina, February 1837) and `workforce_pull_births` read OK (ratio 1.36, April 1838) |
| `TE_SELF_CHECK … resettle_moves_booked` | Display only or Full: once a game, at the first census step of a state whose Internal Resettlement arrivals since its last step were 5% of its people or more and at least 1,000 (2026-10-19; `te_demog_rs_selfcheck`) | the residual left after the counted arrivals (`rest`) is not below minus a quarter of them: the walk's `move_partial_pop` moved the people it counts, and they are in the state's population change. A positive `rest` is the engine's own migration, or, on a save continued across this build, the year's months before the counters began (`residual` is the whole, arrivals included) | `rest` below −0.25 × `arrived`: about minus `arrived` means the counted moves aren't in the population change, about minus half that they are counted twice, so every destination books arrivals the engine didn't make | take the known moves back out of the residual's sum in `te_demog_flows` (the `te_dg_rk_on` block's two lines) and leave their booking off (`te_demog_rs_take` keeps `te_dg_rk_on` at 0), so the moves go back to the residual's booking, with only the transit dead kept as known kills |
| `TE_SELF_CHECK … metro_world_market_hub` | any rule's census (Display only or Full), development builds only: once a game, at the first state's metropolitan-share count (its first yearly pulse; spec §5.2) | `is_world_market_hub` reads the market area's hub, which the base game creates where a market area has a Port and places in its best-scoring state, often a market capital with no Port (`WORLD_MARKET_HUB_SCORE_*`): some states read yes (`hubs=`), some Port states are not hubs (`ports_not_hub=` above 0) and there are no more hubs than countries; `hubs_without_port=` is printed, not judged (since 2026-10-25), with `port_states=` and `countries=` | `hubs=0`: the trigger reads no in state scope, so no state takes the gateway term and New York and Buenos Aires read lower than intended; `ports_not_hub=0`: it reads "has a Port", so every port state takes +30; more hubs than countries: it reads some other state property | in `te_demog_mt_t_gateway` (`te_demog_metro_values.txt`) read the gateway from a large port instead, `b:building_port ?= { level >= 5 }`, and say so in the Trade and Finance bar's hover (`te_demog_mt_bar_gateway_tt`) |
| `TE_SELF_CHECK … um_nexus_scaling` | Full: once a game, `START` when a Mind Upload Nexus's monthly refresh finds its country's hosting at 0.9 full or less with the advanced materials input figure at +100% or more (about a quarter full), the verdict a week later (`te_debug_demog.130`). No line means no country's hosting reached a quarter under Full (an observer run past 2100, or the harness's transition) | the building reads its digital assets output and advanced materials input axes at what the refresh expected (each good's other bonuses plus its own multiplier, (1 + those) × (utilisation × factor − 1)), within 0.05: the engine applies a building's runtime goods `_mult` axes from a state's pulse at the state's multiplier, the newly registered mod-good input axis too. It compares the building's read with itself, so it says nothing about the state's and country's lines (`um_nexus_cascade`) | a good reading only its other bonuses: digital assets so (an axis registered long ago, which companies use) means the modifier or its multiplier failed, so under Full every Nexus produces as outside Full; advanced materials alone so means the new registration failed; another figure: a source changed within the week (read the goods tooltip). A state that lost its Nexus within the week re-arms the check | digital assets: apply the modifiers from a building iterator in the state pulse (`every_scope_building = { limit = { is_building_type = building_mind_upload_nexus } … }`) instead of `b:`, and if that fails too, put each good's modifier on a ladder of static modifiers at tenths of its multiplier, as `family_limitation_scaled`'s fallback does; advanced materials: check `goods_input_advanced_materials_mult` and its two siblings in `mod_entity_modifier_types.txt` |
| `TE_SELF_CHECK … um_nexus_cascade` | Full: once a game, `START` at a Nexus's monthly refresh in a state whose own tourism output read is +30% or more (airports, `tourism_output`), the verdict a week later (`te_debug_demog.131`). No line means no Nexus stood in such a state under Full | the building's other tourism (its read of the axis less the Nexus's own modifier) is the state's read, up to 0.25 more (a company's +0.2 is the only building-level tourism line) and at most 0.05 less: a building's goods read carries its state's lines (and through them the country's), which the refresh's offset rests on, so an empty Nexus makes nothing there | below the state's (at least 0.1 below, since the state reads 0.3 or more and a company at most 0.2): the building's read leaves the state's lines out, so an empty Nexus makes their share of its tourism and services (the airports' tourism, the financial cycle's services). `NO_VERDICT` (more than 0.25 above: a building-level line the check doesn't know) re-arms | read the state's and the country's axis too (`modifier:goods_<axis>_<good>_mult` on the state; the country's on `owner`) and add them to the other bonuses in `te_demog_um_nexus_good` |
| `TE_SELF_CHECK … rate_below_measured` | Full, normal speed: once a game, at the census step after a state's deaths fell in one step from the probes' measured range (the window just measured at −0.9 or above at both ends, the walk's average total) to −0.95 or below (the new window's start), with no war dead, kills or Internal Resettlement's moves and that window's residual within a quarter of the new window's deaths (at least 100 a year). It arms only where a stop at −0.9 would show: the deficit such a stop leaves must clear the OK band's low side (half the deaths and a month at the old rate) by that quarter of the deaths, so a drop from an old window above about 0.3 of the bare curve doesn't arm (its month's lag would swallow the deficit: the review of #1082). The verdict needs the window's end at −0.95 or below too (2026-10-20; `te_demog_rbm_selfcheck_flows`). Such a quiet state is rare (late states' deaths are about 1 per 1,000 a year, their migration often tens): the likeliest place is a save from before this build, whose late states drop from the old −0.8 (a fifth of the bare curve) to their own rate at their first step, or a late medical leap from a low old rate. The console's replay (option a) runs no walk and doesn't touch the check. A game may show no line at all | a year below −0.95 ran as the walk's linear line expects: the residual (the walk applies the census's wealth line per pop, as the engine does) is within half of the expected deaths (the low side widened by a month's `lag`, Q7's "within a month"). The engine's per-pop rate holds its line from −0.9 to −1, and the census's floor at −1 stands | `residual` below that band: near minus `if_stopped_at_0_9` (the deaths a stop at −0.9 would add), the engine stops at −0.9; a figure far from it (the size of the `baseline`) is emigration the baseline missed, so read the state's population over the year before taking the fallback. A residual above the band is migration (a stop at −0.9 only adds deaths): no line, and a later state can arm | the floor back at −0.9: `RATE_TOTAL_FLOOR` in `scripts/analysis/demographics_params.py` to −0.9, then `scripts/generators/gen_demographics.py` |
| `TE_SELF_CHECK … delayed_state_event` | every game, in the first month: the first country's monthly pulse sends its capital a state event with `days = 7` (`te_debug_demog.199`, the path the self-checks above used to take) and itself the verdict with `days = 14` (`.198`), beside `workforce_lines_net` (2026-11-06) | a state event triggered with a delay runs; the `TE_PROBE delayed_state_event` line a week before holds its scopes (check its root is the capital) | it never runs, as the 1.14.5 and 1.15 saves showed for every self-check's verdict | the mod's three gameplay calls of this kind ran nothing either. **Read BROKEN** in the 2026-11-08 new game (January 16, 1836, no `TE_PROBE` line), so they now wait on country events as the self-checks' `.2nn` relays do: `te_demog_events.5` runs `.4`'s day-later refresh in each of the country's states, `monument_events.34` and `.35` run `.30`'s next order and `.31`'s orphan pass in each state `gm_state_tomorrow` marked. The check stays: OK in a later patch means the engine fixed the path, and the relays could go back to plain delayed calls. **BROKEN again on 2026-11-16** in both unattended games (build `dab9335f1` and `main` at `81b947368`, January 16, 1836, no `TE_PROBE` line), as in every game read since 2026-11-08 (`docs/testing/game-qa-results-2026-11-11.md` to `-13.md`). It is the expected verdict and asks nothing; its line now says so instead of asking for the move that was already made |
| `TE_SELF_CHECK … demog_runaway` | Full: at a state's census, once a state (`te_dg_chk_runaway` keeps the code and `_year` the census year, so a later save shows a trip whose line has rolled away), the first year a state of 10,000 people or more shows a sign of a runaway (2026-11-06) | no line: no state ran away. No sign held in any sane state of a 2020, a 1940 and the 1926 save | `why=` names the first sign: 1 the walk's people read below 0 (its sum wrapped at the script's ±9.2e13), 2 over 500 million people, 3 ten times last year's with no province change, skipped where the rise is three quarters or more net migration (#1933, as 5), 4 life expectancy under 5, 5 the window a step measured ran with the deaths term at its floor (`te_dg_ed_clamp_d`) and killed under 5 per 1,000, uploaded minds counted (`te_demog_cdr_all`), at a life expectancy under 60: the engine killed almost nobody where the model's life table says people die (#1500, 2026-12-13: the floor alone is no sign), skipped in a census whose rise in people is three quarters or more net migration (#1500: arrivals swamp the base the year's deaths were counted against), 6 crowding's input over 5, 7 the births term at its ceiling of 10, 8 only the census's guards 1 to 3 (a model rate below 0, or a short life table in a state under 10,000). A state the guards cleared prints `guard=` (1 people, 2 life expectancy, 3 a model rate, 4 known kills of a third or more of its people in the step's window) in place of the terms it no longer has; the fourth guard alone logs nothing (§ The runaway tripwire, item 7). The line's year and figures date the onset that the 1.15 observer game's East Bengal couldn't (§ The runaway tripwire, below) | the guards (#1476) are built: a guarded state runs on the engine's own rates. Bring the line to the owner, with the state's figures in the next saves (§ below) |

No `primogeniture_scaled` line at all after a game's first year means no state took the line fresh: no country had Primogeniture, or the game was continued from a save where every Primogeniture state already held it. Start a new game, or enact the law. A `START` with no verdict means the state changed hands within the week; the check doesn't run again in that game. Before 2026-11-06 a `START` never had a verdict, here or in any check whose verdict is a state event (`primogeniture_scaled`, the three workforce checks, `measure_country_types`, `conscription_term_read`, `wave_timed_country_type`, `family_limitation_scaled`, the two `um_nexus` checks): each waited its week as a state event triggered with a delay, which never ran, so none of these facts has been read in a game yet. Each now waits on the owner's country event (`delayed_state_event` below). No `primate_state_flag` line means no country of three states or more ran a census under Full. No `planned_capital_moved` line means nobody founded a planned capital (take the decision, or watch an observer run past Steel-Frame Buildings); with `penalty=1`, the base game's own move penalty stacks on the decision's costs, so consider lowering the authority cost. No `measure_country_types` line means no measure that moves family size went on (start Child Allowance under Pro-Natalist Policy); a `START` with no verdict, that the capital changed hands within the week.

`unemployment_rate_read` read OK in the 2026-11-11 harness run (`read=0.048 walk=0.192`, Mecklenburg-Strelitz) beside `unemployment_share_read`, so it is retired, with the walk's own count behind it (`te_dg_unemp_walk`, option t's `unemp_walk=`; #1046, the owner's 2026-10-17 condition). `unemployment_share_read` (`docs/testing/ai-economy-playtest.md`) is the one check of the conversion. Option t's `unemp=` is the capital's stored conversion: compare it with the state panel's unemployed in a state with visibly idle workers.
The two workforce carrier checks may not fire in a short game: console option p (phase 2 step 1, below) sets up both
carriers in the player's country. **Woman Soldiers and Pollution Impact** carry their moved working-adult lines as a
script-only type on a modifier at a multiplier (×0.5, × the region's impact), the fact `primogeniture_scaled` tests:
if that line reads BROKEN, revert Woman Soldiers' block (`common/static_modifiers/te_demog_workforce_injections.txt`)
and Pollution Impact's line in `common/static_modifiers/extra_modifiers.txt` to the engine field too, and the Trade
Unions' two traits, which the engine scales ×0.5 while the group is marginal and ×2 while it is powerful.

## Late Marriage and Birth Spacing (#906)

1. **Full, a new 1836 game as Britain.**
   - The Population panel's children-per-woman tooltip shows "Late marriage ×0.90" and "women marry at about 26",
     with "Birth spacing ×1.00". The country line reads about 26 and 0%.
   - A Japanese state's Demographics subtab: Birth spacing ×0.80, Late marriage ×1.00, women marry at about 19.
   - A Chinese state: Birth spacing ×0.99.
   - A state in Posen: Late marriage ×0.92 (a share of 0.8), women marry at about 25.
2. **Option l** on the capital after its first census step: `lm=1.000`, `bs=0.000`, `lm_target` near 1 (an
   unincorporated state reads `lm_target=-1.000`), and
   `absorbed_b` holding 0.1 × the capital's agrarian share on top of the laws' own absorbed birth lines.
3. **Disabled, a new game, a farming state in Britain** (Primogeniture). After its first yearly pulse, its birth-rate
   breakdown shows Primogeniture's farm births at +10% × its Peasants' and Farmers' share, as a Laws and Institutions
   line, and no "Cadet Sons Leave the Land" birth line. The modifier still shows its migration line. (The self-check
   above tests the same thing from the log.)
4. **Full, the same state after its first census step:** no Laws and Institutions birth line, Census: Births present,
   and option n's `q_b` at 0.
5. **A split state.** Release or annex part of a state region (debug). At its next census the new state's option l
   shows its sibling's `lm` and `bs`, not the start table's.
6. **A whole state region changing hands** (a debug transfer, or a revolution that wins). At the new state's first
   census, option l shows the old state's last `lm` and `bs` (the region's copy). Option q answers whether
   `on_state_owner_change` still sees the old state's variables: if it does, a follow-up can carry the census's ring
   and medicine through conquests too.
7. **An old save** made under Full before this build: each state's tooltip shows ×1.00 for both practices until its
   next yearly pulse, then its seed.
8. **Fast mode** (option h) for a few clock years: the capital's `lm` moves once a clock year, toward `lm_target`.
9. **`debug.log`:** no error from `te_demog_practice_effects.txt`, the generated `te_demog_pr_*` values, `region =
   sr:` or `state_region = s:` lookups ("Invalid strategic region"), or `te_demog_events.4` fired from the rural
   refresh.
10. **Two yearly plain-text saves of the Full game:** keep them. The harness's `practices-check` (not built yet; the
    late-marriage plan, Task 12 Step 2) compares each state's stepped shares with the model's.
11. Optional, for phase 3: does `every_neighbouring_state` from a British state include a French one?

## Medical Outreach (#929)

1. **Full.** Issue Medical Outreach in a state behind its medicine targets. Once the state has caught up, the decree
   ends on its own; the decree panel names the reason as "This state's medicine is still behind what our technology
   and laws allow, and the next yearly count won't close the gap on its own", not a raw comparison. A state whose
   Causes of Death section shows no arrow (medicine at its targets) can't be picked, and an issued decree is still in
   place a week later (2026-10-23: a held decree is judged without its own line; if it ends at once,
   `te_demog_medicine_behind_without_outreach` misreads the state's spread).
2. **Full, an observer run of a few decades:** AI countries issue it in states behind and let it lapse; few states
   hold it once caught up.

## The WHO's spread of medicine

The line moved from Intergovernmental Organizations to the Global Pandemic Response's convention modifier
(`un_pandemic_cooperation_modifier`, held on the United Nations journal entry and scaled by the UN's enforcement).

1. **Full.** In a country that has researched Intergovernmental Organizations but is not a party, a state's
   `TE_DEMOG_MODS` line reads `diff=` 0.10 plus the communication techs' lines, with none from the technology. Once the
   country is a party (the Global Pandemic Response carried, the modifier on its entry), `diff=` is higher by 0.05 times
   the UN's enforcement. If it doesn't rise, a state's read doesn't see a state-type line on a journal-entry modifier:
   hold the modifier on the country instead, as the Law of the Sea's is (the list at the head of
   `common/scripted_effects/un_state_effects.txt`).

## Phase 2 step 1: the interfaces

The census computes who works, the pensioners, health need and the old-age threshold, and every working-adult line
moves to two script-only families re-applied by one "Laws and Institutions" pair. No birth, death or workforce number
should move in any game. Spec: `docs/superpowers/archive/specs/2026-10-12-demographics-phase2-consequences-design.md` §1.10;
plan: `docs/superpowers/archive/plans/2026-10-12-demographics-phase2-interfaces.md`, Task 8. The three workforce self-checks
are in the table above.

1. **Nothing moves (Disabled).** A Women's Suffrage country's state shows the same working-adult ratio as a game on
   `main` (option l's `wa_mod=`). Its workforce tooltip shows one "Laws and Institutions" line; the law's own tooltip
   still reads "Workforce Ratio +15%".
2. **Laws refresh that day (Disabled).** Enact Women's Suffrage by the console: the pair (`ww_mod=` and `pair=`)
   follows the same day. Raise Old Age Pension's institution level: the line follows within a month.
3. **Under Full the pair stays.** After a state's first census step (its births and deaths term in force), `ww_mod=`
   and `pair=` still hold the families' sum and the workforce tooltip still shows the line.
4. **The figures in 1836 (Display only or Full).** Option l in Britain's capital after its first count: `wa_share`
   about 0.7, `at_work` about 0.45-0.5, `wf_target` about 0.25, `wbase` about 0.25, `old_age` about 58-62, `need` about
   1.0, `pensioners` 0, `pension_kind` 0, `child_work` 0.3 (Child Labor Allowed).
   - **`wf_engine`, step 2's stop rule** (the engine's workforce over people). About 0.25 confirms the census's reading;
     about 0.20 means the engine's ratio is workforce over dependents (as the define's and the modifier's descriptions
     read), and step 2 re-derives the scale and its term on that scale before any fit (spec §1.8). Read it in a few
     states, and in one with many aristocrats or slaves (`wbase` away from 0.25). The `pop_workforce_read` self-check
     says whether the read works at all.
5. **A pension country.** A country with Old Age Pension: `pension_var=65` (the owner's variable, read through the
   `owner.var:` chain) and `pensioners` above 0; a country without one: `pension_var=-1`. Switching the welfare law to
   UBI makes `pension_var=-1` that day and `pensioners` read 0 at the state's next count.
6. **The skew probe** (options f and g, unrun since #828): how fast a working-adult modifier moves a pop's workforce
   share. Step 2's plan is written after this result (spec §2.1): an instant pull needs a ramp, a slow one a lag on the
   panel. (2026-10-20: the ramp is gone, owner's call; the engine's pull is the lag.)
7. **The benchmark** (option d): the step's cost within 25% of `main`'s.
8. **`debug.log`:** no "Failed to fetch variable" or script errors from `te_demog_work_*`, `te_demog_women_rate`,
   `te_demog_old_age_pass`, `te_demog_slot_births`, `te_demog_workforce_lines_refresh` or `te_debug_demog_wf_*`; no
   load error from the two new INJECT files (`te_demog_workforce_injections.txt` under `interest_group_traits` and
   `static_modifiers`) or from `te_debug_demog_triggers.txt`'s define reads.
9. **Call 3's carriers reach a state (option p).** In a new game under Display only (so the self-checks run too), in
   a country whose Trade Unions are neither marginalized nor powerful (a marginal group's traits apply at half size, a
   powerful group's at double), run option p once. Its log gives three pairs of `TE_DEMOG_MODS` / `TE_DEMOG_WORK` lines
   (before, a day later, a month later), and within about five weeks the `workforce_amendment_type` and
   `workforce_ig_trait_type` self-checks:
   - **a day later:** `replaced=` up 0.01 (Community Service) and, once the Trade Unions are loyal, 0.05 more (the
     trait); `part_m=` up 0.007; `part=` up 0.014 with the trait (both in the game's units since 2026-10-20);
     `womens=` up 0.025 (Woman Soldiers at ×0.5);
     `ww_mod=` (the families' sum) up by their total. `pair=` and `wa_mod=` (the engine's own field) haven't moved yet,
     unless option p enacted the law, which refreshes the pair that day: the month's lag of spec §1.9;
   - **a month later:** `pair=` equal to `ww_mod=`, and `wa_mod=` up by the old flat lines, as on `main`: +0.01,
     +0.05 and +0.025;
   - **the tooltips:** the Trade Unions' trait shows one "Workforce Ratio +5%" line and one "Census: People at Work
     +1.4%" line, not a +5% and a −5%; Woman Soldiers in the country's modifiers shows one "Workforce Ratio" line;
     Community Service shows "Workforce Ratio +1%" and "Census: Men at Work +0.7%";
   - **a kind that fails** (its type stays at 0 a month later, or its tooltip shows the cancel): take that row's
     fallback in the Self-checks table. A failed kind loses its line in every game, so fix it before the release.
10. **Pollution Impact, in passing:** in a polluted state of the same game, option l's `cap=` reads −0.1 × the impact
    and `replaced=` −0.05 × the same.

## Calibration step 3: the regional mortality gap

Spec: `docs/superpowers/archive/specs/2026-10-12-demographics-calibration-step3-design.md` (owner calls 1–3, 2026-10-12). Under
Full the census absorbs the Landowners' Famine Reserves per farm pop, and infection gains a malaria factor. The three
self-checks are in the table above (`famine_reserves_absorbed`, `working_conditions_read`, `malaria_trait_read`).

1. **Nothing moves outside Full.** Disabled, a new game as the East India Company: a subsistence-farm pop's mortality
   breakdown shows Famine Reserves (−20% while the Landowners are powerful), and a state's births and deaths are as on
   `main`. Display only: the same, and the Demographics subtab's figures show the malaria factor (below).
2. **Full, the East India Company's states.** After a state's first census step, option n's `rep_d` reads about the
   trait's share of the state's deaths (East Bengal: about −0.2 × its farm workers' share of the bare curve, about −0.19
   in 1841) and `md` rises by as much. The Causes of Death section's "other effects on some of its people" falls from
   about ×0.7 to about ×1.0 (the trait now moves deaths between farm workers and the rest, not out of the state).
3. **Full, a West African state with malaria** (the Gold Coast, which the map files give the trait): the Causes of
   Death section's Infection and Hunger hover lists "Malaria: ×1.08 (until Malaria Prevention)", and the row's
   multiplier is the product of the factors shown. A state without malaria shows no Malaria line. A Pacific state
   with severe malaria (New Guinea) shows ×1.13.
4. **Malaria Prevention** (by the console, or late in a game): the tech's tooltip shows
   "Malaria Control +100%". At the state's next census step the Malaria line goes (×1.00 reads as no line). Quinine
   changes nothing.
5. **An old save** made under Full before this build: each state's Infection and Hunger hover shows no Malaria line
   until its next yearly pulse.
6. **`debug.log`:** no "Failed to fetch variable" or script errors from `te_demog_malaria_level`,
   `te_demog_pop_country_absorbed_deaths`, `te_demog_f_infection_malaria` or `te_debug_demog.40`/`.41`; no unknown
   `has_state_trait` or `state_region = s:` lookups.
7. **The observer run** (Full, 1836–1901, normal speed): India's peacetime births less deaths near +8 to +9 per 1,000
   (the spec's §3 projects it), Africa's inside +3 to +8, and every other region where the spec's table puts it.

## Family Policy measures (step 3a)

The measures and their panel (`docs/superpowers/archive/specs/2026-10-12-demographics-phase2-consequences-design.md` §3.3-§3.7).
Until step 3b the census reads only Free and Restricted Contraception's means lines, so births don't move for the
others; check the switching, the costs and the politics.

1. **Full, a new game; console the Family & Reproductive Policy law** (or enact it). The Demographics tab's Family
   Policy section, open after the pyramid: "Law in Force" names the law and shows the law's tooltip; each measure the
   law allows is a row with its running cost, "Off" and a Start button; the rest sit dimmed under "Under Other Laws",
   their hover naming the laws that allow them. No label, cost or term cut short ("Honours for Large Families",
   "Restricted Contraception", "Barred to 1915").
2. **Start Child Allowance** (Pro-Natalist Policy): the budget shows a new expense line of about 0.5% of GDP a year ×
   (the 0-14 share ÷ 0.3), weekly; the Devout and Trade Unions gain +1 approval; the term reads "On to <year + 5>";
   the button reads End, greyed, its tooltip "Its five-year term runs to <year>". At each yearly census the expense
   follows GDP.
3. **Honours, Later Longer Fewer, Birth Limit, the Crash Campaign**: authority falls by 50, 150, 300, 300 (the
   rebalance of 2026-10-16; Restricted Contraception 200, Birth Limit 400 once tightened to one child). Sex
   Education: the Ministry of Education's bureaucracy cost +10%. Restricted Contraception: feminist movement support
   up, and (option l) the capital's `fmeans` falls by 0.2; Free Contraception raises it by 0.1.
4. **Birth Limit's button**: Start (two children), Tighten (one child, the modifier swaps at once), then End once five
   years have run, which also ends the Rural Exemption. The Rural Exemption's Start is greyed "Needs Birth Limit in
   force" without it.
5. **The Crash Campaign**: no button ends it; five years to the month after it starts it ends with the "Crash Campaign
   Over" notice, legitimacy recovers its 10, and the row reads "Barred to <year + 10>" until then.
6. **Leaving the law**: with measures on, enact another family law (console). Every measure the new law doesn't allow
   ends at once, each with its "… Ended" notice; under a law that allows it again it starts a new term.
7. **Display only**: the section shows, one line above the rows says the measures act only under Full, and every
   button is greyed with that reason.
8. **An AI country with a measure on** (an observer run of a few decades, Full): a shrinking or ageing AI on
   Pro-Natalist Policy takes Child Allowance or Honours, at most one money measure a year; one in a famine on
   Population Control takes Free Contraception, Later Longer Fewer or Birth Limit, never more authority measures
   than its free authority covers; none ends one before five years. Read the country's `te_dg_ms_*` in a plain-text
   save.
9. **A revolution that wins** under Full, the old government holding a measure: at once, the winner has the
   measure's variable (copied from the loser), modifier and cost, or a notice if its law doesn't allow it.
10. **Every game (Disabled)**: the family laws' AI weights: an AI country in famine moves toward Population Control
    Measures; one whose population shrinks by more than 0.1% a year, toward Pro-Natalist Policy. Crowding counts only
    where half a country's people live in states at Migration Crowding's ceiling (none before about 1900).
11. **Parental Leave (Full)**: option l's women's-work family (`womens=`) rises by 0.02 in every state, and the pair
    (`pair=`) follows within a month; its expense follows the capital's women's rate. `debug.log`: no error from
    `te_demog_measure_*`, `te_demog_messages.txt`, `te_demog_ms_law_on_action` or `te_debug_demog.10` (the
    self-check's verdict event: an error there would leave a `START` with no verdict, which reads like a capital
    that changed hands).

## Phase 3: the urban pattern and Planned Capital

The national urban pattern's effects and the Plan a New Capital decision (spec §5.1; mod_systems/demographics.md § Demographics,
"The urban pattern's effects and Planned Capital"). Everything here acts under Full only.

1. **Full, a new game, a country of three states or more whose Urban Pattern row reads Primate or Dominant** (in the
   1903 observer census Argentina and Egypt read Dominant, Siam and Colombia Primate). Through 1836 each state takes
   its modifier at its yearly count: the largest city **Primate City** (Urban Center throughput and migration
   attraction up), every other
   state **Provincial Neglect** (migration attraction down, turmoil penalties up), each at the strength the Urban
   Pattern tooltip shows (none at 25% primacy, full at 60%). Hover a state's modifier: its figures are the full sizes
   times that strength. A Balanced or Dispersed country gets neither (in the 1903 observer census Britain, France and
   the United States read Balanced).
2. **The tooltip** (Overview's and Where People Live's Urban Pattern rows): the strength, the largest city by name and
   each field as it applies; "none" with the reason for a Balanced or Dispersed pattern or a country under three
   states. The Primacy row's tooltip names the largest city. No label or value cut short.
3. **Display only**, a new game: no state carries either modifier, and the tooltip's last paragraph says what Full would
   do.
4. **A country of one or two states**: no modifier, though its primacy reads near 100%; the tooltip says why.
5. **The decision** (Full; Modern Sewerage shows it, Steel-Frame Buildings opens it): the greyed reasons read right
   (pattern, peace and plays, moved recently, the 50 years with the next year, 100 authority, a site). Take it: the
   event offers up to three sites, largest first, never the capital or the largest city. Each site's tooltip gives
   Building the New Capital for 1825 days and Planned Capital for 7300 days (it said 0 days for both before the
   durations became literals, 2026-10-23). Choosing one: the capital
   moves at once; the treasury drops by about 3% of a year's GDP; Building the New Capital takes 100 authority for five
   years; the new capital shows Planned Capital for 20 years; the decision is greyed "the next from <year + 50>". Not
   Now (the default) spends nothing and the decision stays open. While the event is open the decision is greyed "Our
   planners are not already choosing a site"; let the event lapse and nothing moves. Start a war (or lose a site) with
   the event open: that site's option goes. `debug.log`: the `planned_capital_moved` lines.
6. **After the move**: does the base game let you move the capital again at once with its map interaction (the
   `penalty=` line says whether its Moved Capital Recently came with the decision)? Move it back: Planned Capital ends at
   the old site's next yearly count.
7. **An observer run to 2000, Full**: how many AI countries plan a capital, when and where (a plain-text save's
   `te_dg_pc_year`). The rule allows it only to Primate countries of eight census states or more, at 45% primacy or
   more, whose largest city Migration Crowding presses at its ceiling (multiplier 4.5, ten times the reference density;
   no state before 1902 in step 3a's saves), with the money and authority; expect a handful, none before about 1900,
   not dozens. None should move a capital twice within 50 years.
8. **A revolution that wins** within five years of a planned capital: the winner still pays the building's authority
   until the five years end, and the decision stays greyed for the rest of the 50 years.
9. `debug.log`: no error from `te_demog_place_*`, `te_demog_capital.1` or `te_debug_demog.60`, and none while the site
   event is open (the move's 675 branches sit behind a click-only marker).
## Family Policy in the census (step 3b)

The census reads the measures and the family laws (spec §3.2, §3.5; `docs/systems/mod_systems/demographics.md`, § Family Policy in
the census). Console option x writes the capital's `TE_DEMOG_FAMILY` line: the six types it reads, the policy term,
Birth Limit's part, the sex ratio's add in force and the census's stored terms. No new self-check: the one unverified
engine fact (a country modifier's script-only type reaching the state) is step 3a's `measure_country_types` row above,
and a BROKEN there means no measure moves births here either.

1. **Full, Pro-Natalist Policy, no measure**: option x reads `desired=0.050`, `measures=0.000`, `policy=1.050`. After
   the capital's next census its Children per Woman tooltip lists "Family policy: ×1.05"; the law's old +10% births
   no longer reaches the census's term (option n's `q_b` excludes it). **Disabled or Display only**, same law: the
   state panel's birth rate keeps its Laws and Institutions line with the +10%, as before; under Display only the
   tooltip shows ×1.05 and births don't move.
2. **Child Allowance on** (Full, Pro-Natalist Policy): option x `desired=0.190`, `measures=0.140` and `policy=1.190`
   at once, while `st_policy=1.050` and the tooltip keep the last census's figure; at the capital's next census
   `st_policy=1.190`, "Family policy: ×1.19", children per woman up by roughly a tenth of a child in a rich state,
   `planned` up and `unplanned` unchanged.
3. **Family Housing**: `urban_relief=0.500`, `urban_left=0.500` at once; at the next census `st_urban_left=0.500` and
   the tooltip's "Urban life" factor moves halfway to 1.
4. **Sex Education** (Population Control or Family Planning): `means_lit=0.200`; `means_live` rises where literacy is
   under 0.8 and stays where it is above.
5. **Restricted Contraception**: `maternal=0.250`; after the capital's next step its Causes of Death Childbirth row
   lists "Family policy: ×1.25" and mothers' deaths per 100,000 births rise by a quarter (`mmr=`).
6. **Birth Limit** (Population Control): `bl_part=-0.30` (−0.45 at one child), `policy` 0.70 (0.55) less the other
   measures. Before Microprocessor `srb=5.0` but `srb_add=0.0`; once it is researched `srb_add=5.0` (10 at one child),
   and over the next censuses the 0-4 band's boys outnumber its girls by about 110 to 100 (115 at one child).
7. **Rural Exemption** with Birth Limit: `bl_relief=0.500`; in a farming capital (`agr=` high) `policy` rises by
   0.5 × `agr` × Birth Limit's 0.30 or 0.45.
8. **A save from step 3a, under Full**: the state subtab's Causes of Death section says it waits for the census until
   each state's next step (the gate now needs `te_dg_in_mat`), then shows the Family policy factor.
9. **`debug.log`**: no error from `te_demog_tfr_policy`, `te_demog_ms_birth_limit_part`, `te_demog_srb_add`,
   `te_demog_newborn_split`, `te_demog_f_maternal_laws` or `te_debug_demog.1`'s option x.

## Phase 2 step 2: the workforce, pensions and health costs

Under Full the census sets each state's workforce (a term W from who is of working age and who works, landing on its
target at each census step since 2026-10-20), the country chooses a pension position, pays a pension bill and a health bill, and work deaths
split by the census's own workers. Under Display only the figures and the section show and the buttons are greyed;
outside Full nothing changes. Spec: `docs/superpowers/archive/specs/2026-10-12-demographics-phase2-consequences-design.md` §2.
The two self-checks are in the table above. None of these gates the merge.

What the offline evidence already says (2026-10-12):
- **The stop rule (spec §1.8).** In the 1 January 1836 save, 82% of the world's people sit at exactly 0.250 workforce
  over workforce plus dependents, 17% at 0.300 (a +0.05 line) and slaves near 0.5. The engine's ratio is workforce over
  people, as the census's rates in the game's units assume (the old `WORKFORCE_SCALE`); `workforce_ratio_scale`
  confirms it in game.
- **The pull is slow in the saves.** Pops start at their state's ratio whatever their type (aristocrats at 0.25, not
  0.2) and drift: the aristocrats' gap to the peasants grew 0.0026 to 0.0047 over 1836 (about 0.0002 a month), and by
  1901 is 0.033 of the 0.05 their bases differ by. Countries with Women Own Property (+0.05) sat at 0.276-0.306 against
  0.30 for decades, and countries with no line at 0.22-0.26. So the game's own figure can trail the census's set ratio
  by 0.01-0.03 in fast-growing states; the panel shows it beside the target, and `workforce_follows_target` says
  whether the engine's figure follows the ratio W sets (half of its move there within five years).

1. **Display only, a new 1836 game.** The Population panel's Demographics tab shows Work and Retirement after the
   overview (open), and the state subtab after Causes of Death. Nothing ends in "…": "84 (Linked to Average)" is the
   longest value. The overview shows Working Age (about 70% in Britain) and Old Age From (about 58-62) where the
   dependency ratio was; the Working Age hover gives the dependency ratio, which counts the people outside the working ages (2026-12-09), not those under 15 and over 64: Raised (70) or Linked to Common Longevity lowers it at the next census, and under 1836's no-pension rules it is the children alone.
2. **The buttons under Display only (a country with Old Age Pension; enact it by the console).** All five greyed, one
   line above them ("Pension settings act only under the Full Demographics rule"); each tooltip lists the failing
   condition and the effect. No Pension Bill row.
3. **Full, the same country.** Press Raised (70): the age reads 70 at once; the line above the buttons gives the year
   the term ends; the other four grey with "The setting has held for five years". At the next yearly census the Pension
   Bill row appears (option r's `bill=`, `bill_share=`) and falls against Standard's; the capital's `w=` (option r)
   rises by at most 0.01 at its next census. Option s ends the term to try the next. Trade Unions show the −2 approval
   modifier.
4. **A linked position.** From Early (60), Linked to Average sets 65 at once and then moves at most a year a year
   toward old age from − 5 (option r's `link_target=`), at the yearly census only: enacting another law that year
   doesn't move it.
5. **Leaving Old Age Pension** (enact UBI): the Pension Age, Pensioners and Bill rows and the buttons go, the IG
   modifier with them, and the budget's Old-Age Pensions expense goes the same day; a return to Old Age Pension starts
   at Standard with no term running.
6. **Full, the workforce term.** A state's workforce breakdown shows "Census: Workforce" in place of "Laws and
   Institutions" from its first census step (the pair comes off); option r's `w=` starts at the old pair (`pair=` before
   the step) and is the target (`w_target=`) from then on: a Women in the Fields state moves from near +0.30 to its
   target at that step, and the game's own figure follows over the next years (until 2026-10-20 W drifted down 0.01 a
   step). The
   state subtab's Workforce hover shows the game's figure, the set ratio and the census's target.
7. **The health bill.** Under Full, from the first census, the Health Need row's hover gives the health system's extra
   bureaucracy cost (about 0 in 1836); the country's modifiers show "Census: Health Care Needs". Its institution cost
   in the budget panel moves by that share.
8. **An AI country picks a position.** In an observer run under Full to the late game, a few AI countries with Old Age
   Pension leave Standard: option r on one (switch to it) or the census log's `TE_DEMOG_WORKC` lines (`pos=`).
9. **The observer gate (spec §2.6).** An observer run under Full to 2100 with the census log on (option b), then
   `demographics_observer_report.py LOGS --work`: the game's workforce follows the set ratio within 0.03 where a term is
   in force, no state's set ratio past 0.8 or under 0.1, and the pension bill's share of revenue across the great
   powers (15-30% expected for a rich country at Standard around 2000-2020).
10. **A late save, please.** No 2000-2020 save existed for the fit, so the rich-today bands were fitted on the harness's
    Rich-today inputs (a 2020-like structure) and B on the 1953 save's revenue over GDP (median 0.27 among the 15
    largest economies). Keep a plain-text save of a rich country around 2000-2020 (debug mode) and run
    `demographics_harness.py workforce SAVE`-style checks on it; `pensions SAVE` reads its revenue over GDP.
11. **Work deaths' split.** Under Full, option r's `fws_wk=` (the census's women among workers 15-64) splits work
    deaths at the next step: about 0.17 in a 1836 farming state (No Women's Rights' 0.1), about 0.46 under Protected
    Class (0.48). Since 2026-10-25 under Display only too, and option r logs `fws=` beside it, the same figure once the
    state has a count (§ Women's share of the workers). The Causes of Death section's work row still adds up.
12. **A revolution that wins** under Full, the old government holding Raised and a bill: at once the winner shows the
    same pension age and position, the Trade Unions' −2 modifier, the Old-Age Pensions expense and the health bill; its
    states' "Census: Workforce" continues the old values (option r's `w=` on the capital) rather than the flat lines.
    The same after a conquest of a whole state region: the new state's term lands from the region's copy at its first
    census.
13. **`debug.log`:** no "Failed to fetch variable" or script errors from `te_demog_work_effects.txt`,
    `te_demog_work_values.txt`, the pension scripted GUIs, `te_debug_demog_wf_term_checks` or the `TE_DEMOG_WORKC` line.

## Phase 2 step 4: conscription, the youth bulge and sex balance

The census counts each state's men aged 20 to 39 (its conscription term against the 1836 world's share), its young adults
(the youth bulge) and its sex balance, and takes the war dead from the men's ages, under Display only too. Step 4
shipped the three effects held back (`demographics_params`' `CONSCRIPTION_EFFECTS`, `YOUTH_BULGE_EFFECTS`,
`SEX_BALANCE_EFFECTS`); the migrant booking (2026-10-12, § The migrant booking below) turned them on, so the items
below are written for them on. Spec: `docs/superpowers/archive/specs/2026-10-12-demographics-phase2-consequences-design.md`
§4; no plan document (owner, 2026-10-12). The two self-checks are in the table above.

1. **The 1836 figures (Full, a new game).** Option t in the capital after its first count (`TE_DEMOG_CONSEQ`): `share`
   about 0.139, `term` and `mc` within ±0.05 and equal, `consc_mod` with `mc` in it where `mc` is 0.01 or more either
   way (else only laws' and technologies' lines), `youth` about 0.16, `y_now` and `yb` 0, `sex` 91–98; `sxb` -1 (no
   state starts short of men), `tfr_sex` 1 and `women_add`, `fewer`, `more` 0. The country line: `fam_share`
   about 0.139, `term` about 0, `yb_states` 0.
2. **Conscript battalions follow the term (Full).** The engine fact the self-check can't read. Find a state with a term
   of a tenth or more either way (option t's `mc` in a colony or a frontier state, or the Fighting-Age Men row's ×):
   its conscription tooltip lists "Census: Fighting-Age Men" at that size, and its conscription limit (the battalions
   it can raise; the country panel's "+N" conscript battalions summed) is about the same share above or below the same
   state in a Display only game of the same date. If the line is there and the battalions don't move, take the
   `conscription_term_read` fallback.
3. **The war dead land in the pool's ages (Full or Display only).** During a war with dead, option a's replay of a
   state with dead (`demographics_harness.py replay debug.log` prints OK) and its pyramid: the men's bars of 20–24 to
   35–39 fall, 15–19 and 40–44 don't.
4. **A youth-bulge state shows its modifier (Full).** In a later game (1880s or after), a state whose Demographics
   subtab shows a Youth row: its modifiers list "Census: Youth Bulge", radicals and turmoil effects at the strength the
   row's hover gives; option t's `unemp=` matches the state panel's unemployed as a share of its workforce (the self-check's scale). Until the
   2026-10-16 log triage the Youth row never showed: its gate read `state_unemployment_rate` from a scripted GUI, which
   gets none. The census now stores its read (`te_dg_unemp`) and the row reads that, so in a save from before, a state
   shows the row from its next census. `error.log` has no `te_demog_sguis.txt:516` line.
5. **The sex-balance modifiers (Full).** A state below 90 men per 100 women (after a war with many dead; console
   option t's `sex`) lists "Census: Fewer Men" at the strength its Sex Balance hover gives, its children per woman's
   breakdown shows "Few men to marry" below 1.00, and option t's `sxb` is its balance; a state at 110 or more lists
   "Census: More Men". In peace both should be rare (§ The migrant booking, item 2).
6. **Display only and Disabled.** No state lists any of the census's modifiers (option t: `mc` and `yb` -1); the
   Fighting-Age Men row's hover says "would set"; the Youth row still shows where a bulge would be. Switching a Full game
   to Display only isn't possible mid-game: start one of each.
7. **The panel's rows.** Fighting-Age Men reads like "28% (×1.00)" as Work and Retirement's last row on the tab and the subtab, nothing ends in "…", and
   the hover gives the share of people, the 1836 reference (13.9%) and what the census sets ("The census sets its
   conscription ×…" under Full, "would set" under Display only); an old save's census reads "After the next count" until
   the state's next count. No hover says "not applied yet".
8. **`debug.log`:** no "Failed to fetch variable" or script errors from `te_demog_consequence_*`,
   `te_demog_sex_births_store`, `te_debug_demog.30` or option t.

## Phase 3: the event wave

Ten events (the parent spec's §9) fire when the census crosses their thresholds, at most once a generation per country,
under Full only: `events/te_demog_wave_events.txt`, `docs/systems/mod_systems/demographics.md` § Phase 3: the event wave. The owner
judges their text and balance here (owner, 2026-10-12). No plan document; the self-check is in the table above.

1. **Each event from the console (Full, any date).** `event te_debug_demog.1`, option w, then each of the ten in the
   chooser: the picture fits the text (the Baby Boom's switches from a classroom to a family watching television once
   Television is researched), no raw loc keys or `[...]` left in the description, the flavor and the options read in
   the house voice, each option's tooltip lists what it does, and nothing is said that the effects don't do. The
   Lost Generation's figure reads 0% outside a war, as the console fires it with no war behind it.
2. **The options' balance.** For each event, is there a player for whom each option is the best? The two harm menus
   (the Lost Generation, the Empty Villages) give no option an upside: each spares one harm. Note any option that is
   never worth taking, or always.
3. **The Greying's two cases.** Under Old Age Pension: five options, raising the age greyed with its reason while the
   pension setting's five-year term runs (choose a position on the tab first) and, once taken, the tab shows Raised
   Pension Age with its new term; cut benefits and raise contributions show a Pension Reform income row in the Budget
   panel's Breakdown tab. Without the law: three options (the borders, almshouses, the family).
4. **Missing Girls' relax option.** Under Population Control Measures with Birth Limit at one child (Microprocessor
   researched): relaxing returns it to two children on the tab at once, its term running on; at two children with its
   term run, relaxing ends it and the Rural Exemption with it; at two children within its term, the option is greyed.
5. **The Overspill's new towns** in a country with a Settlement Authority and Modern Urban Planning: the Authority's
   settlement plan switches to Planned Towns; without either, the option still works and says nothing about them.
6. **The firing itself (Full, a long game or fast mode).** `debug.log` and the save: an event fires at the yearly census, after
   the census, at most one of the yearly eight a year, and not again within 25 years (`te_dg_wv_<event>`, a timed
   variable); none in an 1836 game before the end of 1837. The AI answers them too.
7. **The war tracker in a real war (Full).** At war, the country holds `te_dg_wv_war_from`, `_war_dead` (rising with
   the war's dead), `_war_seen` and `_war_men` (its men of fighting age when the war began); the Lost Generation fires
   the month the dead pass a twentieth of them; the variables go the first month at peace, and the Baby Boom fires then
   if the war ran two years and its dead passed a hundredth.
8. **The Last Generation?** fires the day Biological Immortality is researched under Full (a late save, or the tech
   granted by the console), and never again in that game.
9. **Bare Branches in the settler societies.** In the overnight run's 1900 and 1904 saves it was due in 9-12 countries of
   a million people or more: the USA, Canada, Argentina, Chile and Cuba, which had more men than women then, and Mexico,
   Bolivia and Colombia, which are the census's migrant booking (the reason step 4's effects are held back). Note where
   it fires in a play-test; the follow-up on the migrant booking should take the second group out.
10. **`debug.log`:** no script errors from `te_demog_wave_*` or `te_debug_demog.80`/`.81`, and no
    `Failed to fetch variable` or `Data error in loc string` lines naming them.

## Phase 3: the late game

Built 2026-10-12 from the late-game design (`docs/superpowers/archive/specs/2026-10-11-demographics-late-game-design.md`; `docs/systems/mod_systems/demographics.md` § Phase 3: the late game). No new self-check: every engine fact it reads is proven (a script-only type on a technology reaching a state, #892; a pop's `wealth` as a value, the Gini walk; the wealth pair's per-pop scaling, probe P6; a building's active method in a state value, `te_state_railway_train_code`). Console option **v** researches the ageing ladder at once, so the items below run in an evening: a Full game, any year, then `observe` or fast mode (h) for some census years. Option **u** logs the capital's late figures (`TE_DEMOG_LATE`) and the country's.

1. **The ladder starts the late game.** After v, each state's next census holds `te_dg_elig` (option u's `elig=`), rising toward its target at the medical diffusion rate; `rate=` reads 0 (immortality's r) and `pull=` 0.03; `s5=`/`d5=` show a band's treated share and deficit. A country with no ladder logs `elig=-1`.
2. **Who is reached.** Under Public Health Insurance with a large health system nearly everyone (`hs_cover=1.00`); under Private Health Insurance only the rich at first (`hs_cover=0.00`, `threshold=` falling about 2 a year from 80); under Human Purity nobody (`banned=1`, `elig=` drifting to 0 while bodies keep their age: `d5=` holds); under Mandatory Augmentation at least 0.9 (`floor=0.90`); under Unrestricted Augmentation `reach=20` and `threshold=` 20 lower.
3. **Deaths fall under Full.** The capital's deaths per 1,000 (the overview) fall over the census years after v; option n's `md=` grows negative. Under immortality the census term goes down to the engine's own floor (2026-10-20: option n's read near −0.95, `clamped=0`), so deaths run at the census's rate, about 2.1 per 1,000, not the 2.4 a fifth of the bare curve gave while the mod held the read at −0.8. `clamped=1` now means mild hunger's deaths alone passed the census's rate, or a state line took the read past −1: the ring then follows the engine's (the on-top scales).
4. **Rich pops die less (call 14).** A rich pop's mortality tooltip shows a larger "Census: Deaths by Wealth" line than a poor pop's in the same state (option u's `slope=` negative, `wealth_w=` the pair in force); the state's total deaths stay the census's.
5. **The panel.** Life Expectancy reads "100+" past 100 (since 2026-10-20 the figure itself, "over 10,000" past 10,000: § The safeguards pass); Old Age From reads "None" under immortality, its hover with the untreated's figure; Living to 100 and Biological Age rows appear from the late game; the Longevity section (Longevity Care, Longevity Gap) shows, nothing cut short; children per woman's hover shows the mean age at childbirth and, under immortality, the births to women of 50 and over. The country tab and a state subtab.
6. **The pyramid's toggle.** Shown only where biological bands exist; the biological pyramid moves the treated toward their biological ages (under immortality a tall column at 25-35); the bars stay inside the panel (the scale covers both). The toggle is a `default_button_action` button whose onclick is `GetVariableSystem.Toggle` (until now the mod toggled only section headers that way): it switches on one click and back on the next, on the tab and the subtab apart.
7. **Pensions.** Under Old Age Pension, Linked to Common Longevity heads five years below the untreated's threshold, Linked to Average below the state's (option r's `link_target=`); an AI country with a gap over 20 points picks Linked to Common. The health bill's longevity term shows in option u's `health_lx=`.
8. **Outside Full nothing changes.** Under Display only the late figures show but births and deaths follow the base game: Biological Immortality's, Mental Health Awareness's and Mind Backups' mortality lines show flat under Laws and Institutions as before.
9. **Ectogenesis.** A State Youth Center on Ectogenesis raises `ecto_levels=`; the mean age at childbirth and maternal deaths move as the share grows.
10. **Cost.** Option d (benchmark) in a late save with the ladder: a treated state's step against an untreated one's (the interpreter counts about 2.9× the statements); a late plain-text save with the census against one without (about 100 more variables a treated state, about 6 MB with every state treated).
11. ~~**The gap's politics stay off.**~~ On since 2026-10-16 (owner): § Modern safety and the gap's politics, items 4 and 5, check them on instead.
12. **The panel's unproven GUI.** With the tab and the subtab open in a game with no late game, `debug.log` and `error.log` hold no "Failed to fetch variable" for `te_dg_lx_*`, `te_dg_bb*`, `te_dg_cbb*` or `te_dg_old_age_c` (every read sits under a gate in `te_demog_lx_sguis.txt`). Old Age From's value, a SelectLocalization inside a loc value the GUI picks with its own SelectLocalization, reads "None" or the years, never the raw key. Nothing elides: "38 (calendar 61)", "Show Biological Ages", "Longevity Care". The country tab's Biological Age and Longevity Care hovers read the capital's rate and market threshold.
13. **B's late reading (call 16).** The fit read the one plain-text late save there was, 2062's `Baseline.v3`: 7 of its 15 largest economies raise under 10% of GDP while spending 5-34 times that (the AI's chronic insolvency), and one economy is 40 times the next. Its other eight agree with 0.06 (median 0.26, B 0.059), as do 1949, 1953 and 1959. Keep a plain-text save from a healthy game after 2000 and run `demographics_harness.py pensions SAVE`: the bill should sit at 15-30% of revenue at 18-22% pensioners.
14. **Late births (fixed 2026-10-16).** In a late save (the France → European Union game, `european union_2033_12_21.v3`) every late state's next census holds births above 0 (option u's capital, the overview's births per 1,000 off 0.00) at about the plain sweep's rate for its TFR, and its trend arrows come back (`te_dg_stepped` 1). That first refresh measures a window the frozen terms ran under, so `clamped=1` on it alone is not BROKEN. Before the fix every late state under a TFR of 2 recorded no births and froze its births and deaths terms. The census's under-fives stay few for years after: the fix makes no children for the years already stepped, and the engine's children of those years sit in the ring as migrants at other ages. Console option c_world (`event te_debug_demog.1`) re-seeds every late state in the world: afterwards `TE_DEMOG_RESEED_LATE states=` names how many, every late state's pyramid has a broad base again (the EU's under-fives about 1–2% of its people at a TFR near 1.1, not the 0.06% of the 2033 save), our country's figures follow at once and other countries' at their own yearly census. Each state seeds again at its next pulse (an off-pulse seed is marked) and first steps a year after that. A seed leaves the births and deaths terms as they were, so the frozen terms stand until that first step, up to about two years: not BROKEN.
15. **The laws' longevity care lines (2026-10-17).** The law tooltips show the census's lines: Public Health Insurance "Longevity Care Through the Health System +100%", Charity Hospitals +25%, Private Health Insurance "Longevity Care Price Fall +100%", Human Purity "Longevity Care Banned" in red, Unrestricted Augmentation "Longevity Care Market Reach +20", the Regulated Augmentation Market's price fall +50%, and Mandatory Augmentation +100% and "Minimum Longevity Care Reach +90%", none showing a raw key, each hover giving its description. `debug.log` holds no `Unknown modifier type` for them. Option u reads them back (item 2). Every engine fact is proven: a script-only state type on a law reaching the states (the augmentation laws' chronic treatment), a script-only country type and a country bool read with `modifier:` (the Banking panel's intervention points and locks), so there is no self-check.
16. **Deaths by cause at the body's age (2026-10-18).** Under immortality (option v, then fast mode for a few decades), the Causes of Death pie's chronic illness slice shrinks as bodies wind back, and infection and accidents and violence take over: the model's rich state with everyone in care has chronic illness at 38% of natural deaths after 30 years and 23% after 50, where the calendar bands this replaced gave it about 90%. The Leading Cause cell follows the pie. The Chronic Illness hover, on the tab and the subtab, adds that the rate is by the body's age and how many years younger bodies are; with no late game it has no such sentence, and `debug.log` holds no "Failed to fetch variable" for `te_dg_lx_age` or `te_dg_lx_bio`. No self-check: the count reads the late sweep's own locals and sums, no new engine fact.

## Phase 3: Family Limitation and Cultural Hegemony's drift

Family Limitation becomes a national practice under Full: a share of couples, 0–1, that France starts at 0.6 (history's
modifier), that rises toward a target from Forced Heirship on the farms, literacy and the church law, and that closes
part of the gap to the countries across its borders. Its one line in the means is the share less what modern
contraception has replaced. Forced Heirship's rural birth cut moved to the moved lines' absorbed family (outside Full the
Laws and Institutions pair re-applies it; under Full Family Limitation stands in). Cultural Hegemony's drift moves each
country's desired fertility a little toward the hegemon's, by how far the hegemon's culture leads its own. Late Marriage
and Birth Spacing now spread from neighbouring states too. Outside Full nothing changes but the Display only panel's
practices, which spread. Spec: `docs/superpowers/specs/2026-10-08-demographics-design.md` §13 and §6; results:
`docs/testing/demographics-family-limitation-2026-10-12.md`. The three self-checks are in the table above.

1. **France at the start (Full, a new 1836 game).** France's modifiers list Family Limitation at +60% means to plan a
   family, as before. The Population panel's children-per-woman hover: "60% of couples practise family limitation" in
   the country line, and in the capital's terms "family limitation's part +60%". A French farming state's birth-rate
   breakdown has no "Divided Holdings" birth line and no Laws and Institutions line for it after its first census step.
2. **The spread (Full, a few years in).** Belgium, Switzerland or Spain shows Family Limitation in its modifiers once
   its share passes 2% (in the first five years or so), at the share the hover's country line gives. Britain shows none
   unless the strait check says the iterator crosses water.
3. **Forced Heirship outside Full (Disabled, a new game).** A French farming state's birth-rate breakdown shows the
   −15% × farm share as a Laws and Institutions line after its first yearly pulse, and Divided Holdings keeps its
   migration line. The same in Display only.
4. **The hegemon's example (Full, a late game with Cultural Hegemony on).** In a country under the foreign benchmark,
   a state's children-per-woman hover shows "The cultural hegemon's example" away from ×1.00 (within ×0.90–×1.10), and
   option l's `hegemon=` matches it. The hegemon itself reads ×1.00.
5. **Display only and Disabled.** France keeps history's modifier at +60% for good; no country gains it; every hover
   reads "The cultural hegemon's example: ×1.00".
6. **`debug.log`:** no "Failed to fetch variable" or script errors from `te_demog_fl_effects.txt`,
   `te_demog_spread_*`, `owner.var:te_dg_pr_fl`, `global_var:ch_rank_1`, `te_debug_demog.90` or the two inline
   self-checks.
7. **A revolution's winner (Full).** It inherits `te_dg_pr_fl` and its line comes back at the next yearly census
   (the line is re-added every census year).

## The migrant booking (2026-10-12)

The census books each state's migration residual (the engine's own migration: the Vic3 save's weekly statistics agree
with it) by its migrant profile, now with a cap on how much of one class and sex a step can take or add (3% and 5%;
the rest over every age and both sexes) and a labour split that moves to half women as a state's men run short or
pile up. Results and the re-walk of the 2026-10-12 run: `docs/testing/demographics-migrant-booking-2026-10-12.md`. It
rests on no new engine fact, so it adds no self-check; `conscription_term_read` (table above) arms again with the
effect on. Display only shows the same pyramids as Full; neither changes the game outside Full.

1. **Emigration leaves women and men (Full or Display only, a game run to the 1870s or later).** A state that loses
   people year after year (its Net Migration row negative most years; in the 2026-10-12 run, Hill Punjab, Hyderabad,
   West Karelia, the Central Provinces) keeps 90 or more men per 100 women aged 20 to 59, and its pyramid's men aged 20
   to 39 are not much shorter than its women. Before the booking such states fell to 2–50.
2. **Few sex-balance modifiers in peace (Full): the band's real test.** In a save with no great war in the last twenty
   years, fewer than one state in fifty lists "Census: Fewer Men" or "Census: More Men" (`demographics_harness.py
   consequences SAVE` prints the share). The re-walk predicts 0–1% to 1901, but runs about a point high, and its
   emigration states sit at 90–91: if the game's settle just under 90 (a few percent of states at a sliver of the
   effect), move `LABOUR_BALANCE_LOW` to 96 → 92 and regenerate.
3. **Frontiers are no longer male (Full).** A frontier filling fast (the American West, the Canadian prairies,
   northern Mexico) stays near 100–110 men per 100 women. This is the band's price, not a bug: the results doc's
   § The frontier gives the owner's choice.
4. **Conscription terms stay moderate (Full).** The great powers' Fighting-Age Men rows read ×0.95 to ×1.10 through the
   19th century; no state below ×0.85 or above ×1.25 (the old ceiling, removed 2026-10-16) from migration alone. The
   next run's `consequences` on its saves should agree with the re-walk (people past ±0.15: under 2%).
   **Hidden (2026-10-16):** a state's modifier list, both the full view and the condensed one, no longer shows "Census:
   Fighting-Age Men" even where the row reads other than ×1.00, and a state with only the hidden census modifiers
   leaves the condensed box faded; the state's conscription rate tooltip still names it; a state far above ×1.25 (a
   frontier or a young-pool boom) is the case to look for, since nothing caps it.
5. **`debug.log`:** no errors from `te_demog_migrant_rates` or `te_demog_labour_balance`.

## Modern safety and the gap's politics (2026-10-16)

Modern safety: work deaths and deaths from accidents and violence × (1 − the share the era 7-9 technologies prevent),
a factor of its own beside laws (`docs/systems/mod_systems/demographics.md` § Causes of Death). The gap's politics: call 15 on at
the late-game design's sizes. Both act on the game under Full only; under Display only the census's figures (the
hovers, life expectancy) move with safety but births and deaths don't. Neither rests on a new engine fact (a script-only
type on a technology reaching a state is #892's; approval sums its lines before it rounds, owner 2026-10-16), so no
self-check.

1. **The hovers multiply (Full or Display only).** In a state of a country with Industrial Robotics, the subtab's Work
   row hovers "Laws ×a" and "Safety ×b" and reads a × b; Accidents and Violence hovers laws, safety and turmoil and reads
   their product. A state whose last count came before the change reads "Safety ×1.00" until its next count.
2. **The carriers' tooltips.** Prefabricated Construction, Industrial Robotics, Containerization and Knowledge Economy
   show "Safer Work"; Modern Urban Planning, Computer-Aided Design and Cellular Networks "Safer Streets and Homes".
   Option l doesn't print them; the hover is the check.
3. **Life expectancy moves a little (Full or Display only).** A rich country's life expectancy rises about two and a
   half years over its era 7-9 research (the harness's rich state with the Combustion Engine: 75.9 → 78.3). Nothing
   moves before era 7.
4. **The gap's politics appear (Full, late game).** With longevity care reaching some people and not others (option v,
   a Private Health Insurance country, so the market reaches the rich first), the country carries "The Longevity Gap"
   with Trade Unions and Rural Folk approval down to −3 × the gap × the share not in care, and a state with a wide gap
   carries its own "The Longevity Gap" with labor movement support up to +10% × the gap. The overview's and subtab's
   Longevity Gap hovers no longer say the effects aren't applied.
5. **Sizes, which the play-test now judges.** Under Public Health Insurance with a large health system the gap stays
   small and so do the modifiers; under Private Health Insurance the unions' approval should fall by one or two points
   at most while the market reaches only the rich. If the unions turn on every late country, halve
   `LX_POLITICS_APPROVAL`; if no one notices, the gap may not get wide enough for the sizes to matter.
   **Fractional approval:** the country modifier is −3 × a multiplier between 0 and 1, so it applies fractions such as
   −0.9. The game adds an interest group's approval lines before it rounds (owner, 2026-10-16), so the fraction counts
   toward the whole-number total: the Trade Unions' tooltip lists The Longevity Gap at its fraction, and the total can
   move by a point where the lines together cross a half.
6. **Outside Full nothing changes.** Under Display only and Disabled no "The Longevity Gap" modifier anywhere, and
   births and deaths follow the base game whatever a country researches. A game switched from Full to Disabled loses the
   country's modifier at its next yearly pulse (`te_demog_lx_politics_clear`) and the state's at its next state pulse.

## Policing, criminal justice, Synthetic Biology and the measures' authority (2026-10-16)

The Ministry of Public Safety and the criminal-justice laws on accidents and violence, Autonomous Vehicles as modern
safety, Synthetic Biology's step on the ageing ladder and the Family Policy measures' new authority upkeep
(`docs/systems/mod_systems/demographics.md` § Causes of Death, § Phase 3: the late game, § Family Policy measures). Every line is a
script-only type on a carrier the census already reads (#892's fact), so no self-check.

1. **The carriers' tooltips.** Each police law's institution lines show Deaths from Violence and Accidents a level of
   the Ministry of Public Safety: Local Police and Private Policing −2%, Dedicated and Militarized −3%; Restorative Justice −4%,
   Rehabilitation-Focused −8%; Penal Labor Camps Deaths at Work +10%; Autonomous Vehicles "Safer Streets and Homes"
   +10%; Synthetic Biology Ageing in Longevity Care −5% and Biological Immortality −70%.
2. **The hover moves (Full or Display only).** In an incorporated state of a Dedicated Police country with the
   Ministry at level 5, Accidents and Violence's "Laws and Institutions" factor reads 0.15 lower than with the Ministry
   at 0, after the state's next count; under Rehabilitation-Focused criminal justice a further 0.08 lower. Its lore line
   names the Ministry and both laws. An unincorporated state reads no police line at all (the law's line is per
   Ministry level, which reaches incorporated states only).
3. **The ladder (Full, late game).** With mRNA Therapeutics, Personalized Medicine, Genetic Engineering and Synthetic
   Biology, the Biological Age hover's ageing rate reads 0.70 in the capital (0.75 without Synthetic Biology); with
   Biological Immortality 0.
4. **Birth Limit's row** reads 300 authority, still 300 after Start, and 400 after Tighten; the country's authority
   falls by the same. The Missing Girls event's relax option says the upkeep falls by 100, and authority rises by 100
   when it is taken.
5. **A player's Start needs the upkeep free.** With less free authority than a measure's upkeep its Start is greyed
   with "Needs @aut! N free authority to start", N the upkeep; Birth Limit at two children greys Tighten under 100
   free. End is never greyed for authority. The engine reads `authority >= <script value>` as the UN's buttons read
   `influence >= un_found_influence_cost`.
6. **AI authority (observer run, Full).** A famine AI on Population Control Measures starts Birth Limit only with 325
   or more free authority and tightens it only with 125 more; no AI runs into negative authority from the measures
   alone. Read `te_dg_ms_*` and the country's authority in a plain-text save.
7. **Communal Child-Rearing by who governs (Full).** Under Communal Child-Rearing alone the section's rows are Child
   Allowance, Parental Leave, Family Housing and Free Contraception, and the others sit dimmed, Sex Education's hover
   naming a Council Republic or Anarchy and Honours' and Restricted Contraception's a Single-Party State or Autocracy
   with Outlawed Dissent. Console a Council Republic: Sex Education becomes a row. Console a Single-Party State and
   Outlawed Dissent with Honours on, then Censorship: Honours ends at once with its "Honours for Large Families Ended"
   notice, which names the government as a cause. Birth Limit and the Crash Campaign stay dimmed under every
   government.

## The laws' census and Dynastic Wealth lines (2026-10-17)

Five more terms that read laws with `has_law` now read lines the laws carry, so each law's tooltip says what it does
(`docs/systems/mod_systems/demographics.md` § Dynastic Wealth, § Phase 2 step 1, § Late Marriage and Birth Spacing, § Family
Limitation). The values are the old ones, so no figure moves. Every engine fact but one is proven: a script-only state
type on a law reaching the states (the augmentation laws' chronic treatment) and a script-only country type read with
`modifier:` (the Banking panel's intervention points). The one that isn't, a state type on an amendment (Undivided Farm
Succession), is the `workforce_amendment_type` self-check's.

1. **The tooltips.** Child Labor Allowed "Census: Children at Work +30%", Restricted Child Labor +10%; Primogeniture &
   Entail and Undivided Farm Succession "Late Marriage on the Farms +15%"; State Religion, the Millet System and People
   of the Book "Family Limitation Among the Literate −50%", Total Separation and State Atheism +50%; Serfdom and
   Manorialism "Dynastic Wealth: Land Tenure +15", Tenant Farmers and both Latifundias +5, Peasant Proprietorship
   and Homesteading −10, Collectivized Agriculture −20; Graduated Taxation "Dynastic Wealth: Taxes on Wealth −5";
   Laissez-Faire "Dynastic Wealth: Economic Laws +10", Extraction Economy, Guilds and Chartered Monopolies and
   Freedom of Contract +5, Interventionism, Antitrust Enforcement and Regulated Utilities −5. None shows a raw key, each
   hover gives its description, and `debug.log` holds no `Unknown modifier type` for them.
2. **Dynastic Wealth reads them (any rule).** The Demographics tab's Wealth section (Display only or Full) shows
   the Land Tenure, Taxes on Wealth and Economic Laws bars as before: a Serfdom country's Land Tenure bar is 15 × its
   farm share, a Laissez-Faire and Freedom of Contract one's Economic Laws bar +15. With the rule Disabled the
   Inheritance group's description shows the same national score as before the change.
3. **The census reads them (Full).** The workforce hover's working ages are unchanged: under Child Labor Allowed the
   10-14s still work at 30%. A Forced Heirship country that takes Undivided Farm Succession (The Last Division, or the
   console) has its farming states' marriage age rise at the next counts, as under Primogeniture; a State Religion
   country's Family Limitation rises half as fast with literacy as a Freedom of Conscience one's.

## UBI's working ages in the late game, and the Workforce row (2026-10-17)

Under UBI and Post-Scarcity a late-game state's working ages end at its blended old-age threshold, the one the
Demographics tab's Old age from row shows, no longer at the untreated's (`docs/systems/mod_systems/demographics.md` § Phase 2 step
1). A threshold of None ends them nowhere. The Workforce row and its hover now add up and name their scales. Pure
script order and loc, pinned by `test_demographics_late.py` and `test_demographics_work.py`, so no self-check.

1. **The EU test game (Full, UBI, longevity care).** Load `european union_2042_04_04` and pass a state's next census
   step (on the state's own day). In the state of the report (save id 456, Old age from 128), the Workforce hover's working age
   reads about 99% of people where it read 50%, at work at most 70% (the game's count since 2026-10-20; at most 100%
   before) where it read 127%, and workers past the end about 0%; Census: Workforce is heading for about the term it
   has (+42%) rather than +19%.
2. **None (Full, UBI).** A state whose Old age from reads None counts nobody as past the working ages: its Workforce
   hover's "Past the working ages and still at work" reads 0.0%.
3. **The Workforce row adds up (country tab and state subtab).** Where people work past the working ages the row
   reads three terms, e.g. "50% × 69% + 10% = 45%", the middle one never above 70% (the game's count since
   2026-10-20); where nobody does (no pension law), two. The `+` term shows no stray space before it and nothing at
   all when it rounds to 0%.
4. **The state hover's scales.** The game's line names the census's aim (no ×0.70 since 2026-10-20); the Full line's
   base plus "now" equals the "its pops are set to" figure, and its base plus "heading for" equals the aim (25% + 42%
   = 67%, 25% + 19% = 44% in the report's state before this fix).

## Log triage 2026-10-17: three self-checks' verdicts

The 2026-10-17 observer run (Full, a new 1836 game to 1898) logged three BROKEN lines. Two were the engine (their
fallbacks are in), one was the probe (fixed). The Self-checks table above has the new rows.

- **`working_conditions_read`: real.** `read=0.100` at a Walloon mine in January 1836, the table's laborers line at
  full size. Vanilla's code static modifier `working_conditions` applies to each building × (1 + its
  `building_working_conditions_mult`), and Workplace Safety takes −0.2 a level. The growth probe's 1949 capital read
  0 because France held Workplace Safety at five there (its save: investment 5), not because a building's read can't
  see the table. So the walk counted working conditions twice wherever Workplace Safety was below five, and once where
  the engine applied none. The constants are gone: the walk takes working conditions through the group reads alone.
  Under Display only and Full this lowers the walk's estimate of the engine's deaths in mining, logging, oil,
  plantation, rubber and industry states, by the table's share of their workers' deaths (about 1% of curve deaths in
  the probe's 1949 world): their migration residual reads that much less immigration, and under Full the deaths the
  census counts on top of its own (the Causes of Death section's "other effects on some of its people") fall with it.
  The spec's §2.1 choice for building-scope lines (bare weight or the census's rate) is still the owner's to redo; the
  walk keeps bare weight.
- **`unemployment_rate_read`: real.** `read=0.048 pops=0.195` in Mecklenburg-Strelitz: a quarter, about the
  workforce's share of the people in 1836, so the engine's `state_unemployment_rate` reads as the idle workforce over
  all the state's people (vanilla's own `mon_unemployment_estimate` doubles it, "way off actual unemployment rate"). The
  youth bulge took it as a share of the workforce, the harness's figure, so it saw about a quarter of the unemployment
  it was fitted on. The documented fallback is in: the walk counts the workforce of pops with no workplace over all
  the workforce (`te_dg_unemp`, `te_demog_work_walk_pop`), and the youth bulge, the event wave's Youth Bulge and the
  pension AI read that. The AI's 10% and 5% now bite at a tenth and a twentieth of the workforce, so it picks Early
  more often than it did. The self-check now tests the diagnosis (the engine's figure against the count × the
  workforce share); nothing in the census read the engine's figure any more, until the follow-up below.
  **Owner's follow-up (2026-10-17):** one source for every reader. The census now stores the shared conversion,
  `te_state_unemployment_share` (the engine's figure over the workforce's share of the people,
  `te_unemployment_values.txt`), as `te_dg_unemp` at its walk, and keeps the walk's count beside it as
  `te_dg_unemp_walk`, which the self-check now reads and which is the fallback. Where the engine's figure is per
  person, the two agree and nothing the census does moves. The youth bulge was fitted on the pops' count, which the
  harness still takes from a save (`demographics_save_inputs.state_unemployment`), so the fit stands while the
  self-checks read OK. The workforce share it divides by is up to a year old (the conversion's yearly walk), and a
  state the census walks first takes the census walk's own.
- **`workforce_follows_target`: the probe.** Braunschweig's capital: W landed in 1837 from the moved lines' pair
  (0.039) and fell to 0.002 by 1842, its target. The engine stood at 0.249 at the landing, about 0.04 below the 0.289
  its pops were set to, and at 0.252 in 1842, beside the 0.252 they were set to then. W's fall brought the set ratio
  back to the engine, so no move was due (0.003), yet the check asked for half of W's move the other way (0.018). Both
  a fast and a slow pull end at 0.252 here, so the line said nothing about the pull. The check now asks for half of
  the move from the engine's figure at the landing to the ratio set now, and arms only where that move is at least
  0.03. The 1898 save (all census states with 50,000 people or more, n = 788) reads engine ≈ 0.89 × the pops' bases +
  0.52 × W + 0.02: the engine carries about half of W by then, with gaps of 0.02 where W is 0.02-0.05 and 0.06-0.07 in
  Sweden's states (W 0.10-0.11). That leans slow, but W's history is not in a save; the corrected check decides.

What the next game should show:

1. **`working_conditions_read`** OK, `read` ≈ `expected` = 0.1 at `scale=1.00` in 1836.
2. **`unemployment_rate_read`** OK, `read` near `per_people`, `census` ≈ `walk`, and both four times or so `read` in 1836.
   `unemployment_share_read` (any rule, `docs/testing/ai-economy-playtest.md`) agrees: the same fact, read from its own walk.
   **Once both have read OK in a game or two, remove `unemployment_rate_read` and the walk's own count behind it**
   (`te_dg_unemp_walk`, option t's `unemp_walk=`; owner, 2026-10-17). `unemployment_share_read` stays as the one check.
   Done (#1046, 2026-11-12): both read OK in the 2026-11-11 harness run (`docs/testing/game-qa-results-2026-11-11.md`).
3. **The youth bulge (Full).** A state whose census counts more than a tenth of its workforce idle and whose 20-29
   share is above 0.18 shows the Youth row with an unemployment part about four times what it showed, and its modifier
   at that multiplier; option t's `unemp=` (the stored conversion) is about the state panel's unemployed over its workforce.
4. **`workforce_follows_target`** may not come in an 1836 game's first decades: it needs a capital whose set ratio
   moved 0.03 from its engine figure. Its OK or BROKEN, when it comes, is the engine's pull's verdict (W lands at once
   since 2026-10-20, so the pull is the only lag).

## The panel on Banking's model (issue #1029)

The Demographics tab and the state subtab rebuilt on the Banking panel's pattern: an overview of eight icon cells,
Causes of Death with a pie at both levels, the pyramid, the levers, History's eight charts with pips, and States rows
that open the state. The order, collapse flags, type sizes and widths are pinned offline by
`test_demographics_layout.py`; deaths by cause by `test_demographics_cause_deaths.py` and its self-check, above. What
only the game can show:

1. **The overview (Display only or Full, both hosts).** Eight cells, two to a row, none cut off: the census year
   above, then Natural Change and Net Migration, Life Expectancy and Leading Cause, Fertility and Median Age, Working
   Age and Gini. Before the second count the stepped figures read "Next count" in grey; the arrows show from the
   third. Each cell's hover is the old row's; Life Expectancy's adds women's and men's figures (on an old save, a grey
   line until the next yearly census). The icons are the mod's own since icon batch 6 (`docs/systems/demographics_gui_icons.md`):
   note any that reads badly at 44 px.
2. **The pie (Display only or Full, after the first step).** Causes of Death shows a ringed pie, slices clockwise from
   12 o'clock in the legend's order, its colours matching the legend's swatches, and the slices' shares adding to
   100%. A state with war dead shows a War slice. Under Full the Added on Top slice and row appear; under Display only
   it stays 0. The country's pie is its states' summed. If the pie draws a single colour or nothing, the stacked
   progresspie recipe fails here: `gui_modding_guide.md`, "Pie charts of script-held data", has the bar fallback.
3. **The legend's hovers.** Each cause row's hover gives its rate against a poor country's, ×m, and its factors (the
   state's own; the country's by people, with the capital's). The Deaths and Share columns hold their longest figures
   without eliding.
4. **History (a tracked country, a few decades in).** Eight charts: Births and Deaths per 1,000, Net Migration, Life
   Expectancy, Children per Woman, Median Age, Deaths by Cause (stacked, in the pie's colours), Gini and Wealth
   Concentration. A year with war dead shows a red pip over its bars, a famine month an amber one, a demographic event
   (the event wave) a blue one, and the key under the charts names them. Hovering a bar names the year's marks.
5. **States (the country tab).** Ten rows, largest first, each the state's name, people, life expectancy, median age,
   children per woman and Gini; Show All appears with more than ten census states and shows them (up to 40; past 40
   the button says so). A click on a row opens the state panel: note **which tab and subtab it opens on**. The row
   sets the Population subtab to Demographics, but the state panel may open on another tab, in which case the click
   lands one tab away from the census. Hovering a row highlights the state; a right click opens its menu.
6. **The state subtab.** The census line names the next count ("Census of 1850, the next in 5 months", "in a month",
   "this month"), a year after the state's last. The subtab's sections follow the country's order, less Family Policy, History, Where People Live and
   States.
7. **Type sizes.** Rows at 17, headings at 20, the overview at 16: nothing overlaps or elides at 1080p and at the UI
   scale the owner plays at.

## The state's Dynastic Wealth terms (2026-10-18)

The state subtab's Wealth section lists What Sets the Target under the score's bar, as the country tab does: the
Inheritance law, land tenure, who owns capital, income inequality, taxes on wealth and the economic laws. Land tenure,
ownership and inequality are the state's own; the law, tax and economic terms are its owner's, read through
`State.GetOwner.MakeScope` (a new read in this file, though `states_panel.gui` uses it). What only the game can show:

1. **The rows render (Display only or Full, a scored state).** Six pillars, each with a bar and a signed figure, none
   blank. 50 plus the six figures is the target in the score row (`te_demog_st_wc_value`), unless the target is at 0
   or 100, or Continuity of Title holds.
2. **The owner's terms.** Open a foreign state on its Demographics subtab: the law, tax and economic rows show its
   owner's laws, not yours.
3. **Land Tenure's hover** gives the state's share of peasants and farmers as a percentage (`te_dg_agr_share`).
4. **Continuity of Title.** While it holds (`inheritance_events.6`), the note under the rows shows.

## Adults' infection and the late carriers (#1045, 2026-10-18)

Infection at ages 5-64 (15-64 until #2281) takes medicine a second time (`te_demog_infection_adult`, the local `te_dg_inf_ad`), so a rich
state's adults die of infection at the rich world's rate in eras 9-10, and Personalized Medicine (era 11) and Advanced
Nanofabrication (era 12) take infection treatment to its new cap, 0.99. `test_demographics_registry` and
`test_demographics_cause_deaths` hold the life table, the Causes of Death estimate and the late sweep's count to the
model; `demographics_harness.py lategame` prints the 15-44s' infection deaths by era. No new engine fact (a local and a
script value, as the other factors), so no self-check. What only the game can show:

1. **The hover's line (Display only or Full).** In a state with antibiotics, the subtab's Infection and Hunger hover
   ends its factors with "Aged 5–64, a further ×0.xx"; a state with no infection treatment (an 1836 colony) shows no
   such line. A rich state reads about ×0.25; a state whose last count came before the change reads its stored
   medicine, so the line is right at once, while its life expectancy and deaths move only at its next count.
2. **The pie (a rich country, Display only or Full).** Infection and Hunger's slice is smaller than before: today it
   should sit well under chronic illness and accidents and violence in a rich state.
3. **The technologies' tooltips.** Personalized Medicine shows Treatment of Infection +3% beside its chronic line;
   Advanced Nanofabrication +2%.
4. **Immortals (Full or Display only, a country with Biological Immortality and everyone in care).** The state's
   Leading Cause is Accidents and Violence, and infection is a sliver (the harness: 3% of deaths at 50 years).
5. **The outline.** The Demographics tab's twenty-year outline moves with the state figures (the country's factor,
   `te_dg_inf_ad`, set at each count beside access).

## Women at work and families among migrants on their carriers (modifier-types stage 3, 2026-10-19)

Since 2026-10-25 the women's-rights laws carry no Women's Work Outside the Home line: the census's own count of women
among its workers took its place (§ Women's share of the workers, below, which replaces this section's law half).

The migrant profile's two inputs were a `has_law` ladder and a `has_technology_researched` ladder; they are now
census-only types on their carriers, so each law's and technology's tooltip says what it does (`docs/systems/mod_systems/demographics.md`
§ The census, Flows). The values are the old tables', so no figure moves, except that Commercial Aviation and Jet Engine
Technology now add families too, which moves a late-game state's migrant profile toward families. No new engine fact: a
state type on a tech's or law's `modifier` read in state scope is check a (option l, 2026-10-10), and a mod tech carrying
a census type is the Contraceptive Pill's. So no self-check. What only the game can show:

1. **The tooltips.** Paddle Steamer and Railways "Families Among Migrants +10%", Combustion Engine +15% (beside its
   Deaths from Violence and Accidents line), Commercial Aviation and Jet Engine Technology +5%. None shows a raw key,
   each hover gives its description, and `debug.log` holds no `Unknown modifier type` for them.
2. **The capital's reads (option l, any rule).** `TE_DEMOG_WORK` logs `fam_mig=` (0.20 with Paddle Steamer and
   Railways, 0.45 with all five: the techs' lines alone, without the families' base).
3. **The census reads them (Full or Display only).** A state with net migration keeps the profile it had before the
   change, unless its owner has an aviation tech: there the young-adult bulge of its arrivals or departures is a little
   flatter.

## Women's share of the workers (2026-10-25)

The census's own count of women among its workers (`te_dg_fws_wk`; before a count, what the sexes' rates give:
`te_demog_women_worker_share`) now splits work deaths under Display only as under Full, and sets the labour migrants'
women's share and Late Marriage's women's-work term under both. The women's-rights laws' Women's Work Outside the Home
line went, and so did the families' women's-rights term (`docs/systems/mod_systems/demographics.md` § The census, Flows). No new
engine fact: the count has run under both settings since phase 2 step 2, and the new value reads script values the
panel already shows, so no self-check. What only the game can show:

1. **The tooltips.** Women in the Fields, Women Own Property, Women in the Workplace, Women's Suffrage and Protected
   Class show no "Women's Work Outside the Home" line, and `debug.log` holds no `Unknown modifier type` for
   `state_female_work_share_add`.
2. **The capital's reads (option l, either rule).** `TE_DEMOG_WORK`'s `fws=` is the census's count: about 0.17 in a 1836
   farming state (0.10 before, No Women's Rights' share), about 0.4 to 0.46 under Protected Class with the late
   technologies.
3. **Display only.** A farming state's Causes of Death work row: women's share of the work deaths moves from 10% to about
   17%, and the row still adds up.
4. **Migration (either rule).** In a state with net migration and three in ten jobs women-typical, about a quarter of
   the labour migrants are women under Women in the Fields (18% before) and about a fifth under Women's Suffrage
   without the late technologies (a quarter before). Under Women in the Workplace, Women's Suffrage or Protected Class
   the families' share of migrants is 15 or 16 points lower than before; under No Women's Rights it is unchanged.
5. **The outline.** The Demographics tab's twenty-year outline splits work deaths by its states' counts, not by the
   owner's law, so under Full it agrees with the states' own Causes of Death rows.

## Dynastic Wealth's remaining shocks, r > g and the Inequality effect (2026-10-19)

The financial boom (+5 once a banking cycle reaches Frenzy), the ownership shocks (a state's state-owned share of its
capital moving 10 points or more in a year: half a point a point, at most ±10), land reform (−10 × each state's
agrarian share) and the target's seventh term, Return on Capital (2 × (the real policy rate − growth averaged over
about five years), at most ±5, once the banking cycle has started), all under every Demographics rule; and the
Inequality effect (`te_demog_census_inequality`, radicals from movements +10% for each 0.2 of shown Gini above 0.45, no cap since 2026-10-20)
under Full only. `test_demographics_wc_shocks.py` runs each through the interpreter. No new engine fact: the reads are
the ownership term's walk, `has_law_or_variant` (the monetary system's), `on_state_owner_change` (five systems'), the
banking triggers and the radicals type Concentrated Property carries, so no self-check. What only the game can show:

1. **The boom (any rule, the banking rule on).** A country whose cycle reaches Frenzy: every state's Wealth
   Concentration jumps 5 that month (a step in the History chart's Dynastic Wealth bars, the state subtab's
   score). No second jump while the cycle stays in Boom or Frenzy; after it falls below Boom (a crash takes it to 40 or
   less), the next Frenzy jumps again. Two cases that are by design, not bugs: a Frenzy pulled back below Boom
   without a crash (a rescue with the cycle's tools) re-arms too, so its next Frenzy takes another +5 with no −5
   between; and a save loaded while a country is already in Frenzy takes the +5 at that country's first monthly pulse,
   since that frenzy was never counted.
2. **An ownership shock (any rule).** In a state of 20 capital levels or more, nationalise buildings holding a tenth or
   more of its capital (the building panel): at the state's next yearly pulse its score falls by half the points moved
   (a fifth of its capital nationalised: −10). Privatising them back raises it the same way. A state that changed hands
   in the year takes none that year; one whose people moved a lot takes it all the same (since 2026-10-20). The rule
   measures the state-owned share, so a year of private building that dilutes a large state-owned share raises the
   score the same way.
3. **Land reform (any rule).** Enact Peasant Proprietorship (or Homesteading, or Collectivized Agriculture) from Serfdom
   or Tenant Farmers or a variant: within a month every state's score falls by 10 × its share of Peasants and Farmers
   (the state subtab's Land Tenure hover gives the share), and the national figure follows. From Commercialized
   Agriculture nothing jumps.
4. **Return on Capital (any rule).** The row reads 0 on both tabs until the cycle has started and a yearly pulse has
   passed with a year's growth behind it. After that its hover gives the real rate (the policy rate less inflation) and
   the growth average, the row is 2 × their difference within ±5, and 50 plus the seven rows is the target (unless it
   is at 0 or 100, or Continuity of Title holds). Open a foreign state's subtab: the row and hover are its owner's.
   Until the term is in force (the banking rule off, the cycle not started, or no yearly pulse with a year's growth
   since), the hover gives no figures and says it adds nothing (`te_demog_wc_rg_on`).
5. **A revolution's land reform (any rule).** A revolution for Peasant Proprietorship that overthrows a Serfdom or
   Tenant Farmers government and wins: within a month of the win every state's score falls by 10 × its agrarian share,
   as for the same law enacted in peace (`te_demog_wc_civil_war_inherit` gives the winner the old government's law
   role). The winner's Return on Capital growth average carries on from the old government's.
6. **The Inequality effect (Full).** A state whose shown Gini is above 0.45 lists Census: Inequality, with radicals
   from movements +5% at 0.55, +10% at 0.65 and +15% at 0.75, on at that slope with no cap (owner, 2026-10-20); none
   under Display only or Disabled.

## Internal Resettlement in the census, and the US frontier (2026-10-19)

A Settlement Authority's moves are booked by their programme's own profile at both ends and taken out of the migration
residual, its transit dead are known kills, and the US frontier's 1836 seed starts young and male
(`docs/systems/mod_systems/demographics.md` § Demographics, "Internal Resettlement in the census, and the US frontier").
`test_demographics_resettle.py` holds the script to the model; `demographics_harness.py resettle` and `frontier` print
what it should do, with the Full effects below. One self-check, `resettle_moves_booked` (table above). Under Display
only nothing changes outside the census's own figures. **Under Full the census's consequence modifiers follow the new
structures** (phase 2 step 4: Census: More Men and Fewer Men, the conscription term, which has no ceiling by the owner's
ruling of 2026-10-16, and the youth bulge), so the owner should accept or veto what follows:

- **The frontier at the 1836 seed** (harness stand-in): all eleven states (the Old Southwest and Florida since
  2026-10-20) start with Census: More Men, radicals from movements +10% in Wisconsin (178 men per 100 women aged
  20-59, past the full 150), +8.6% Florida (144), +6.1% Louisiana (134), +5.9% Illinois (134), +4.9% Iowa (130), +4.6%
  Missouri (128), +4.3% Mississippi (127), +4.0% Michigan (126), +3.2% Arkansas (123), +1.1% Alabama (114) and +0.8%
  Indiana (113). Conscription +61% Wisconsin, +38% Florida, +26% Illinois, +24% Iowa and Louisiana, +20% Missouri and
  Mississippi, +16% Michigan and Arkansas, +10% Alabama, +7% Indiana. Wisconsin's 20-29
  share, 0.19, passes the youth bulge's 0.18: a youth bulge of 0.2 where a fifth of its workforce has no work. Ten
  years on Wisconsin still has full More Men and +25% conscription; after 25 years only Wisconsin keeps a little
  (+2% radicals).
- **A programme's ten years** at 10,000 movers a year into a destination of 100,000 people from a source of 1,000,000:
  Penal Transportation's destination 254 men per 100 women aged 20-59, full More Men, conscription +161%; Military
  Colonies' and the Development Program's (with no women's jobs) 153-154, full More Men, conscription +77% to +83%;
  Rustication's conscription +75% (young people, both sexes). Their sources: Penal Transportation's 69, full Fewer
  Men (children per woman ×0.80, more women at work, feminist support up), conscription -32%; Military Colonies' and
  the Development Program's 84, conscription about -15%. Family programmes stay about 97 with conscription +0% to +9%.
  Before this change the residual's caps kept such states within about 90-111; known moves bypass them (the builder's
  call, put to the owner: the alternative books them through the caps).

1. **The frontier starts male (Display only or Full, a new 1836 game as or beside the US).** Open Wisconsin, Iowa and
   Illinois on their Demographics subtab: men per 100 women aged 20-59 about 178 (Wisconsin), 144 (Florida), 134
   (Illinois, Louisiana), 130 (Iowa), 123-128 (Arkansas, Michigan, Mississippi, Missouri) and 113-114 (Indiana,
   Alabama), with a pyramid whose men aged 20-59 stand well past its women; Ohio, Kentucky and Georgia as before
   (about 95). The state's people are the game's. Under Full, all eleven states' modifiers list "Census: More Men"
   (radicals from movements: at full from 150, Wisconsin) and their conscription tooltips "Census: Fighting-Age Men"
   above ×1.
2. **It fades as it ages.** Twenty-five years on, the frontier states sit near 98-105 and Wisconsin about 118 (the
   residual's own arrivals correct their sex split, `LABOUR_BALANCE_HIGH`).
3. **A programme's destination (Display only or Full).** Run a Penal Transportation Authority for a few years: its
   destination's men aged 18-35 grow far past its women (the harness's stand-in reaches 254 men per 100 women aged
   20-59 in ten years at 10,000 a year into 100,000 people); a Land Grants destination stays near even and grows
   younger. Rustication's destination gains people aged 15-24 (in the pyramid, the 15-19 and 20-24 bands; 25-29 not),
   Managed Retreat's the old. Under Full, the male destinations list Census: More Men.
4. **The source.** The states the walk takes from (the *Recruited for resettlement* readout) lose the programme's
   profile: a Penal Transportation source's young men, a Rustication source's 15-24s. Under Full, a heavily drained
   Penal Transportation source lists Census: Fewer Men.
5. **Transit deaths in the pie (Display only or Full, a coercive programme).** A source of Special Settlements or
   Penal Transportation shows its transit dead in the Causes of Death section's "Killed" slice the year after; its Net
   Migration row is the people moved away, no longer the dead too. So do the resettlement events' kills: the hard
   winter's (`resettlement.3`, second option) and the settlements' famine (`resettlement.6`, second option).
6. **Net Migration.** A destination's Net Migration row counts its settlers (about the building's *Settlers arrived*
   over the year plus the engine's own migration). A frontier that grows by more than a quarter in a year by
   resettlement keeps its census (no re-seed: its pyramid does not jump back to the equilibrium shape; since
   2026-10-20 no move of any size re-seeds a state).
7. **Census off.** With the rule Disabled, `event te_debug_demog.120` logs only its closing line (no state holds a
   counter or a frontier mark).
8. **`debug.log`:** `event te_debug_demog.120` lists the player's states' counters since their last step
   (`TE_DEMOG_RESETTLE`); no errors from `te_demog_rs_*` or `te_demog_frontier_*`. On a save continued across this build,
   `resettle_moves_booked` reads OK with a positive `rest` (its first step's counters cover only the months since the
   load).

## The Settlement Authority's frontier scales with world population (2026-10-25)

Both frontier densities (2 and 10 people per km²) and the AI's 0.5 per km² bonus now hold at a world population of one
billion and scale in proportion to `global_population` (`resettlement_world_population_scale`,
`mod_systems/pops_and_migration.md` § Internal Resettlement). `test_resettlement_programme_registry.py` pins the wiring; only the game
shows the numbers.

1. **1836.** In a new game, the Settlement Authority's build requirements on an open frontier (Siberia, the American
   West) read an opening density a little above 2 (world population over a billion) and a closing density about five
   times it; Migration Crowding Tolerance raises both as before. The line's second sentence (2026-10-25) renders the
   base (2, or 10 on a state that has one), "×1.xx for today's world population" and "×1.xx for this state's Migration
   Crowding Tolerance" with numbers, not raw keys, and base × the two factors matches the limit shown (to rounding).
2. **Late game.** On a save with about 4 billion people, the same tooltip reads about 4× the 1836 figures before
   tolerance, and `event te_debug_resettlement.1` (option d) logs the same thresholds in its `TE_RESETTLEMENT: frontier`
   lines.

## The metropolitan share (spec §5.2, 2026-10-19)

A state's metropolitan share, 0-100: the share of its urban people living in its largest city, a modelled stock that
starts at its target and moves a twentieth of the way there at each yearly count (mod_systems/demographics.md § Demographics, "The
metropolitan share"). It is computed and shown under Display only and Full; its two modifiers and its fertility term act
under Full only. `test_demographics_metro.py` holds the script's target to `demographics_metro.py` (its twin) term by
term, the update, the refresh, the fertility term and the Overspill's trigger; `demographics_metro.py` prints the
anchors. One new engine fact, the hub trigger, has a self-check (`metro_world_market_hub`, above). What only the game
can show:

1. **The row (Display only or Full, a new game).** Open a state's Demographics subtab: under Urban People, Settlement
   reads a label and a share ("Metropolis, 72%") with an arrow toward its target, once the state has had its first
   yearly count (before that the row is absent). A state with fewer than 5,000 urban people reads None, with the reason
   on hover. No label or value cut short.
2. **The hover's bars.** The tooltip gives the share, the target and the labels' edges, then the eight terms as bars
   (Capital, Trade and Finance, Area, Farms and Mines, Urbanization, Infrastructure, Crowding, Urban Planning), each with
   its signed figure, then the effects paragraph. The bars add up with 40 to the target (within 5 and 95). Lock the
   tooltip: each bar's own hover gives its reason. **If the bars don't draw** (an empty band under the text, or no
   tooltip at all), the custom tooltip type failed: take the fallback in `gui/te_demographics_metro.gui`'s header (the
   row's `tooltip = "te_demog_mt_st_tt_plain"`, which lists the terms as lines, and no `tooltipwidget`).
3. **The anchors (Display only is enough; `event te_debug_demog.140` logs a `TE_DEMOG_METRO` line a state).** In 1836
   Île-de-France, the Home Counties and Buenos Aires read Metropolis, New York Leading City, the Rhineland and
   Brittany Several Cities, Texas and an agrarian Russian province Market Towns (`demographics_metro.py`'s reasoned
   inputs). Note any that read far off, with the line's terms: the anchors were fitted by reasoning from the walk's
   inputs, not on a save.
4. **The effects (Full).** A Metropolis state (60% or more) carries Metropolis (the modifier: crowding sooner,
   infrastructure from population +10%, Urban Center throughput +5%, turmoil penalties +5%), a
   Leading City state part of it, a Several Cities state nothing, and a Market Towns state under 20% the Dispersed
   Towns modifier (infrastructure from population down to −10% at 5%). Hover the modifier: its figures are the full
   sizes times the strength the row's hover gives. Under Display only no state carries either, and the hover's last
   paragraph says what Full would do.
5. **The crowding sign.** A Metropolis state's Migration Crowding should start sooner, not later: its
   `state_migration_crowding_density_mult` in the modifier tooltip reads −10% at full strength (the type is the state's
   capacity, so a negative value crowds sooner; owner, 2026-10-20).
6. **Fertility (Full).** In a Metropolis state the children-per-woman hover's Urban life factor reads a little lower
   than the same urban share elsewhere (the urban term raised by up to a tenth: ×0.84 becomes ×0.82 at 80% urban).
7. **The Overspill (Full).** It now needs a census state whose share reads Metropolis and whose Migration Crowding is at
   its ceiling; it lands on the most urban such state. A Primate country whose largest city is crowded but reads
   Leading City no longer gets it.
8. **The country line (Display only or Full).** Where People Live's Metropolises row reads "N of M", and its hover counts
   each label; the counts match the states' subtabs.
9. **Planning.** The Ministry of Urban Planning's tooltip shows Metropolitan Share Target −1 a level; a Settlement
   Authority on Planned Towns lowers its state's Urban Planning bar by 2 a level; a Planned Capital by 10.
10. `debug.log`: no error from `te_demog_metro_*`, `te_demog_mt_*` or `te_debug_demog.140`, and none while the subtab is
    open.

## Uploaded minds (2026-10-19)

The uploaded-minds spec's build (`docs/superpowers/archive/specs/2026-10-16-demographics-uploaded-minds-design.md`; § Uploaded
minds in `mod_systems/demographics.md`). `test_demographics_uploads.py` holds the step's uploads, the country's year and Mind Backups'
restore to the model; `demographics_harness.py uploads` prints the calibration and the scenarios. One self-check,
`um_nexus_scaling` (above). Everything here is under Full; a game needs Mind Backups (after Biological Immortality and
Neural Lace) and a completed Nexus, so an observer run past 2100 or the console's research is the way in. What only the
game can show:

1. **The Nexus under Full.** Before any upload, a completed Nexus's goods each show Output by Hosted Minds (or Inputs
   by Hosted Minds) at −100% less whatever else lifts the good there (airports' tourism, a boom's services, a company's
   digital assets), and it makes and uses nothing; within a month of the country's first census with minds each good
   reads its factor × the utilisation × (1 + those bonuses) − 1 (digital assets +1400% at full with no other bonus), and
   the output follows. A level a construction site just added is scaled the same month. Outside Full none of the eight
   is there and the Nexus makes what it always made, within a month of a change of rule.
2. **Research.** The country's research speed tooltip shows Empty Hosting cancelling the Nexus's +5% a level down to the
   utilisation's share; with the Nexus understaffed the cancel is smaller, never below the method's own line.
3. **The rows.** The Longevity section shows Backed Up (the share in care) from Mind Backups, and Uploaded Minds once a
   mind is hosted: the share of people, hosted against capacity, last year's uploads and chosen endings. Living to 100
   rises above the bodies' figure, which its hover keeps; deaths per 1,000 fall by the uploads, and the Natural Change and
   Deaths hovers say how many uploaded. The biological pyramid has its Non-biological line. Under Display only none of
   the pool shows.
4. **A lost Nexus.** Downsize a Nexus (or lose its state) with the hosting full: at the country's next yearly census the hover lists
   the archived minds, and the remaining Nexuses make what the active minds over the smaller capacity give. Build the
   levels back: the archived come back at the next census before anyone new uploads.
5. **How fast it fills.** The harness's transition (Biological Immortality's first decades) fills one Nexus in about
   seven years for a country of 100 million everyone in care; at immortality's steady state uploads fall to a trickle
   (24-53 thousand a year) and a Nexus takes a century and more. Read a late save's `te_dg_um_util` against that: if
   Nexuses sit empty for decades the owner may want a larger share of deaths eligible, or capacity per level lower.
6. **The output's size** (the owner's choice, 2026-10-20: a late-game wonder at full capacity, years to fill). A full
   level makes about £40M a week at base prices, most of it 300,000 digital assets. Watch the digital assets price in a
   market with a full Nexus: a crash there says the factor is too large.
7. **The explanations** (2026-11-26). With Mind Backups and a completed Nexus before any mind is counted, the Longevity
   section's Uploaded Minds row reads None yet, and its hover explains the wait on the census; at the census that first
   counts a mind the row shows the figures instead, never both. In the Nexus's breakdown each of the eight lines reads
   Output by Hosted Minds or Inputs by Hosted Minds, and in the research speed tooltip the cancel reads Empty Hosting,
   with Hosted Minds and Hosting links to Mind Hosting: check that the links render (no raw brackets) and open the
   concept, and that Uploaded Minds opens from the rows' hovers and How It Works.
7. **The Devout (switch off).** With `UM_POLITICS` on and regenerated, the Devout lose 3 approval while the minds pass 1%
   of people and minds; off (the default) nothing shows.
8. **Who owns the levels (owner: read the line).** Once a game under Full, `debug.log` has `TE_INFO um_nexus_ownership`
   with the `self`, `country` and `private` fractions of a Nexus's levels. The owner expects national ownership by
   default; a high `self` or `private` share says the profit of a full Nexus goes to its staff or to investors instead.
9. **Staff.** The method's staff are fixed: under Full an empty Nexus owes wages on no revenue, cuts pay and lays off
   staff, 5% at a time, and when minds arrive re-hires slowly, so a filling Nexus runs below its output for a while.
   Watch an empty Nexus's employment and its staff's radicals; scaling its employment with the minds would take the
   engine's `building_employment_<type>_mult` (registered) at the utilisation − 1, a follow-up not built.
10. **A civil war.** A Mind Backups country under Full whose rebels win: at its next yearly census the winner's Uploaded Minds
    row shows the nation's pool (not an empty one), and Empty Hosting is on its research tooltip from the day of the win.
11. **A level just built.** The construction hook refreshes a Nexus the site has just rebuilt; if the new building's
    modifier sums don't exist yet in that block, it reads no other bonuses, and for up to a month the Nexus runs without
    them offset (an empty one makes its bonuses' share of its goods) until the next monthly refresh corrects it.
12. **Rebels' Nexus.** During a civil war a Nexus the rebels hold makes nothing (they host no minds), and its research line
    runs uncancelled (they have no census of the pool) until the war ends.

## Participation in the game's units (2026-10-20)

The census's participation rates are in the game's units: the historical rates × 0.7 (men 0.644, women from 0.035, the
lower strata's women at least 0.14, a shortage of men up to +0.07), and the carriers' participation lines with them
(Restorative Justice +1.4% men, Rehabilitation +2.1%, the Ministries of Labour +0.35% and +0.7% a level, Community
Service +0.7%, Mandatory Minimums −0.7%, the Trade Unions' two traits +1.4%). The hidden `WORKFORCE_SCALE` (0.7) that
converted the census's target is gone, so the target, W and the workforce the pops are set to don't move; the panel's
rates and at-work share read about 0.7 of what they did. Parental Leave's upkeep reads the women's rate over the
ceiling and doesn't move either. Offline the harness and the golden show it exact (the PR body); no self-check, since
the engine reads no new fact.

1. **Paris (or any capital), Full, a running game.** The Workforce row's result is about what the pops show: Paris
   read working age 0.985 × at work 0.977 = 96% against pops at 67% (base 0.25 + Census: Workforce 0.424) before; now
   its at-work term and result are 0.7 of those (0.985 × 0.684 = 67%), the pops' figure once Census: Workforce has
   reached its aim. An old save's state reads the old units until its next census step. The hover's men's rate reads about 64% and women's below it.
2. **Nothing else moves (Full).** Census: Workforce (`w=` on option r's `TE_DEMOG_WF` line), `census_target=` and
   `set=` read as on `main` in the same save at the same date; the pension bill and the Family Policy expense line
   (Parental Leave) as well.
3. **The law and trait tooltips.** Restorative Justice shows "Census: Men at Work +1.4%", Rehabilitation-Focused +2.1%,
   the Pro-Capital Ministry of Labour "Census: People at Work +0.7%" a level; option p's self-checks
   `workforce_amendment_type` and `workforce_ig_trait_type` read `expected` at the new sizes (the laws' 0.014 or
   0.021, an amendment ±0.007) and 0.014, and still say OK.

## No re-seed on a big move; the province line; Dynastic Wealth's growth sample (2026-10-20)

The owner's call of 2026-10-20: a census no longer seeds a state again when its people move more than a quarter in a
year (in the 2057 EU game that rule fired 8 times in 4 months, every time on migration, and threw away each state's
year). Any move now goes through the step's booking: up to 5% in or 3% out of each class and sex by the profile, the
rest flat over everyone as whole families. Dynastic Wealth's ownership shock drops the same rule, and r > g's
growth average takes each year's growth in log points (a fall and its recovery cancel; the hovers show it as a
compound annual rate) and replaces its ±10 clamp on each year with a skip: a year in which the country gained or lost
states and its GDP moved more than a tenth, or a GDP of 0 or below, takes no growth sample and re-bases the GDP. Both
Dynastic Wealth changes run under every Demographics rule. The engine has no merge or split on-action, so a
`TE_INFO` line reports when a state's provinces change.
`test_demographics_territory.py`, `test_demographics_wc_shocks.py` and
`test_demographics_registry.py` (`test_a_big_move_is_stepped_and_booked_as_migration`) run the script. No self-check: the
province count is the base game's own form (`occupation_values.txt` counts a state's provinces with `every_province` in
a script value), Grand Monuments' `gm_occupation_read` is a self-check of the same read (not yet read OK), and the
line gives no verdict.

1. **The province line (Full or Display only; read `debug.log`).** Watch for `TE_INFO demog_province_change` after a
   war that splits or rejoins a state region: a peace that hands over part of a region, a revolt that takes part of a
   state, and the end of that revolt. Each line gives `provinces=old->new`, `people=` (the last census's -> now), the
   owner's tag and the state's name. A merge reads as provinces and people rising together in the surviving state. A
   split reads as provinces and people falling together in the state that keeps the old record, since the piece's
   pops leave with it; the piece is a new state with no census and seeds. So a fall in both is a split to report, not
   emigration. One province more in an unincorporated state (a colony growing) prints nothing; any other change
   prints, so a colony that gains two provinces between counts shows a line with a small change in people: leave
   those out. If merges happen, the census books the joined state's people as immigrants at the state's own structure
   (flat beyond the caps) and keeps the year's births and deaths: report whether its pyramid looks plausible the year
   after. If no line other than a colony's ever appears, the engine doesn't merge or split states in play. If none
   appears even after a revolt that took part of a state, the count may read 0:
   `scripts/analysis/save_country_probe.py --states` on a save shows each state's `te_dg_provinces`, which should be
   its province count, not 0.
2. **A big move keeps the year (Full or Display only).** A state whose people grow or fall by more than a quarter in a
   year (the EU's Kars, Ecuador, Canary Islands in the 2057 game; a refugee wave) still shows births and deaths per
   1,000 and its trend arrows the census after, and its Net Migration row is the move; its pyramid keeps its shape,
   with the inflow spread over every age beyond the caps, rather than jumping to the equilibrium shape.
3. **Return on Capital after a conquest (any rule, the banking rule on).** At the country's first yearly pulse after it
   gains or loses a state and its GDP jumps more than 10% (or a GDP was 0), the growth figure in the Return on Capital
   hover stays where it was; at the next, it moves by a fifth of that year's growth on the new territory. A year that
   only founds a colony state moves it as any year does. The hover's figure is a compound annual rate. From an average
   of 0, a same-territory +20% year shows about +3.7%, and a crash and its recovery to the same GDP nearly cancel: a
   −50% year then a +100% year show about +2.8% (+12% before the log average).

## The safeguards pass: medicine, floors and the life table's tail (2026-10-20)

The owner's calls of 2026-10-20 (`docs/systems/mod_systems/demographics.md` § The safeguards pass): chronic treatment to 0.99 with
Genetic Engineering (0.05), Molecular Assemblers and Biological Immortality (0.12 each); no floor on a cause's laws factor
but 0 (was 0.2); no ceiling on crowding's infection term (was +50%); the means' cap 1 (was 0.95); the life tables' open
last interval, so late e0 runs into the thousands; the display capped at "over 10,000". `test_demographics_life_tail`,
`test_demographics_model`, `test_demographics_late` and the registry's twins hold script and model together. No new
engine fact (script values and locals as the tables already use), so no self-check. What only the game can show:

1. **Late e0 in the thousands (Full or Display only, a late save).** A state with Biological Immortality and its people
   in care reads a life expectancy in the hundreds or thousands (the harness's rich state about 1,700; its women's and
   men's figures and e65 alike), where it read 100+ before. A state before the late game reads what it read before, to
   the decimal (its hover's last census figure is the check, after one count). The country's figure is the states'
   average weighted by people, so one late state can lift it far: that is the figure, not a fault.
2. **The display cap.** Where any figure passes 10,000 (`TE_DEMOG_CENSUS` lines' `e0=`; the pool must die at under 10
   per 100,000 a year), the reading says "over 10,000", the states list "10K+", the hovers "over 10,000" for that
   figure alone. Below 10,000 every one shows the number.
3. **The states list's column.** The 56-pixel Life column shows a tenth of a year below 999.95, whole years from there
   (1,709), and 10K+ from 9,999.5, so no figure rounds up past its branch: check a four-digit figure isn't cut
   (`test_demographics_layout` holds the edges, 999.95 and 9,999.5, to the width).
4. **The history chart (my call: the axis follows the data).** Since 2026-11-14 the axis fits the figures below 100
   too (the last section of this file); what follows is the check as written on 2026-10-20. Until a figure past 100 is
   recorded the Life Expectancy chart's axis is 0-100, as before; once one is, the axis runs to the largest bar (at most 10,000), so the years before
   the late game shrink to slivers. The owner judges whether that reads well, against the alternative of a fixed 0-100
   axis whose late bars are all full. A bar over 10,000 stops at the top and its hover says "Its bar stops at 10,000". On an
   old save the axis reads 100 until the next census sets it (`te_demog_hist_e0_axis_shown` falls back while
   `te_dg_h_e0_max` is missing), and `debug.log` has no variable-not-found line for it with the chart open.
5. **Chronic deaths fall at era 12 (Full or Display only).** The technologies' tooltips show Treatment of Chronic Disease
   +5% on Genetic Engineering and +12% on Molecular Assemblers and on Biological Immortality. Each lifts the target at
   once; the state's chronic factor follows as medicine spreads. With all six a rich state's Chronic Illness hover reads
   medicine ×(1 − access × 0.99), and the pie's chronic slice shrinks. A release build (the census inputs commented out)
   shows none of the three lines.
6. **Accidents and violence below 0.2 (Full or Display only).** In a late state with Mind Backups, Mental Health
   Awareness and the police laws, the Accidents and Violence hover's laws factor reads about ×0.10 where it read ×0.20,
   and its deaths fall a few percent; under Full the deaths floor (`RATE_TOTAL_MIN`) may bind a little more.
7. **Crowding and the means.** Île-de-France's (or the most crowded state's) Infection and Hunger hover shows crowding
   ×2.0 where it read ×1.5. A rich, literate state with the Pill and Family Limitation reads Means up to 100%.

## The census's rates down to the engine's floor (2026-10-20)

The owner's call: the census's birth and death terms go down to the engine's own per-pop floor, a total of −1 (until
then −0.8), and lose their ceilings (M's +3, the step's scales' −0.9 and +4). Everything here is under Full; Display
only and Disabled are unchanged. `docs/systems/mod_systems/demographics.md` § Phase 2 step 4 ("The floor"). The owner's 2057 EU
game is the test: continue its last save on this build, run a year or two, and compare with the 2057-11-01 figures.

1. **Late deaths at the census's rate.** In the late EU states the mod held at −0.8 (about 260 of them, 1.9 billion
   people), deaths per 1,000 fall from about 2.2 to the census's own, about 1.0 (the Basque Country, Tuscany, East
   Switzerland). The Causes of Death section's Deaths Added on Top falls from ×2.2–×5.0 to near ×1 and leaves red; its
   hover no longer names the floor in those states. Worldwide that is about 2.3 million fewer deaths a year.
2. **Option n.** On a late capital: `read_d=` near −0.95 (it was −0.8), `clamped=0` and `clamp_d=0`, and `dz=` near
   0 (it was +1.3 on average, and +4, the old cap, in four EU states).
3. **No pop at 0 that shouldn't be.** A rich pop's mortality tooltip in a late state shows the census's lines summing
   to above −100% (it dies at the treated's rate at least); a plain pop's total sits just above −100%.
4. **Births.** Late states' births are unchanged (their totals average −0.55; the floor never bound for births).
5. **A famine in the late game.** Where severe starvation hits a late state, Deaths Added on Top can now read ×10 or
   more (there is no cap); the Causes of Death pie stays whole and its shares add up (no slice negative or past
   100%), and `debug.log` has no script error from `te_demog_cause_deaths_store` or `te_demog_lx_cause_deaths`.
6. **The self-check.** Grep `debug.log` for `rate_below_measured` (the Self-checks table): the continued 2057 save is
   the likeliest place for its line: a late state arms at its first step on this build and is read at its second. No
   line is no verdict.
7. **The wealth line in the walk.** A late state with the census's wealth slope (option u's `slope=` negative), or any
   state under Private Health Insurance: dz (option n) and the Net Migration row no longer carry the line's deaths.
   Before this build the walk left the line out, so dz read about 0.3 high at the slope's bound and the residual booked
   the gap as immigrants. Before the late game nothing moves unless Private Health Insurance's line is in force; under
   Display only that line moves the census's own figures (its residual), never the game's.
8. **A state line of −100% deaths or more** (an event modifier; none in the base game; option n shows the read): the
   census adds nothing more, its term stays 0, and the state's next count keeps its last own death rate
   (`te_dg_cdr_model`), since the year's ring had too few deaths to read it back.

## The owner's follow-ups (2026-10-20)

The hyperinflation crisis's Dynastic Wealth shock (every Demographics rule), no cap on the Inequality effect, the
Old Southwest and Florida in the 1836 frontier, a note on the state's Deaths Added on Top hover under Private Health
Insurance and all six chronic carriers in the health bill (the last four under Full only, the frontier also under
Display only). `docs/systems/mod_systems/demographics.md` § Demographics. `test_demographics_wc_shocks.py`,
`test_demographics_resettle.py`, `test_demographics_rate_floor.py` and `test_demographics_model.py` pin the script. No
new engine fact, so no self-check: the shock is the banking crash's `te_demog_wc_shock` in an event's `immediate`, and
the note's scripted GUI reads the owner's law as the panel's other state-scope GUIs do.

1. **The hyperinflation shock (any rule, the banking rule on).** In the console, `event te_inflation.1` on your country
   (or let a country's inflation reach 50%): every state's Dynastic Wealth falls 5 at once (the state subtab's
   score, the History chart's bars), and the national figure follows. Each option's tooltip says so: the reform's
   "falls by 5 more", dollarisation's "takes nothing more", riding it out's "falls by 5 again" if the crisis returns.
   Take the currency reform: every state falls 5 more. Ride it out with inflation still at 50% or more: 24 months later
   the crisis fires again and takes another 5. Nothing in `debug.log` from `te_demog_wc_shock` or
   `te_inh_apply_concentration_modifiers`.
2. **The Inequality effect has no cap (Full).** A state whose shown Gini is above 0.65 lists Census: Inequality above
   +10% radicals from movements: +15% at 0.75 (play-test item 6 of "Dynastic Wealth's remaining shocks").
3. **The Old Southwest and Florida (Display only or Full, a new 1836 game).** Mississippi, Alabama, Louisiana and the
   US's Florida open with more men than women aged 20-59 (about 127, 114, 134 and 144 per 100) and, under Full, Census:
   More Men; Georgia, Kentucky and Ohio open as before (item 1 of "Internal Resettlement in the census, and the US
   frontier").
4. **The Private Health Insurance note (Full).** Enact Private Health Insurance and wait for a state's next count: its
   Demographics subtab's Deaths Added on Top hover ends with a line saying that under the law the richest can die at no
   rate at all and then show as a negative line of their own. Without the law the line is gone. The Population panel's
   Demographics tab's hover has no split and no note. In a rich late state under the law, the other effects on some of
   its people can read below ×1 while the whole state's reads high by the same amount: that is the edge the note
   describes, accepted by the owner.
5. **The health bill's six technologies (Full).** A late-game country with Genetic Engineering, Molecular Assemblers or
   Biological Immortality: the Health Need row's hover gives "treating chronic illness" 5% higher for each (up to +30%
   with all six), and the Ministry of Health's institution cost moves by as much.

## The state's Modifiers section (2026-10-21)

The owner's request: the standing modifiers the census gives a state move out of the state panel's modifier rows and into
a Modifiers section on the state's Demographics subtab, as the Dynastic Wealth six moved to their tile. Nine of
them: Census: Inequality, Youth Bulge, Fewer Men, More Men, the Longevity Gap, Metropolis, Dispersed Towns, Primate City
and Provincial Neglect. `docs/systems/mod_systems/demographics.md`, item 6 of its opening list. `test_hidden_state_modifiers.py`
and `test_demographics_layout.py` pin the script and the markup. No new engine fact, so no self-check; what only the
game shows is below.

1. **The section (Full).** Open a state's Demographics subtab: Modifiers follows Wealth and comes before How Demographics
   Works, open by default. A state with none reads "The census has put no modifiers on this state." A rich industrial
   state (Gini above 0.45) lists Census: Inequality with its icon; the country's largest city lists Primate City and the
   other states Provincial Neglect (a country of three states or more, a primate share above 25%); a state whose largest
   city holds more than 40% of its urban people lists Metropolis, and one below 20% lists Dispersed Towns. Hover a row:
   the tooltip is the modifier's own, with its effects at the strength the state has now.
2. **Gone from the rows (Full).** The same state's modifier row over its picture, and the condensed view's box, show none
   of the nine. Tourism and pollution still hide as before. Check the condensed view with a state that has Inequality and
   no modifier the rows show: the box must fade out, not leave an empty frame; with one the rows do show, the box stays. Each
   row's name filter is now a 65-deep `Or` chain (it was 56); if a row shows every modifier again, or `debug.log`
   logs a GUI parse error for `states_panel.gui`, the depth is the first suspect.
3. **What stays in the rows.** Plan a New Capital (Full): the new capital's Planned Capital modifier is in the state's
   modifier row with its time left, and not in the Modifiers section. An event wave's option modifier (The Demographic
   Dividend) is in the rows too.
4. **Rows and counts agree.** Add or remove one (let a state's Gini cross 0.45, or its young adults fall below 18% of
   its people): at the next yearly count the row appears in or goes from the Modifiers section, and "none" shows when
   the last goes. `debug.log` has no `FetchData failed` from `TimedModifier` or `gui_state_demog_modifier_count`.
5. **The one edge.** Under Full with Inequality showing on a state, switch the rule to Disabled in game: the subtab goes,
   and the modifier stays on the state, hidden from the rows, until its next yearly pulse takes it off (the effect still
   applies for up to a year). Display only keeps the subtab, so there the section just reads "none" after the pulse.

## Public goods: the health, school and IP laws' Dynastic Wealth lines (2026-10-21)

An eighth term on Dynastic Wealth's target (`docs/systems/mod_systems/demographics.md` § Dynastic Wealth, "Public goods"):
Private Health Insurance, Private Schools, Terakoya and Traditional IP Protection +5, Strict IP Protection +10, Public
Health Insurance and Public Schools −5. It is a script-only country type read with `modifier:`, like the economic laws'
term, so no engine fact is new. Offline the sums and the wiring are tested; the game shows the rest.

1. **The tooltips.** Each of the seven laws shows "Dynastic Wealth: Public Goods" with its value (+5, +10 or −5),
   the type's hover gives its description, and `debug.log` holds no `Unknown modifier type` for it. Terakoya, Japan's
   variant of Private Schools, reads +5 like its parent.
2. **The bar (any rule).** The Demographics tab's Wealth section lists a Public Goods bar between Economic Laws and Return
   on Capital, and a state's Wealth subtab lists the same. Enact Private Health Insurance, Private Schools and Strict IP
   Protection (the console): +20; Public Health Insurance and Public Schools: −10. The hover names the laws.
3. **The shown target.** With the three private laws enacted, the Inheritance group's "heading for" figure rises at once
   by the term's change since the last yearly refresh (Traditional IP Protection to Strict: +5), and a state's score drifts
   toward it by 3% of the gap a year.
4. **1836's start.** Read an 1836 save: any country that opens on a private or public health or school law should read a
   Public Goods bar of ±5 or ±10, and the national figure should have moved no more than that from before this change.
   This is the one thing nobody has measured (the repository holds no start history); if many countries sit at the same
   sign, re-centre the values rather than the start.
5. **`debug.log`:** no error from `te_demog_wc_public_term` or `te_demog_wc_national`.

## Slavery's Dynastic Wealth line (2026-10-21)

A ninth term on the target: Colonial Slavery, Legacy Slavery and Debt Slavery +10, Slave Trade +5, Slavery Banned 0
(`docs/systems/mod_systems/demographics.md` § Dynastic Wealth, "Slavery"). The same wiring as Public Goods (above), so no new
engine fact; the line is flat and national, so it counts the law in force and not the slaves.

1. **The tooltips.** The four laws show "Dynastic Wealth: Slavery" with +5 or +10, and Slavery Banned shows nothing.
   `debug.log` holds no `Unknown modifier type` for it.
2. **The bar (any rule).** The Demographics tab's Wealth section and a state's Wealth subtab list a Slavery bar between Public
   Goods and Return on Capital, and its hover names the four laws. Enact Debt Slavery (the console): +10; Slave Trade: +5;
   Slavery Banned: the bar reads 0.
3. **1836's start.** Countries that open under a slavery law (read an 1836 save; the USA, Brazil and several others do) show a
   Slavery bar of +5 or +10, and their national figure should not have moved by more than that. If it looks too heavy for a
   country with few slaves, the line wants weighting by the state's slaves (`mod_systems/demographics.md` says what that takes).
4. **Closing the trade and abolition.** A country that moves from Slave Trade to Legacy Slavery gains 5 on every state's
   target at once (the "heading for" figure), and one that then moves to Slavery Banned loses 10; the scores follow by 3% of
   the gap a year.

## The inheritance laws' Dynastic Wealth line (2026-10-21)

The inheritance law and its amendments now carry their part of the target as a line,
`country_wealth_concentration_inheritance_add`, where #822 read them with `has_law` and `has_amendment`; until now only
each law's on-enact text named its figure (`docs/systems/mod_systems/inheritance.md` § Inheritance). The values are the old targets less 50, so no figure moves. A
script-only country type on an amendment read with `modifier:` is vanilla's own pattern (Reinstated Fueros'
`country_two_spains_conservative_drift_add`, Tradition of Free Elections' `country_forbid_electoral_fraud_bool`), so no
engine fact is new.

1. **The tooltips.** Primogeniture & Entail shows "Dynastic Wealth: Inheritance Law +30", Freedom of Testation +10,
   Forced Heirship −25, State as Universal Heir and Possession by Use −50; Customary Inheritance shows nothing. The
   amendments show it too: Estate Duties −30, the Birthright Endowment −20, Perpetual Dynastic Trusts +30, Undivided Farm
   Succession +10. The type's hover gives its description, the laws' on-enact texts no longer name a number, and
   `debug.log` holds no `Unknown modifier type` for it.
2. **No figure moves (any rule).** The Inheritance group's "heading for" figure and the Demographics tab's Inheritance Law
   bar read as before: a Primogeniture country +30, with Estate Duties 0; a Forced Heirship country with Estate Duties
   −50, not −55 (the term is held to 50 either way). Take Estate Duties through its petition (`event amendment_petition_events.17` on a Primogeniture country with
   Political Agitation): the bar and the "heading for" figure fall by 30 within a day.
3. **`debug.log`:** no error from `te_inh_law_amendment_target`.

## Resettlement events load again; Metropolis without the Financial District (#1096, 2026-10-21)

`resettlement.6`'s second option passed a `{ }` block as `te_demog_note_kills`'s argument, which the engine can't
take: it lost the file's brace count and dropped every event after it (`resettlement.7`, `.8`, `.9`, `.20`). The
argument is now a script value, `resettlement_famine_dead`. The Metropolis modifier's Financial District throughput
is gone: the type isn't registered, and a Financial District produces nothing for throughput to scale.

1. **`error.log` at load:** no `te_demog_note_kills failed for unknown arguments: value, max`, no `Unexpected token`
   or `Inconsistent effect scopes` in `events/resettlement_events.txt`, no `Event } is orphaned` in `debug.log`, and no
   `Unknown modifier type: building_financial_district_throughput_add`.
2. **The events fire.** No `Event not found!` for `resettlement.7`, `.8`, `.9` or `.20` (`resettlement_effects.txt`
   lines 596, 720, 802 and 806). A coercive programme five years old rolls A Petition to Return (`resettlement.7`).
3. **The famine's dead (Display only or Full).** Item 5 of *Internal Resettlement in the census* above: the settlements'
   famine (`resettlement.6`, second option) shows its 5,000 farmers, or the state's farmers if fewer, in the Killed
   slice the year after.
4. **The Metropolis hover (Full).** A Metropolis state's modifier and the urban pattern's hover name the Urban Center's
   throughput alone.

## Causes of Death: the deaths on top counted under their causes (owner, 2026-10-22)

The deaths the engine adds on top of the census under Full (famine, pollution, devastation, dangerous work, events)
count under their own causes instead of an Added on Top slice. Each engine mortality line on top carries a tag at its
value naming its cause; the pops' own lines are read by cause in the walk. Each natural cause's multiplier takes its
own share of the deaths on top, so the ring places pollution's on the old and famine's on children; devastation's dead
join the war dead, civilians of every age. The self-check `cause_tags_read` is in the table above.

1. **No Added on Top slice.** Full, any country: the Causes of Death pie and legend have seven slices, no Added on Top
   row, on the country tab and the state subtab. The war slice reads War, Devastation.
2. **A polluted state.** Full, an industrial state with heavy pollution, from its second count: the Chronic Illness row's
   hover says how many of its deaths the game's effects added on top, naming pollution; the pie's chronic share is
   higher than a clean neighbour's of the same age structure.
3. **A devastated state.** A state fought over for a year: the War and Devastation row counts civilians beside any war
   dead ("of them civilians"), and its hover's figure is about devastation's share of the state's deaths.
4. **A famine.** A state in severe starvation: Infection and Hunger's hover names severe starvation among what the game
   added; the state's infant deaths rise more than its deaths at 70.
5. **The deaths row.** The state's Deaths per 1,000 hover, under Full, gives the census's own rate against the game's
   (×), and the floor's red note where the census had no base rate left to take off.
6. **A tagged modifier's tooltip.** A plague or famine event modifier shows "Counted in Causes of Death under
   Infection and Hunger" beside its mortality line, at the same value; Pollution Impact shows Chronic Illness at the
   pollution line's value.
7. **The history chart.** A save from before this build: its older years keep their Added on Top layer (and the
   year's hover lists it); the years after show none.

## Stronger demographic effects (2026-10-22)

The effects design (`docs/superpowers/specs/2026-10-22-demographic-effects-impact-design.md`): Dynastic Wealth
(every rule setting) and the census's Inequality, urban pattern, metropolitan share, sex balance and youth bulge (Full),
now worth about one vanilla law at their reference and rising past it. No self-check: every field is a registered type
on a modifier with a multiplier, and the bubble line rests on the banking cycle's own scaled script-only modifiers
(`scripting_best_practices.md`).

1. **The tooltips show the new figures.** Any rule: a state's Dynastic Wealth tile lists Concentrated Property at
   up to +20% investment, political strength from wealth +20%, qualifications −20%, education access −10% (at a score
   of 80); a Forced Heirship country (France) shows Dispersed Property with no investment line. Full: the Urban
   Pattern, Settlement, sex balance and Youth hovers give the new sizes.
2. **Past the reference.** A state at a score of 90 or more carries Concentrated Property at more than its full size
   (the multiplier above 100%); a primate country past 50% primacy shows Primate City above 100%.
3. **The bubble line.** A country whose banking cycle runs, with a national figure of 80: the Banking dashboard's
   next-month bubble range reads about 0.3 more than its other sources (Dispersed Wealth at 20: 0.4 less).
4. **Land Reform.** A land-hungry farm state with the Land Reform movement present: the movement's support breakdown
   names Land Hunger, and the field's description reads (not a raw key).
5. **Socialist and labor support.** Full, a late state with a Gini above 0.70: the socialist and labor movements'
   support names Census: Inequality.
6. **Cultural minority support.** Full, a primate country with a minority-culture province: Provincial Neglect there
   lifts its Cultural Minority Movement.
7. **Metropolitan Crowding.** Full, a Metropolis state: the new modifier stays out of the state's rows but shows in
   Migration Crowding's breakdown at 10% at a share of 60; Metropolis itself shows the other three lines.
8. **Fewer Men after a great war.** Full, a country that lost a twentieth of its men: the women's rights movement's
   support rises in the hardest-hit states, by up to 25% at 80 men per 100 women.
9. **Primate City's fade** (Phase 0): in a late game, the primate city's Migration Crowding hover. Crowding near its
   ceiling would argue for fading Primate City's upside with development (the spec's Phase 3).
10. **Primate countries past full strength.** Full, 1836: the save readout (`puerto rico_1836_01_20.v3`) puts 41 of
    the 66 countries with an urban pattern past full primacy strength (23 at 1–1.5×, 18 at 1.5–2×; about 93 M
    people), where the old curve capped 47 of them at 1×. The worst (Kandy, Chile, Tidore, Brunei) give their
    provinces Provincial Neglect turmoil of about +28% and their capital about +37% Urban Center throughput. Check
    those countries stay governable; the levers are a lower cap than 2 on the primacy strength, or the reference back
    toward 60%.
11. **Observer run to about 1950.** AI stability and law paths under the stronger Dynastic Wealth (AI Britain's
    reforms slower under more aristocratic clout, historically right until 1911), and the worst radicals and turmoil
    stacks (`demographics_harness.py effects SAVE`; an ordinary save works).

## The Leading Cause of Death's icons and the Famine pip (2026-10-22)

The Leading Cause of Death cell shows a headstone until deaths by cause are first counted, then the leading cause's own
icon, one for each of the pie's seven causes (`demographics_gui_icons.md`). The History charts' Famine pip is an amber
bowl in place of vanilla's goods-shortage box.

1. **Before the first count.** A new game, on the country tab and a state's subtab: the cell shows the headstone and
   reads Next count, and `error.log` and `debug.log` have no line about `te_dg_dc_lead` (the hidden cause icons read
   it; their container's visible waits for the count).
2. **The cause's icon.** After the first count, on both: the icon is the cause the reading names (Infection beside the
   virus, and so on). A state whose leading cause differs from its country's shows its own.
3. **No overlap.** At most one icon in the cell at once, never the headstone under a cause's icon.
4. **The Famine pip.** A country that had a famine year: its pip over the year's bars and in the key reads as an amber
   bowl at 10 px, distinct from the War and event pips.

## The History pips' lane and the War and event pips (2026-10-22)

Each History chart keeps a 36 px lane above its bars for the pips (the frame 132 tall, the bars' 96 px at its foot),
so a pip no longer covers the top of a bar. The War pip is a pair of red crossed swords, the event pip a blue disc with
a white dot; all three pips have a dark rim.

1. **The lane.** A census history with war, famine and event years, at 5, 20 and 100 years: the pips sit above the
   bars, never on them, in their three rows, and a bar at the chart's maximum reaches the top of the bars' area, not the
   frame's.
2. **Labels and axis.** Each chart's top and bottom axis labels still line up with the bars' top and foot, and Net
   Migration's zero line still runs through the middle of its bars.
3. **Drawn outside the column.** The pips are placed above their column (negative positions); if they don't show at
   all, the engine clips a child to its parent, and the lane needs the pips moved into the plot's own box.
4. **The key.** The key above the charts shows the same three pips at the same sizes.

## The census's inputs with the rule off (2026-10-24)

Under Disabled, every census-only modifier's name ends in a grey "(Demographics off)" and its hover in a note that no
census runs (`te_demog_custom_loc.txt`, through the `te_demog_census_off_name` entry in the name). The
name has no scope of its own, so the call goes through `GetPlayer`, as vanilla's `concept_enactment_phase_ingame_added`
does; no modifier name in vanilla or the mod has used it before.

1. **Disabled.** A new game with the rule on Disabled: Vulcanization's tooltip reads "Contraception (Demographics
   off)", the tag grey and one space after the name, and the line's hover ends in "The Demographics game
   rule is off, so no census runs and this does nothing." Since 2026-12-16 the whole name is grey, "Contraception"
   as well as the tag (`te_demog_census_off_open` opens `#grey` in one data call, the tag closes it in another); if
   only the tag is grey, or the name shows a stray `#grey` or `#!`, the engine parses each call's text on its own:
   fall back to the tag's own `#grey … #!` and leave the name plain. The Medical Outreach decree (Spread of Medicine) and Public
   Health Insurance (Health Care Access) read the same. Longevity Care Banned, a boolean, shows the tag after its name.
2. **Full and Display only.** The same tooltips with no tag and no note, and no trailing space before a colon on the
   Nation tab's census rows (Rural Exemption from the Birth Limit).
3. **German or Spanish.** With the game in German, the name is the translation with "(Demografie aus)" after it, not the
   English name.
4. **The log.** `error.log` has no `not valid for 'te_demog_census_off_name'` or `_desc` burst (the Banking Cycle title's
   `GetPlayer.GetCustom` writes one, `docs/audits/open_issues.md` L11). If it does, or the tag shows a raw key, the
   fallback is the release's: comment the lines out of a build that ships with the census off
   (`scripts/release/comment_out_census_inputs.py`), and take the calls back out of the loc. The 2026-10-27 08:03
   launch logged one such burst, before its save had loaded: the Pollution Impact loading tip, with no player. The
   calls are guarded since (§ Modifier names with no player).

## The Workforce Ratio lines under Full (2026-10-24)

Under Full, the two moved Workforce Ratio families name what the census does with them instead
(`te_demog_wf_replaced_name`, `te_demog_wf_womens_name` and `te_demog_wf_womens_desc` in `te_demog_custom_loc.txt`), by
the same `GetPlayer.GetCustom` call as the section above. The women's-work family's name is the call alone, so it reads
women's work first (owner, 2026-10-25).

1. **Full.** Old Age Pension's institution effects read "Workforce Ratio (replaced by the census)", all of it grey,
   with the value plain white rather than green (2026-12-16);
   Women's Suffrage reads "Women’s Work" (no parenthesis since 2026-10-25), and the line's description, where the
   game shows one (the Nation tab row's tooltip), starts "How far women's rights" and names +35%, not a raw
   `ScriptValue` call. The Nation tab's women's-work row reads "Women’s Work: …".
2. **Display only and Disabled.** The same tooltips read plain "Workforce Ratio", with no trailing space, and the
   women's-work description starts with the base game's "The ratio of Workforce to Dependents". If the name is blank
   or a raw key here, the macro in `te_demog_wf_plain` doesn't expand through custom loc: write the vanilla name's text
   into the key instead.
3. **The log.** As above: no `not valid for 'te_demog_wf_` burst in `error.log`.

## The birth and death lines under Full (2026-10-25)

Under Full, the moved birth and mortality lines on laws, technologies and institutions keep their vanilla names with a
grey "(Demographics)" after them (`te_demog_line_name` in `te_demog_custom_loc.txt`; owner, 2026-10-25).

1. **Full.** Women's Suffrage reads "Birth Rate (Demographics)"; Public Health Insurance's institution effects read
   "Mortality (Demographics)". In German, the base game's own name for Birth Rate, then "(Demografie)".
2. **Display only and Disabled.** The same lines read plain "Birth Rate" and "Mortality".
3. **Unmoved lines.** A state's own birth rate and mortality tooltips, and pops' lines such as severe starvation, keep
   vanilla's names: only the moved types carry the tag.
4. **The log.** As above: no `not valid for 'te_demog_line_name'` burst in `error.log`.

## Log triage 2026-10-25 (night)

The owner's new 1836 game under Full (from 17:29, to about 1877) printed these verdicts.

- **`metro_world_market_hub`: the trigger is fine, the check's premise was wrong.** `hubs=234 port_states=241
  hubs_without_port=100 ports_not_hub=107 countries=285`. The base game places a market area's hub in its best-scoring
  state: ten a Port level, one per 100,000 GDP, 100 for the market capital (`WORLD_MARKET_HUB_SCORE_*`). So a market
  capital without a Port is often the hub, and 100 hubs without one is the engine's placement, not a bad read. The check
  no longer requires every hub to have a Port; it prints the count and asks for no more hubs than countries instead.
  The gateway term therefore lands on many portless market capitals, which also take the Capital term. **Owner's call
  (2026-10-25):** keep the hub and rename the bar, from Port or Finance to Trade and Finance; its hover no longer calls
  the hub a port. Check: the Settlement row's hover lists Trade and Finance, and a hub without a Port takes its +30.
- **`unemployment_rate_read`: a false BROKEN.** `read=0.000 walk=0.070` on 8 January 1836: the engine hadn't computed
  any unemployment yet. `unemployment_share_read` read OK in the same game a fortnight later (`read=0.048
  per_people=0.048`, Mecklenburg-Strelitz). The check now arms only once the engine's figure is above 0.
- **`workforce_follows_target`: BROKEN, the verdict item 4 above waited for.** `engine_at_landing=0.257 set=0.287
  engine=0.265` in 1842: in five census years the engine covered 0.008 of a 0.030 move (half was 0.015). The engine's
  own pull is slow, so a state's workers trail the census's figures for years. No script change (the row's fallback);
  the Workforce row's hover shows the gap.
- OK: `primate_state_flag`, `pop_workforce_read` (0.249), `workforce_ratio_scale`, `famine_reserves_absorbed`,
  `working_conditions_read`, `malaria_trait_read`, `fl_neighbours_read`, `neighbouring_state_reads`,
  `cause_deaths_estimate`, `cause_tags_read`.

## The ring's 300 years and the pyramid past 85 (issue #1075, 2026-10-27)

No self-check: every read the build makes is proven (`modulo` on the census year, as the open slot's; the GUI's
`Multiply_CFixedPoint`, `SelectLocalization` in a text and `GreaterThanOrEqualTo_CFixedPoint` on a stored variable).
`mod_systems/demographics.md` § The ring's 300 years has the design.

1. **A save from before, re-filed**: retired with the script's re-filing (#1429). Vanilla 1.15 loads no save of mod
   1.2.0, the only release on the 150-year ring.
2. **The rows past 85** (any rule). In a late save on 1.15 (2050 or later; the 2057 France game was on 1.14), a
   long-lived state's subtab and its country's tab draw rows past 85 in 85+'s place (85–99, 100–124 and up, the
   highest labelled "N+"), each bar per five years of age; the hover gives the people in the row and says how the bar
   is drawn. The Biological button's view splits by biological age, with fewer rows. No "Failed to fetch variable" line in
   `error.log` with the pyramid open on a split state and an unsplit one.
3. **An ordinary pyramid.** A new 1836 game, and a 2000 save: every pyramid ends at 85+ as before, with the outline
   on it.
4. **Cost.** The benchmark (`event te_debug_demog.1`, option d) in the 2057 save and in an 1836 game: a plain state's
   step costs about 30% more statements than before in the test interpreter (16,200 to 20,900, nobody past 150);
   a late state with people past 150 up to twice the occupied slots. The issue's estimate was a few percent of a
   month's tick at worst.
5. **Save size.** The 2057 save as plain text before and after a year: up to about 300 more ring variables and a few
   dozen row variables in each state with people past 150.

## Modifier names with no player (log triage 2026-10-27)

Every name that reaches Demographics' custom loc (the census inputs' "(Demographics off)", the moved Workforce Ratio
and birth and death lines, Women's Work) now calls it as
`[SelectLocalization(GetPlayer.IsValid,'<entry>_ingame','<plain key>')]`, vanilla's guard for loading-tip text. The
08:03 launch on 2026-10-27 showed why: before the save loaded, the Pollution Impact loading tip listed
`state_region_pollution_health`'s lines, and its three census lines logged `Object of type 'country' is not valid for
'te_demog_census_off_name'` (and `_desc`, `te_demog_wf_replaced_name`): 1,980 lines in three seconds. No self-check:
loc can't run one.

1. **An observer.** Start an observer game, open a law tooltip with a census line (Restorative Justice: Deaths from
   Violence and Accidents, Census: Men at Work) and the Pollution Impact concept. The names read plain, with no tag and no raw
   `_ingame` key, and `error.log` has no `not valid for 'te_demog` line and no line naming `IsValid`.
2. **The loading screen.** On a load whose tip is Pollution Impact ("Show me another tip!" rolls a new one), the effects
   list reads plain, and `error.log` has no `jomini_custom_text.h:91` line for a `te_demog` entry.
3. **In game, unchanged.** § The census's inputs with the rule off items 1–3, and the Workforce Ratio and birth and
   death lines' tags under Full, read as before.

Fallback: if `GetPlayer.IsValid` logs or a name shows the raw `_ingame` key, put the bare calls back (the burst is
cosmetic) and register the loading-tip burst in `docs/audits/mod_known_noise.md`.

## The GUI and localization audit (2026-10-27)

The Demographics slice of the audit (`docs/audits/gui_audit/demog_nation_window.md`, DEM-1 to DEM-8, and #1202's loc
fixes). Offline: `test_demographics_layout.py` (the link rows' widths, the lists' builder and markup),
`test_demographics_registry.py` (`test_the_youth_and_metropolis_lists`, the fertility wording), the GUI lint and the
audits. Nothing here rests on an engine fact a script can check, so there is no self-check: these are GUI reads.

1. **Children per Woman (Display only or Full, both hosts).** The hover is the title, one line, the capital's (the
   state's) terms, then "Mean age at childbirth: 29.4" and, where any are stored, the share of births to women of 50
   and over; "after the next count" in a census from before mean age was stored. No sentence points at "the figures
   above". The model's text is in How → Children per Woman.
2. **How Demographics Works (both hosts).** Work and Retirement and Longevity sit after Causes of Death, each with
   its notes. The Work note's last paragraph splices three rules: the fighting-age one prints the 1836 reference as a
   percentage (it reads `GetPlayer`, so check it on the state subtab too), then the youth-bulge and sex-balance
   rules.
3. **The trimmed hovers.** Pension Age, Workforce, Pension Bill, Fighting-Age Men, Youth, Sex Balance, Longevity
   Care, Longevity Gap, Biological Age, Backed Up and Uploaded Minds each show a title, a line and their figures, and
   none ends in a blank line. The held-back switches still show their grey "Not applied yet" lines where a switch is
   off.
4. **The Youth list (Full or Display only, a country with a youth bulge).** Under the Youth row, up to ten rows,
   strongest first: the state's name and "26% aged 20–29, strength 80%", no elision at 17. The count in the Youth
   row's hover matches the rows (up to ten). A click opens the state on its Demographics subtab (as the States table's
   rows do: note the tab it lands on), hovering highlights the state, a right click opens its menu, and the hover is
   the state's Youth Bulge tooltip with the click note.
5. **The Metropolises list.** Under Where People Live's Metropolises row, its states, largest share first, with
   "61% in its largest city". The row's count is live and the list is drawn at the country census, so a state that
   crossed 60% this year can be counted before it is listed: note it if the two disagree for longer than a year.
6. **Every named state opens.** The three largest cities' rows are buttons like the States table's ("1.2M urban
   people"); Most and Least Concentrated have a goto arrow in their right-hand slot that opens that state. Nothing
   logs `Failed to fetch variable` for `te_dg_wc_top` or `te_dg_wc_bottom` while the Wealth section is open (the
   arrows' datacontext sits under the rows' gate).
7. **Small points.** The Gini cell's hover drops "A dash means…" once a Gini shows. The youth-bulge and more-men
   lines print their radicals and turmoil figures in red, and the state's lines name the modifier its Modifiers
   section lists.
8. **The pension buttons (#1202, Full under Old Age Pension).** Each button's hover prints its interest groups'
   reactions as the static modifier's own coloured lines (`GetStaticModifier('te_demog_pension_pos_*').GetDesc`),
   then its failing conditions and its effect. Standard's says no group reacts.
9. **The greyed tab.** Before the first census (a country released mid-game), the Population panel's Demographics
   tab is greyed with "#b Demographics#!", "Not open yet. It opens once:" and the census line ticked or crossed.

## The Census Data window's Demographics tab (2026-10-31)

The Census Data window (vanilla's pop browser, `gui/pop_browser_panel.gui`) gains a strip over it: Pops, vanilla's
window, and Demographics, the census of whichever country the window shows (§ The Census Data window in
`docs/systems/mod_systems/demographics.md`). For it the country's sections read the `Country` in their context instead of
`GetPlayer`, which the Population panel's tab now relies on too. Offline: `test_demographics_census_window.py` (the
override against vanilla's file, the strip, no `GetPlayer` or "our" in what the sections reach, the controls),
`test_demographics_layout.py` (the three columns) and the GUI lint. These are GUI reads, with no engine fact a script
can check, so there is no self-check.

1. **The Population panel's tab is unchanged (Full).** Every section shows the player's figures as before, every
   hover renders (no raw `[Country...]` text, no blank tooltip), and `debug.log` has no `wanted context of type
   'Country'` or `Failed to fetch variable` lines while the tab is open. This is the change's main risk: the tab now
   reads the window's `AccessPlayer` context where it read the global `GetPlayer`.
2. **The strip (Full or Display only).** The Population panel's Census Data button opens the window with two tabs
   centred over it, Pops selected; vanilla's filters, charts and table are as before. Demographics shows the census
   in three columns that scroll; Pops brings vanilla's window back. The window reopens on the tab last chosen. With
   the rule Disabled there is no strip and the window is vanilla's.
3. **Another country.** Open a foreign country's Census Data window ("French Census Data"): its Demographics tab
   shows France's figures, not the player's (compare its overview with France's own Population panel figures, the
   population and the capital's name in the Causes of Death hovers). Its Work and Retirement section has no pension
   buttons or their grey notes, its Family Policy rows no buttons, and the columns stay aligned.
4. **What only a played country has.** For an AI country the pyramid draws no pale outline and its legend says the
   outline is drawn only for played countries; a minor power's History charts each say the census keeps a yearly
   record only for played countries and major powers; a major power's show its record.
5. **A state row.** Clicking a state in the window's States, Where People Live or Wealth rows opens that state on its
   Demographics subtab (note whether the Census Data window stays open behind it).
6. **The greyed tab.** For a country released mid-game, before its first census, Demographics is greyed and its hover
   says it opens with the country's first census.
7. **Wealth's strata incomes (added 2026-10-31).** In the window, Wealth shows the Gini and no Lower, Middle or Upper
   income cells, for the player's country and another alike; the Population panel's tab still shows all four. With the
   window's Demographics tab open, `debug.log` has no `PopsOverviewPanel` lines. The first build logged nine a frame
   there, about 40,000 across debug.log and error.log in two minutes, from those three cells. Note whether the Gini
   cell, now alone in its row at the left, reads as intended or wants centring.

## RejoovenEsense's longevity care (2026-10-31)

RejoovenEsense, a biotechnology company that unlocks with Biological Immortality, carries the census's market reach
(+10 levels of wealth, half Unrestricted Augmentation's 20) on its prosperity bonus, and its flagship, the RejoovenEsense
Compound, carries the census's rejuvenation (+2% a year, workforce-scaled) on its own state. Both are script-only state
types a country modifier carries to the states, which item 15 of § Phase 3: the late game proved for the laws, so there
is no self-check. Offline: `prestige_good_roster_audit`, `loc_coverage_audit` and `test_demographics_cause_tags.py` (its
chronic illness tags).

1. **The tooltips.** The company's prosperity bonus shows "Longevity Care Market Reach +10" and the Compound's method
   "Rejuvenation +2%", neither a raw key, each hover giving its description.
2. **The read (Full, late game).** In a country with Biological Immortality and the company prosperous, option u's
   `reach=` reads 10 more than the laws give (30 under Unrestricted Augmentation) and `threshold=` 10 lower; in the
   Compound's state, fully staffed, `pull=` reads 0.05 (immortality's 0.03 and the Compound's 0.02). When the bonus
   lapses (prosperity below 75), `reach=` drops back by 10.
3. **The logos (icon batch 8).** In the companies panel and on the flagships, RejoovenEsense shows an hourglass with a
   green sprout growing from its sand, and InGen a mosquito in a disc of amber, each in the bronze emblem frame, not
   the labeled PLACEHOLDER cards they had before.

## Largest Cities (2026-11-03)

Where People Live lists the country's largest towns by name, above the three states the game's city ranking puts
first, renamed Largest Urban States (§ Largest Cities in `docs/systems/mod_systems/demographics.md`). The names come from
the five hub accessors, and `GetMineHubName` is used nowhere in vanilla, so the first check is that every kind of town
prints a name. Offline: `test_demographics_towns.py` (the generator, each state's order, the country's merge, the rows)
and the GUI lint, which warns that four of the five accessors are unproven in a `.gui`. The names are GUI reads with no
engine fact a script can check, so there is no self-check.

1. **Every kind of town prints a name (Full or Display only).** From the game's start (the start's census fills the
   list, before any state has a settlement share, from the share's target), in a country with many states (the USA,
   Russia), open the Population panel's Demographics tab and press Show More. Each row shows a town
   name, the state's name and a figure, and the hover names the town again with its kind ("the port town of …"). Look
   for at least one capital, one port and one mining town; a state with a large mining or farming workforce is where a
   mining or farming town leads. No row shows `HUB_NAME_`, an empty name or a raw `[State...]`. If one does, note the
   kind and the state: a mining town printing nothing means `GetMineHubName` doesn't exist in the GUI, and the
   fallback is the state's name for that kind in `gen_demog_towns.py`'s `KINDS`.
2. **The figures look plausible.** In 1836 the capital of each state should lead its towns (Helsingfors in Uusimaa,
   Stockholm in Svealand) except in a state of mines, farms or forests with few urban jobs. Ten rows of a large country
   should mix capitals and second towns: a big state's port can outrank a small state's capital. Compare a row's people
   with the state's urban people and its Settlement share on its subtab: the largest town holds that share of them
   (in the first year, the share's target, the figure the tooltip says it is heading for). A state with no mines lists
   no mining town.
3. **Show All.** The button shows once a fourth town is listed, opens the list to ten and closes it to three, and the
   Population panel's tab and the National Info window share the setting.
4. **Another country.** National Info's Demographics tab for a foreign country lists its own towns, and clicking a row
   opens that state. Then take or release a state the list names: until the next census the row keeps its town and
   figure from the old owner's count, and `error.log` shows no failed `Var` read (the rows read the list's country,
   not the state's owner).
5. **Known, not a bug.** A town keeps the map's name after a player renames it, as every hub accessor does. A state
   split between two countries gives both owners its hub names.

## The runaway tripwire (2026-11-06)

The first 1.15 observer game reached 1923 with East Bengal (state 16, owned by Bengal, the "Revolutionary East India"
that won the Dominion of India's civil war in February 1917) holding some 9×10¹⁵ people. Every census sum there wraps at
the script's fixed-point limit, so the census can't count the state any more. Bengal's own census history already read
a life expectancy of 0.5 and a net migration of −4,513 per 1,000 in its first sample, 1917, and the game kept no earlier
save, so the onset is undated. Sindh (F48) held 1.19 billion people in 1922, still in range, and showed the failure mode
once a state is that large: crowding of 60–90 drives infection past the infants' death cap, life expectancy falls to
0.5, the model's death rate turns negative, and the deaths term sits at its floor, so the engine kills nobody there. In
the years the saves cover the census was cutting East Bengal's births, not raising them; what took the state from tens
of millions to around 10¹⁵ came before 1917.

`TE_SELF_CHECK BROKEN demog_runaway` (the Self-checks table) is the instrument for the next run. Offline:
`test_demographics_runaway_check.py` runs it on the saves' figures.

1. **Run an observer game under Full past 1930** and grep `debug.log` for `demog_runaway`. Copy any line out at once
   (the log rolls over in minutes in a long run). A line with `why=3`, `4`, `5` or `6` in a state of normal size is the
   onset itself; record its year, the state, its owner and the figures, and keep the autosave from that year. If the
   line has rolled away, the save still has it: `save_country_probe.py --states --var '^te_dg_chk_runaway'` lists every
   state that tripped, with the code and the census year (`te_dg_chk_runaway_year`).
2. **No line at all** is the expected result: the trigger may be rare (one state in one game so far).
3. **The guards are built** (#1476, 2026-11-06), each at the tripwire's bound for the same sign, so a sane game meets
   none: the census clears its terms when its own figures are out of range (people's sum wrapped or over 500 million,
   life expectancy under 5, a model rate below 0), crowding's infection factor stops at a pull of 5, and the births
   term at +10. A line with `guard=` is a state the census handed to the engine's own rates. Check in the next saves
   that it stops running away: its Census: Births and Census: Deaths lines gone from its birth rate and mortality
   tooltips (`te_dg_mb` absent, `te_dg_rate_guard` set), its Laws and Institutions lines back within a month, and its
   people no longer growing many times over. A state that keeps running away with no census term is the engine's
   own, not the census's: bring both lines to the owner.
4. **A `guard=` line in a state of normal size** (`why=4` or `8`) is the guard acting on a state that hadn't run away
   yet: the census's model has collapsed there. Note the state's crowding, standard of living and medicine; that is the
   onset the guards stopped.
5. **Sign 5 skips a census whose rise is mostly arrivals** (#1500, owner 2026-11-12). The first 1.15 observer game
   past 2015 logged one line, `why=5` in Witu's Amhara in 2018, and its 2017–2021 autosaves held the mark on eight
   states, tripped from 1913 to 2018. Seven read sane in those saves (people steady, life expectancy 41 to 58); the
   eighth, Hereroland, had emptied (no people). Saves and logs: `/mnt/d/vic3te-data/demog-runaway-sign5-2026-11-07/`.
   The three trips with a surviving line were each a year of arrivals: Amhara 2018 (a merge, net migration 1,051,054
   of a 1,032,549 rise), Sachsen 1859 (a merge, 2,453,762 of 2,464,737; sane again by 1867) and Nauru 1907 (no
   province change, 17,437 of 17,910, from one person). The year's births and deaths were counted against a base the
   arrivals swamped, so the rates read near 0 and the deaths term floored for that census. Sign 5 now stands aside
   where net migration is three quarters or more of a rise in people (those three read 0.97 to 1.02). A runaway's own
   rise is births and too few deaths, so it is skipped only where arrivals are three times its natural increase, and
   the skip sets no mark: the next census reads the state afresh. **To check**: an observer game's `why=5` lines
   (and `te_dg_chk_runaway = 5` marks in its saves) should be rare, and each should read its `mig=` under three
   quarters of `people` − `prev`. A sane state still tripping on sign 5 means the skip isn't enough: reopen #1500 (its other options were two
   censuses running, or the floor in the model). Six of its sane states had no surviving line, so this can happen.
   **2026-12-13: it did, with no migration.** The owner's game logged `why=5` in West Indies (D71) in 1959 with
   `mig=0`, a rise of 925 people and `md=-1.011`; the 1961 autosave has it sane (586,070 people, life expectancy 52.5,
   `te_dg_md` −0.976, the clamp let go), and four other states sit at `te_dg_md` −0.95 or below. #1500 is reopened with
   the figures (evidence in `/mnt/d/vic3te-data/demog-runaway-sign5-2026-12-13/`). **Resolved the same day: the
   floor alone is no longer a sign.** The floor binds where mild hunger's line alone kills more than the model's rate
   (or a state line takes the read past −1), and a floored state then dies at the model's rate or above it, never
   below: West Indies died at 19.99 per 1,000 in 1959 and 16.3 in the floored window after it. Sindh's road to the
   floor, a model death rate below 0, has been the guards' since #1476 (guard 3, why 8). Sign 5 now needs the window
   a step measured (not a seed's, which writes no deaths) to have run at the floor (`te_dg_ed_clamp_d` 1) and killed
   under 5 per 1,000, uploaded minds counted, at a life expectancy under 60; the migration skip stays. At the floor a
   state dies at the model's rate or above, so deaths under 5 mean a model rate under 5: a late game's long lives can
   reach that sanely, and no sane life table under 60 can. **To check in a late game** (past the longevity
   technologies): no `why=5` line in a state with life expectancy of 60 or more, which the bound leaves out by design. **To check**: no `why=5` line in a sane state. A `why=5` line now
   is a floor at which plain pops die at 0: read the state's `te_dg_os_d` (a state line past −1) and its pops' hunger
   in the next save, and bring it to the owner.
6. **First `why=7`: Ingria, 1977** (the owner's 1.15.2 USA game, 2026-11-19). `state=Sankt-Peterburg owner=RUS
   people=196594 prev=3995797 provinces=30 mig=6985682 mb=10.000 cbr=839.64 cdr=6369.36 e0=42.46`. Russia's capital
   took a 25-warhead Leadership salvo in 1977 (the owner). Each warhead booked a tenth of `state_population` as known
   dead, but that figure doesn't fall until the next tick and the salvo lands in one effect, so all 25 booked a tenth
   of 4 million, about 10 million in all, while the kills compounded to about 3.8 million. The census took the other
   6 to 7 million for arrivals, and the year's rates pinned its births term at the ceiling. Fixed: the strikes book
   from the day's running figure (`nd_strike_people_before`/`_after`, `extra_effects.txt`). **To check** (Full, a
   salvo of several warheads on one state): the state's next census reads a net migration near 0, not millions, and
   no `demog_runaway` line; `nuclear_weapon_events`' death figures fall warhead by warhead. Ingria itself keeps the bad
   year in its books, and the 1978 census made it worse: 197,774 to 19,852 people (`te_dg_mb` 5.3, `te_dg_md` 9.1,
   net migration −134,293; the 1979.4.1 autosave). The 1977 rates it carried (840 births and 6,369 deaths per 1,000)
   are the year's events over the survivors, so any strike that kills most of a state blows them up, booked rightly
   or not; the over-booking fix does not cover it. Proposed to the owner: a guard for a census year whose known
   kills are a large share of the people, handing that state to the engine's rates as the #1476 guards do.
   Autosaves of 1977.7 to 1978.7: `/mnt/d/vic3_triage_2026-11-19/saves/`.
7. **The fourth guard: known kills of a third or more** (owner, 2026-11-19; built from item 6's proposal;
   `demographics.md` § The census's births and deaths, the census's guards' (4)). Under Full, strike one state hard
   enough to kill a third or more of its people within one census year (item 6's salvo killed 95% of Sankt-Peterburg),
   and keep the saves either side of its next census. At that census:
   - a save after it holds `te_dg_rate_guard = 4` on the state (`save_country_probe.py --states --var
     '^te_dg_rate_guard'`), and no `te_dg_mb` or `te_dg_md`;
   - its birth rate and mortality tooltips show no Census: Births or Census: Deaths line that year, and its Laws and
     Institutions lines are back within a month;
   - no `demog_runaway` line for it, and no `te_dg_chk_runaway` set by that census (the fourth guard alone logs
     nothing);
   - the census seeded again at the people left (the lead session's addition): `te_dg_stepped = 0`, no
     `te_dg_cbr_model`, and its Demographics subtab shows no births, deaths or Killed slice for that year.
   The year after, the census steps again: Census: Births and Census: Deaths are back, its births and deaths per
   1,000 sit near its neighbours', no term is near +10 (`te_dg_mb`, `te_dg_md`), and its people don't fall by most of
   what was left, as Ingria's did in 1978. A strike that kills under a third steps as before, its dead in the Killed
   slice.
8. **First sign-3 lines since #1500: two one-province colonies swamped by arrivals** (the owner's 1.15.2 USA game,
   2026-11-19, the 1982 census). `why=3 state=Cape Colony owner=E00 people=351990 prev=18287 provinces=1 e0=42.60
   cbr=0.53 cdr=2.19 mig=346237` and `why=3 state=Swedish Gold Coast owner=SWE people=480277 prev=11553 provinces=1
   e0=36.10 cbr=0.00 cdr=0.28 mig=470116`. In both, net migration is more than the whole rise and births and deaths
   ran a natural decrease: what sign 5's skip (item 5) was built for, on sign 3, which has no skip. Neither is the
   model running away: the 1982.10 save reads both sane (life expectancy 42.6 and 36.1). Both owners are one-state
   countries just freed (`recently_decolonized`): E00 formed on 1981.12.24, and Sweden's piece passed to E03 by the
   mod's planned decolonization (`decolonization_events.401`) three minutes of play after its census. The Gold
   Coast's arrivals match Windward Coast's departures that census (D04, `mig_raw` −467,410). The mod's persecution
   pulse (`trigger_mass_migration`, 80% of a culture to the one most attractive foreign state) is ruled out there:
   D04 holds Discrimination, and the decree that also sets the flag has an AI weight of 0. So the move looks like the
   engine's own migration. No matching source was found for Cape Colony. **Owner's call:** give sign 3 the same
   arrivals skip as sign 5, or keep it as a flag on a tiny state flooded with tens of times its people. Saves:
   `/mnt/d/vic3_triage_2026-11-19/l6/saves/` (172340 = 1982.4.1 before, 173714 = 1982.10.1 after).
   A third, in the same game's 1986 census (#1933): `why=3 state=Mindanao owner=D67 people=1466401 prev=141277
   provinces=3 e0=35.18 cbr=1.71 cdr=7.36 mig=1398204`, net migration 1.06 of the rise, sane rates. **Built (#1933,
   2026-11-27): the skip.** Sign 3 now stands aside where net migration is three quarters or more of the rise, as sign
   5 does; the three lines read 1.00 to 1.06. The census's migration is what is left of the engine's own change once
   its births and deaths are counted, so a skipped tenfold year had births of a quarter of the rise at most, and a
   runaway of births still trips; the signs after 3 still read the state. If the owner would rather keep the flag on a
   flooded tiny state, reverting #1933's limit puts it back. **To check:** no `why=3` line whose `mig=` is three
   quarters of `people` − `prev` or more.

## W's lead: the census sets the pops past its aim (2026-11-07)

`workforce_follows_target` read BROKEN on 2026-10-25 (night): in five census years Braunschweig's engine figure covered
0.008 of a 0.030 move to the ratio its pops were set to. The engine's pull is its births: a pop's newborns join it at
the ratio it is set to and its dead leave at its own (the Paradox forum's "Workforce ratio drift: how fast?",
2024-08-30), so a state closes about its birth rate's share of the gap a year, 4% in 1836 and 1% in a rich country
today, where a move takes some 58 years to get half done. W now runs past its target by as much as closes half the
gap between the game's figure and the aim in a census year, at most 0.2 either way (`te_demog_workforce_lead`,
`demographics_params.WF_LEAD_HALF`), and the lead shrinks to nothing as the gap closes. The new self-check
`workforce_pull_births` reads the engine fact; `workforce_follows_target` now reads the move to the aim. Offline:
`test_demographics_work.py` (`TestWorkforceTerm`'s lead tests, the closed loop on the births' pull) and
`test_demographics_model.py`.

1. **The pull's verdict** (Full, a new 1836 game). `TE_SELF_CHECK … workforce_pull_births` within the first few census
   years: OK, `ratio` about 1 to 1.6 (Braunschweig's 0.008 against the 0.005 its births alone predict).
2. **The follows check** (Full, the same game). `TE_SELF_CHECK OK workforce_follows_target`, where it read BROKEN
   before: the capital covered half its move to `aim` within five census years, most of it in the first two.
3. **The lead in the console** (Full). Option r on a capital whose aim moved (a women's-rights law, a pension
   setting): `lead=` near +0.20 or −0.20 at the first count after the move, then falling toward 0 as `engine=` reaches
   `census_target=`, and `engine=` not passing `census_target=` by more than about 0.005.
4. **The hover** (Full). The state subtab's Workforce row: the census's aim, the game's count, and the higher (or
   lower) ratio the pops are set to, with the line on newborns; the term's part reads W, its aim and the lead past it.
   The state's workforce ratio tooltip shows Census: Workforce at W, lead included, and its description says why.
5. **Late game** (Full, a save from 2000 on, births about 10-12 per 1,000). Change the pension setting (option s ends
   the term): the state's game figure covers half its move in about six census years, not decades.
6. **What to watch.** If the engine starts a new pop (a migrant group, a new profession) at its state's set ratio, a
   lead makes it start past the aim; `workforce_pull_births` reading fast is the sign. Under about 6 births per 1,000
   the lead at its cap is still slow (half a move takes 12 years at 6 and 23 at 3); a short top-up of births and
   deaths that the census backs out of its own count, only where a state is far off, is the follow-up (owner,
   2026-11-07).

## The sweep's death rates multiplied first (#967, 2026-11-12)

The census took a cohort's survivors as people × (1 − rate ÷ 100000), which kept only the rate's whole deaths per
100,000, and the seed kept its growth power as a product cut at every age. Both now multiply first (`te_demog_age_slot`,
`te_demog_fold_slot`, `te_demog_seed_slot` and the late sweep's; `docs/systems/mod_systems/demographics.md`, "Deaths in
fixed point"). The census's deaths rise by under 1e-5 of a state's people a year, about 0.005 per 1,000. Offline:
`test_demographics_fixed_point.py` holds the sweep to the model in the engine's fixed point, and the largest product of
a seed or a step is the same as before at every population tried.

No self-check was added. The rewrite rests on no engine fact the census did not already use at a larger size: the
seed's `state_population × 100000` (owner check 3) and the step's own `te_dg_births × te_dg_nb_f` are bigger products
than a cohort × its rate. A check that the ring's total equals the state's people would pass whatever the sweep did,
since each step sets the ring's scale to the people. And a sweep gone wrong already trips two rows of the Self-checks
table: `cause_deaths_estimate` (the sweep's natural deaths against the independent estimate by cause) and
`demog_runaway`.

1. **The self-checks still read OK** (Full or Display only, a new 1836 game, a few years). `TE_SELF_CHECK OK
   cause_deaths_estimate` at the first census step of a state with 1,000 natural deaths, `fit` between 0.9 and 1.1
   as before; no `TE_SELF_CHECK BROKEN demog_runaway`.
2. **A big capital's step replays** (Full or Display only). As a country with a large capital (Great Qing in 1836),
   console option a, which replays the capital's step, then `demographics_harness.py replay debug.log`: OK, the worst
   slot error where it was (about 0.01% at 2 million people). A slot far off, or deaths of 0 or more than the people,
   would mean a product went past the range. If so, revert this change's two effect files; the old form costs 1e-5 of
   the people in deaths.
3. **A late-game capital** (Full, a save past the first ageing carrier). Option a's replay again, and the capital's
   deaths per 1,000 in the panel against the year before: the same to the first decimal.
4. **A seed** (any rule that runs the census). Console option c, which re-seeds the country's census, then the
   country's pyramid: the same shape as before the re-seed, the bars from 85 up no shorter or longer by eye.

## The history charts' axes follow their figures (2026-11-14)

Five history charts had fixed axes (Births and Deaths 0 to 60, Net Migration ±20, Children per Woman 0 to 8, Median Age
0 to 60) or a label that did not follow its axis (Life Expectancy's bars rescaled past 100 while its label still read
100). Each axis is now the largest figure the chart's samples hold, rounded up and never under a small minimum (10, or 2
for net migration and children per woman), so it shrinks to small figures as well as growing to large ones, and the
label prints it (`te_demog_history_axes`; `docs/systems/mod_systems/demographics.md`, "The history charts' axes span what
they show, and fit it"). Offline: `test_demographics_chart_axes.py`.

No self-check was added: the script's pieces are each in use elsewhere (`ceiling = yes` after a divide in the Strategic
Reserve's steppers, an expression for a progressbar's `min` in vanilla's market panel, a script value printed by
`raw_text` in the Solar System rows). What only the game shows is how the charts read.

1. **A new 1836 game** (Full or Display only, two censuses). The five charts fill their frames where they sat low
   before: for a typical country the labels read about 40 (births and deaths), +2 and -2 or a little more (net
   migration), 40 (life expectancy), 6 (children per woman) and 25 (median age), each a round number at or just above
   its tallest bar, at both sizes (the panel's and the full-screen viewer's). The other three charts keep their fixed
   labels (100%, 1, 100).
2. **A late game** (a save where life expectancy is over 100, or a median age over 60). After one census the Life
   Expectancy chart's label reads a round number at or above its tallest bar (130 for 123.4), no bar is cut off at
   the top, and Median Age's does the same; Children per Woman draws on 2 or 3, not 8.
3. **Net Migration's lower half.** A year of net emigration hangs from the zero line to its length against the axis,
   the label below reads the same number as the label above with a minus, and a positive year draws nothing below
   the line. This is the one bar whose `min` is an expression. Its small minimum (2 per 1,000) is the one to judge:
   a country with almost no migration should read as flat, not as noise.
4. **An old save.** Loaded before its first census under this version, the charts draw on their old fixed axes (60,
   ±20, 100, 8, 60: `te_demog_hist_<axis>_axis_unset`), `debug.log` has no variable-not-found line for
   `te_dg_h_*_max` with the History section open, and within a year each tracked country's axes are set and the
   charts change scale once. A save from between 2026-10-20 and this version holds life expectancy's axis already,
   at 100 or more, until that census.
5. **Another country's charts** (the Census Data window's Demographics tab, a country with a longer life than the
   player's). Its charts draw on its own axes, not the player's, so two countries' charts no longer share a scale:
   read the labels when comparing.
6. **One extreme year** (my call: one axis for all three ranges). A war year whose deaths pass the other years' lifts
   the Births and Deaths axis for as long as that year is in the store, in the 5-year and 20-year views too, where
   the year itself may be out of sight. The owner judges whether that reads well, against an axis for each range.
7. **A falling axis** (my call). The axis is read again at each census, so it can step down from one year to the
   next as an old high year leaves the 100-year store, and every bar grows at once. Rare; say if it reads as a jump
   in the figures.

## The Healthcare principles in the census (2026-11-14)

The Healthcare power bloc ladder carries census inputs and a discount on the Family Policy measures' money upkeep
(`docs/systems/mod_systems/demographics.md`, "The Healthcare principles"). Offline: `test_healthcare_principles.py`
pins the ladder and `test_demographics_measures.py` the discount. No self-check was added: script-read state types
already sit in principles' `member_modifier` and `institution_modifier` (Cultural Plurality V), and script reads a
country type off a principle too (`country_cultural_pull_add`, Cultural Hegemony's pull).

1. **The tooltips** (any rule). A Healthcare tier's tooltip lists Health Care Access and Mortality with one decimal
   (0.5% at tiers I and II, 1.5% at V), a level of the Ministry of Health. The three health laws' own lines read with
   one decimal too (3.0%, 6.0%, 10.0%); if they read wrong, set `decimals = 0` back on `state_health_care_access_add`
   and `state_demog_absorbed_mortality_mult` and make the ladder's steps whole percents.
2. **Access** (Full). In a bloc with Healthcare, a member's incorporated state under a health law: the Causes of Death
   section's Health Care Access heads for 40% + the law's line + the principle's, each times the Ministry of Health's
   level, and closes on it faster from tier II (`TE_DEMOG_MODS`' `diff=` higher by 0.05, 0.10 from tier IV). If access
   doesn't move, a principle's `institution_modifier` doesn't reach a state's read of a script-only type: carry access
   flat in `member_modifier` instead (2.5, 5 and 7.5 points).
3. **Outside Full** (Display only or Disabled). The same state's mortality tooltip lists Laws and Institutions lower
   by the principle's absorbed line within a month of the bloc taking the principle.
4. **Family Policy** (Full). With Child Allowance running in a member of a tier III bloc, the row's running cost is
   10% under what it reads outside the bloc, and the budget's Family Policy row follows at the next yearly pulse.
5. **Malaria** (any rule). A member without Malaria Prevention owning a malarial state at tier III: the state's Local
   Climate tooltip shows its malaria part eased by a quarter; under Full its infection hover's Malaria line shrinks.
6. **Healthcare Aid** (Full, then Disabled). A recipient's state heads for 10 points more Health Care Access, with no
   health system too, its infection hover's treatment heads 10 points higher, and its mortality tooltip shows no line from the article; with the rule off, Laws and
   Institutions is 5% lower, as the article's own line was.

## The sex balance at all ages (2026-11-23)

The pyramid section (the Population panel's tab, the Census Data window's and the state subtab) shows Sex Balance,
All Ages under Sex Balance, Ages 20 to 59: men per 100 women of every age, read live from the census's bands
(`te_demog_state_sex_balance_all`, `te_demog_country_sex_balance_all`). The States section's row hover and the Map
Room's Sex Balance hover add the same figure. Offline: `test_demographics_registry.py`'s
`test_the_all_ages_sex_balance_is_the_rings` holds it to the ring. Nothing in the census reads it.

1. **The rows** (any rule but Disabled). On an 1836 save, the country's and a state's all-ages row read a point or
   two above the 20-59 one (the model's 1836 seeds: Britain 96.8 against 95.0, France 95.9 against 94.5; the young
   are many and more boys are born), with no arrow, and its hover has no "last census". An old
   save shows it at once, with no error.log line about a missing variable. If a row reads 0, the bands' prefix in the
   value is wrong for that scope.
2. **The hovers.** A row of the States section and a state on the Sex Balance map each list both figures.

## Left from #1046: four things only the game shows (2026-11-27)

Four items of #1046 (what was left of #894) wait on a game, not on script; each is from #1046, and each says what a
result would change. The harness's Impact of Institutions and the technology hook's limit stay on the issue.

1. **Private Health Insurance's floor (Full), from #1046.** The census applies the law's wealth line (−0.002 a wealth
   level for each level of the health institution, on the on-top family) on its own pair, Census: Deaths by Wealth, at its
   share of the bare curve, and never below −0.005 a wealth level (`te_demog_k_wealth_line_floor`, owner option b: a
   wealth-99 pop dies at no less than half the census's rate). Before the late game (no wealth slope), raise the
   institution a level at a time from 1 to 4 and wait for a state's census step after each: `te_dg_w` (a save, or the
   state's mortality tooltip's Census: Deaths by Wealth) grows from level 1 to 2 (−0.002, −0.004 × the census's share),
   reaches the floor at level 3 (−0.005, where the line would be −0.006), and level 4 reads the same as 3. A line that
   keeps growing past level 3 means the floor isn't read; one that doesn't move from level 1 means the law's line
   doesn't reach the on-top family.
2. **Severe starvation at food security 0, from #1046.** The walk's severe-starvation ladder takes each step's middle
   (`_starvation_buckets(severe=True)`), so its bottom step reads 0.9375 where the engine's starvation value is 1.0 at
   exactly 0. Keep monthly saves through a famine deep enough that a state's pops reach food security 0: if most of
   its starving pops sit at exactly 0 (the save's `food_security={ starvation= }` at 1), the census books about 6%
   too few of their famine deaths, and a step at exactly 0 belongs in the ladder; if few do, leave it.
3. **The year after a famine, from #1046.** The census nets mild starvation in its term M at each step (yearly at
   normal speed), so when a famine ends between steps the term stays netted until the next one: an earlier run read births and deaths
   terms 0.2 to 0.4 off for a year after a famine, and the walk booked severe deaths a step or two after the famine's
   record ended (Japan 1886, East India 1880–81). In the next game with a famine, read the state's `te_dg_md` and
   `te_dg_mb` (option n, or the monthly saves) for the year after it ends. Still off by 0.2 or more: re-net M monthly
   in starving states (no on-action fires on a change in starvation), the fix #1046 proposed.
4. **Laws and Institutions, named once (outside Full), from #1046.** Outside Full a laborer's mortality tooltip can
   show two or three lines all named "Laws and Institutions": the general pair (`te_demog_line_deaths_*`), its class's
   (`te_demog_line_laborers_deaths_*`) and the wealth pair (`te_demog_line_wealth_deaths_*`). If they confuse in
   play, name the class and wealth pairs apart (their loc keys beside the general pair's). The law and technology
   hooks already refresh the pairs at once and again a day later (`te_demog_events.4`, then `te_demog_events.5` with
   `days = 1`, since a delayed state event never runs), so a pair that has not followed a law by the next day
   (item 2 of "Phase 2 step 1: the interfaces") is not the event's timing: bring it to the owner.

## Public health (#2234, 2026-12-02)

Infection gains a factor, 1 − the state's public-health share, from Modern Sewerage (0.03) and Pasteurization (0.40)
in proportion to the urban share up to 60% (`docs/systems/mod_systems/demographics.md`, "Public health"). Offline:
`test_demographics_registry.py` holds the script to the model (`TestPublicHealthDriftScript`, the public factor in
`TestCauseFactorsScript`), and `test_demographics_modifiers.py` the two carriers. No self-check: the type is read
with `modifier:` like the census's other script-only state types.

1. **The hover** (Full). A state whose owner holds Pasteurization: the Causes of Death infection row's hover lists
   Public health between Medicine and the standard of living, ×1.00 → a lower target the year Pasteurization lands,
   the arrow closing about 5% of the gap a year. A rural state's target cuts less than a town state's.
2. **An old save** (Full). A save from before #2234 loads with the line at ×1.00 (no stored share); a state whose owner
   holds Pasteurization shows the arrow to its target (×1.00 → about ×0.7) until its next yearly census, which sets
   the line to the target at once; no error.log line about `te_dg_ph`.
3. **The technologies' tooltips** (any rule). Modern Sewerage and Pasteurization list Public Health (3% and 40%);
   with the census off the name carries the "census only" tag.
4. **The 1836–1900 gate run** (Full, observer, normal speed). The world multiple stays inside ×1.40–1.65
   (`demographics_observer_report.py --saves`); the offline bound puts the change at +0.7% at most. Record when AI
   Britain researches Pasteurization: the Romans game had it between 1882 and 1927, and the fit assumed history's
   pace.
5. **The rule off and on** (Full, then Disabled across a state's yearly pulse, then Full). The reseed keeps the
   state's public-health share: its hover line reads as before, arrow and all, and doesn't jump to the target.

## Access caps, reach and early safety (#2234 stage 3, 2026-12-02)

Charity Hospitals and Private Health Insurance give 6 and 8 points of health-care access a Ministry of Health level;
access stops at 80% under Charity Hospitals or No Health System and 90% under Private. Infection's medicine reaches past
access as far as Modern Vaccines' line (0.25) times literacy. Dynamite, Electrical Generation and Steel Railway Cars
prevent a fifth of work deaths, and Knowledge Economy's work line is 0.05 (`docs/systems/mod_systems/demographics.md`,
"Access", "Reach", "Modern safety"). Offline: `test_demographics_registry.py` holds the cap and reach to the model
(`TestAccessCapScript`, `test_reach_matches_the_model`), `test_demographics_modifiers.py` the carriers. No self-check:
`has_law_or_variant` and `modifier:` reads, as elsewhere in the census. No health law has a variant today, so the cap's
variant read is the registry's alone (`test_a_variant_of_public_reaches_everyone`).

1. **The cap in the hover** (Full). Under Charity Hospitals at Ministry of Health level 7 or more, the Health Care
   Access hover's "The most the health law allows" reads 80%, and "Where it is heading" stops there while markets,
   charity and the law add up to more. Enact Public Health Insurance: the cap reads 100%.
2. **Reach** (Full). After Modern Vaccines, the infection row's Medicine factor falls at the next yearly count by
   more in a literate state than in an illiterate one with the same access; the hover's lore names Reach of Medicine.
   An old save's states read medicine without reach until their next count; no error.log line about `te_dg_in_reach`.
3. **The tooltips** (any rule). Modern Vaccines lists Reach of Medicine 25%; Dynamite, Electrical Generation and Steel
   Railway Cars list work safety 7%, 7% and 6%; Knowledge Economy 5%. With the census off each carries the "census
   only" tag.
4. **The observer run to 1980** (Full, observer). France and Britain about 53M and 56M in 1976 (#2234's complaint:
   about 30M); life expectancy in the West about 66 in 1950 and 70 or more by 1980
   (`demographics_observer_report.py --saves`, its 1950 and 1980 columns). The 1836–1900 world multiple stays inside
   ×1.40–1.65; the offline bounds put stages 2 and 3 together at +1% at most.

## A Report on Social Insurance (#2234 stage 4, 2026-12-02)

`te_demog_wave.11`, under Full: once any country has researched Antibiotics, a country under No Health System or
Charity Hospitals that knows Pharmaceuticals hears it a chance in five a year, at once when a neighbor or bloc partner's
infants die two-thirds as often or less, or as a war whose dead passed a twentieth of its men of fighting age ends; ten
years after it fired it can come again (`docs/systems/mod_systems/demographics.md`, "A Report on Social Insurance").
Offline: `test_demographics_wave.py`'s `TestHealthReport`, `test_enact_law.py`'s call sites. No new self-check: its
options pass their laws through `te_enact_law_checked`, whose `TE_SELF_CHECK OK|BROKEN enact_law` already covers
`enact_law` (`docs/testing/vanilla-1-15-playtest.md`, "Panels and systems").

1. **The greyed options** (console: `event te_debug_demog.1`, option w, then "A Report on Social Insurance"). On a
   country without Pharmaceuticals both insurance options show, greyed, with the technology crossed; on one with it both
   are offered, and the one the country already holds is greyed. Taking either passes the law that day (the Laws panel),
   with each interest group's approval for a law change; one being enacted in the health group is cancelled first.
2. **Shelving.** The default option puts Social Insurance Shelved (-5 approval, fading) on each interest group whose
   stance on either insurance law is above neutral, and on no other; its tooltip says a new report can come no sooner
   than ten years on.
3. **The descriptions.** Fired by the console, the behind variant shows where a neighbor qualifies, else the plain one. After a war that killed a twentieth of the men of
   fighting age ends (a long war in an observer run), the war's variant shows. Where a
   neighbor's infants die two-thirds as often or less, the behind variant names it, with both figures per thousand
   (ours the larger). A war that also brings the Baby Boom sends the report fourteen days after it, still with the
   war's variant.
4. **The observer run to 1980** (Full, observer): `te_dg_hr_open` set within a year of the first country's Antibiotics;
   most of the 20 largest AI economies on Public or Private Health Insurance by about 1960 (the owner's 2/3, to be
   tuned here); no country hears the report twice within ten years. A count of the countries under each health law in
   1950, 1960 and 1980 (`demographics_observer_report.py --saves`, or the saves' laws) is what to bring back.

## The treatment rows (#2234's follow-up, 2026-12-02)

The Causes of Death section shows the three treatments under Health Care Access: on a state's subtab each stored
treatment, "now → target" while it moves, and on the country's tab its states' figures weighted by their people.
Offline: `test_demographics_registry.py`'s `TestCausesSection` (the rows, their gates and the chronic hover's laws) and
the moving values' test, `test_demographics_cause_deaths.py`'s weighted treatments. No self-check: the rows read
figures the census already stores.

1. **The state's rows.** Under Health Care Access: Infection Treatment, Chronic Illness Treatment and Childbirth
   Treatment, in the legend's order, labels unclipped in the 250-wide column. A state still catching up (a newly
   researched medical technology, or Medical Outreach) shows "now → target"; a state caught up shows the figure alone.
2. **The country's rows.** The same three under the country's access, no arrow, once a count has run since the update
   (an older save shows them from its next count). Each figure lies between its states' and leans to the populous ones.
3. **The hovers.** Each state hover names its cause, the pace (the same share of the gap as access's hover), and what
   raises it: medical technology, and for chronic illness the augmentation laws but No Augmentation and Human Purity.

## The History charts' war pip: war dead past 1 in 100,000 (owner's play-test note, 2026-12-04)

The war pip over a History year read the census's War and Devastation slice, so devastation in any state, whatever its
cause, marked the year; in a large country that was most years, at peace too. Now a calendar year is marked only when
the country's war dead that year (the rise in the dead of all its wars, and the Spacers the Space Forces book as war
dead) pass 1 in 100,000 of its people (`te_demog_hist_war_mark_share`). Offline: `test_demographics_war_pip.py` runs
the count in the census's interpreter. No self-check: the count reads the same war dead the census already shares out.

1. **Peace.** A large tracked country at peace for some years, with devastation somewhere (an old war's, Violent
   Hostility's or a weapons accident's): no war pip over those years, while the Causes of Death pie and the War Dead map
   still show devastation's dead.
2. **A war.** The same country in a war with real fighting: a war pip over each calendar year with battles, set during
   the year (hover the bar: "war dead"), including a year in which the war began after the country's census day.
3. **A token war.** A war joined with almost no fighting (a few hundred dead in a country of tens of millions): no pip.
4. **The key's hover.** The key's War Dead hover reads the new text: 1 in 100,000, soldiers and Spacers, and why
   devastation doesn't count.

## A state gone from the country's lists (#2392, 2026-12-04)

The census drew the Demographics tab's lists of states once a year, so a state lost, merged or split since stayed on
them. In the owner's 2029 game Byzantium's part of Yemen merged into Arabia's between January and April, and until the
autumn census its rows in the Youth and Metropolis lists read NULL_STATE: hundreds of `has_variable` errors a second
while the tab was open. Now each country's monthly pulse draws every list again from the states it holds, with the
Youth row's count, and a row whose state is not valid hides until then (`State.IsValid`). Offline:
`test_demographics_registry.py`'s `test_the_month_drops_a_state_gone_since_the_census`, `test_demographics_layout.py`'s
`ListedStatesTest` and `test_demographics_towns.py`'s `test_a_slot_whose_state_is_gone_hides`. No self-check: the
monthly draw is the census's own, which dropped this entry in the owner's game; whether `State.IsValid` reads false
for a destroyed state's entry is unread, and item 1 reads it.

1. **A merged state, before the month's draw.** Lose a state that is on the Youth or Metropolises list (or in the States
   table or Largest Cities) to a country that already holds part of its region, so the engine merges the two. Pause
   that day and open the country's Demographics tab: no blank row in any list, and while it is open debug.log and
   error.log gain no `Scoped object of type 'state' is not valid (State NULL_STATE` line from a `te_demog_*` script
   value. A blank row means `State.IsValid` reads true for the dead entry; the month's draw still removes it.
2. **The month's draw.** A month later the lost state is on no list, and the Youth hover's count matches its rows
   (past ten, the rows stop at ten).
3. **A whole state ceded** (to a country with no part of its region, or released): it stays listed with its own
   figures until the month's draw, then leaves the lists.
4. **A state gained**: a conquered state that had a census under its old owner joins the lists at the month's draw,
   before the next country census.

## The young adults' causes of death (#2281, 2026-12-17)

The 1836 schedules now give people between 5 and 45 more infection and less chronic illness and violence, and medicine's
second reach starts at 5, so a rich country's young stop dying at several times history's rate. Offline the owner's 1952,
1969 and 1982 saves' Great Britain moves from 63.8, 66.8 and 70.8 years to 65.8, 68.7 and 72.5. No save needs a
migration: a state's next count uses the new schedules. What only the game can show:

1. **An old save, before and after (Full).** Note a rich state's Life Expectancy and Causes of Death, load the save on this
   build and run a year and a month: life expectancy rises by about 1.5 to 2 years, infant deaths stay as they were, and
   the Chronic Illness and Accidents and Violence slices shrink a little. No jump in the population: the year's growth
   rises by about 0.1 points at most.
2. **A poor state in 1836.** Infection and Hunger's slice is a little larger than before, and life expectancy within half
   a year of it.
3. **The hover's line.** Infection and Hunger's hover in a state with antibiotics ends "Aged 5–64, a further ×0.xx".
4. **The Greying of the Nation without a pension law** now waits for 15% past the old-age threshold (14% before).

## Contraception spreads over decades (#2272, 2026-12-17)

The census no longer gives a state a contraceptive technology's full line the year it is researched: the figure it uses
(`te_dg_contra`) moves 4% of the gap a year, so Vulcanization and Feminism take about 17 years to be half felt.
`test_demographics_registry`'s `TestContraceptionDriftScript` holds the script to the model. What only the game can show:

1. **An old save (Full or Display only).** Load a save from before this build with a country that already holds
   Vulcanization: at each state's next count its Children per Woman stays where it was (the held figure starts at the
   target), and the hover shows no "still spreading" line.
2. **A new technology.** In a country that has just researched Vulcanization or Feminism, the next count's Children per
   Woman falls by under a tenth of a child, not by half a child, and the hover's terms end "Modern contraception still
   spreading: x% of the y% the state's technologies give". Each later count moves x about 4% of the gap.
3. **Britain's curve (an observer run to 1910, plain-text autosaves).** Great Britain's children per woman stays above 4
   until the 1880s and falls without one-year drops of 0.3 or more from contraception (`demographics_harness.py history`
   or the overnight reader). The 1836-1900 world multiple stays in its gate (×1.40-1.65): the drift only raises births,
   and only where the methods are known before 1900.
4. **A conquered state.** A state taken by a country without the technologies forgets them over decades, no jump up.
