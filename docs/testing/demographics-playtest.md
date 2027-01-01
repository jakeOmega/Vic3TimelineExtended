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
| `TE_SELF_CHECK … workforce_ratio_scale` | Display only or Full: once a game, at the first capital census step before any workforce term (a 1836 game: its first year) | the walk's `wf_engine` is nearer `per_people` (the set ratio as workforce over people: about 0.25 in 1836) than `per_dependents` (the same as workforce over dependents: about 0.20). No line where it is more than 0.03 from both, as in a game that opens later (a 2026 start), nor where it is near `per_dependents` but not 0.01 or more below the define's base of 0.25, where a new game's pops start and from which they climb past it toward the set ratio (false BROKENs: a 1946 start read 0.300 beside 0.424 and 0.298, 2026 starts 0.249 beside 0.374 and 0.272, and 0.260 beside 0.407 and 0.289, 2026-12-28; an older build still logs them: ignore). The spec §1.8's stop rule, as built | `wf_engine` near `per_dependents`: the engine's ratio is workforce over dependents | re-derive the census's rates (in the game's units since 2026-10-20: `MEN_RATE` and the rest, which took the old `WORKFORCE_SCALE`) and W on that scale (spec §1.8) and refit with `demographics_harness.py workforce SAVE`. Offline the 1836 save already reads over people: 82% of the world's people hold exactly 0.250 (§ Phase 2 step 2) |
| `TE_SELF_CHECK … workforce_follows_target` | Full: once a game, at a capital's census once its workforce term has run five census years and the census's aim (`aim`, `te_demog_wf_engine_target`) stands at least 0.03 from the walk's engine figure when W landed (`engine_at_landing`) | the engine figure has covered at least half of that move (`engine_moved` ≥ `needed`, half of `to_aim`). Since W's lead (2026-11-07) the move is to the aim, not to the ratio the pops are set to (`set`), which runs `lead` past the aim while the figure trails; before, it read BROKEN against `set` (§ Log triage 2026-10-25 (night): 0.008 of a 0.030 move in five years), the verdict the lead answers. Not W's own move: W lands from the moved lines' pair, which the engine may not have reached, so a W falling back to the engine asks nothing of it (the 2026-10-17 line's false BROKEN, § Log triage 2026-10-17) | `engine_moved` under `needed`: even with the lead, a state's workers trail the census's figures for five years or more. Read it with `workforce_pull_births`'s line: if that one read slow, the pull isn't the births; if OK, the lead stood at its ceiling (`set` = 0.95, or 0.70 with slaves) the whole time, as it does at few births | none if the lead sat at its ceiling; if the pull isn't the births, the lead still speeds a pull that scales with the gap, so keep it unless `workforce_pull_births` read fast. No line at all after many years means no capital's aim moved 0.03 from its engine figure at the landing (option r shows the capital's `census_target=` and `engine=`) |
| `TE_SELF_CHECK … workforce_pull_births` | Full: once a game, at a capital's census a census year after its last step marked it (`since`), where the births predicted a move of at least 0.01 (`predicted`, from the ratio its pops were set to, `set_before`, the walk's figure then, `engine_before`, and its births per 1,000) | W's lead's engine fact (2026-11-07): the engine's figure moved by half to three times what the births predict (`ratio`, `moved` over `predicted`, 0.5 to 3). A pop's newborns join it at the ratio it is set to and its dead leave at its own, so its share moves b × (set − share) a year, b its births per head (the Paradox forum's "Workforce ratio drift: how fast?", 2024-08-30, which fits the saves' 4-6% of a gap a year in 1836); W's lead sizes itself on it to close half the gap to the aim each census year | slow (`ratio` under 0.5): the pull isn't the births, and the lead closes under a quarter of a gap a year. Fast (over 3): the pull outruns the births, and the lead's half becomes one and a half times the gap or more, so the figure overshoots the aim and swings back | slow: none needed at once (the lead still speeds a pull that scales with the gap); bring the line and `workforce_follows_target`'s to the owner, and if the gap didn't close faster than before, set `WF_LEAD_CAP = 0` (`demographics_params.py`, then `gen_demographics.py`), today's behavior before the lead. Fast: halve `WF_LEAD_HALF` per doubling of `ratio` past 1 (at `ratio` 4, 0.125), or the cap to 0. **Read 2026-11-16**, two unattended games. On build `dab9335f1`, BROKEN slow: `engine=0.249 engine_before=0.252 moved=-0.0025 predicted=0.0108 ratio=-0.23` (March 5, 1838) in Pará, the capital of Grão-Pará, which vanilla's history puts at war with Brazil from 1 January 1836 (the Cabanagem War). A false alarm: a war likely moves a state's workforce figure by means the births leave out (its dead and its conscripts are workers, devastation moves people), and a figure that moved against its gap can't be the births' at all. On `main` at `81b947368`, OK: `ratio=1.28` (Hadiya, April 10, 1838), the engine fact's first clean read. Since then the mark and the read want a capital whose country is at peace, a war in the year clears the mark (the country's monthly pulse), and a read with `ratio` under 0 logs `TE_PROBE workforce_pull_births against` and reads the next year's mark instead, twice at most; the third read gives its verdict whatever its sign, so a pull too slow to see still reads slow. **Read 2026-12-24** in a 1946 start with its companion mod, BROKEN fast: `engine=0.279 engine_before=0.304 moved=-0.0244 predicted=-0.0109 ratio=2.23 set_before=0.099 aim=0.193` (February 1, 1948). One capital's one year, just past the bar, with 22% of the gap to the aim closed and nothing overshot, so a `ratio` over the bar is now read again the next year like one under 0, and only the third read says BROKEN. **Read 2026-12-25** in the next 1946 game, 2.25 (Tunisia), 2.13 (Zambezi) and BROKEN at 2.16 (`engine=0.281 engine_before=0.304 set_before=0.099 aim=0.196 births_per_1000=32.6`), all in February 1948. Three capitals that close are a real pull of about twice the births', not chance; the cause is unread (all three fell a long way, and the mod's uncapped `WORKING_ADULT_RATIO_SKEW_MAXIMUM` may take the dead from the workers first). It does no harm at that size: the lead closes `ratio` halves of the gap a year, so 2.2 passes the aim by about a tenth of it, and the swing grows only from 4. The bar is 3 since then |
| `TE_SELF_CHECK … conscription_term_read` | Full, while conscription's effect is on (`CONSCRIPTION_EFFECTS`: on since the migrant booking, 2026-10-12; step 4 shipped it held back, with no line): once a game, a week after the first state takes a fresh conscription pair (its term at least 0.01 either way) | the census's conscription pair reaches the state's conscription multiplier (`added` = `expected`, the term) | `added` 0: the pair doesn't reach the state's read. Another figure: a technology or law moved the field inside the week, which says nothing either way: read the state's conscription tooltip for "Census: Fighting-Age Men" | for `added` 0, put the term on `state_conscription_rate_add` as T × the state's own rate (`modifier:state_conscription_rate_add`, read in the refresh, ROOT the state). Whether the read moves the state's conscript battalions is item 2 of § Phase 2 step 4: no script reads them |
| `TE_SELF_CHECK … family_limitation_scaled` | Full: once a game, `START` when the first country's Family Limitation line goes on fresh at 0.02–0.3 (a neighbour of France gaining the practice, usually in the first few years), the verdict a week later from its capital (`te_debug_demog.90`) | the capital's `state_fertility_means_add` rose by the line (`added` ≈ `expected`): the engine scales a script-only state type on a country modifier by its multiplier, and the states read it. The type-on-a-country half is already seen in saves: France's states read history's 0.6 in their means | `added` about 0.6: the multiplier is ignored, so every country's line reads 0.6 once it has any; about 0: the type doesn't reach the states, so no country's practice counts. `NO_VERDICT` (the capital changed hands, or the line came off within the week) re-arms | put the line on a state modifier in each of the country's states, applied by `te_demog_fl_apply` beside the country one (the measures' fallback pattern); or, for an ignored multiplier only, a ladder of static modifiers at tenths of the line |
| `TE_SELF_CHECK … fl_neighbours_read` | Full: once a game, at the first Family Limitation step (the country's first yearly census) of a country the state-scope test says has a foreign neighbour | `every_neighbouring_state` from country scope returns the states across its borders (`foreign` above 0). `own` above 0 says it returns the country's own states too, which the step leaves out either way | `foreign=0`: the practice never spreads | walk the country's own states and each one's `every_neighbouring_state` in `te_demog_fl_step` (a border state then counts once per own state it touches) |
| `TE_SELF_CHECK … neighbouring_state_reads` | Full or Display only: once a game, at the first yearly country census | `every_neighbouring_state` from a state returns a land neighbour (Ulster sees Leinster): Late Marriage and Birth Spacing spread. `strait=1` says it crosses the Ulster–Lowlands strait too, so islands spread with their neighbours across the water; `strait=0`, only through their own conditions (the late-marriage spec 4.4 allows either) | `land=0`: the practices never spread | set `PRACTICE_SPREAD` to 0 in `demographics_params.py` and regenerate (`gen_demographics.py`), so the code says what the game does; with `strait=1`, run the harness's replays with `--straits` |
| `TE_SELF_CHECK … wave_timed_country_type` | Full: once a game, `START` when the first of the event wave's four census-line options is chosen (Missing Girls' ban or payments, `code=1`; The Last Generation?'s licences or payments, `code=2`), the verdict a week later from the capital (`te_debug_demog.81`) | the capital's sum of the type (`state_sex_ratio_at_birth_add` or `state_desired_fertility_mult`) rose by the option's line plus any change in the Family Policy measures' lines of that type (`added` ≈ `expected`): a script-only state type on a timed country modifier reaches the state | `added` 0: the census never sees those four options' lines, so they change no birth, nor the women's-work lines the Baby Boom's and the Greying's options carry on the same kind of modifier; `NO_VERDICT` (a measure offset the line within the week) re-arms the check | add each of the four modifiers (and the three women's-work ones) without `days` and store its end date on the country (`te_dg_wv_<modifier>_until`); `te_demog_wave_yearly` removes it when the date passes and puts it back for a revolution's winner that holds the date (the measures' pattern, `te_demog_ms_keep_all`) |
| `TE_SELF_CHECK … cause_deaths_estimate` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z, January 4, 1837: `state=French Oran fit=0.965 deaths=1403 childbirth=12 war=0 killed=0 slices=1403`) | Display only or Full: once a game, at the first census step of a state with at least 1,000 deaths from natural causes and no late game (issue #1029) | the estimate the pie's shares come from, the four causes' rates over the bands last counted, matches the sweep's own deaths (`fit` 0.9–1.1; the model's states read 0.97–1.00), and the slices add up to the deaths, the war dead and the killed (`slices` = `deaths` + `war` + `killed`) | `fit` outside 0.9–1.1: the bands at the step's start aren't the people the sweep killed, so every pie leans; slices that don't add up: a slice read a stale figure | count deaths by cause in the sweep itself (issue #1029's method b): each age group's deaths split by its own causes' rates in `te_demog_sweep` (generated), summed into the eight slices, and drop the estimate and its fit (the late sweep already counts its own this way: `te_demog_lx_cause_deaths`) |
| `TE_SELF_CHECK … cause_tags_read` | Full: once a game, at the census's deaths term (`te_demog_rates_refresh`) of the first state whose engine lines on top of the census come to a tenth or more either way (a polluted, devastated or famine-struck state) (owner, 2026-10-22) | the five Causes of Death tags add up to those lines (`tags` ≈ `on_top`, within 0.03 and a twentieth): the engine scales each tag with the mortality line beside it, in pollution's and devastation's code static modifiers, under a multiplier and as an event modifier decays | `tags` well off `on_top`: a tag isn't scaled with its line (in a code static modifier the engine scales itself, most likely), or a line has no tag (another mod's, or one of the four `DEATH_CAUSE_UNTAGGED` vanilla lines). Either way the deaths that line adds spread over the census's own causes, not their own | a tag the engine doesn't scale: read that source in script instead (devastation is `devastation` × 1.0, pollution its `state_region.pollution_amount` through `P.POLLUTION_HEALTH_MORTALITY`) in `te_demog_on_top_start_part` and `te_demog_on_top_cause`, and drop its tag; a line with no tag: tag it in `DEATH_CAUSE_TAGS`. **Read 2026-11-16**, two unattended games. On build `dab9335f1`, BROKEN: `state=Umbria on_top=0.121 tags=0.000 devastation=0.000` (January 6, 1837). The line with no tag was an earthquake, then one of the untagged lines: Umbria lies in the Alpide belt, where vanilla's earthquake rolls 2 to 4 points of intensity, and its modifier's `state_mortality_mult = 0.05` is per point (0.05 × 2.42 = 0.121; no other untagged line exists in 1837, and the second game's first state read the subtractions true). So the design's "lines of at most 5%" was wrong for both harvest conditions: an earthquake adds 5% to 30% for half a year to a year (24 to 48 weeks). The fallback is built: `earthquake` and `tsunami` are tagged under accidents and violence (`DEATH_CAUSE_TAG_DATABASES` takes harvest conditions; `common/harvest_condition_types/te_demog_cause_tags_generated.txt`), read by `harvest_tags_read` below. On `main` at `81b947368`, OK: `state=Rio Grande do Sul on_top=0.270 tags=0.270 devastation=0.270` (February 23, 1837, the Ragamuffin War): devastation's tag scales with its line. Pollution's is still unread |
| `TE_SELF_CHECK … harvest_tags_read` | Full: once a game, beside `cause_tags_read`, at the deaths term of the first state whose region has an earthquake or a tsunami and whose lines on top or accidents and violence's tag (`accidents`) come to a tenth or more, two points of intensity (2026-11-16) | the tags add up to the lines on top as in `cause_tags_read`: the mod's first INJECT into a harvest condition's `modifier` block adds to vanilla's block, and its tag scales with the intensity as the line beside it does | short: the tags fall short of the lines, so the INJECT is ignored or its tag doesn't scale with the intensity; the earthquake's deaths spread over the census's causes, as before. Over: the tags exceed the lines, so the line has gone: the INJECT replaced vanilla's block, and earthquakes and tsunamis lost their own lines (mortality, infrastructure, throughput) | over, at once: put `earthquake` and `tsunami` back in `DEATH_CAUSE_UNTAGGED`, take `harvest_condition_types` out of `DEATH_CAUSE_TAG_DATABASES`, run `gen_demographics.py` and delete the generated file it no longer writes; or `REPLACE:` both conditions with vanilla's blocks restated, the owner's call (compatibility). Short: the same revert (nothing is lost but the label). No line means no earthquake or tsunami struck a census state at two points or more; an earthquake in the Alpide belt or on the Ring of Fire always does. **Read OK on 2026-11-16** in an observer game on this build: `state=Miranda on_top=0.100 tags=0.100 accidents=0.100 devastation=0.000 date=March 18, 1839`, so the INJECT adds to vanilla's block and its tag scales with the intensity; in the same game `cause_tags_read` read OK (Santa Catarina, February 1837) and `workforce_pull_births` read OK (ratio 1.36, April 1838) |
| `TE_SELF_CHECK … resettle_moves_booked` | Display only or Full: once a game, at the first census step of a state whose Internal Resettlement arrivals since its last step were 5% of its people or more and at least 1,000 (2026-10-19; `te_demog_rs_selfcheck`) | the residual left after the counted arrivals (`rest`) is not below minus a quarter of them: the walk's `move_partial_pop` moved the people it counts, and they are in the state's population change. A positive `rest` is the engine's own migration, or, on a save continued across this build, the year's months before the counters began (`residual` is the whole, arrivals included) | `rest` below −0.25 × `arrived`: about minus `arrived` means the counted moves aren't in the population change, about minus half that they are counted twice, so every destination books arrivals the engine didn't make. People the engine moved out in the year do the same to one state (Niederschlesien, 1947: `rest` −14,749 of 20,830), so a miss is NO_VERDICT and the next state is read; BROKEN at the third with no OK (2026-12-27) | take the known moves back out of the residual's sum in `te_demog_flows` (the `te_dg_rk_on` block's two lines) and leave their booking off (`te_demog_rs_take` keeps `te_dg_rk_on` at 0), so the moves go back to the residual's booking, with only the transit dead kept as known kills |
| `TE_SELF_CHECK … refugee_hosts` | Full: once a game, at the first new year after a year in which 100,000 people or more would have fled abroad (2026-12-22; `te_demog_rf_world_report`) | some of them moved: the choice of hosts (`ordered_country`, its adjacency, law, war and acceptance tests) lets countries through. The yearly `TE_INFO refugee_flight` line has every year's `wanted_k` and `moved_k` | `moved_k=0`: no country passes, so nobody ever flees across a border | drop `te_demog_rf_host`'s tests one at a time in the console, starting with the culture's acceptance; until it's fixed the census runs as before the flights |
| `TE_SELF_CHECK … refugee_flight_left` | Full: once a game, at the first census step of a state that sent 5,000 refugees or more abroad, and 0.5% of its people, since its last step (a seed's count doesn't do: Cundinamarca, 1836, read a false BROKEN in two AI runs) (2026-12-22; `te_demog_rf_selfcheck`) | the residual left after the refugees counted out (`rest`) is at most half their number: they left the state's population | `rest` about plus `sent`: they were counted out and never left, so the census books emigrants the engine kept. A state the engine itself sent many immigrants that year misses too (Warmia, 1948), so a miss is NO_VERDICT and the next state is read; BROKEN at the third with no OK (2026-12-27) | set `FLIGHT_RATE` to 0 in `demographics_params.py` and regenerate |
| `TE_SELF_CHECK … metro_world_market_hub` | any rule's census (Display only or Full), development builds only: once a game, at the first state's metropolitan-share count (its first yearly pulse; spec §5.2) | `is_world_market_hub` reads the market area's hub, which the base game creates where a market area has a Port and places in its best-scoring state, often a market capital with no Port (`WORLD_MARKET_HUB_SCORE_*`): some states read yes (`hubs=`), some Port states are not hubs (`ports_not_hub=` above 0) and hubs are fewer than the other states (`states_not_hub=`; until 2026-12-24 no more than the countries, which a country with a market area on each of several shores breaks: `hubs=171 countries=103 port_states=455 ports_not_hub=284` in a 1946 start was a false BROKEN); `hubs_without_port=` is printed, not judged (since 2026-10-25), with `port_states=` and `countries=` | `hubs=0`: the trigger reads no in state scope, so no state takes the gateway term and New York and Buenos Aires read lower than intended; `ports_not_hub=0`: it reads "has a Port", so every port state takes +30; hubs in half the states or more: it reads some other state property | in `te_demog_mt_t_gateway` (`te_demog_metro_values.txt`) read the gateway from a large port instead, `b:building_port ?= { level >= 5 }`, and say so in the Trade and Finance bar's hover (`te_demog_mt_bar_gateway_tt`) |
| `TE_SELF_CHECK … um_nexus_scaling` | Full: once a game, `START` when a Mind Upload Nexus's monthly refresh finds its country's hosting at 0.9 full or less with the advanced materials input figure at +100% or more (about a quarter full), the verdict a week later (`te_debug_demog.130`). No line means no country's hosting reached a quarter under Full (an observer run past 2100, or the harness's transition) | the building reads its digital assets output and advanced materials input axes at what the refresh expected (each good's other bonuses plus its own multiplier, (1 + those) × (utilisation × factor − 1)), within 0.05: the engine applies a building's runtime goods `_mult` axes from a state's pulse at the state's multiplier, the newly registered mod-good input axis too. It compares the building's read with itself, so it says nothing about the state's and country's lines (`um_nexus_cascade`) | a good reading only its other bonuses: digital assets so (an axis registered long ago, which companies use) means the modifier or its multiplier failed, so under Full every Nexus produces as outside Full; advanced materials alone so means the new registration failed; another figure: a source changed within the week (read the goods tooltip). A state that lost its Nexus within the week re-arms the check | digital assets: apply the modifiers from a building iterator in the state pulse (`every_scope_building = { limit = { is_building_type = building_mind_upload_nexus } … }`) instead of `b:`, and if that fails too, put each good's modifier on a ladder of static modifiers at tenths of its multiplier, as `family_limitation_scaled`'s fallback does; advanced materials: check `goods_input_advanced_materials_mult` and its two siblings in `mod_entity_modifier_types.txt` |
| `TE_SELF_CHECK … um_nexus_cascade` | Full: once a game, `START` at a Nexus's monthly refresh in a state whose own tourism output read is +30% or more (airports, `tourism_output`), the verdict a week later (`te_debug_demog.131`). No line means no Nexus stood in such a state under Full | the building's other tourism (its read of the axis less the Nexus's own modifier) is the state's read, up to 0.25 more (a company's +0.2 is the only building-level tourism line) and at most 0.05 less: a building's goods read carries its state's lines (and through them the country's), which the refresh's offset rests on, so an empty Nexus makes nothing there | below the state's (at least 0.1 below, since the state reads 0.3 or more and a company at most 0.2): the building's read leaves the state's lines out, so an empty Nexus makes their share of its tourism and services (the airports' tourism, the financial cycle's services). `NO_VERDICT` (more than 0.25 above: a building-level line the check doesn't know) re-arms | read the state's and the country's axis too (`modifier:goods_<axis>_<good>_mult` on the state; the country's on `owner`) and add them to the other bonuses in `te_demog_um_nexus_good` |
| `TE_SELF_CHECK … rate_below_measured` | Full, normal speed: once a game, at the census step after a state's deaths fell in one step from the probes' measured range (the window just measured at −0.9 or above at both ends, the walk's average total) to −0.95 or below (the new window's start), with no war dead, kills or Internal Resettlement's moves and that window's residual within a quarter of the new window's deaths (at least 100 a year). It arms only where a stop at −0.9 would show: the deficit such a stop leaves must clear the OK band's low side (half the deaths and a month at the old rate) by that quarter of the deaths, so a drop from an old window above about 0.3 of the bare curve doesn't arm (its month's lag would swallow the deficit: the review of #1082). The verdict needs the window's end at −0.95 or below too (2026-10-20; `te_demog_rbm_selfcheck_flows`). Such a quiet state is rare (late states' deaths are about 1 per 1,000 a year, their migration often tens): the likeliest place is a save from before this build, whose late states drop from the old −0.8 (a fifth of the bare curve) to their own rate at their first step, or a late medical leap from a low old rate. The console's replay (option a) runs no walk and doesn't touch the check. A game may show no line at all | a year below −0.95 ran as the walk's linear line expects: the residual (the walk applies the census's wealth line per pop, as the engine does) is within half of the expected deaths (the low side widened by a month's `lag`, Q7's "within a month"). The engine's per-pop rate holds its line from −0.9 to −1, and the census's floor at −1 stands | `residual` below that band: near minus `if_stopped_at_0_9` (the deaths a stop at −0.9 would add), the engine stops at −0.9; a figure far from it (the size of the `baseline`) is emigration the baseline missed, so read the state's population over the year before taking the fallback. A residual above the band is migration (a stop at −0.9 only adds deaths): no line, and a later state can arm | the floor back at −0.9: `RATE_TOTAL_FLOOR` in `scripts/analysis/demographics_params.py` to −0.9, then `scripts/generators/gen_demographics.py` |
| `TE_SELF_CHECK … delayed_state_event` | every game, in the first month: the first country's monthly pulse sends its capital a state event with `days = 7` (`te_debug_demog.199`, the path the self-checks above used to take) and itself the verdict with `days = 14` (`.198`), beside `workforce_lines_net` (2026-11-06) | a state event triggered with a delay runs; the `TE_PROBE delayed_state_event` line a week before holds its scopes (check its root is the capital) | it never runs, as the 1.14.5 and 1.15 saves showed for every self-check's verdict | the mod's three gameplay calls of this kind ran nothing either. **Read BROKEN** in the 2026-11-08 new game (January 16, 1836, no `TE_PROBE` line), so they now wait on country events as the self-checks' `.2nn` relays do: `te_demog_events.5` runs `.4`'s day-later refresh in each of the country's states, `monument_events.34` and `.35` run `.30`'s next order and `.31`'s orphan pass in each state `gm_state_tomorrow` marked. The check stays: OK in a later patch means the engine fixed the path, and the relays could go back to plain delayed calls. **BROKEN again on 2026-11-16** in both unattended games (build `dab9335f1` and `main` at `81b947368`, January 16, 1836, no `TE_PROBE` line), as in every game read since 2026-11-08 (`docs/testing/game-qa-results-2026-11-11.md` to `-13.md`). It is the expected verdict and asks nothing; its line now says so instead of asking for the move that was already made |
| `TE_SELF_CHECK … university_training_throughput` | any rule: once a game, two weeks after the first country with a staffed University in an incorporated state accepts Tuition-Free Higher Education (`te_schooling_events.90`) | University throughput scales the training its method gives the state (`after` above `before` by 0.015 or more), as it does innovation | `after` = `before`: the amendment's 15% raises innovation only. A figure that fell gives no verdict (`TE_INFO`) and the next country is read: a 2026 start logged BROKEN at 0.269 to 0.118 on 2026-12-25, in its first weeks, a false alarm | give the amendment `state_pop_qualifications_mult` of its own (`te_schooling_amendments.txt`) and take "and trains more people" out of its text |
| `TE_SELF_CHECK … university_people_taught` | Full or Display only: once a game, at the second census step of the first state with a staffed University (`te_demog_sk_taught_selfcheck`) (2026-12-31) | the script-only `state_people_taught_add`, INJECTed beside vanilla's qualifications line, reaches the state and scales with the levels (`taught` 60,000 a level or more) | `taught` 0 or far short: every University's levels still count whole, whatever the state's people | restate the three vanilla methods whole (`REPLACE:`) with the line in them |
| `TE_SELF_CHECK … demog_runaway` | Full: at a state's census, once a state (`te_dg_chk_runaway` keeps the code and `_year` the census year, so a later save shows a trip whose line has rolled away), the first year a state of 10,000 people or more shows a sign of a runaway (2026-11-06) | no line: no state ran away. No sign held in any sane state of a 2020, a 1940 and the 1926 save | `why=` names the first sign: 1 the walk's people read below 0 (its sum wrapped at the script's ±9.2e13), 2 over 500 million people, 3 ten times last year's with no province change, skipped where the rise is three quarters or more net migration (#1933, as 5), 4 the model's own life expectancy (`te_dg_e0_own`, before the year's deaths on top: until 2026-12-27 it counted them, and vanilla's flu read BROKEN in 38 sane states of a game from 1946, with their terms cleared) under 5, skipped in a famine (severe starvation at 5% of the people or more, in a state that isn't growing) and at a change of two provinces or more or the census after it (2026-12-22: 21 states tripped in an AI run of 1836–1900, none a runaway), 5 the window a step measured ran with the deaths term at its floor (`te_dg_ed_clamp_d`) and killed under 5 per 1,000, uploaded minds counted (`te_demog_cdr_all`), at a life expectancy under 60: the engine killed almost nobody where the model's life table says people die (#1500, 2026-12-13: the floor alone is no sign), skipped in a census whose rise in people is three quarters or more net migration (#1500: arrivals swamp the base the year's deaths were counted against), 6 crowding's input over 5 in a state whose births over deaths added 4% or more in the year (the growth since 2027-01-01: Abu Dhabi tripped in a 2026 start on its five units of farmland, growing 1.25%), 7 the births term at its ceiling of 10, 8 only the census's guards 1 to 3 (a model rate below 0, or a short life table in a state under 10,000, with 4's exceptions). A state the guards cleared prints `guard=` (1 people, 2 life expectancy, 3 a model rate, 4 known kills of a third or more of its people in the step's window) in place of the terms it no longer has; the fourth guard alone logs nothing (§ The runaway tripwire, item 7). The line's year and figures date the onset that the 1.15 observer game's East Bengal couldn't (§ The runaway tripwire, below) | the guards (#1476) are built: a guarded state runs on the engine's own rates. Bring the line to the owner, with the state's figures in the next saves (§ below) |

No `primogeniture_scaled` line at all after a game's first year means no state took the line fresh: no country had Primogeniture, or the game was continued from a save where every Primogeniture state already held it. Start a new game, or enact the law. A `START` with no verdict means the state changed hands within the week; the check doesn't run again in that game. Before 2026-11-06 a `START` never had a verdict, here or in any check whose verdict is a state event (`primogeniture_scaled`, the three workforce checks, `measure_country_types`, `conscription_term_read`, `wave_timed_country_type`, `family_limitation_scaled`, the two `um_nexus` checks): each waited its week as a state event triggered with a delay, which never ran, so none of these facts has been read in a game yet. Each now waits on the owner's country event (`delayed_state_event` below). No `primate_state_flag` line means no country of three states or more ran a census under Full. No `planned_capital_moved` line means nobody founded a planned capital (take the decision, or watch an observer run past Steel-Frame Buildings); with `penalty=1`, the base game's own move penalty stacks on the decision's costs, so consider lowering the authority cost. No `measure_country_types` line means no measure that moves family size went on (start Child Allowance under Pro-Natalist Policy); a `START` with no verdict, that the capital changed hands within the week.

`unemployment_rate_read` read OK in the 2026-11-11 harness run (`read=0.048 walk=0.192`, Mecklenburg-Strelitz) beside `unemployment_share_read`, so it is retired, with the walk's own count behind it (`te_dg_unemp_walk`, option t's `unemp_walk=`; #1046, the owner's 2026-10-17 condition). `unemployment_share_read` (`docs/testing/ai-economy-playtest.md`) is the one check of the conversion. Option t's `unemp=` is the capital's stored conversion: compare it with the state panel's unemployed in a state with visibly idle workers.
The two workforce carrier checks may not fire in a short game: console option p (phase 2 step 1, below) sets up both
carriers in the player's country. **Woman Soldiers and Pollution Impact** carry their moved working-adult lines as a
script-only type on a modifier at a multiplier (×0.5, × the region's impact), the fact `primogeniture_scaled` tests:
if that line reads BROKEN, revert Woman Soldiers' block (`common/static_modifiers/te_demog_workforce_injections.txt`)
and Pollution Impact's line in `common/static_modifiers/extra_modifiers.txt` to the engine field too, and the Trade
Unions' two traits, which the engine scales ×0.5 while the group is marginal and ×2 while it is powerful.

## Late Marriage and Birth Spacing (#906)

6. **A whole state region changing hands** (a debug transfer, or a revolution that wins). At the new state's first
   census, option l shows the old state's last `lm` and `bs` (the region's copy). Option q answers whether
   `on_state_owner_change` still sees the old state's variables: if it does, a follow-up can carry the census's ring
   and medicine through conquests too.

## Medical Outreach (#929)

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

## Calibration step 3: the regional mortality gap

Spec: `docs/superpowers/archive/specs/2026-10-12-demographics-calibration-step3-design.md` (owner calls 1–3, 2026-10-12). Under
Full the census absorbs the Landowners' Famine Reserves per farm pop, and infection gains a malaria factor. The three
self-checks are in the table above (`famine_reserves_absorbed`, `working_conditions_read`, `malaria_trait_read`).

7. **The observer run** (Full, 1836–1901, normal speed): India's peacetime births less deaths near +8 to +9 per 1,000
   (the spec's §3 projects it), Africa's inside +3 to +8, and every other region where the spec's table puts it.

## Family Policy measures (step 3a)

The measures and their panel (`docs/superpowers/archive/specs/2026-10-12-demographics-phase2-consequences-design.md` §3.3-§3.7).
Until step 3b the census reads only Free and Restricted Contraception's means lines, so births don't move for the
others; check the switching, the costs and the politics.

8. **An AI country with a measure on** (an observer run of a few decades, Full): a shrinking or ageing AI on
   Pro-Natalist Policy takes Child Allowance or Honours, at most one money measure a year; one in a famine on
   Population Control takes Free Contraception, Later Longer Fewer or Birth Limit, never more authority measures
   than its free authority covers; none ends one before five years. Read the country's `te_dg_ms_*` in a plain-text
   save.
9. **A revolution that wins** under Full, the old government holding a measure: at once, the winner has the
   measure's variable (copied from the loser), modifier and cost, or a notice if its law doesn't allow it.

## Phase 3: the urban pattern and Planned Capital

The national urban pattern's effects and the Plan a New Capital decision (spec §5.1; mod_systems/demographics.md § Demographics,
"The urban pattern's effects and Planned Capital"). Everything here acts under Full only.

7. **An observer run to 2000, Full**: how many AI countries plan a capital, when and where (a plain-text save's
   `te_dg_pc_year`). The rule allows it only to Primate countries of eight census states or more, at 45% primacy or
   more, whose largest city Migration Crowding presses at its ceiling (multiplier 4.5, ten times the reference density;
   no state before 1902 in step 3a's saves), with the money and authority; expect a handful, none before about 1900,
   not dozens. None should move a capital twice within 50 years.
8. **A revolution that wins** within five years of a planned capital: the winner still pays the building's authority
   until the five years end, and the decision stays greyed for the rest of the 50 years.
## Phase 2 step 2: the workforce, pensions and health costs

Under Full the census sets each state's workforce (a term W from who is of working age and who works, landing on its
target at each census step since 2026-10-20), the country chooses a pension position, pays a pension bill and a health bill, and work deaths
split by the census's own workers. Under Display only the figures and the section show and the buttons are greyed;
outside Full nothing changes. Spec: `docs/superpowers/archive/specs/2026-10-12-demographics-phase2-consequences-design.md` §2.
The two self-checks are in the table above. None of these gates the merge.

8. **An AI country picks a position.** In an observer run under Full to the late game, a few AI countries with Old Age
   Pension leave Standard: option r on one (switch to it) or the census log's `TE_DEMOG_WORKC` lines (`pos=`).
12. **A revolution that wins** under Full, the old government holding Raised and a bill: at once the winner shows the
    same pension age and position, the Trade Unions' −2 modifier, the Old-Age Pensions expense and the health bill; its
    states' "Census: Workforce" continues the old values (option r's `w=` on the capital) rather than the flat lines.
    The same after a conquest of a whole state region: the new state's term lands from the region's copy at its first
    census.

## Phase 2 step 4: conscription, the youth bulge and sex balance

The census counts each state's men aged 20 to 39 (its conscription term against the 1836 world's share), its young adults
(the youth bulge) and its sex balance, and takes the war dead from the men's ages, under Display only too. Step 4
shipped the three effects held back (`demographics_params`' `CONSCRIPTION_EFFECTS`, `YOUTH_BULGE_EFFECTS`,
`SEX_BALANCE_EFFECTS`); the migrant booking (2026-10-12, § The migrant booking below) turned them on, so the items
below are written for them on. Spec: `docs/superpowers/archive/specs/2026-10-12-demographics-phase2-consequences-design.md`
§4; no plan document (owner, 2026-10-12). The two self-checks are in the table above.

2. **Conscript battalions follow the term (Full).** The engine fact the self-check can't read. Find a state with a term
   of a tenth or more either way (option t's `mc` in a colony or a frontier state, or the Fighting-Age Men row's ×):
   its conscription tooltip lists "Census: Fighting-Age Men" at that size, and its conscription limit (the battalions
   it can raise; the country panel's "+N" conscript battalions summed) is about the same share above or below the same
   state in a Display only game of the same date. If the line is there and the battalions don't move, take the
   `conscription_term_read` fallback.
## The migrant booking (2026-10-12)

The census books each state's migration residual (the engine's own migration: the Vic3 save's weekly statistics agree
with it) by its migrant profile, now with a cap on how much of one class and sex a step can take or add (3% and 5%;
the rest over every age and both sexes) and a labour split that moves to half women as a state's men run short or
pile up. Results and the re-walk of the 2026-10-12 run: `docs/testing/demographics-migrant-booking-2026-10-12.md`. It
rests on no new engine fact, so it adds no self-check; `conscription_term_read` (table above) arms again with the
effect on. Display only shows the same pyramids as Full; neither changes the game outside Full.

2. **Few sex-balance modifiers in peace (Full): the band's real test.** In a save with no great war in the last twenty
   years, fewer than one state in fifty lists "Census: Fewer Men" or "Census: More Men" (`demographics_harness.py
   consequences SAVE` prints the share). The re-walk predicts 0–1% to 1901, but runs about a point high, and its
   emigration states sit at 90–91: if the game's settle just under 90 (a few percent of states at a sliver of the
   effect), move `LABOUR_BALANCE_LOW` to 96 → 92 and regenerate.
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

## Dynastic Wealth's remaining shocks, r > g and the Inequality effect (2026-10-19)

The financial boom (+5 once a banking cycle reaches Frenzy), the ownership shocks (a state's state-owned share of its
capital moving 10 points or more in a year: half a point a point, at most ±10), land reform (−10 × each state's
agrarian share) and the target's seventh term, Return on Capital (2 × (the real policy rate − growth averaged over
about five years), at most ±5, once the banking cycle has started), all under every Demographics rule; and the
Inequality effect (`te_demog_census_inequality`, radicals from movements +10% for each 0.2 of shown Gini above 0.45, no cap since 2026-10-20)
under Full only. `test_demographics_wc_shocks.py` runs each through the interpreter. No new engine fact: the reads are
the ownership term's walk, `has_law_or_variant` (the monetary system's), `on_state_owner_change` (five systems'), the
banking triggers and the radicals type Concentrated Property carries, so no self-check. What only the game can show:

5. **A revolution's land reform (any rule).** A revolution for Peasant Proprietorship that overthrows a Serfdom or
   Tenant Farmers government and wins: within a month of the win every state's score falls by 10 × its agrarian share,
   as for the same law enacted in peace (`te_demog_wc_civil_war_inherit` gives the winner the old government's law
   role). The winner's Return on Capital growth average carries on from the old government's.

## Uploaded minds (2026-10-19)

The uploaded-minds spec's build (`docs/superpowers/archive/specs/2026-10-16-demographics-uploaded-minds-design.md`; § Uploaded
minds in `mod_systems/demographics.md`). `test_demographics_uploads.py` holds the step's uploads, the country's year and Mind Backups'
restore to the model; `demographics_harness.py uploads` prints the calibration and the scenarios. One self-check,
`um_nexus_scaling` (above). Everything here is under Full; a game needs Mind Backups (after Biological Immortality and
Neural Lace) and a completed Nexus, so an observer run past 2100 or the console's research is the way in. What only the
game can show:

4. **A lost Nexus.** Downsize a Nexus (or lose its state) with the hosting full: at the country's next yearly census the hover lists
   the archived minds, and the remaining Nexuses make what the active minds over the smaller capacity give. Build the
   levels back: the archived come back at the next census before anyone new uploads.
5. **How fast it fills.** The harness's transition (Biological Immortality's first decades) fills one Nexus in about
   seven years for a country of 100 million everyone in care; at immortality's steady state uploads fall to a trickle
   (24-53 thousand a year) and a Nexus takes a century and more. Read a late save's `te_dg_um_util` against that: if
   Nexuses sit empty for decades the owner may want a larger share of deaths eligible, or capacity per level lower.
8. **Who owns the levels (owner: read the line).** Once a game under Full, `debug.log` has `TE_INFO um_nexus_ownership`
   with the `self`, `country` and `private` fractions of a Nexus's levels. The owner expects national ownership by
   default; a high `self` or `private` share says the profit of a full Nexus goes to its staff or to investors instead.
10. **A civil war.** A Mind Backups country under Full whose rebels win: at its next yearly census the winner's Uploaded Minds
    row shows the nation's pool (not an empty one), and Empty Hosting is on its research tooltip from the day of the win.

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
   **Seen 2026-12-22:** the engine does merge and split states: France's part of Constantine went from 2 provinces to 34
   and from 57,345 people to 1,832,734. Since then such a year's people go to `te_dg_land_net`, not net migration: after
   the line, the state's `te_dg_net_migration` reads 0 at the same census and `te_dg_land_net` about the change in people.
   Since 2026-12-23 that census's births and deaths per 1,000 also stay near the year before's, and so do the next two
   years' (`te_demog_land_events`); before, Guatemala's went to 0 births and 1,038 deaths per 1,000.
## Stronger demographic effects (2026-10-22)

The effects design (`docs/superpowers/specs/2026-10-22-demographic-effects-impact-design.md`): Dynastic Wealth
(every rule setting) and the census's Inequality, urban pattern, metropolitan share, sex balance and youth bulge (Full),
now worth about one vanilla law at their reference and rising past it. No self-check: every field is a registered type
on a modifier with a multiplier, and the bubble line rests on the banking cycle's own scaled script-only modifiers
(`scripting_best_practices.md`).

10. **Primate countries past full strength.** Full, 1836: the save readout (`puerto rico_1836_01_20.v3`) puts 41 of
    the 66 countries with an urban pattern past full primacy strength (23 at 1–1.5×, 18 at 1.5–2×; about 93 M
    people), where the old curve capped 47 of them at 1×. The worst (Kandy, Chile, Tidore, Brunei) give their
    provinces Provincial Neglect turmoil of about +28% and their capital about +37% Urban Center throughput. Check
    those countries stay governable; the levers are a lower cap than 2 on the primacy strength, or the reference back
    toward 60%.
11. **Observer run to about 1950.** AI stability and law paths under the stronger Dynastic Wealth (AI Britain's
    reforms slower under more aristocratic clout, historically right until 1911), and the worst radicals and turmoil
    stacks (`demographics_harness.py effects SAVE`; an ordinary save works).

## The census's inputs with the rule off (2026-10-24)

Under Disabled, every census-only modifier's name ends in a grey "(Demographics off)" and its hover in a note that no
census runs (`te_demog_custom_loc.txt`, through the `te_demog_census_off_name` entry in the name). The
name has no scope of its own, so the call goes through `GetPlayer`, as vanilla's `concept_enactment_phase_ingame_added`
does; no modifier name in vanilla or the mod has used it before.

3. **German or Spanish.** With the game in German, the name is the translation with "(Demografie aus)" after it, not the
   English name.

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

## RejoovenEsense's longevity care (2026-10-31)

RejoovenEsense, a biotechnology company that unlocks with Biological Immortality, carries the census's market reach
(+10 levels of wealth, half Unrestricted Augmentation's 20) on its prosperity bonus, and its flagship, the RejoovenEsense
Compound, carries the census's rejuvenation (+2% a year, workforce-scaled) on its own state. Both are script-only state
types a country modifier carries to the states, which item 15 of § Phase 3: the late game proved for the laws, so there
is no self-check. Offline: `prestige_good_roster_audit`, `loc_coverage_audit` and `test_demographics_cause_tags.py` (its
chronic illness tags).

2. **The read (Full, late game).** In a country with Biological Immortality and the company prosperous, option u's
   `reach=` reads 10 more than the laws give (30 under Unrestricted Augmentation) and `threshold=` 10 lower; in the
   Compound's state, fully staffed, `pull=` reads 0.05 (immortality's 0.03 and the Compound's 0.02). When the bonus
   lapses (prosperity below 75), `reach=` drops back by 10.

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

3. **The guards are built** (#1476, 2026-11-06), each at the tripwire's bound for the same sign, so a sane game meets
   none: the census clears its terms when its own figures are out of range (people's sum wrapped or over 500 million,
   life expectancy under 5, a model rate below 0), crowding's infection factor stops at a pull of 1 (5 until 2027-01-01, #2172) and shrinks with medicine and public health, and the births
   term at +10. A line with `guard=` is a state the census handed to the engine's own rates. Check in the next saves
   that it stops running away: its Census: Births and Census: Deaths lines gone from its birth rate and mortality
   tooltips (`te_dg_mb` absent, `te_dg_rate_guard` set), its Laws and Institutions lines back within a month, and its
   people no longer growing many times over. A state that keeps running away with no census term is the engine's
   own, not the census's: bring both lines to the owner.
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

## The Healthcare principles in the census (2026-11-14)

The Healthcare power bloc ladder carries census inputs and a discount on the Family Policy measures' money upkeep
(`docs/systems/mod_systems/demographics.md`, "The Healthcare principles"). Offline: `test_healthcare_principles.py`
pins the ladder and `test_demographics_measures.py` the discount. No self-check was added: script-read state types
already sit in principles' `member_modifier` and `institution_modifier` (Cultural Plurality V), and script reads a
country type off a principle too (`country_cultural_pull_add`, Cultural Hegemony's pull).

2. **Access** (Full). In a bloc with Healthcare, a member's incorporated state under a health law: the Causes of Death
   section's Health Care Access heads for 40% + the law's line + the principle's, each times the Ministry of Health's
   level, and closes on it faster from tier II (`TE_DEMOG_MODS`' `diff=` higher by 0.05, 0.10 from tier IV). If access
   doesn't move, a principle's `institution_modifier` doesn't reach a state's read of a script-only type: carry access
   flat in `member_modifier` instead (2.5, 5 and 7.5 points).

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
3. **The year after a famine, from #1046.** The census nets mild starvation in its term M at each step (yearly at
   normal speed), so when a famine ends between steps the term stays netted until the next one: an earlier run read births and deaths
   terms 0.2 to 0.4 off for a year after a famine, and the walk booked severe deaths a step or two after the famine's
   record ended (Japan 1886, East India 1880–81). In the next game with a famine, read the state's `te_dg_md` and
   `te_dg_mb` (option n, or the monthly saves) for the year after it ends. Still off by 0.2 or more: re-net M monthly
   in starving states (no on-action fires on a change in starvation), the fix #1046 proposed.

## Access caps, reach and early safety (#2234 stage 3, 2026-12-02)

Charity Hospitals and Private Health Insurance give 6 and 8 points of health-care access a Ministry of Health level;
access stops at 80% under Charity Hospitals or No Health System and 90% under Private. Infection's medicine reaches past
access as far as Modern Vaccines' line (0.25) times literacy. Dynamite, Electrical Generation and Steel Railway Cars
prevent a fifth of work deaths, and Knowledge Economy's work line is 0.05 (`docs/systems/mod_systems/demographics.md`,
"Access", "Reach", "Modern safety"). Offline: `test_demographics_registry.py` holds the cap and reach to the model
(`TestAccessCapScript`, `test_reach_matches_the_model`), `test_demographics_modifiers.py` the carriers. No self-check:
`has_law_or_variant` and `modifier:` reads, as elsewhere in the census. No health law has a variant today, so the cap's
variant read is the registry's alone (`test_a_variant_of_public_reaches_everyone`).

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

4. **The observer run to 1980** (Full, observer): `te_dg_hr_open` set within a year of the first country's Antibiotics;
   most of the 20 largest AI economies on Public or Private Health Insurance by about 1960 (the owner's 2/3, to be
   tuned here); no country hears the report twice within ten years. A count of the countries under each health law in
   1950, 1960 and 1980 (`demographics_observer_report.py --saves`, or the saves' laws) is what to bring back.

## The young adults' causes of death (#2281, 2026-12-17)

The 1836 schedules now give people between 5 and 45 more infection and less chronic illness and violence, and medicine's
second reach starts at 5, so a rich country's young stop dying at several times history's rate. Offline the owner's 1952,
1969 and 1982 saves' Great Britain moves from 63.8, 66.8 and 70.8 years to 65.8, 68.7 and 72.5. No save needs a
migration: a state's next count uses the new schedules. What only the game can show:

1. **An old save, before and after (Full).** Note a rich state's Life Expectancy and Causes of Death, load the save on this
   build and run a year and a month: life expectancy rises by about 1.5 to 2 years, infant deaths stay as they were, and
   the Chronic Illness and Accidents and Violence slices shrink a little. No jump in the population: the year's growth
   rises by about 0.1 points at most.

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

## A broadly skilled public (2026-12-24)

1. **An older save's skills are converted once.** Load a save from before this build that has skills. After the first state
   count, Science is two thirds and Crafts and Commerce four thirds of what they were, in every country at once, and the
   professions' trained shares move no more than in a normal year. Two `TE_INFO demog_skills` lines of one country a year
   apart show it.
2. **Off with the rule.** Switch Demographics from Full to Disabled: the six bonuses are gone by the next yearly pulse.
3. **How much a late game holds.** On a late save of the owner's, `pub=` on the same line gives the six shares. If Science
   is near full and the rest near 0, the others need another way up (`demographics.md`, § Skills).

## The workforce's turnover (2026-12-22)

Under Full, a state whose workforce trails the census's figure by two points or more takes up to 20 extra births and as
many extra deaths per 1,000 a year (`demographics.md`, § Phase 2 step 2). `test_demographics_turnover.py` holds the script
to the model and the census blind to it. What the engine does with the people it swaps is only in the game, and nothing
logs it:

The first check (2026-12-22, a copy of an October 1927 save, to April 1929) found the terms sized on too few pops where
births were floored in a famine: Oklahoma reached 43 billion people. Since fixed. Elsewhere the affected states' workforce
share rose 2.4 points against 0.5 in their neighbors', literacy fell 1.5 points against theirs, no faster in the quarters
with the terms than without, and unemployment rose about 2 points more; the census resetting the older save's skills hid
any cost to those.

**Passed on the fixed build (2026-12-22, the same save and dates).** Oklahoma held no term in its famine and a normal one
after it (355,000 people in 1929); the largest term was 0.71, and no state holding one moved by 10% in a quarter. Against
160 states without it in the same countries, 31 with it gained 2.0 points more workforce share and 1.1 points less literacy,
which fell no faster in the quarters with the terms than without. Four small, hungry states whose births the engine didn't
floor held it, and it stayed at its size there.

Still open, on any later save whose skills this build has already counted: skills in the affected states hold beside their
neighbors' over a few years. If they fall, halve `WF_TURNOVER_MAX`.
