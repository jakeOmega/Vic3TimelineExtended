# Vanilla 1.13 known bugs (not the mod's responsibility)

When triaging mod error-log entries, these vanilla 1.13 bugs surface even with the mod loaded but are pre-existing in vanilla itself. Verify any matching entry against vanilla source before spending time fixing.

Each entry: error text, vanilla file path with line, root cause, frequency observed in our 1.13 testing.

Every backticked `.txt` / `.gui` / `.yml` path in an entry, heading or body, becomes an anchor, and error.log lists the whole call stack. So don't anchor on a vanilla scripted effect, trigger or script value file the mod calls: the entry would also tag the mod's errors through it. Anchor on the vanilla caller at the bottom of the stack, and write any other path in plain text. `POST /validate/registries` warns `helper_anchor_mod_calls` for such an entry (#730). When the signature cannot match a mod call, say why in the entry, right under the heading:

```
- reviewed: helper anchor, signature cannot match a mod call (<why>)
```

Each line of an entry's first code block is a message substring, and the entry tags an error whose message holds any of them (`:NNN` line numbers fold to `:N`). Write message text there, never a bare path: `common/x/y.txt:12`, `y.txt:12` or `Script location: <path>` on its own matches that file at every line, so it tags every error whose stack runs through the file, mod-caused ones included. The STATE_HAWAII entry's path line hid 42 mod lines that way (#873). The heading's path already restricts the file, and the loader warns on a path-only line, and on an entry with no signature at all (`POST /validate/registries`). It also warns (`mod_only_anchor`) on an entry anchored on a file only the mod has, which a backticked mod path in the body does as easily as the heading; a mod file that replays vanilla content (the generated ideologies) takes `- reviewed: mod anchor, <why>`. Message text that names the faulting file, such as `Div/0 near <path>` or `Value of wrong type in '<path>`, is fine; check that the mod doesn't override that file (`05_transfer_money.txt` was the mod's).

When the message is generic and mod script can reach the vanilla file too (an AI strategy, a diplomatic catalyst, a vanilla on_action or scripted trigger the mod calls), put a stack line under the heading. The entry then tags only an error none of whose stack frames is a mod file, that is, a path that exists in the mod (#863):

```
- stack: vanilla only
```

It also settles a helper anchor for the mod's script calls, whose errors carry the calling file in their stack; `helper_anchor_mod_calls` still counts a mod `.gui` that reads the helper, since a GUI read leaves no frame. It protects only when no other entry on the same anchor can match the message, since the first match tags the line; the loader warns when one can. Nor can it see a mod cause with no mod frame, such as vanilla code iterating mod content (the ship-transfer entry's mutual articles). Leave it off when the message itself pins vanilla's bug: STATE_HAWAII's `Invalid right side during comparison 's'` is vanilla's typo whatever sets off the AI evaluation, so a UN ballot's stack doesn't make it the mod's.

Some entries tag lines with a mod file in their stack on purpose: the mod's override of a vanilla GUI file that keeps vanilla's faulty block, the mod's own `replace/` loc file. `scripts/analysis/log_triage.py` lists a vanilla entry's mod-framed lines under "Hidden by a vanilla entry, with a mod file in the stack", marked NOT REVIEWED, since that is also how a hidden mod error looks (#873, #1194). Once you have read them, say why they are vanilla's:

```
- reviewed: mod frame, <why the mod file in the stack is not the cause>
```

A message both sides can cause, with nothing in the line to tell which, goes on the watch list at the end of this file instead of in a section that hides it.

> **Re-verify pass due (2026-07-03, 1.13.9 migration):** vanilla 1.13.6–1.13.9 modified 24 of the files tracked below (notably `movement_events.txt`, `agitators_events/coup_events.txt`, `treaty_articles/31_ship_transfer.txt`, `journal_entries/07_hokkaido.txt`, `laws/00_distribution_of_power.txt`, `ideologies/01_character_ideologies.txt`, `scripted_effects/00_victoria_ip4_scripted_effects.txt`). Spot-diffs were inconclusive — line numbers have shifted and some flagged regions were rewritten. On the next `log-triage` run against a 1.13.9 session, retire any entry whose error no longer appears rather than trusting the stale line numbers here.

## Vanilla bugs the mod fixes

Most bugs in this file are left to vanilla. A few hurt play enough that the mod patches them, and each patch is meant to go once vanilla fixes the bug. So each one:

- starts its file, or its block, with `# VANILLA FIX:`, naming this section and when to remove it (`git grep -l "VANILLA FIX:" common/ events/ gui/` lists them);
- has a test that reads the committed `vanilla_parsed/` and fails once vanilla has fixed the bug, or has changed what the patch restates, so the rebuild after a vanilla patch names it (`docs/guides/vanilla_patch_runbook.md` § 6c);
- has a row here. No `###` heading: this section holds no log signatures.

| Bug | Mod fix | Remove when | Test |
|---|---|---|---|
| Caesaropapism, a variant of State Religion, doesn't count as State Religion where vanilla lists only `law_state_religion`: the state-church Urban Center method (`unlocking_laws`), and the Free Churches, secular bureaucrats and secular academia methods and the Public and Private Schools laws (`disallowing_laws`). The engine doesn't read a variant as its parent there: a Caesaropapist Russia was kept on Free Churches and ran Public Schools (Workshop report, 2026-11-08). The mod fixes five of the six; Public Schools stays allowed under Caesaropapism by design (owner, 2026-11-08, on a second Workshop comment: the state that runs the church runs the schools too), and the test fails if vanilla starts disallowing it. Vanilla's other two variants, the Millet System and People of the Book, have the same gaps and are left as they are (tolerant variants, perhaps meant to allow these). The sweep that found these, every vanilla list naming a parent law without its variants, also turned up Manorialism, Bakufu, Neo-Absolutism, Sakoku, the Canton System, Homesteading and Colonial Administration; each may be intended, and none is fixed | `common/production_methods/te_vanilla_caesaropapism_fix.txt`, `common/laws/te_vanilla_caesaropapism_fix.txt` (Private Schools only): each list restated with `law_caesaropapism`; `gen_law_consistency.py` reads Private Schools' | Vanilla lists `law_caesaropapism` in them | `test_vanilla_caesaropapism_fix.py` |
| Vanilla's two royalist movement types put a data call in their type names: `movement_royalist_absolutist` is "[COUNTRY.GetCustom('absolutist_or_tsarist_movement')] Movement" (and `movement_royalist_constitutional` the same with `royalist_or_tsarist_movement`), which their `_name` keys splice. The engine draws a type's name as plain text, so wherever it names the type the call printed verbatim: the header of an effect tooltip that enters the movement ("[COUNTRY.GetCustom('absolutist_or_tsarist_movement')] Movement" over the lines of an Absolutist organization's petition answer, `te_pa_org.5`, 2026-12-18) and vanilla's `state_pop_support_movement_royalist_*` modifier names, which the mod's Private Actors modifiers use | `localization/english/replace/timeline_extended_override_l_english.yml`: the type names plain ("$movement_royalist_absolutist_short$ Movement", as vanilla's `conservative_movements_list_tt` words them), and vanilla's call moved into `_name`, which the engine reads with `COUNTRY`, so Russia's movement is still the Tsarist Movement | Vanilla's type names hold no data call, or its `_name` keys stop splicing them | `test_vanilla_royalist_movement_names.py` |
| Vanilla names its treaty-article play, `dp_default_treaty_article`, `$war_goal_treaty_article_type_name$`, a key it never defines, so the play's notice and its name read the raw key: "France started a war_goal_treaty_article_type_name Diplomatic Play against Lucca" when Private Actors pressed a Corporate Concessions demand (owner's game, 2026-12-15). Vanilla never starts the play itself (`possible = { always = no }`); the mod's `te_pa_gp_press` and the UN's force options do | `localization/english/replace/timeline_extended_override_l_english.yml` defines `war_goal_treaty_article_type_name` as "Treaty Enforcement" | Vanilla defines the key, or names the play otherwise | `test_vanilla_treaty_article_play_name.py` |
| Vanilla's dynamic names for the Russian Civil War's Green warlords at Vologda and Samara are `rus_warlord_komi_peasant_republic` and `rus_warlord_orenburg_peasant_republic` (`common/dynamic_country_names/00_dynamic_country_names.txt:142` and `:238`), keys it never defines; its loc has the unused `rus_warlord_komi_people_republic` and `rus_warlord_orenburg_peoples_republic` instead. The country's name read the raw key (owner's game, 2026-12-25). No other name in that file lacks its key on 1.15.3 | `localization/english/replace/timeline_extended_override_l_english.yml` defines both, worded as vanilla's Russian Peasant Republic | Vanilla defines the keys, or uses the ones it has | `test_vanilla_russian_warlord_names.py` |
| The game can crash (RVA `0x4404880` on 1.15.3) when several states pass 500 infrastructure (`PAVED_ROAD_MIN_INFRASTRUCTURE`) on one day, up or down, in countries with Paved Roads. The parallel state update rebuilds each such state's road connections on its own thread, and all of them append to one list with no lock, so a list freed by one thread is written by another. Read from the exe and four crash dumps (2 and 24 December 2026). One January 2044 save crashed in 4 of 9 launches without the fix and none of 6 with it. The mod reaches it more than vanilla, whose games end soon after the technology (`.claude/skills/log-triage/lessons.md`, the `0x4404880` section) | `common/defines/te_vanilla_paved_road_crash_fix.txt` raises the threshold to 1,000,000, so no state crosses it. Cost: no paved roads, so a state of 500 infrastructure without a railway keeps hardened or dirt roads | Paradox fixes the update. Patch notes are the only sign, since the bug is in the exe; the test fails if vanilla changes the define or its technology | `test_vanilla_paved_road_crash_fix.py` |
| Vanilla's `war_support_from_taking_loans` and `war_support_from_servicing_debt` divide `principal` by `credit`, which wraps past 2,147,483,647 (`scripting_best_practices.md`). An indebted country with a larger debt ceiling reads a negative one at war and loses no war support for its debt, or a far too small one and loses too much, up to 0.5 a week. Read from the script (2026-12-25); not seen in a game | `common/script_values/zz_te_war_support_debt.txt` restates both with `scaled_debt`, the same ratio, which doesn't wrap | Vanilla no longer divides by `credit` there | `test_credit_reads.py` |
| Vanilla's South American national identity entries (`je_south_american_national_identity_emergence`, then `je_south_american_national_identity`) open to any South American country with a Spanish-speaking primary culture, except four unions, but their effects and `culture_south_america.1` to `.3` know eleven republics by tag. Any other country runs the chain with no culture to change. A Brazil that formed the mod's South American Union did, October 2 to 5, 1956: its neighbors read "Genesis of the  culture" with all three names blank, no culture changed, and `events/brazil/culture_south_america.txt:894` logged about 4,800 lines in one second (owner's game, 2026-12-28). Read from the script, not seen: a republic that forms the Union during the second entry completes it at once, since no homeland test names the Union | `common/journal_entries/te_fix_south_american_identity.txt` restates both entries: shown and completed only for `te_has_south_american_identity` (`formable_gating_triggers.txt`), with a hidden outcome that ends either one for any other country | Vanilla shows the first entry only to countries it has a culture for | `test_vanilla_south_american_identity_fix.py` |
| Vanilla's `ai_has_reasons_to_not_oppose_law` compares `imposed_law`, a law, with `scope:law.type`, a law type, so a law another country imposes never counts as a reason for the AI not to oppose it, and each read logs an error (the `03_political_strategies.txt` entry below; 112 in a 1946 start's twenty years, 2026-12-31). Its +750 weight toward enacting that law comes from a sister trigger that compares law with law, and works | `common/scripted_triggers/00_a_te_vanilla_forced_law_fix.txt` restates the trigger with `imposed_law ?= scope:law`. Not seen in a game | Vanilla compares law with law there | `test_vanilla_forced_law_fix.py` |

## Comparisons that can never pass, or always pass

A trigger that compares a bounded value against a literal outside its range is constant, and the engine logs nothing. Vanilla has two, both on a 0-to-1 value compared against 25 (`scripting_best_practices.md` § "Activism, Turmoil and Their Kin Run 0 to 1"). The mod doesn't patch them. `trigger_range_audit.py --root <game>` finds them; `test_trigger_range_audit.py` holds `vanilla_parsed/` to the one it can see, since the snapshot has no events. No `###` heading: this section holds no log signatures.

| Where | Comparison | What it does |
|---|---|---|
| `movement_events.6` (A Rally in the City), option a, at `events/movement_events.txt:968` | `scope:relevant_movement.political_movement_radicalism <= 25` | Always true: the option adds loyalists in the state whatever the movement's activism. It reads as meant for 0.25. |
| `invoke_doctrine_of_lapse`, the AI's `propose_score`, at `common/diplomatic_actions/46_doctrine_of_lapse.txt:151` | `scope:target_country.capital = { turmoil > 25 }` | Never true: the +10 for a target whose capital is in turmoil never applies. The mod's three aid articles made the same test until 2026-11-15 (#1829). |

A related oddity, seen in the file and in no log: `gfx/portraits/portrait_modifiers/01_headgear.txt:5007` and `:5023` keep the Maasai out of a headgear with `THIS = cu:maasai`, in upper case where vanilla's other culture tests write `this`. Vanilla writes `THIS =` in upper case in more than a hundred lines of `common/` and `events/`, so it most likely reads the same. Nothing to patch (#2366).

## Latent crashes the mod does not patch

Vanilla script that can crash the game but has not been seen to. The mod leaves each one alone until the row's condition is met. If it is met, the patch follows § "Vanilla bugs the mod fixes" above. No `###` heading: this section holds no log signatures.

| Where | What can crash | Patch it when |
|---|---|---|
| Goods Transfer (`goods_transfer`), its `possible` at `common/treaty_articles/13_goods_transfer.txt:32`, and its weekly `non_fulfillment` condition at line 78 | `is_market_reachable_for_trade` with no `is_country_alive` guard. On a country with no states the trigger can search from a null capital and crash the game: 1.15.1, RVA `0xd63d38`, where the mod's banking contagion did it in a 2026-11-16 observer run (#1871; `scripting_best_practices.md` § "`is_market_reachable_for_trade` Crashes the Game on a Country With No States"). The `possible` is evaluated with a stateless country in scope: the AI's treaty weighing read its line 44 for one in the 2026-11-08 observer run (the stateless-country entry under § "Script errors observed"). Line 78 reads the source country of a goods transfer that is already in force. Checked against 1.15.1 (`vanilla_parsed/`). | A crash at RVA `0xd63d38` (or the same site on a later version) with the mod's contagion guarded. Then make a `# VANILLA FIX:` that puts `is_country_alive = yes` ahead of both reads (on the source country for line 78), and report it to Paradox. `unguarded_uses()` in `test_banking_contagion_alive_guard.py` flags both uses when run on the vanilla file. Two things first (#1872's review): an INJECT appends its guard after vanilla's lines, so the patch needs a REPLACE of the article, the owner's call; and that checker counts no guard placed first inside a scope change or an `any_*` trigger, so it would flag line 78's natural fix (`source_country = { is_country_alive = yes … }`) until it learns that case. |

## Script errors observed

### `common/ai_strategies/00_default_strategy.txt:5065` — invalid `region` event target
- stack: vanilla only

```
Error: Event target link 'region' returned an invalid object
```

The `strategic_region_scores` block does `any_scope_state = { region = scope:region }` but `scope:region` is unset in some evaluation contexts. Vanilla bug. **818 occurrences** in a ~10-year observer-mode session.

### `common/scripted_buttons/ryukyu_rivalry_buttons.txt:131, 142, 153, 517` — invalid `this` comparison

```
Error: Invalid right side during comparison 'this'
```

Lines like `c:CHI ?= this` evaluate `this` in scopes where it's not a country. Vanilla bug. **72 occurrences** in observer-mode.

### `common/journal_entries/04_indian_famines.txt:25`, `common/journal_entries/03_afghanistan.txt:397-414`, `common/journal_entries/00_alaska.txt:137`, `common/company_types/00_companies_asia.txt:353`, `common/company_types/00_companies_mp1.txt:1346`, `common/company_types/00_companies_americas.txt:342`, `common/company_types/00_companies_soi.txt:415` — invalid `region` event target

```
Event target link 'region' returned an invalid object
```

Same root cause as the AI strategy bug: `region` event target is invalid in the JE / company-type evaluation scope (typically when iterating across pseudo-states or substates that don't carry a strategic region). **40+ occurrences total across these definitions.**

### `common/on_actions/00_on_actions_monthly.txt:145` — invalid country/strategic-region

```
Error: has_strategic_region_interest_tier trigger [ Invalid Country or StrategicRegion! ]
```

The `colonial_claims_check` on-action has `has_strategic_region_interest_tier = { strategic_region = root.region ... }` where `root.region` is sometimes invalid. Vanilla bug. **10 occurrences.**

### `common/script_values/command_values.txt:373` — `naval_battle_size` produces type-none and Div/0

```
Value of wrong type in 'common/script_values/command_values.txt:373'. Got value of type 'none'
Div/0 near common/script_values/command_values.txt:373
```

The `naval_battle_size` script value reads `scope:military_formation.num_ships_not_in_battle` and later divides by it; in some evaluation contexts the formation/ship count is unset, producing a none-typed value and a divide-by-zero. Vanilla bug. **136 occurrences (124 type-none + 12 div/0)** in a single 1.13 mod session.

### `common/naval_battle_conditions/00_naval_battle_conditions.txt:210, 263` — `fixed_range` in non-random context

```
range directive used, but no randomization is available! Might be in a trigger rather than effect.
```

Multiple naval conditions use `intensity = { fixed_range = { min = X max = Y } }` (line 210 = `naval_condition_squall`/similar, line 263 = a later condition). The engine evaluates these in a context it doesn't consider randomized. Vanilla bug, same root cause across all `fixed_range` uses in this file. **9+ occurrences per session.**

### `events/iberia_events/ip4_coup_events.txt:562` — Div/0 in `add_radicals` divisor

```
Div/0 near events/iberia_events/ip4_coup_events.txt:562
```

The Spanish-coup (`ip4`) golpista-radicalisation block computes `add_radicals = { value = { add = scope:golpista_general.num_units_share divide = owner.army_size } }` and `owner.army_size` is 0 in some evaluation contexts (e.g. owner has no standing army at coup-resolution time). Vanilla bug. **6 occurrences** in a single 1.13 mod session.

### `common/dynamic_country_names/00_dynamic_country_names.txt:832` — `owns_entire_state_region` in country_definition scope

```
Error: owns_entire_state_region trigger [ Wrong scope for trigger: country_definition, expected country ]
```

Dynamic-country-name `trigger` blocks evaluate in `country_definition` scope, but the entry around line 832 (Centrocaspian Dictatorship and similar) calls `owns_entire_state_region`, which requires `country` scope. Vanilla bug — should be wrapped in a `country = { ... }` accessor or use a country_definition-compatible alternative.

### `common/on_actions/00_on_actions_yearly.txt:559` — `c:JAP`/`c:CHI` compared without `exists` guard

```
Error: Event target link 'c' returned an unset scope
Error: Invalid left side during comparison 'c'
```

The Ryukyu-rivalry `coin_toss` trigger does `c:CHI = this` / `c:JAP = this` without first checking `exists = c:CHI` / `exists = c:JAP`. When either tag isn't on the map (released, formed, or yet-to-spawn), the engine logs both errors. Vanilla bug.

### `common/journal_entries/07_hokkaido.txt:24` — `s:STATE_HOKKAIDO.region_state:JAP` unset

```
Error: Failed to scope to country by tag 'JAP'
Error: Event target link 'region_state' returned an unset scope
```

The Hokkaido JE's `possible` block reaches `s:STATE_HOKKAIDO.region_state:JAP` without checking whether `c:JAP` exists or owns any part of Hokkaido. When JAP isn't on the map (released, replaced by another tag, or absent in scenario start), the trigger fails. Vanilla bug.

### `common/journal_entries/00_congo_free_state.txt:121, 127, 133` — the Free State's status line reads its opinion before the entry starts
- stack: vanilla only

```
Failed to fetch variable for 'free_state_international_opinion' due to not being set
Event target link 'var' returned an unset scope
Invalid left side during comparison 'var'
```

`je_free_state` is shown while inactive (`is_shown_when_inactive`: a monarchy, `scramble_for_africa_complete`, no `free_state_created`), and its `status_desc` compares `var:free_state_international_opinion` with 90 and 45, a variable only the entry's own activation sets. So every frame the journal draws the inactive entry logs these three lines at each of the three `triggered_desc`s. In the owner's 1910 game (2026-11-03) it was 13,720 lines in 18 seconds with the journal open, enough to rotate all six error.log generations. The mod doesn't override the file. Vanilla bug; cosmetic, apart from the log volume.

### `common/journal_entries/00_negotiation_quests_je.txt:973` — `je_negotiate_sol`'s timeout reads the interest group's promise variable with no guard
- stack: vanilla only

```
Failed to fetch variable for 'promise_quest_degree' due to not being set
Event target link 'var' returned an unset scope
Invalid left side during comparison 'var'
```

The timeout of `je_negotiate_sol` (an interest group's promise to raise the standard of living, from the Iberian negotiation events) adds two and a half years when `scope:ig.var:promise_quest_degree = 4`, with a bare `=` and no `has_variable`. The variable is set on the interest group by vanilla's negotiation event (events/iberia_events/negotiation_events, in its `immediate`) and removed by vanilla's own promise clean-up (common/scripted_effects/04_negotiation_scripted_effects), so a timeout read after the clean-up, or for an interest group that never had it, logs these three lines; which of the two it was is not traced. 2026-11-13: five sets in four seconds of a 1945 game (7 and 8 February 1946), while the game ran. The mod has no file at this path and names neither the entry, the variable nor the promise effects anywhere. Vanilla bug; the timeout then takes its base seven and a half years.

### `common/journal_entries/00_communism.txt`, `events/communism.txt`, `events/election_events/*.txt`, `common/political_movements/02_cultural_movement.txt` — `leader = { ... }` without `has_leader` guard
- stack: vanilla only

Affected vanilla files (all share the same root cause):
- `common/journal_entries/00_communism.txt:185`
- `events/communism.txt:526`
- `events/psychology_events.txt:26`
- `events/pm_events.txt:313`
- `events/election_events/election_liberal_events.txt:219`
- `events/election_events/election_contextual_events.txt:243`
- `events/election_events/election_neutral_events.txt:31`
- `events/election_events/election_conservative_events.txt`
- `events/election_events/election_moderate_events.txt`
- `events/election_events/election_generic_events.txt`
- `events/election_events/election_other_parties_events.txt`
- `events/election_events/communist_fascist_election_events.txt`
- `common/political_movements/02_cultural_movement.txt:1096`
- `events/red_scare_events.txt:102, 125, 283, 306, 954`
- `common/character_interactions/00_character_interactions.txt`
- `common/journal_entries/00_fascism.txt`
- `events/agitators_events/government_petition_events.txt`
- `events/commander_events.txt`
- `events/prostitution_events.txt`
- `common/parties/conservative_party.txt:936, 947`
- `common/parties/religious_party.txt:357`
- `events/agitators_events/agitators_election_events.txt:1194, 1200, 5101`
- `events/soi_events/00_lobbies_events_03.txt:220, 245, 300, 858, 1729, 2507`
- `events/agitators_events/land_ownership_law_events.txt:1947`
- `events/ig_suppression_events.txt:771` (the suppression entry's ending event reads `scope:target`'s leader; 2026-11-08, Mecklenburg's Trade Unions)
- `events/1848.txt:840, 958, 1089` (three 1848 events' triggers call the `can_have_radical_leader` scripted trigger, which reads each group's `leader` first; 2026-11-17, Croatia's Trade Unions, one `Could not get leader` and one unset `leader` line per event in one second, no mod frame)

```
Error: Could not get leader of interest group
Error: Event target link 'leader' returned an unset scope
Error: Invalid left side during comparison 'popularity'
Error: Invalid right side during comparison 'popularity'
```

`je_vanguard`, the related communism-event option, most election-event branches, and the cultural-movement leader-recruitment path iterate `any_interest_group = { leader = { ... } }` without first checking `has_leader = yes`. Marginal IGs and IGs in newly-formed or recently-released countries can lack a leader for several months. Vanilla pattern across multiple content systems — affects every country running these JEs/events/movements while an IG is leaderless. The `popularity` comparisons are a character interaction reading the missing leader's popularity.

Mod script reaches the same reads, through a vanilla trigger it calls on a leaderless interest group or a diplomatic catalyst it sets off; those stacks carry a mod frame and stay visible (`- stack: vanilla only`, #863). Across the 2026-10-10 and 2026-10-11 observer runs that was 410 lines (UN ballots 170, the nuclear crisis events 170, the nuclear custody events 70), against 3,732 with no mod frame. A country can also stay leaderless for good, which multiplies these lines: about 1,700 an hour from one country in 2026-10-07's France game. Vanilla's Indian-revolution hack (the `00_code_on_actions.txt:5440` entry below) retires the rebels' interest-group leaders and the engine fails to replace them, so the groups keep pointing at deleted characters and never get new ones. Count a country's lines per hour before blaming the scripts above. 2026-10-10: about 200 lines from the conservative and religious parties' scripts (`leader` read for party membership) for one revolt-born country, the Baluchistani Uprising.

### `common/political_lobbies/00_political_lobbies.txt:536, 545, 554, 563, 572` — a lobby's ideology terms read each governing group's leader, with no guard
- reviewed: mod frame, the mod frame is an effect that sets off the engine's lobby re-evaluation (a relations change, a diplomatic catalyst); the read is vanilla's lobby appeal on a governing group that has no leader

```
Could not get leader of interest group
Event target link 'leader' returned an unset scope
```

The lobby appeal's ideology terms (`### Ideologies`) walk `scope:target_country`'s groups in government and call `interest_group_has_liberal_ideology` and its four siblings (vanilla's scripted triggers, plain path common/scripted_triggers/00_scripted_triggers.txt:1664 to :1688), each a bare `leader = { ... }`. A governing group with no leader logs both lines at each of the five, every time the engine scores a lobby for that country. The engine scores lobbies after a change of relations or a diplomatic catalyst, so the stack often carries the mod effect that made the change, which is why this entry reviews the mod frame instead of leaving it to the leader entry above (`- stack: vanilla only`). Seen: 2026-11-19, Croatia's Trade Unions, 40 lines in one second from a UN ballot's catalyst (un_vote_cast_effects.txt); 2026-12-13 (1961.1.1), Guatemala's Intelligentsia and Catholic Church, 60 lines in one second from the nuclear taboo event's Champion option (events/nuclear_taboo_events.txt, `nd_taboo_opt_champion`, whose only acts are a modifier and `change_relations` with the armed great powers). The mod writes no lobby script. A country whose groups stay leaderless for good logs these at every lobby scoring: count its lines per hour, and read the save, before blaming the effect in the frame (the leader entry above).

### `common/treaty_articles/18_acquire_monopoly_for_company.txt` — `Event target link 'type' returned an invalid object`

```
Error: Event target link 'type' returned an invalid object
```

Vanilla acquire-monopoly-for-company article references `scope:article.input_building_type` (and chained `type` lookups) in trigger contexts where the article scope hasn't bound the building_type yet. Surfaces when the article appears in a treaty draft before the input_building_type is selected. **57+ occurrences** in a single 1.13 mod session.

### `common/war_goal_types/03_conquer_state.txt:156-185` — `has_strategic_region_interest_tier` invalid country/region

```
Error: has_strategic_region_interest_tier trigger [ Invalid Country or StrategicRegion! ]
```

The `conquer_state` AI evaluation block calls `has_strategic_region_interest_tier` in scopes where either the country or strategic region argument doesn't resolve. Same family as `00_on_actions_monthly.txt:145`. Vanilla bug. **6+ occurrences per session.**

### `common/on_actions/00_code_on_actions.txt:7300-7400` — intentional vanilla `debug_log` calls

Plain English messages emitted by intentional vanilla `debug_log = "..."` calls in election / party / revolution on-actions. Substring patterns that catch every variant:

```
Election Campaign
Party Created
Party Disbanded
Coalition Created
Coalition Disbanded
Society Created
Society Disbanded
Created - 
Disbanded - 
```

Vanilla 1.14 also logs every party by name, `[party] Created - [country]` (line 7399) and `[party] Disbanded - [country]` (line 7407), which the last two lines catch. Examples seen in the wild: `Election Campaign Started`, `Election Campaign Ended`, `Conservative Party Created`, `Revolutionary Coalition Disbanded`, `Fascist Party Created`, `Patriotic Party Created/Disbanded`, `Faith Party Created`, `Anarchist Society Disbanded`, `Agrarian Party Created/Disbanded`, `Free Trade Party Created/Disbanded`, `Communist Party Created`, `Christian Party Disbanded`, `Clerical Party Created`. These are debug telemetry, not errors. Recognize and skip — they dominate `mod_only=true` triage during election cycles because the categorizer can't distinguish intentional `debug_log` from real errors.


### `common/on_actions/00_code_on_actions.txt:5209, 5565` — `handle_revolutionary_sps` removes an insurrectionary group from government
- stack: vanilla only

```
remove_ruling_interest_group effect [ InterestGroup is insurrectionary ]
add_ruling_interest_group effect [ InterestGroup is insurrectionary ]
```

Under a single-party state the on_action calls `handle_revolutionary_sps`, whose `every_interest_group` (logged at common/scripted_effects/00_victoria_scripted_effects.txt:3558) removes every governing group without a party, including one already in revolt, which the engine refuses; the next block (line 3565) adds every party group not in government, again including one in revolt. 10 lines across the 2026-10-10 and 2026-10-11 runs. `- stack: vanilla only` because the message is generic and mod script removes ruling groups too.

### `common/on_actions/00_code_on_actions.txt:3847, 6727` — on_actions read a scope their caller did not set
- stack: vanilla only

```
Event target link 'scope' returned an unset scope
Undefined event target 'target'
Undefined event target 'diplomatic_play'
set_variable effect [ This scope doesn't support variables. Scope: empty ]
```

`on_country_released_as_company_subject` (line 3847) opens `scope:target` and sets a variable on it, and a Japanese diplomatic-play on_action (line 6727) opens `scope:diplomatic_play`; in some firings the engine sets neither. One or two lines each in the 2026-10-10 and 2026-10-11 runs.

### `common/on_actions/00_code_on_actions.txt:1833` — diplomats expelled by script set off an on_action with no diplomatic action
- reviewed: mod frame, the mod only calls `set_diplomats_expelled` (Expel their diplomats, covert_warfare.2 option c); the block that fails is vanilla's

```
untyped effect [ Scoped object is not valid. Type: Diplo action
```

`on_diplomats_expelled` runs whenever `set_diplomats_expelled` does, with the diplomatic action as its root. Vanilla uses the effect only inside its own Expel Diplomats action; called from an event there is no action, so the root is invalid and the block is dropped. All it holds is the We Are Not Amused achievement. The expulsion itself doesn't depend on it. Two lines for each expulsion, one for each side (2026-12-29, two games).

### `common/on_actions/00_code_on_actions.txt:5766` — a won secession reads the rebels' capital after they lost it
- stack: vanilla only

```
Event target link 'capital' returned an invalid object
Event target link 'state_region' returned an invalid object
save_scope_as effect [ Scoped object is not valid. Type: State Region
```

The on_action saves `scope:target`'s `capital.state_region` as `former_rebel_capital` (vanilla's comment: the capital's owner is already dead), but a rebel country left with no states has no capital. One line each in a 2026-10 observer run.

### `common/on_actions/00_code_on_actions.txt:7224` — dynamic state names set hub names vanilla has no port name for
- stack: vanilla only

```
set_hub_names effect [ Attempting to assign a key that does not have localization to a hub ]
```

The dynamic state-name effects (common/scripted_effects/00_dynamic_state_names_europe.txt, e.g. Wallonia `set_hub_names = french` at line 4980, Posen `set_hub_names = polish` at 1375) switch every hub of a state to one culture's names. Vanilla's loc has each culture's city, farm, mine and wood names for Wallonia and Posen, plus a port name for one culture only (`HUB_NAME_STATE_WALLONIA_port_german`, `HUB_NAME_STATE_POSEN_port_russian`), though neither state region has a port hub. The log doesn't name the hub, so which key the engine misses is unconfirmed; it logs once per switch. 2 lines across the 2026-10-10 and 2026-10-11 runs.

### `common/on_actions/00_code_on_actions.txt:957` — a flagship's loss compares its owner with a Great Britain that is gone
- stack: vanilla only

```
Error: Invalid right side during comparison 'c'
```

`on_flagship_destroyed` checks for the Nobody Did Their Duty achievement with `scope:ship.owner ?= c:GBR`. The `?=` covers an unset owner, not a missing Great Britain, so once no country holds GBR every flagship sunk logs this line (the same shape as the Ezo Republic's `c:JAP` entry). Once, 2026-11-26, at 2046.2.3 of a 2045–2046 game, no mod frame. The mod has no copy of the file and no hook on `on_flagship_destroyed`; that GBR was gone is read from the line itself (`c:GBR` fails only when no country holds the tag), not from a save.

### `common/defines/00_defines.txt`, `common/defines/00_ai.txt`, `common/defines/00_graphics.txt` — define macro not specified warnings

```
defined in 'common/defines/00_
Maybe a define macro is missing
```

Vanilla defines that reference macros which aren't always set. Cosmetic warning during startup. Confirmed examples include `CIVIL_WAR_UPRISING_STATE_EXCESSIVE_ARMY_FRACTION`, `BUILDING_MAX_PROFIT_TO_PAUSE_HIRES`, `HIGH_POP_THRESHOLD`, `ROLE_RULER`, `MIN_COMBAT_UNITS_FOR_MULTIPLE_COMMANDERS_*`, `RETIRE_COMMANDER_INTERACTION_KEY`, `COMMANDER_DESIRED_RANK_DISPARITY_*`, and (new in 1.13.9, `00_graphics.txt`) `FLAGSHIP_DECORATION_LOCATOR` — vanilla emits one entry per macro per startup. (Signature narrowed to `common/defines/00_` so a *mod* define warning from extra_defines.txt still surfaces in triage — an earlier revision wrongly listed the mod's own `WORLD_MARKET_MONOPOLY_MIN_SHARE` here; that define was dead config and has been removed from extra_defines.txt.)

### `common/laws/00_distribution_of_power.txt:1` — `set_only_legal_party_from_ig` + `remove_ruling_interest_group` on invalid IG
- reviewed: helper anchor, signature cannot match a mod call (the mod calls only `inherit_free_elections_effect` from this file, for Anarchy's Tradition of Free Elections, and it runs nothing but `add_amendment`; the signature is `set_only_legal_party_from_ig` and `remove_ruling_interest_group` errors). The mod's law-consistency cascade (`te_fix_inconsistent_laws`, from `on_law_activated`) can activate `law_single_party_state`, so these errors can carry its frames, but they are still vanilla's unguarded `on_activate` (2026-10-27: one of three activations that session came through the cascade)
- reviewed: mod frame, open question #1852 (is the law sweep running in a half-built revolutionary country?): a mod-framed line of this entry is that question's only log trace, so read each new one against the issue. What is settled is whose the failing effects are: the mod runs neither (no `set_only_legal_party_from_ig` or `remove_ruling_interest_group` in its common/ or events/), it only activates Single-Party State (the law-consistency sweep's `activate_law`, or `create_dynamic_country` copying its origin's laws), and vanilla's `on_activate` logs the same with no mod in the stack (22 of the 26 lines of 2026-11-14)

```
Error: set_only_legal_party_from_ig effect [ Invalid target interestgroup ]
Error: remove_ruling_interest_group effect [ InterestGroup is insurrectionary ]
Country in scope has no parties
```

A start that sets the law in history logs one `set_only_legal_party_from_ig` line per one-party country, because history runs before there are rulers, and by the script the country is left with no legal party named (read in saves on 2027-01-02: no `only_legal_party` under `parties`, and second parties form): the start has to name it afterwards, as the 2026 start's `te_modern_start_only_party` does (12 lines in a 1946 start, 2026-12-31). Vanilla `law_single_party_state` (and adjacent governance laws) call `set_only_legal_party_from_ig` and `remove_ruling_interest_group` in `on_activate` blocks without guarding against insurrectionary or absent IGs. Same family as `00_victoria_ip4_scripted_effects.txt:449`. Vanilla bug. The resignation event (`events/resignation.txt:414`) reaches the same `remove_ruling_interest_group` error through vanilla's scripted effect when the ruling group has joined a revolution (2026-10-06, twice). The mod reaches the `set_only_legal_party_from_ig` line too, without calling this file's helpers: a country formed by a planned decolonization (form_decolonized_country, from option a of decolonization_events.400) activates the law it is given, whose `on_activate` names a group the new country lacks (2026-10-24, one line, `:1311`). So the `reviewed` note above holds for helper calls only; a mod-framed line of this signature is still the vanilla law's missing guard. Read again on 2026-11-14 (#1818), a 1949–1957 game with 26 lines: `:1314` is `set_only_legal_party_from_ig = ruler.interest_group` and `:1324` the `remove_ruling_interest_group` inside `every_interest_group = { limit = { is_in_government = yes NOT = { has_party = yes } } … }`, which does not leave out an insurrectionary group. Four lines had a mod frame. Three came on 1954.6.30 as a nested cascade, outermost frame first: a law had just been activated and `fix_incompatible_laws` replaced a second one (extra_on_actions.txt:1862; the hand-written fixer in extra_effects.txt, whose first branch gives a country with a voting law and No Campaign Finance Laws Unregulated Donations); that activation ran the generated sweep (`te_fix_inconsistent_laws`, extra_on_actions.txt:1891, into extra_law_consistency_generated.txt), whose Distribution of Power step put Single-Party State in place of the law it found barred; and the law's `on_activate` logged one `set_only_legal_party_from_ig` line and two `remove_ruling_interest_group` lines, so by the messages the country had no ruler's group to name and two insurrectionary groups in government. The fourth was a planned decolonization again (decolonization_events.txt, option a of `.401`; 1956.4.22). The other 22 lines had no mod frame, on six days. One set of three among them, on 1954.9.2, is about three minutes of play after the framed three and may be the same country, so it is not counted as a second case. **Open (#1852):** in the sweep the voting laws are barred only by `law_chiefdom` or `law_command_economy`, and Chiefdom is what Governance Principles holds before it is set. So the framed three may be a revolution's country swept while the engine was still giving it its laws, the start-date fault mid-game, with a law replaced that its origin held; or a Command Economy country whose revolution demanded a voting law, where the sweep did what it is for. The log cannot tell them apart: not which country it was, nor its other laws, and no save of that game between 1947.1 and 1958.2 is kept. The issue proposes a once-a-game self-check; since 2026-11-27 it is in, `law_sweep_unbuilt_country` (BROKEN for reading A) with an `INFO law_sweep_new_country` line (`docs/testing/law-consistency-playtest.md`). **Read again on 2026-11-19 (1.15.2, saves either side):** a framed line came on 1978.10.4 (`:1343`, through extra_on_actions.txt:1902 and extra_law_consistency_generated.txt:7195) while Kalat's socialist uprising was being built (its party lines that second name "Revolutionary PREFIX Kalat"), with no `set_only_legal_party_from_ig` line, so this time the country had a ruler. Vanilla's own `on_revolution_start` then logged the same `remove_ruling_interest_group` message through `handle_revolutionary_sps` (00_victoria_scripted_effects.txt:3207), having found the uprising in Single-Party State. Kalat held Oligarchy and Agrarianism; its uprising held Command Economy (the movement's, after the copied Agrarianism) and Single-Party State in place of Universal Suffrage, which vanilla's own `disallowing_laws` bar under Command Economy, and Labour Suffrage needs Council Republic. So the sweep judged a law the uprising really held and chose as designed: the second reading, for this case. The build also overwrote the banking cascade's State-Owned Banking with Kalat's copied law (`scripting_best_practices.md`, the `on_law_activated` section). An unframed set on 1980.10 (launch of 15:17) was Kaarta's uprising copying Kaarta's own Single-Party State before it had a ruler: vanilla's path, no mod involved.

### `gui/block_windows.gui:650` — malformed item desc

```
gui/block_windows.gui:650 - Malformed item desc '', item descriptions can only contain a single child and no properties
```

Vanilla GUI script for blocked-windows panel has a malformed item desc (empty string). Visual-only — single occurrence per session.

### `gfx/map/spline_network/military_route_graphics/02_railroad_vehicles.txt:7` — invalid `market` event target

```
Error: Event target link 'market' returned an invalid object
```

Vanilla railroad-vehicle graphics definition reads `market` in a scope where it's not bound. Surfaces in routine map-rendering ticks. Vanilla bug.

### `common/scripted_effects/00_victoria_ip4_scripted_effects.txt:449` — bad-state checks on coup IGs
- reviewed: helper anchor, signature cannot match a mod call (the mod calls only `inherit_free_elections_effect` from this file, for Anarchy's Tradition of Free Elections, and it runs nothing but `add_amendment`; the signature is `abandon_revolution`, `add_ruling_interest_group` and `remove_ruling_interest_group` errors)

```
Error: abandon_revolution effect [ InterestGroup's country doesn't have a valid growing revolution ]
Error: remove_ruling_interest_group effect [ InterestGroup is insurrectionary ]
Error: add_ruling_interest_group effect [ InterestGroup is insurrectionary ]
```

Iberia DLC (IP4) coup-resolution scripted effects call `abandon_revolution` / `remove_ruling_interest_group` on IGs whose state doesn't match the effect's preconditions (no growing revolution to abandon, IG already insurrectionary), and line 462 puts an insurrectionary golpista IG back in government with `add_ruling_interest_group` (from `ip4_coup_events.txt:456`). Vanilla bug — the effects should be guarded but aren't.

### `common/diplomatic_catalysts/00_diplomatic_catalysts.txt:2333, 2413` — the event catalysts offer the overlord lobbies an appeasement factor they do not list
- reviewed: mod frame, the mod's own events create the catalyst; the factor the overlord lobbies reject is the catalyst's

```
is a valid appeasement reason for political lobby 'lobby_pro_overlord'
is a valid appeasement reason for political lobby 'lobby_anti_overlord'
```

`change_appeasement` takes only a factor the lobby type lists for the sign of the amount (`appeasement_factors_pro` for a gain, `appeasement_factors_anti` for a loss; `scripting_best_practices.md` § `change_appeasement`'s `appeasement_special_events_*` Factor). `catalyst_event_positive` (line 2333; 2334 before 1.15.1) and `catalyst_event_negative` (line 2413; 2414 before) pass `appeasement_special_events_positive` / `_negative` to both `add_lobby_appeasement_from_diplomacy_unidirectional` and `add_overlord_lobby_appeasement_from_diplomacy`. The country lobbies list both factors. Neither overlord lobby lists either one, on either side, so the overlord half of every event catalyst is rejected. That includes catalysts the mod creates from its own events (28 `create_diplomatic_catalyst` calls in nine files), and it's still the catalyst's defect. Once, 2026-10-04, for `lobby_pro_overlord`.

This entry used to blame vanilla's lines 285 and 292 for `appeasement_relations_decreased` failures, anchored on the lobby effects file (00_lobby_effects.txt) and read as a `factor`/`reason` field mix-up. Those vanilla calls are signed correctly. The failures were five mod event options that passed the factor with the signs reversed (fixed 2026-10-04), and the anchor hid them, because the mod's calls go through the same scripted effect and error.log lists every file in the call stack. Keep this entry anchored on the catalyst and its signature on the lobby type.

### `common/ideologies/01_character_ideologies.txt:1781`, `:3365`, `:8438`, `:8671` — wrong-scope triggers in character/IG scope
- reviewed: mod anchor, common/ideologies/modified.txt is apply_ideologies.py's replay of vanilla's ideologies, so these vanilla errors are logged at the mod's copy

```
Error: ig_approval trigger [ Wrong scope for trigger: character, expected interest_group ]
Error: is_in_government trigger [ Wrong scope for trigger: character, expected interest_group ]
Error: any_diplomatically_relevant_country trigger [ Wrong scope for trigger: character, expected country ]
Error: any_diplomatically_relevant_country trigger [ Wrong scope for trigger: interest_group, expected country ]
```

Vanilla character-ideology blocks call IG-scope or country-scope triggers (`ig_approval`, `is_in_government`, `any_diplomatically_relevant_country`) without the right enclosing scope. Vanilla bug across multiple ideologies (e.g. integralist `lawmaker_ideology` and `non_loyalist_political_strength` at `:8438`/`:8671` forget the `owner ?= { ... }` wrap that vanilla applies correctly at `:4705`/`:4941` for the same trigger). Surfaces in mod's auto-generated `common/ideologies/modified.txt` because `apply_ideologies.py` faithfully replays the vanilla content (so the error references both the vanilla source and the regenerated copy). Will go away when vanilla fixes it — do not patch around it in `ideology_modifications.py`. What the `is_in_government` lines cost (read in the script, 2026-12-31; 35 lines in a 1946 start's twenty years): in `non_interest_group_leader_weight`, Vanguardist loses its +50 under a one-party Council Republic and Anarchist its +75 under Anarchy, for a character whose group governs. Fascist, Authoritarian, Integralist and others write the same test correctly, inside `interest_group ?= { … }`.

### `events/iberia_events/ip4_coup_events.txt:401` — `capital` effect in character scope

```
capital effect [ Wrong scope for effect: character, expected country ]
```

Vanilla IP4 coup-resolution event calls `capital = ...` on a character scope where it expects country scope. Single-line bug. Skip.


### `events/iberia_events/ip4_coup_events.txt:716, 722, 728, 734` — coup weights read Home Affairs in a country without it

```
Event target link 'institution' returned an invalid object
```

A coup option's AI weight steps up with `owner.institution:institution_home_affairs.investment >= 2` … `>= 5`, unguarded. A country with no Home Affairs institution (no internal-security law that creates it) has nothing for `institution:` to return, so each of the four checks logs once per evaluation. 4 lines across the 2026-10-10 and 2026-10-11 observer runs.

### `events/movement_events.txt:815`/`:820` — `Undefined event target 'relevant_state'` cascading into wrong-scope effects

```
Undefined event target 'relevant_state'
Event target link 'scope' returned an unset scope
add_loyalists_in_state effect [ Wrong scope for effect: none, expected state ]
add_radicals_in_state effect [ Wrong scope for effect: none, expected state ]
add_modifier effect [ Wrong scope for effect: none
```

Vanilla political-movement event references `event_target:relevant_state` where it's not bound in the immediate scope; cascade emits "unset scope" + `add_loyalists_in_state` / `add_modifier` "Wrong scope for effect: none". Single root cause, three log lines — recognize as one vanilla bug, not three.

### `events/agitators_events/exiles_events_02.txt:677` — an exile event reads interest-group leaders with no guard
- stack: vanilla only

```
Could not get leader of interest group
Event target link 'leader' returned an unset scope
```

Vanilla's exile event reads `leader` on every interest group of the country without checking it has one. On 2026-10-25 (1915) it fired for India, whose groups' leaders had been deleted (the Indian-revolution entry, `00_code_on_actions.txt:5440`): five unset `leader` lines and one `Could not get leader` line a group. The mod doesn't override the file.

### `events/agitators_events/exiles_events_02.txt:1169, 1173` — an exile freed by the melodrama event is made a group leader before joining a group
- stack: vanilla only

```
set_as_interest_group_leader effect [ Character has no valid Interest Group ]
```

`exiles_more_events.6`'s first outcome moves the villain to the country (`transfer_character = ROOT`), frees the character from exile and then runs `set_as_interest_group_leader = yes`, once in the effect and once inside its `custom_tooltip`. A character freed from exile has no interest group yet, so both lines error and the character leads nothing. Once each, 2026-11-06 observer game (about 1850). The mod neither overrides the file nor calls `free_from_exile_effect`.

### `events/russo_chinese_events.txt:372` — Vladivostok's option adds loyalists in a state scope
- stack: vanilla only

```
add_loyalists effect [ Wrong scope for effect: state, expected country ]
```

`russo_chinese.3.b` runs `add_loyalists = { value = large_radicals strata = upper }` inside `scope:vladivostok_scope`, a state; the effect takes a country, so no loyalists are added. The port and `modifier_vladivostok_civilian` in the same block still apply. Once, 2026-11-06 observer game (about 1850). The mod doesn't override the file.

### `events/neighbor_events.txt:627, 628` — `neighbor_neighbor_state` unset
- stack: vanilla only

```
Undefined event target 'neighbor_neighbor_state'
Event target link 'scope' returned an unset scope
add_radicals_in_state effect [ Wrong scope for effect: none, expected state ]
```

Vanilla's neighbour event reads a saved state it didn't save in that branch, and the radicals effect after it runs on no state. Once on 2026-10-25. The mod doesn't override the file.

### `events/agitators_events/coup_events.txt:983`/`:984` — `Undefined event target 'legacy_of_democracy_state'` cascading into wrong-scope effects

```
Undefined event target 'legacy_of_democracy_state'
Event target link 'scope' returned an unset scope
add_radicals_in_state effect [ Wrong scope for effect: none, expected state ]
add_modifier effect [ Wrong scope for effect: none
```

Same pattern as `movement_events.txt:815`. Vanilla coup-event references an unbound event target; cascades into `add_radicals_in_state` / `add_modifier` "Wrong scope for effect: none". One vanilla bug, three log lines.

### `events/ig_suppression_events.txt:1016` — `Event target link 'scope' returned an invalid object`

```
Event target link 'scope' returned an invalid object
```

Vanilla IG-suppression event accesses a saved scope that has been invalidated by the time the option fires. Vanilla bug. Skip.

### `common/treaty_articles/31_ship_transfer.txt:54` — `Event target link 'scope' returned an invalid object`

```
Event target link 'scope' returned an invalid object
```

Vanilla ship-transfer treaty article references a scope that's invalidated during certain treaty-evaluation paths. High repeat count under treaty-heavy gameplay. Vanilla bug. Skip.

Not registered, because the mod causes them: in 1.14.5 the same article's `SHIP_TRANSFER_REQUIRES_RECIPROCAL_ARTICLE` check (line 58) runs `any_scope_article_option = { NOT = { has_type = alliance } NOT = { has_type = defensive_pact } target_country = scope:source_country }`. It leaves out vanilla's only two mutual articles, but the mod adds four more (`joint_military_exercises` and `intelligence_sharing_pact` in common/treaty_articles/extra_treaty_articles.txt, `cultural_exchange_program`, `nuclear_arms_limitation`), so a treaty holding one logs `Can only get target_country of directed article options. <article> is not directed`, `Event target link 'target_country' returned an unset scope` and `Invalid left side during comparison 'target_country'` (34 lines across the 2026-10-10 and 2026-10-11 observer runs, all from the first two). Until 2026-10-11 the bare `31_ship_transfer.txt:54` signature tagged them as this entry (#873). Since 2026-10-17 they are tracked mod noise (mod_known_noise.md, open_issues.md L27).

### `events/agitators_events/land_ownership_law_events.txt:945`/`:946` — `Undefined event target 'farmer_wealth_concentration_state_scope'` cascading into wrong-scope effects

```
Undefined event target 'farmer_wealth_concentration_state_scope'
Event target link 'scope' returned an unset scope
add_radicals_in_state effect [ Wrong scope for effect: none, expected state ]
```

Same pattern as `movement_events.txt:815` and `coup_events.txt:983`. Vanilla `land_ownership_law_events.7` option `c` references an unbound `scope:farmer_wealth_concentration_state_scope`; cascades into "unset scope" + `add_radicals_in_state` "Wrong scope for effect: none". One vanilla bug, three log lines.

### `events/slave_revolts.txt:38` — `Could not get leader of interest group` in revolt-synthesized country

```
Could not get leader of interest group
Event target link 'leader' returned an unset scope
```

Vanilla slave/peasant-revolt event walks `every_interest_group` and reads `leader` on each, but revolt-synthesized countries (e.g. "Indian Peasant Revolt") have IGs with no leader set yet. Six IG names per occurrence (`Armed Forces`, `Anglican Church`, `Industrialists`, `Landowners`, `Petite Bourgeoisie`, …) — recognize as one vanilla bug per revolt, not six. Skip.

### `events/india_events/princely_states.txt:61` — `change_relations` same-country self-loop

```
change_relations effect [ Trying to change relations between the same country
```

Vanilla princely-states event has `change_relations` between two scope refs that resolve to the same country (commonly seen with Oudh). Vanilla bug; the event is missing a `NOT = { this = scope:other }` guard. Skip.

### `events/royal_wedding.txt:351` — `remove_character_role` on character without that role

```
remove_character_role effect [ Attempting to remove role that character does not have
```

Vanilla royal-wedding event removes a role that the chosen wedding character doesn't carry. Vanilla bug; should be wrapped in `has_role = X` limit. Skip.

### `events/royal_wedding.txt:112, 205, 206, 210` — unbound option-branch scope

```
Undefined event target 'marriage_country_1'
Event target link 'scope' returned an unset scope
Event target link 'ruler' returned an invalid object
ruler effect [ Wrong scope for effect: none, expected country ]
change_relations effect [ Wrong scope for effect: none, expected country ]
Invalid left side during comparison
```

Vanilla royal-wedding event references `scope:marriage_country_1` in option-branch triggers before the option that binds it has run. Cascades into "Invalid left side during comparison" on the same line. Cosmetic — the AI score branch evaluates to false and the option's relative weight stays at the base. One vanilla bug, four log lines per event firing.

### `events/peoples_springtime.txt:693, 1111, 1112, 1124` — multiple revolution/variable errors

```
abandon_revolution effect [ InterestGroup's country doesn't have a valid growing revolution
add_ruling_interest_group effect [ InterestGroup is insurrectionary
remove_ruling_interest_group effect [ InterestGroup is insurrectionary
Failed to fetch variable for 'springtime_timer_var'
has_variable trigger [ This scope doesn't support variables. Scope: empty ]
Event target link 'var' returned an unset scope
Invalid left side during comparison 'var'
```

Vanilla 1848-Springtime event chain has multiple flaws: `abandon_revolution` is called without checking the country still has a growing revolution; `add_ruling_interest_group` / `remove_ruling_interest_group` are called on insurrectionary IGs (not legal); and `springtime_timer_var` is read before it's been set in some branches. All vanilla bugs across the same 1848-Springtime event tree. Skip.

### `common/on_actions/00_on_actions_monthly.txt:206` — `retire_character` on already-dead character

```
retire_character effect [ Character is already dead
```

Vanilla character-aging on-action calls `retire_character` without a `is_alive = yes` guard. Vanilla bug. Skip.

### `events/japan_events/ep2_shogunate_events.txt:726`, `events/soi_events/00_lobbies_events_03.txt:503`, `events/psychology_events.txt:136`, `events/brazil/pedro_brazil_events.txt:1042` — `ruler = { ... }` without `has_ruler` guard

```
Event target link 'ruler' returned an invalid object
```

Vanilla event triggers read `ruler = { ... }` properties without an outer `has_ruler = yes` guard. Throws when the country has no ruler (vacant throne, revolt-synthesized country, regency edge cases). Same root cause across all four files; recognize as one vanilla pattern, not four. Likely more files share this — match the message `Event target link 'ruler' returned an invalid object` for any new occurrence. 2026-10-04: also the council-republic checks in `common/parties/anarchist_party.txt:156` and `common/parties/communist_party.txt:440` (`owner = { ruler = { has_ideology = … } }`), two lines each. 2026-10-05: also the Caudillo event's trigger in `events/brazil/caudillo.txt:201` (`ruler = { interest_group ?= { … } }`), two lines. 2026-10-18: also the Exile interaction's "ideology not too close" check in `common/character_interactions/00_character_interactions.txt:570, 576, 582, 588, 594` (`owner.ruler = { has_<x>_ideology = yes }` in `exile_character`'s `possible`), five lines in one second with no mod frame. 2026-11-08: also Seek Royal Marriage's `possible` in `common/diplomatic_actions/45_seek_royal_marriage.txt:56` (`scope:target_country = { … ruler = { is_adult = yes … } }`), one line with no mod frame. Since 2026-10-25 the two party checks log at the mod's copy of them instead: see the next entry.

### `common/parties/zz_te_party_join_weights.txt:482, 815` — vanilla's council-republic ruler reads, replayed in the mod's join weights
- reviewed: mod anchor, the file is gen_party_join_weights.py's restatement of vanilla's party join_weight fields, and these two lines are vanilla's

```
Event target link 'ruler' returned an invalid object
```

First Past the Post (#1165) injects the `join_weight` of every vanilla party but the revolutionary one, and an injected field replaces vanilla's whole field, so the generator restates vanilla's lines around the mod's two terms. The engine then runs the mod's copy and reports the mod's line. The two reads are vanilla's council-republic checks from anarchist_party.txt:156 and communist_party.txt:440 (`owner = { has_law_or_variant = law_type:law_council_republic ruler = { has_ideology = ideology:ideology_vanguardist } }`), which the entry above lists at their vanilla lines. They log when a council republic has no ruler: one line each, 2026-10-31 at 02:22:49, with no other frame. Don't add `?=` in the generator, which restates vanilla word for word; the lines go when vanilla guards them. The entry tags that message at any line of the file, so it would hide a `ruler` read in the mod's own terms too; `test_first_past_the_post.py` keeps the terms, and the triggers they call, free of one.


### `events/soi_events/00_lobbies_events_03.txt:1675` — `scope:relevant_lobby_member` unset in `lobby_events.52`

```
Undefined event target 'relevant_lobby_member'
Event target link 'scope' returned an unset scope
add_modifier effect [ Wrong scope for effect: none
```

The default option (`lobby_events.52.a`) adds `lobby_member_pol_str_negative` to `scope:relevant_lobby_member`, which the event did not bind in that firing. One line each in the 2026-10-10 run.

### `common/scripted_effects/00_victoria_ep2_scripted_effects.txt:1177` (called from `common/journal_entries/07_iwakura_mission.txt`) — `var:current_expedition_location_var` unset

```
Event target link 'var' returned an invalid object
Could not get country from scope!
```

Vanilla Iwakura-mission scripted effect reads `var:current_expedition_location_var.techs_researched` without checking the variable is set. When the expedition location var is unset (expedition not yet dispatched / cleared), the chain throws "var invalid" + "Could not get country from scope". Same family as the unset-event-target cascade. Vanilla bug. Skip.

### `events/agitators_events/agitators_law_events.txt:921` — `Undefined event target 'supporting_ig'` cascading into wrong-scope effects

```
Undefined event target 'supporting_ig'
Undefined event target 'supporting_ig_leader'
Event target link 'scope' returned an unset scope
add_modifier effect [ Wrong scope for effect: none
has_trait trigger [ Wrong scope for trigger: none, expected character ]
add_trait effect [ Wrong scope for effect: none, expected character ]
```

Same pattern as `movement_events.txt:815`, `coup_events.txt:983`, and `land_ownership_law_events.txt:945`. Vanilla `agitators_law_events.9` option `b` references an unbound `scope:supporting_ig`; cascades into "unset scope" + `add_modifier` "Wrong scope for effect: none". One vanilla bug, three log lines.


### `events/agitators_events/agitators_law_events.txt:743, 750` — `scope:neutral_ig` unset when the option runs

```
Undefined event target 'neutral_ig'
add_amendment effect [ Invalid sponsor ]
```

The option adds a modifier to `scope:neutral_ig` (line 743), then attaches an amendment the same group sponsors (line 750), but the event never bound `neutral_ig` in that firing, so the modifier is skipped and the amendment has no sponsor. One line each in the 2026-10-10 run.

### `events/agitators_events/revolution_events_01.txt:1291` — `Event target link 'home_country' returned an invalid object`

```
Event target link 'home_country' returned an invalid object
```

Vanilla revolution event reads `home_country` on a scope where it isn't always set (typically when the referenced character has no recorded home_country). Engine logs the failure and skips the dependent effect. No mod-side fix.

### `events/agitators_events/revolution_events_01.txt:1700, 1705, 1724, 1729` — Siege of the Arsenal options read a revolution the immediate didn't save
- stack: vanilla only

```
Event target link 'scope' returned an invalid object
add_civil_war_progress effect [ Scoped object is not valid. Type: Civil war
```

`revolution_pulse1_events.15` saves `ongoing_revolution` in its `immediate` from `random_civil_war = { civil_war_save_scopes = yes }`, and its trigger also accepts a secession (`any_secession_ongoing`). Both options then move that civil war's progress with no check that the scope holds one. On 2026-10-25 it held the null civil war (`Civil war (4294967295)`, logged when the option was taken). While the event sat open it logged 290 lines in three seconds, one per read per frame, with no mod frame. The mod neither overrides nor fires the event, and doesn't override `civil_war_save_scopes`. No mod-side fix.

### `events/technology_events.txt:220` — radio event's opium option reads a ruler the immediate didn't find
- stack: vanilla only

```
Undefined event target 'radio_ruler'
Event target link 'scope' returned an unset scope
```

`technology_events.20` saves `radio_ruler` from `random_scope_character = { limit = { is_ruler_of_own_country = yes } }`, but its trigger doesn't require a ruler, so a country without one gets the event with the scope unset. The opium option's `trigger` then reads it, one pair of lines per evaluation (2026-10-25, once). No mod-side fix.

### common/scripted_effects/00_government_type_change_effects.txt:19, 20 (called from `common/government_types/05_council_republics.txt`) — `get_ruler_for` unset cascading into `set_character_as_ruler` wrong-scope

```
Event target link 'get_ruler_for' returned an unset scope
set_character_as_ruler effect [ Wrong scope for effect: none, expected character ]
```

Vanilla council-republics government-type transition tries to install a ruler via `scope:country.get_ruler_for = ...` when the country has no eligible ruler character; the second error is the classic cascade from the first (the now-`none` scope passed into `set_character_as_ruler`). One vanilla bug, two log lines. Anchored on the vanilla caller alone, not the helper file: the mod's own government types (timeline_extended_governments.txt) call the same `change_to_*` helpers, so a helper anchor would tag their errors as vanilla (#730).

### `events/iberia_events/ip4_anarchism_events.txt:610` — `Event target link 'civil_war_origin_country' returned an invalid object`

```
Event target link 'civil_war_origin_country' returned an invalid object
```

Vanilla anarchism event reads `civil_war_origin_country` on a scope where the saved scope is unset (typically when fired outside a civil-war revolt-spawned context). Engine logs the failure and skips the dependent effect; can fire hundreds of times per game tick if the calling iterator is broad. Same shape as `revolution_events_01.txt:1291` (`home_country` invalid). No mod-side fix.

2026-10-04: the same link in `common/journal_entries/03_korea.txt:233`, where `random_country = { limit = { civil_war_origin_country = scope:korea_scope } }` asks it of every country, most of which are not revolts. 189 lines in one tick, one per country.


### `events/iberia_events/ip4_anarchism_events.txt:315` — `scope:propaganda_of_the_deed_victim` unset

```
Undefined event target 'propaganda_of_the_deed_victim'
Event target link 'scope' returned an unset scope
kill_character effect [ Wrong scope for effect: none, expected character ]
```

Option `anarchism_events.2.b` runs `scope:propaganda_of_the_deed_victim = { kill_character = yes }` when the event saved no victim, so the kill falls on an empty scope. One line each in the 2026-10-10 run.

### `events/iberia_events/regency_events.txt:114-120` — `Undefined event target 'ig_candidate_1'` cascading into wrong-scope effects/triggers

```
Undefined event target 'ig_candidate_1'
Event target link 'scope' returned an unset scope
set_character_as_ruler effect [ Wrong scope for effect: none, expected character ]
set_variable effect [ This scope doesn't support variables. Scope: empty ]
is_immortal trigger [ Wrong scope for trigger: none, expected character ]
```

Iberian regency event references `scope:ig_candidate_1` without ensuring the saved scope was established earlier in the chain. Cascades into multiple wrong-scope effects/triggers downstream — same shape as `movement_events.txt:815` and `agitators_law_events.txt:921`. One root cause, five log lines.

### `common/scripted_triggers/00_ip4_victoria_scripted_triggers.txt` — `owner` trigger called in `amendment_type` scope
- reviewed: helper anchor, signature cannot match a mod call (only `amendment_banned_from_enactment` reads `owner` where an amendment type is in scope, and the mod never calls it; it calls this file's `ig_counts_as_marginal`, `country_is_colonial_or_company` and `character_has_*_ideology` triggers from interest group, country and character scopes; #730)

```
owner trigger [ Wrong scope for trigger: amendment_type, expected country, building, character, new_combat_unit, company, decree, institution, interest_marker, interest_group, journal_entry, law, market
```

Iberia DLC (IP4) scripted trigger calls `owner` while scoped to an `amendment_type`, which the trigger doesn't support. Vanilla bug. Skip.

### `common/scripted_triggers/ip4_negotiation_triggers.txt:156` — `any_interest_group` in `law` scope

```
any_interest_group trigger [ Wrong scope for trigger: law, expected country ]
```

Vanilla IP4 negotiation trigger iterates `any_interest_group` from a `law` scope (expected country). Also surfaces via `common/scripted_effects/04_neg_event_options_scripted_effects.txt` and `events/iberia_events/negotiation_events.txt:267` in the call chain, plus a sibling `owner trigger [ Wrong scope for trigger: amendment_type ]` (same root family as the 00_ip4_victoria_scripted_triggers.txt entry above). Vanilla bug. Skip.

### `common/scripted_effects/00_expedition_effects.txt:3` — `unassign_from_formation` on a commander not in a formation

```
unassign_from_formation effect [ Scope commander is not assigned to a formation ]
```

Vanilla `set_as_expedition_leader` calls `unassign_from_formation = yes` on a character who isn't currently assigned to a formation. Fires when an expedition leader is picked from a non-mobilized commander (e.g. `west_america_expedition_events.txt`). Harmless — the unassign is a no-op. Vanilla bug. Skip.

### `events/ig_revolutions.txt:289` — `join_revolution` with no growing revolution

```
join_revolution effect [ InterestGroup's country doesn't have a valid growing revolution ]
```

Vanilla revolution event calls `join_revolution` on an IG whose country has no growing revolution at the time the effect resolves (the precondition lapsed between event fire and option). Vanilla bug — the effect should be guarded but isn't. Skip.

### `common/naval_mission_types/00_naval_mission_types.txt:97` — `source_country` read on a non-directed treaty article

```
Can only get source_country of directed articles. cultural_exchange_program is not directed
Event target link 'source_country' returned an unset scope
Invalid left side during comparison 'source_country'
```

Vanilla naval-mission logic at `:97` calls `source_country` on a treaty article unconditionally, but `source_country` is only valid on *directed* articles. The error names the mod's mutual article `cultural_exchange_program` (common/treaty_articles/108_cultural_exchange.txt) because that's what's in scope when a country with that article active evaluates the mission — but the unsafe assumption is in **vanilla** code (vanilla mutual articles like defensive pacts trip it identically). The mod article correctly uses `kind = mutual`; making it directed would be wrong. Three log lines, one vanilla root cause. Register-and-skip; cannot be fixed mod-side.

### `common/treaty_articles/14_treaty_port.txt:425` — article `infamy` preview reads an unset `scope:state`
- stack: vanilla only

```
Value of wrong type in 'common/treaty_articles/14_treaty_port.txt
```

Vanilla's Treaty Port article computes `infamy = { value = 0  scope:state = { add = state_infamy_value } … }` with no guard. While the treaty designer has the article listed but no state picked yet, the engine re-evaluates that block every render frame with `scope:state` unset, so `state_infamy_value` is read in a `none` scope and the value comes back typed `none`. Roughly 7,300 lines in a six-generation rotation (2026-09-20) — the single largest log producer in that session, and it cascades into the `00_infamy_values.txt` entry below. Nothing mod-side triggers it: the mod's `treaty_draft_panel.gui` / `treaty_panel.gui` overrides only add company-input rows. Cosmetic; cannot be fixed mod-side without overriding the whole vanilla article.

### `common/script_values/00_infamy_values.txt:40, 50, 60, 87, 97, 110, 122, 136, 194` — state-scoped infamy triggers evaluated in `none` scope
- stack: vanilla only

```
is_incorporated trigger [ Wrong scope for trigger: none, expected state ]
is_homeland_of_country_cultures trigger [ Wrong scope for trigger: none, expected state ]
any_scope_culture trigger [ Wrong scope for trigger: none, expected country, state ]
has_claim_by trigger [ Wrong scope for trigger: none, expected state ]
is_land_adjacent_to_state trigger [ Invalid target state ]
has_strategic_region_interest_tier trigger [ Invalid Country or StrategicRegion! ]
Event target link 'root' returned an invalid object
Scoped object of type 'state' is not valid (State NULL_STATE
Value of wrong type in 'common/script_values/00_infamy_values.txt
```

Downstream cascade of the `14_treaty_port.txt:425` entry above: `state_infamy_value` is a state-scoped script value, so every state trigger inside it errors once per render frame when the treaty designer evaluates the article without a chosen state. Eight distinct trigger errors per frame, ~7,800 lines in one six-generation rotation (2026-09-20). Same root cause, same verdict — register and skip.

2026-11-09 (1.15): the war-goal half of the same cascade words it differently when the target state's handle is null, where before the scope was unset: `<trigger> trigger [ Scoped object of type 'state' is not valid (State NULL_STATE (x000000)) ]` at fourteen lines of this file (`event_target_comparison_trigger`, `is_incorporated`, `is_homeland_of_country_cultures`, `any_scope_culture`, `or`, `root`), once each in the second after a save load, followed by the Conquer State entry's `scope:target_country` lines below. The AI was weighing a Conquer State goal whose state had gone.

2026-11-26: `Value of wrong type in 'common/script_values/00_infamy_values.txt:40'. Got value of type 'none'` (the soft-cap `limit` on `state_infamy_population_share_uncapped`), twice in the second Return State's preview logged the same message (the Return State entry below), in a new 1836 game.

### `common/ai_strategies/00_default_strategy.txt:3950, 3977, 4379` — the AI's `recklessness` reads a target country that isn't there
- stack: vanilla only

```
Event target link 'scope' returned an invalid object
```

The default strategy's `recklessness` (from line 3945) reads `scope:target_country` in three places with no `exists` test: whether the target is an unrecognized country, whether its infamy is at pariah level, and whether it is a rival or holds the country's homelands. Where the engine asks for the figure with a target that is no longer valid, each logs once, so the three always come in equal numbers: 63 each over two hours of the owner's game of 2026-11-29 (1918 to 1927), no mod frame (#2174). Those three terms then add nothing. What asks for it with a dead target isn't known. The mod's `INJECT:ai_strategy_default` never touches the block. `- stack: vanilla only` keeps a mod effect that sets off the same read visible.

### `common/naval_battle_conditions/00_naval_battle_conditions.txt:210` — `range` directive used inside a trigger

```
range directive used, but no randomization is available! Might be in a trigger rather than effect. Invocation near 'common/naval_battle_conditions/00_naval_battle_conditions.txt:210'
```

A vanilla naval-battle-condition script value uses a `range = { … }` directive from a context the engine can't randomize in (the message's own guess — "might be in a trigger rather than effect" — is the diagnosis). The value falls back to a deterministic result. Vanilla file, not present in this mod. Cosmetic.

### `common/ai_strategies/00_default_strategy.txt:2382` — `s:STATE_HAWAII` names a state region that does not exist

```
Invalid right side during comparison 's'
```

Vanilla's default AI state-value script weights Hawaii with

```
if = {
	limit = {
		has_journal_entry = je_hawaiian_interest
		scope:target_state = { state_region = s:STATE_HAWAII }
	}
	add = { value = 50  desc = "STATE_VALUE_JE_HAWAII" }
}
```

but the state region is called **`STATE_HAWAIIAN_ISLANDS`** (`map_data/state_regions/05_north_america.txt:920`). `s:STATE_HAWAII` occurs exactly once in the whole vanilla game — this line — and is defined nowhere, so the comparison's right side never resolves. A missed rename.

Fires per AI state-value evaluation, so the volume is large once it starts: 5,708 lines in a nine-minute window (2026-09-20). Consequence in vanilla and modded games alike is that the `+50` Hawaii weighting never applies; the AI simply doesn't prefer Hawaii the way the script intends.

Not mod-caused and not worth fixing mod-side: this mod's common/ai_strategies/edited_default_strategy.txt is an `INJECT:ai_strategy_default` that adds law/institution scoring and never touches the state-value block, and correcting the typo would mean carrying a copy of that whole block across every vanilla patch for a cosmetic AI-weight miss. Note the trigger is condition-gated, so an earlier log window with zero occurrences is not evidence it is new. Until 2026-10-10 the signature also held this file's path, which the matcher reads with any line number, so the entry tagged every error with the default strategy anywhere in its stack: 42 mod lines from UN ballots in that day's run (`Event target link 'capital' returned an invalid object`, fixed in the mod).

### `common/war_goal_types/21_return_state.txt:40, 57, 69, 70, 83, 84` — war-goal `infamy` preview reads `scope:target_country` before it is bound
- stack: vanilla only

```
scope:target_country trigger [ Scoped object of type 'country' is not valid (Country  (4294967295)) ]
Event target link 'scope' returned an invalid object
Value of wrong type in 'common/war_goal_types/21_return_state.txt
```

The same shape as the `14_treaty_port.txt:425` entry above, in the war-goal half of the diplomacy UI. Each of these vanilla war goals computes `infamy = { … }` with a `multiply` whose `limit` opens `scope:target_country = { is_subject_of = root … }` unguarded, and the play UI evaluates the block to preview the infamy cost before a target country is bound. `Country (4294967295)` is the engine's invalid handle (`0xFFFFFFFF`). The sibling `scope:target_state = { add = state_infamy_value }` on the line above is the same bug that drives the `00_infamy_values.txt` cascade.

The same block appears in `common/war_goal_types/03_conquer_state.txt` (`:69`, `:83`) and `common/war_goal_types/00_annex_country.txt` (`:66`, `:81`); all three are listed here so the basename index covers them.

20 lines in one session (2026-09-20). In 1.15.1 the same reads sit one line lower (70 and 84, the `scope:target_country = {` lines) and log `Event target link 'scope' returned an invalid object`: four lines on 2026-11-17, all while the game was paused (the war-goal preview), with no mod frame. Not mod-caused: this mod defines only `te_reunify_country` and `te_un_mandate_restore_state` under `common/war_goal_types/`, and references `wg_return_state` / `wg_conquer_state` / `wg_annex_country` nowhere in `common/` or `events/`. Cosmetic — the `multiply` simply fails its limit, so the subject-related infamy discounts don't apply during the preview.

1.15.2 (2026-11-19): the same unguarded `scope:target_country = {` logs at `common/war_goal_types/14_liberate_subject.txt` (`:53`, the liberty-desire limit) and `common/war_goal_types/20_regime_change.txt` (`:61`, `:76`, the loyal and rebellious subject multipliers), nine lines over three launches, each beside the `00_infamy_values.txt` `root` lines. Two of the launches loaded the save with every mod missing, so these are vanilla's own; the mod overrides neither file.

2026-11-26 (1.15.2): `common/war_goal_types/26_transfer_subject.txt` logs the first message at `:66` and `:81`, the same unguarded `scope:target_country = { is_subject_of = root … }` in its loyal and rebellious subject multipliers: four lines over two launches of a 2045–2050 game, no mod frame. Return State's own `maneuvers` (`:40`) and `infamy` (`:57`) blocks, which open `scope:target_state` unguarded, log `Value of wrong type in 'common/war_goal_types/21_return_state.txt:N'. Got value of type 'none'` when the state is not bound: five lines in one second of a new 1836 game (1837.11.24), not paused, beside two lines of the same message at 00_infamy_values.txt:40 (entry above), so the AI weighing a Return State goal. The mod overrides neither file (its war goals are the five `te_*` files) and none of the script values they read (`state_infamy_value`, `state_infamy_population_share_uncapped`).

### `common/scripted_triggers/00_ai_triggers.txt:614, 624, 644` — AI regional-objective iterators meet a null objective (1.14.4)
- reviewed: helper anchor, signature cannot match a mod call (the mod calls only `ai_has_enact_weight_modifier_journal_entries` from this file, a law-commitment and journal-entry check with no regional-objective iterator; #730)

```
Scoped object of type 'ai_regional_objective' is not valid
```

`ai_is_regional_objective_local_country`, `ai_is_regional_objective_state` and `ai_is_regional_objective_protect_target` run `any_scope_regional_objective = { type = … }`, and the `type` comparison logs `AI Regional Objective (4294967295)`, the engine's null handle, as though the country's objective list held an empty slot. The AI evaluates them from `common/diplomatic_actions/00_relations_actions.txt` and treaty articles such as `common/treaty_articles/01_defensive_pact.txt`. About 1,300 lines in one session (2026-09-26), the second-largest source after the power-bloc invite burst. Not mod-caused as far as the log shows: the mod has no `common/ai_regional_objectives/` and none of the calling files. The null handle comes from engine-side objective bookkeeping; the scripts only read it.
The same null handle reaches `common/diplomatic_actions/56_stake_colonial_claim.txt` (`:241`), whose own `any_scope_regional_objective` check logged it 37 times on 2026-09-26. It also reaches `common/treaty_articles/02_guarantee_independence.txt` (`:188`) with no `00_ai_triggers.txt` frame in between, once on 2026-09-27.

### `common/ai_regional_objectives/00_ai_regional_objectives.txt:37` — the acquire-states objective counts against a missing map entry (1.14.4)

```
Count was less than zero
```

The acquire-states objective's `complete` trigger runs `any_scope_state = { owner = root  count > "root.variable_map(aro_acquire_states_map|scope:target_region)" }`. When the map has no usable entry for the region, the threshold comes out below zero and the engine clamps it. 3 lines in one session (2026-09-26). Not mod-caused: the mod has no `common/ai_regional_objectives/`.

### `common/script_values/ip4_cuba_values.txt:291, 337` — the Cuba journal entry reads `c:USA` without an existence check

```
Event target link 'c' returned an unset scope
Invalid left side during comparison 'compare_value'
Invalid left side during comparison 'average_sol'
```

The join-the-USA score reads `c:USA.prestige` (`:291`) and `"c:USA.average_sol"` (`:337`) with a plain link, not `?=`. Only the CSA branches check that their tag exists. When the USA is gone, every evaluation logs these four lines, and `common/journal_entries/06_cuba.txt` (`:379`) then logs the type-`none` line registered further down. On 2026-09-26 that was 336 lines, 84 evaluations in 19 minutes. `c:CUB` still resolved (Cuba held an election in that window). Not mod-caused: the mod has no Cuba content and overrides neither file.

### `common/political_movements/01_religious_movements.txt:305`, `events/soi_events/00_lobbies_events_01.txt:927`, `events/soi_events/00_lobbies_events_04.txt:878` — `leader = { … }` on an interest group without a leader

```
Could not get leader of interest group
Event target link 'leader' returned an unset scope
```

Vanilla reads an interest group's `leader` with no `?=`: the religious movement's `interest_group_can_join`, and the lobby events' `any_interest_group = { leader = { … } }`. When a group has no leader, each check logs two lines. Sibling of the `ruler = { … }` entry above. 2026-09-26: 155 lines, nearly all from one country (the formed Republic of India, Armed Forces most of all), across twenty minutes of play. If one country's groups stay leaderless that long again, find out why before reading it as this entry.

2026-10-04: the same read in `common/journal_entries/01_natural_borders_of_france.txt:17`, `events/ig_leaders.txt:384` and `events/oil_rush_events.txt:410`, 72 lines, all Khiva's Sunni Ulema. Khiva had lost every state and stayed alive while its war went on (see the landless-country entry below), so its groups had no pops to lead them. The lines start and stop with that window.

### `events/fascism_events.txt:98, 209, 210` — `c:BRZ` and `scope:general_2` read without an existence check

```
Event target link 'c' returned an unset scope
Invalid left side during comparison 'c'
Undefined event target 'general_2'
Event target link 'scope' returned an unset scope
retire_character effect [ Wrong scope for effect: none, expected character ]
```

`c:BRZ = this` (line 98) fails when Brazil no longer exists. `scope:general_2 = { retire_character = yes }` (lines 209–210) fails when the event found only one general to save. One line each per firing, 2026-09-26.

### `events/fascism_events.txt:168, 308` — `scope:general_2` and `scope:fascist_leader_2` read when only one was saved

```
kill_character effect [ Wrong scope for effect: none, expected character ]
Undefined event target 'fascist_leader_2'
Event target link 'scope' returned an unset scope
```

Two more reads of the event's second saved character with no existence check: `scope:general_2 = { kill_character = yes }` (line 168) and `scope:fascist_leader_2 = { has_role_of_type = politician }` (line 308). They fail when the event found only one. Sibling of the entry above; one or two lines a firing, 2026-10-05.

### `events/train_events.txt:28` and `events/agitators_events/revolution_events_02.txt:1777` — an interest group's `leader` read without `?=`

```
Could not get leader of interest group
Event target link 'leader' returned an unset scope
```

The railway event's `any_interest_group = { … leader = { is_busy = no … } }` and the revolution event's `ig:ig_trade_unions ?= { leader = { has_socialist_ideology = yes } }` guard the group but not its leader. Same pattern as the religious-movement and lobby entry above (2026-10-05: the Red Army in Satara, the Trade Unions in Tawantinsuyu, nine lines).

### `common/journal_entries/04_princely_states.txt:40, 41` — `scope:overlord_scope` used after a search that saved nothing

```
Undefined event target 'overlord_scope'
Event target link 'scope' returned an unset scope
post_notification effect [ Type mismatch, notification is incompatible with scope ]
```

The entry saves `overlord_scope` inside a search and then posts `struggle_for_sovereignty_message` to it unconditionally. When the search finds no overlord, both lines fail. Once in a session, 2026-10-05.

### common/scripted_triggers/00_diplomacy_triggers.txt:188 (from `common/script_values/00_infamy_values.txt:185`) — `scope:infamy_target_state.owner` passed as the target
- stack: vanilla only

```
Event target link 'owner' returned an invalid object
```

The infamy value calls `is_scripted_unification_conquest = { TARGET = scope:infamy_target_state.owner }`, and the trigger reads `$TARGET$` with no existence check, so it fails when that state's owner is invalid. Once in a session, 2026-10-05. Not anchored on the trigger file: the mod calls `has_treaty_alliance_with` from it nineteen times, and this signature would match any of those calls passing an invalid owner (#730). The mod's reunification war goal (te_reunify_country.txt) also adds `country_infamy_value`, so the helper-anchor check keeps flagging this entry until a triage names the vanilla caller at the bottom of the stack.

### `common/journal_entries/00_acw_entries.txt:311`, `common/journal_entries/00_hawaii.txt:21`, `common/journal_entries/00_indian_removal.txt:7`, `common/journal_entries/00_sick_man.txt:7`, `common/journal_entries/00_zanzibar.txt:7`, `common/journal_entries/01_algeria.txt:13`, `common/journal_entries/01_french_monarchism.txt:13`, `common/journal_entries/01_paris_commune.txt:108`, `common/journal_entries/02_brazilian_nation_building.txt:13`, `common/journal_entries/02_coffee_and_milk.txt:13`, `common/journal_entries/02_pedro_brazil.txt:13` — `is_shown_in_lobby` reads a tag that may be gone

```
Event target link 'c' returned an unset scope
Invalid left side during comparison 'c'
```

Each entry's `is_shown_in_lobby = { c:USA = THIS }` (Hawaii's `c:HAW`, Zanzibar's `c:OMA`, the Sick Man's `c:TUR`) uses a plain link, not `?=`. Loading a save in which the tag no longer exists logs both lines for each entry, four times per load (2026-10-05, a save in 2015). The mod overrides none of these entries. 2026-10-25: the Sick Man's too, in a 1988 save without the Ottomans. 2026-12-04, 1.15.3, a 2029 save without France or Brazil: the France DLC's three entries (`c:FRA = THIS`: Algeria, French Monarchism, the Paris Commune) and Brazil's three (`c:BRZ = THIS`: Brazilian Nation Building, Coffee and Milk, Pedro II), three lines each, while paused. The mod overrides none of them.

### `common/journal_entries/00_acw_entries.txt:30` — `je_acw_countdown`'s completion removes the Missouri Compromise with no guard
- stack: vanilla only

```
Timed modifier missouri_compromise in scope object
```

The entry's completion effect has a bare `remove_modifier = missouri_compromise`. The United States start with the modifier for fifty years, decaying (the country's history file), so it is gone by 1886 at the latest, while the entry stays active until slavery is banned or a civil war starts. From then on, drawing the completion effect's tooltip logs this line every frame: 1,947 lines in 17 seconds with the game paused (2026-11-13, 15 January 1947; the entry was held by the North American Union, the mod's formable that continues the United States). The mod does not override the file, and its one removal of the modifier (Algorithmic Governance's `on_activate`, in the mod's extra laws) is guarded with `has_modifier`. Vanilla bug; a flood only while that tooltip is open, but enough to rotate error.log in a minute.

### `common/political_movements/00_ideological_movements.txt:4947` — Div/0 in a movement's `state_weight`

```
Div/0 near
```

The `state_weight` that opens `value = state_urbanization_rate` divides by zero in some state (likely one with no urban population). Once in a session, 2026-09-26.

### `common/ai_regional_objectives/00_ai_regional_objectives.txt:194` — befriend objective's `complete` reads a missing variable-map entry

```
Got value of type 'none'
```

`count < "root.variable_map(aro_befriend_countries_map|scope:target_region)"` for a region the map has no entry for. Once in a session, 2026-09-26.

### `common/journal_entries/00_corn_laws.txt:18`, `common/journal_entries/00_canada_australia.txt:164`, `common/scripted_buttons/05_struggle_for_the_highveld_buttons.txt:224`, `events/iberia_events/iberian_union_events.txt:25`, `events/metro_events.txt:9`, `events/trade_route_events.txt:231`, `common/treaty_articles/07_foreign_investment_rights.txt:81` — a country with no states reads its capital or market capital unguarded

```
Event target link 'capital' returned an invalid object
Event target link 'market_capital' returned an invalid object
Event target link 'market' returned an invalid object
has_strategic_region_interest_tier trigger [ Invalid Country or StrategicRegion! ]
```

A country that loses every state while it is still at war stays alive until that war ends, with no `capital` and no `market_capital` (the `market` lines are those links' follow-on). Vanilla evaluates journal entries, buttons and events against it with no `exists` guard: the Corn Laws `possible` (`market_capital.market`), the Canada/Australia and Iberian Union `capital = { is_in_geographic_region … }` checks, Struggle for the Highveld's `any_country = { capital = { … } }`, the metro event's `ROOT.market_capital`, the trade-route event's `capital.market`, and Foreign Investment Rights' `scope:source_country.capital.region`. 2026-10-04: Khiva, 22:24:15 to 22:31:11 (about 70 game weeks, ~380 lines from these files). They stopped when that war ended. The mod's own sites of this shape are guarded with `exists = capital` / `exists = market_capital.owner`, so a mod file in one of these lines is a mod bug. 2026-10-05: four more vanilla sites in one 25-second burst, while the AI weighed treaties: the `goods_valid_trigger` of No Tariffs (`common/treaty_articles/21_no_tariffs.txt:117`, 130 lines) and No Subventions (`common/treaty_articles/26_no_subventions.txt:90`, 65 lines), both `root.market = { … }`; the Indochina intervention event's `capital = { region = … }` (`events/indochina.txt:29`); and the lobby event's `ROOT.market_capital = { owner = ROOT }` (`events/soi_events/00_lobbies_events_04.txt:3758`). 2026-11-08 (observer, 1854–1856): Goods Transfer's `possible`, `market = { is_adjacent_to_market = scope:other_country.market }` (`common/treaty_articles/13_goods_transfer.txt:44`, 42 lines), in a burst of about 10,300 lines in six minutes from these sites (mostly No Subventions and No Tariffs), which rotated every `error.log` generation. The stateless country was Mecklenburg-Strelitz (`MST`, a country made in the game), whose land was gone in the 1855 and 1856 autosaves and which was dead by 1857, with Zululand and Tuat stateless beside it in 1855. 2026-11-17: 6,523 lines in game.log and error.log over about five hours of a 1929–1954 game, No Tariffs 3,574 and No Subventions 2,479 of them, the rest the trade-route, silkworm and Corn Laws reads, every stack without a mod frame: the AI weighing treaties with a stateless country for game-years, not a new cause (the global-market article's 2,010 that day are under its own entry).

### `events/brazil/culture_south_america.txt:386, 894` — the old South American culture is compared before it is saved

```
Invalid right side during comparison 'scope'
```

`culture = scope:old_south_american_culture` inside a `limit`, read where that scope was never saved. 198 lines in one tick, 2026-10-04. Line 894 is event 3's only option, `culture = scope:old_national_culture`: event 1 saves `old_south_american_culture`, so where nothing saved the other name no pop converts. 459 lines in one second, 2026-12-23. The cause is a country vanilla has no national culture for (2026-12-28), which the mod now keeps out of both entries (§ "Vanilla bugs the mod fixes"), so a new line here means one got in.

### `events/agitators_events/agitators_election_events.txt:66, 341` and `events/agitators_events/agitator_law_events_2.txt:2859` — saved agitator, party and interest-group scopes read when unset

```
Undefined event target 'agitator_scope_2'
Undefined event target 'agitator_party_scope'
Undefined event target 'govnas'
Undefined event target 'ongoing_revolution_movement'
Undefined event target 'ongoing_revolution'
Undefined event target 'da_boss'
Undefined event target 'agitator_scope'
Undefined event target 'opposing_ig'
Undefined event target 'supporting_ig'
Event target link 'scope' returned an unset scope
Wrong scope for effect: none
This scope doesn't support variables. Scope: empty
Event target link 'interest_group' returned an invalid object
Trying to change relations between the same country
```

`scope:agitator_scope_2`, `scope:agitator_party_scope` and `scope:govnas` are used in options and `if` limits without an `exists` check, and the follow-on `add_momentum`, `random_member` and `leader` effects then run in no scope. 2026-10-04: 27 lines over eighteen minutes. The same happens to `scope:ongoing_revolution_movement` in option c of `revolution_pulse_events.13` (`events/agitators_events/revolution_events_02.txt:2097`), whose `add_modifier` then runs in no scope. 2026-10-24: an option of the same file at line 2006 reads `scope:ongoing_revolution` and `scope:ongoing_revolution_movement` with no guard, so `add_civil_war_progress` and `add_modifier` run in no scope (two sets of four lines). 2026-10-05: `scope:da_boss` in option b of the scandal event at `agitator_law_events_2.txt:1325`, saved in `immediate` by a `random_interest_group` that can match no group, one line. 2026-10-10: `scope:agitator_scope` in the cancellation triggers and options at agitators_election_events :1911, :1932, :2052 and :2083 (the agitator is gone), `scope:opposing_ig` and `scope:supporting_ig` at agitator_law_events_2 :169 and :367, `this.interest_group.leader` at agitators_election_events :1194 and :1200 for a character whose group no longer exists, and option a of `agitators_election_events.19` (:2923) changing relations with `scope:scary_communist_country` when that is the country itself (a French Commune). One or two lines each.

### `common/political_lobbies/00_political_lobbies.txt:26` — a lobby's upkeep check names a target country that has since died

```
has_diplomatic_relevance trigger [ Wrong target scope for has_diplomatic_relevance, must be country ]
```

`requirement_to_maintain = { trigger = { has_diplomatic_relevance = scope:target_country } }` with no `exists` guard, evaluated for every lobby aimed at a country the same tick it is annexed. 15 lines in one tick, 2026-10-04.

### `common/on_actions/00_code_on_actions.txt:5440` — the Indian-revolution hack leaves the rebels' interest groups pointing at deleted leaders

```
change_tag effect [ It's illegal to change tag to a tag that is in use! ]
```

`on_revolution_start` has a block commented "Script hack for Indian revolutions". When the East India Company faces a non-European revolution, it moves the rebels to the India tag (`change_tag = BHT`). Then it strips each of their primary cultures and retires every character of that culture, interest-group leaders included, before `grant_indian_cultures` gives them new cultures. The `change_tag` line fails when India already exists (in the 2026-10-06 France game it did), and the rest of the block runs anyway.

The engine tries to replace the retired leaders while the country has no culture. That logs one `Invalid Culture scope when creating Character` per leader (`character_templates_utils.cpp:40`) and `Failed to generate leader for Armed Forces in Revolutionary Dominion of India!` (`pdx_assert.cpp:641`). Those two stay unregistered so a mod-caused culture or leader failure still surfaces.

After this, the groups keep a leader id that names no character in the save, so the engine never generates a new one. In the France game, 7 of the 8 groups of the rebels, who won and took the Bengal tag, still pointed at deleted characters nine years later. They were the only 7 among the save's 2,503 groups. Every `leader` read on them logs the pair in the `leader = { ... }` entry above. To read a group's leader id from a save, see the BINARY LAYOUT in `scripts/analysis/save_country_probe.py`.

### `common/character_interactions/01_additional_interactions.txt:1302, 1312` — character interactions read the ruler of a country that has none
- stack: vanilla only

```
Event target link 'ruler' returned an invalid object
Invalid right side during comparison 'ideology'
```

The AI weights of vanilla's character interactions read the ruler with no guard: `this.ideology = owner.ruler.ideology` (line 1007) and `scope:actor ?= { ruler = { has_trait = cruel } }` (lines 1302 and 1312; the `?=` guards the actor, not its ruler). A country with no ruler logs the set. 2026-11-09: six lines in one second from the East India Liberal Revolt, twenty seconds after the Indian-revolution hack above had retired its characters (twelve `Invalid Culture scope when creating Character` lines, on the watch list below) and in the same second as its `Could not get leader of interest group` lines. Every line is at vanilla's file; an error in the mod's extra_interactions.txt would name that file. Since 2026-11-20 line 1007 no longer loads: Grant Leadership (`grant_leadership_to_agitator`) is the mod's `REPLACE:` in te_vanilla_women_in_office.txt, which opens it to women under Protected Class and reads the ruler only behind `exists = owner.ruler`. A `ruler` line naming that file is the mod's.

### `common/journal_entries/00_grand_exhibition.txt:50, 56, 63, 70, 116` — the Grand Exhibition entry reads its points before they are set
- stack: vanilla only

```
Failed to fetch variable for 'grand_exhibition_points_var' due to not being set
Event target link 'var' returned an unset scope
Invalid left side during comparison 'var'
Value of wrong type in 'common/journal_entries/00_grand_exhibition.txt
```

`je_grand_exhibition` sets `grand_exhibition_points_var` in its `immediate` and reads `root.var:grand_exhibition_points_var` with no `has_variable` in the four `status_desc` triggers and in `current_value`. One set of thirteen lines in one second (2026-11-09, May 1878): each of the four triggers logs the first three messages, and `current_value` the fourth, which also reaches debug.log. The mod has no copy of the file and no script that names the entry or its variable. Which country held the entry without the variable isn't known; a revolt country, which is given its parent's entries without their `immediate` having run for it, is the likely one.

### `events/japan_events/ep2_meiji_restoration.txt:914` — the Taikunate option lengthens a career the shogun doesn't have

```
does not have role character_role_politician
```

Option a of `ep2_meiji.7` runs `scope:shogun_scope ?= { add_career_length = { role = character_role_politician … } }`. `add_career_length` needs the character to hold the role it names. The shogun is whoever was `ruler` when the chain began, and a ruler need not be a politician: Tokugawa Iemochi was not. One line when the option is taken (2026-11-09, an observer game in November 1865). The mod has no Meiji event, never reads `scope:shogun_scope`, and its script neither adds nor removes a character role.

### `gui/right_click_menu.gui` — the unassigned-commanders header sets margins on a plain `widget`
- reviewed: mod frame, the mod overrides this file and keeps vanilla's block as it is (compare the logged line with vanilla's copy before reading a new message here as vanilla's)

```
Property 'margin_top'(816) not handled
Property 'margin_left'(814) not handled
Error setting properties for '' (widget)
```

Vanilla's `### UNASSIGNED HEADER` block (vanilla line 16141) gives a `widget` `margin_top` and `margin_left`, which a plain widget does not take. The mod's override keeps vanilla's block as it is (mod lines 16428–16430). One set per opening of the unassigned-generals or admirals menu; cosmetic.

### `gui/building_details_panel.gui:4780` — a building its workforce owns, with no pops, reads the first pop of an empty list
- source: `pdx_gui_data_model.h:421`
- reviewed: mod frame, the mod's override of the panel keeps vanilla's ownership-icon block unchanged, diffed 2026-11-12

```
FetchData failed for 'PopListItem.GetPopType.GetTexture'
Could not get datacontext of type PopListItem from model
```

The ownership icon's `#local workforce` branch (vanilla 1.15.1 line 4753, the icon below it) takes `datacontext_from_model` index 0 of the owned building's pop list, which is empty when the building has no workers. The mod's override keeps vanilla's block as it is (mod line 4780 in 1.15.1; 4723 before). The second line names no file, so the entry also anchors on its source. 2026-10-24: 12 and 4 lines while a building panel was open; cosmetic. 2026-11-12: 92 lines in four bursts between 21:45 and 22:03, as long as the panel showed such a building.

### `gui/politics_panel_types.gui:2080, 2294` — the trend chart's single line drawn from a one-point trend

```
Line must have atleast 2 points
```

Vanilla's generic trend chart (`v3_plotline`, the `singleitem` block's `plotline`) draws its line from whatever trend it is given, and a trend with one recorded point (a new country's or interest group's) is too short for the line renderer. The mod doesn't override the file. 2026-10-24: four lines at once while the politics panel was open; cosmetic. 1.15 moved the line to 2294 (2026-11-06, four lines in gui.log).

### `common/character_roles/01_appointment_roles.txt:22` — an interest-group leader's career ends after the group is gone

```
remove_as_interest_group_leader effect [ Character has no valid Interest Group ]
```

`character_role_ig_leader`'s `on_career_end` ends with `remove_as_interest_group_leader = yes` and no check that the character still has a group, so a leader whose group was dissolved first logs this as the role is taken away. The stack has no other frame. 2026-10-24: one line; harmless.

### `common/journal_entries/06_iberia.txt:47`, `common/journal_entries/01_natural_borders_of_france.txt:88`, `common/journal_entries/05_great_eastern_crisis.txt:33` and `events/technology_events.txt:28` — a country with no states read through its capital
- reviewed: helper anchor, signature cannot match a mod call (the mod reads only the numeric interest_tier_effect_* constants from 00_diplomacy_values, which read no capital, region or market; its override of leverage_threshold_to_invite lives in the mod's own script values)

```
Event target link 'capital' returned an invalid object
Event target link 'region' returned an invalid object
Event target link 'market' returned an invalid object
Scoped object is not valid. Type: State NULL_STATE
Undefined event target 'capital_scope'
```

A country that loses its last state while it is still at war stays in the game until the war ends, with no capital (`scripting_best_practices.md` § Guard Scope References in Triggers). Vanilla reads `capital` unguarded in the Iberian entry's `should_show_when_not_involved` (`top_overlord ?= { capital = { ... } }`), in the natural-borders entry's `is_shown_when_inactive` (`any_subject_or_below = { capital = { ... } }`), in `technology_events.txt`'s car-regulation trigger (`capital.market`) and in `liberty_desire_weekly_change` (`common/script_values/00_diplomacy_values.txt:846`, `root.second_country.capital`). 2026-10-10 (a 300-year 4x observer run): 160, 11, 2 and 23 lines. The same window carries the stateless country's `Could not get leader of interest group` lines. Two vanilla events read the capital the same way: `events/movement_events.txt:1657` (`capital`, then `add_loyalists_in_state` on `NULL_STATE`) and `events/agitators_events/agitators_law_events.txt:1497` (`capital = { save_scope_as = capital_scope }`, so `scope:capital_scope` at line 1523 is undefined), one or two lines each in the 2026-10-10 and 2026-10-11 runs. The Great Eastern Crisis entry's `should_show_when_not_involved` reads `top_overlord ?= { capital = { ... } }` the same way as the Iberian one: one line on 2026-11-06. The vanilla AI strategies read capitals the same way; the next entry covers them, for stacks with no mod frame only.

### `common/ai_strategies/00_default_strategy.txt`, `common/ai_strategies/01_admin_strategies.txt:51` and `common/ai_strategies/02_diplomatic_strategies.txt:724, 778` — the AI reads a stateless country's capital
- stack: vanilla only

```
Event target link 'capital' returned an invalid object
Event target link 'region' returned an invalid object
Event target link 'market_capital' returned an invalid object
Event target link 'market' returned an invalid object
```

The same stateless country as the entry above, read by the AI: the default strategy through a vanilla scripted trigger (Script location common/scripted_triggers/00_scripted_triggers.txt:1065, called from the default strategy; its line 8873 reads `market_capital`), and the admin strategy at line 51 (`capital`, then `region`). Across the 2026-10-10 and 2026-10-11 observer runs it tags 25 lines, none with a mod frame. A mod effect that sets off an AI evaluation reaches the same frames with the same message: a UN ballot's diplomatic catalyst did, 46 lines on 2026-10-10 (stack `un_on_actions.txt:88 <- … <- 00_default_strategy.txt:6513`), and so do a few through the diplomatic strategies. `- stack: vanilla only` keeps those visible (#863). The diplomatic strategies' British secret-goal scores for Southern Africa (`dominate` and `conquer`, commented "Cleaning up Boers and Zulu") read `capital.region` for every subject and for the target (lines 724 and 778); on 2026-10-24 they logged a `capital` and a `region` line each, twice in one session, with no mod frame. Not mod-fixable: vanilla's strategies would need an `exists` guard on every capital read.

### `common/journal_entries/05_grunderzeit.txt:19` and `common/scripted_triggers/00_ip3_victoria_scripted_triggers.txt:1656` — the Gründerzeit entry reads a stateless overlord's capital (1.15)
- stack: vanilla only

```
Event target link 'capital' returned an invalid object
```

`je_grunderzeit`'s `should_show_when_not_involved` runs `top_overlord ?= { country_is_in_german_confederation = yes }`, and that trigger reads `capital = { … }` with no guard; the `?=` guards the overlord, not its capital, so an overlord with no states logs this line wherever the entry is weighed for showing. 11 lines in two minutes, 2026-11-06 observer game (about 1857). The mod overrides neither file.

### `common/diplomatic_actions/38_subjects_increase_autonomy.txt:191` — a declined autonomy request adds liberty desire to a country that is no longer a subject (1.15)
- stack: vanilla only

```
add_liberty_desire effect [ Subject Pact not found for Country:
```

The action's `decline_effect` runs `add_liberty_desire = 10` on the subject with no check that its subject pact still exists, so a request declined after the pact ended (Indore, about 1855, in the 2026-11-06 observer game) logs this once and adds nothing. The mod doesn't override the file.

### `common/diplomatic_actions/36_subjects_grant_own_market.txt:13` — Grant Own Market weighed for a target country with no market (1.15)
- stack: vanilla only

```
Event target link 'market' returned an invalid object
```

The action's `potential` opens with `scope:target_country = { market = prev.market }`, which reads the target's market with no check that it has one, so a target that holds no state logs the line once for each time the action list is built. 10 lines in one second, 2026-11-09, the panel of one such country open. The mod doesn't override the file.

### `events/hawaii_events.txt:352` — the annexation option creates an incident against the Hawaii it just annexed (1.15)
- stack: vanilla only

```
create_incident effect [ Trying to create a diplomatic incident targeted to an invalid country.
```

`hawaii_events.4.b` runs `annex = c:HAW` and then `create_incident = { country = c:HAW value = 10 }`; once annexed, Hawaii no longer exists, so the incident goes nowhere and logs this. Once, for Great Britain, about 1866, in the 2026-11-06 observer game. The mod doesn't override the file.

### `common/journal_entries/01_silkworm_diseases.txt:75, 141` and `events/agitators_events/silkworm_diseases.txt:242` — the pébrine entry compares markets of countries that have none

```
Event target link 'market' returned an invalid object
```

The silkworm-disease entry's triggers run `any_country = { market = ROOT.market ... }` with no `exists` on either side, so a country with no states (no market) fails the comparison. 2026-10-10 observer run: 91 lines at :75, 7 at :141, 1 from the event.

### `common/ai_strategies/03_political_strategies.txt:13` — an AI law-stance trigger compares a law with a law type

```
Left side and right side during comparison were of different types (left was 'law', right was 'law_type')
```

`ai_has_reasons_to_not_oppose_law` (common/scripted_triggers/00_ai_triggers.txt:161) checks `imposed_law ?= scope:law.type` for a country with `je_law_imposition` or `je_british_dictate_law`. `imposed_law` returns a law, `scope:law.type` a law type, so the comparison fails every time the AI weighs a law under an imposition. 66 lines over 40 minutes, 2026-10-10; 112 in a 1946 start's twenty years, 2026-12-31. So a law forced on an AI country never counts as a reason not to oppose it here. The sister trigger `ai_has_enact_weight_modifier_journal_entries` compares law with law (`scope:law = imposed_law`) and works, so the AI still gets its +750 weight toward enacting that law; The mod has repaired it since 2026-12-31 (§ "Vanilla bugs the mod fixes"), so a later build that still logs this line means the mod's copy lost. Its stack ends at `min_law_chance_to_pass` here, so the anchor is the strategy, not the trigger file.

### `common/treaty_articles/17_prohibit_trade_with_global_market.txt:81` — the article's goods check reads the market of a country that has none

```
Event target link 'market' returned an invalid object
```

`goods_valid_trigger` opens with `root.market = { ... }`, evaluated for a country with no states. 65 lines, 2026-10-10 observer run.

### `common/treaty_articles/24_transit_rights.txt:28` — the article's visibility is asked for a country that no longer exists

```
Scoped object of type 'country' is not valid
```

The `visible` block is evaluated with a country that has died (`Country  (64)` in the message). 13 lines, 2026-10-10 observer run. The engine's own `<unknown>:0` form of this line is the source-anchored entry below.

### `common/treaty_articles/24_transit_rights.txt:96` — the AI's evaluation reads the capital of a country that has none

```
Event target link 'capital' returned an invalid object
```

The article's `ai = { evaluation_chance = { … } }` tests `capital.world_market_access` with no `exists = capital` guard, so a country with no capital (one being torn apart, or a revolt with no state yet) logs the line each time the AI weighs the article. 3 lines, 2026-11-06 observer run (1.15, 1885). Line 28 of the same file, above, is a different read.

### `events/poland_events.txt:792` — option e of the Polish uprising changes relations with its own country

```
change_relations effect [ Trying to change relations between the same country
```

`change_relations = { country = overlord value = -50 }` in option e of `poland_events.5`, with no check that `overlord` is another country; in the log it resolved to the country taking the option ('Congress Poland'). Once, 2026-11-06 observer run (1.15, 1885).

### `events/red_scare_events.txt:872, 873` — option b of `red_scare.8` marks an anticommunist leader who is gone
- stack: vanilla only

```
Event target link 'scope' returned an invalid object
add_modifier effect [ Scoped object is not valid. Type: Character
```

`immediate` saves `scope:anticommunist_leader` and gives the character three days of event immortality. Option b then gives the character `modifier_dangerous_warmonger` with no `?=`, so a leader who is no longer valid by the time the option is taken logs both lines. Once, 2026-11-06 observer run (1.15, about 1894).

### `events/russia_events/ip5_communism_events.txt:1704, 1705` — `nomenklatura.4` reads the general's formation after removing the role
- stack: vanilla only

```
Event target link 'commander_military_formation' returned an invalid object
show_as_tooltip effect [ Scoped object is not valid. Type: Military Formation
```

Option a of `nomenklatura.4` (a general voted out) runs `remove_character_role = general` and then `commander_military_formation = { show_as_tooltip = { … } }`, which no longer has a formation to reach. Once, 2026-11-06 observer run (1.15, about 1894).

### `common/treaty_articles/13_goods_transfer.txt:75` — the goods transfer's weekly check reads a source market's goods that aren't there
- stack: vanilla only

```
Event target link 'input_market_goods' returned an invalid object
```

The article's `non_fulfillment` conditions test `"scope:article.input_market_goods(scope:article.source_country)" = { treaty_exports > market_export_cap }` every week with no guard, so a transfer whose good has no market goods entry for the source country logs a line per check. The mod creates no goods transfers in script (only its treaty panels draw them). 21 lines in 90 seconds, 2026-11-06 observer run (1.15, about 1902).

### `events/krakatoa_events.txt:204` — `krakatoa.5` cuts the overlord's liberty desire instead of the subject's
- stack: vanilla only

```
Subject Pact not found for Country
```

`krakatoa.5` (the eruption in a country you don't own) checks that `scope:krakatoa_country` is a subject of `root`, then runs `add_liberty_desire = -30` in `root`, the overlord, which has no subject pact of its own. Once (Netherlands), 2026-11-06 observer run (1.15, about 1898).

### `common/laws/00_church_and_state.txt:37, 493, 592` — the church laws' `on_activate` give a new country the religion of a definition it doesn't have
- stack: vanilla only

```
set_state_religion effect [ 'Country '
```

`law_total_separation`'s `on_activate` (line 592) sets an atheist state's religion to `root.country_definition.religion`, and a revolutionary country's definition doesn't resolve ("doesn't exist"). Once ('Revolutionary El Salvador'), 2026-11-06 observer run (1.15, about 1898). `law_state_religion`'s (line 37) and `law_freedom_of_conscience`'s (line 493) do the same, so a dynamic country that starts with either law and an atheist state religion logs it too: once each on 2026-11-07 (about 2018), from a vanilla uprising ('H27_ADJ Uprising', State Religion) and a revolution ('Revolutionary PREFIX Entre Douro and Minho', Freedom of Conscience). Twice the same day a country the mod's planned decolonization formed from an atheist metropole (`create_dynamic_country` inherits the origin's laws and religion) logged it with the mod's frame (issue #1499). Since 2026-11-12 `form_decolonized_country` passes the released culture's religion when the metropole is atheist (self-check `decol_new_country_religion`, `docs/testing/colonial-holdings-playtest.md`), so a mod-framed line again is a regression.

### `common/laws/01_economic_system.txt:694` — Command Economy's `ai_will_do` reads the ruler of a country with none
- stack: vanilla only

```
Event target link 'ruler' returned an invalid object
```

`law_command_economy`'s `ai_will_do` counts `ruler = { law_stance = { law = law_type:law_command_economy value >= approve } }` among its reasons, with no check that the country has a ruler. Six lines in a 1.15 observer game (2026-11-07, 2018 to 2020), no mod frame. The mod doesn't override the file; it injects into `law_command_economy` twice (the construction-system and legislative-override law files), and neither injection touches `ai_will_do`. The same unguarded read as the `ruler = { ... }` events entry above, which says to treat each new one as that pattern.

### `events/election_events/election_contextual_events.txt:520` — `election_contextual_events.4` compares ages with a leader it may not have saved
- stack: vanilla only

```
Got value of type 'none'
```

The event saves `scope:popular_leader_scope` from an `ordered_scope_character`, or else from a `create_character` in ROOT, then compares `age < scope:popular_leader_scope.age` for every character of the group. When neither saved one, each comparison logs this line: four at once (2026-11-07, about 2008), no mod frame. The block reads no script value the mod overrides. The `:243` lines in the unguarded-leader entry are another event.

### `events/agitators_events/revolution_events_03.txt:117` — `revolution_pulse2_events.1` makes an immortal leader busy and immortal
- stack: vanilla only

```
You cannot apply this effect when set_character_immortal is 'yes', ignoring this
```

The event sends `scope:army_lad_leader_scope` on a military mission with `set_character_busy_and_immortal = yes`, and that character can already be immortal; the engine ignores the effect. The mod sets no character immortal. Once, 2026-11-06 observer run (1.15, about 1899). The `marx_events.3.a` entry below is the same message from another event.

### `events/tibetan_expedition.txt:146` — the Tibetan expedition makes an immortal leader busy and immortal
- stack: vanilla only

```
You cannot apply this effect when set_character_immortal is 'yes'
```

`expedition_events.602.a` runs `set_as_expedition_leader` on `scope:expedition_leader_1`, and that effect (00_expedition_effects.txt, its first line) sets `set_character_busy_and_immortal = yes` on a character who can already be immortal; the engine ignores it. The same message as the two entries for `revolution_pulse2_events.1` and `marx_events.3.a`. Once, 2026-11-17 (1947.7.14), no mod frame; the mod sets no character immortal and doesn't override either file.

### `events/resignation.txt:141` — a resigning ruler retired as a politician it is not
- stack: vanilla only

```
remove_character_role effect [ Attempting to remove role that character does not have
```

`resignation.1`'s option retires `scope:resigning_politician`, the country's ruler, through vanilla's `resign_and_retire` (plain path common/scripted_effects/00_scripted_effects.txt:16), which removes the `politician` role and then the `ruler` role with no `has_role` check. A ruler who holds no politician role logs this line at the first. The mod has no file at either path and never calls `resign_and_retire`. One line, 2026-12-13 (1958.6.8, the owner's game, no mod frame). Vanilla bug; the ruler still resigns.

### `events/resignation.txt:414` — capitulating to a revolution that is no longer growing

```
InterestGroup's country doesn't have a valid growing revolution
```

The resignation event's option runs `capitulate_to_revolution`, whose `abandon_revolution` (vanilla's scripted effect, plain path common/scripted_effects/00_victoria_scripted_effects.txt:3233) fails once the revolution has broken out or ended between the event firing and the choice. 11 lines, 2026-10-10. The same option's `remove_ruling_interest_group` failure is in the 00_distribution_of_power entry.

### `common/company_charter_types/00_company_charter_types.txt:8, 80, 130, 187, 255` — charter AI checks run for a null company

```
Scoped object of type 'company' is not valid
```

The `ai_possible` blocks open with `company_prosperity >= 50`, evaluated with the null company (`Company (4294967295)`), five charter types in one burst. 25 lines, 2026-10-10.

### `events/heavenly_kingdom_events.txt:594` — the Taiping aftermath hands Qing the states it already owns

```
Cannot set ownership of state
```

`every_scope_state = { limit = { owner = ROOT ... } set_state_owner = c:CHI }` ("Just in case"): when ROOT is Great Qing itself, every state is already Qing's and each assignment fails. 34 lines in one tick, 2026-10-10.

### `events/brazil/culture_south_america.txt:741` and `events/belle_epoque_events.txt:174, 178` — country effects run in a state scope

```
random_scope_state effect [ Wrong scope for effect: state
add_radicals effect [ Wrong scope for effect: state, expected country
```

The South American culture event's island branch calls `random_scope_state` inside a state, and Belle Époque's option b calls `add_radicals` with `pop_type` inside `scope:belle_epoque_state`. 4 lines each, 2026-10-10.

### `events/suffragist_events.txt:1184, 1185` — "Votes for Women" names an agitator it never created

```
Undefined event target 'suffragette_agitator_scope'
Event target link 'scope' returned an unset scope
Wrong scope for effect: none
```

`suffragist_events.9`'s `immediate` creates a feminist agitator only when some eligible interest group lacks a feminist leader. When every one already has one, the `else` branch picks a feminist-led group, creates nobody, and `random_scope_character = { limit = { has_variable = suffragette_agitator } }` finds no one, so option a's `scope:suffragette_agitator_scope = { add_modifier = ... }` runs in no scope. The mod does not touch the event or `je_suffragists`, which fires it. 3 lines, 2026-10-10.

### `events/suffragist_events.txt:779` — the suffragist newspaper event reads every interest group's leader with no guard
- stack: vanilla only

```
Could not get leader of interest group
Event target link 'leader' returned an unset scope
```

`suffragist_events.7`'s `trigger` (fired from `je_suffragists`' monthly pulse) holds `NOT = { any_interest_group = { OR = { leader = { has_modifier = treatise_on_the_rights_of_women } … } } }`, with no `has_leader` or `?=`, so each check in a country with a leaderless group logs the pair. Same pattern as the other `leader` entries above. 2026-12-02 (1.15.3): 8 + 8 lines, one pair a month from 1 August 2001 to 1 March 2002, all Zambia's Petite Bourgeoisie, across three launches (14:22, 15:59, 16:56), no mod frame. The mod has no file at this path, and neither fires the event nor overrides `je_suffragists`.

### `common/buildings/11_private_infrastructure.txt:257` — the Trade Center's private-construction check reads a dead investor

```
Event target link 'scope' returned an invalid object
```

`can_build_private = { trade_center_construction_allowed = yes }`: vanilla's trigger (plain path common/scripted_triggers/00_building_triggers.txt:6, 22, 38) reads `scope:investor_country` with no `exists`, and the engine asked with an investor that is set but no longer valid ("invalid object", not "unset"). No script frame calls it: twice in the 2026-10-10 run, three lines each, each in the same second as engine lines about a null country (`<unknown>:0` and the decree file). The anchor is the building, not the trigger file, because the mod calls that trigger itself (te_ai_seed_trade_center_effect).

### `common/buildings/04_plantations.txt:52, 99, 188` — plantation AI values read an invalid owner

```
Event target link 'owner' returned an invalid object
```

`ai_value` reads `owner = { ... }` unguarded; one line each in a burst at 05:17:04 on 2026-10-10 in which the mod's own buildings logged the same line (fixed there with `owner ?=`).

### `common/power_bloc_names/00_power_bloc_names.txt:734` and `common/power_bloc_principles/00_power_bloc_principles.txt:1462, 1498` — power-bloc name and principle checks in the wrong scope

```
Event target link 'c' returned an unset scope
Invalid left side during comparison 'c'
current_cohesion_number trigger [ Wrong scope for trigger: country, expected power_bloc ]
```

The New Orleans League name tests `c:USA != this`, which fails when the USA does not exist. `principle_exploit_members_2` and `_3`'s AI weight reads `current_cohesion_number`, a power-bloc trigger, in the country scope it is evaluated in. One or two lines each, 2026-10-10.

### `common/government_types/03_parliamentary_republics.txt:438` — a change to parliamentary elective finds no ruler candidate

```
Event target link 'get_ruler_for' returned an unset scope
set_character_as_ruler effect [ Wrong scope for effect: none, expected character ]
```

`on_post_government_type_change` runs `post_change_to_parliamentary_elective` (vanilla's scripted effect), which does `get_ruler_for:parliamentary_elective = { set_character_as_ruler = yes }` with no check that a candidate exists. Once, 2026-10-10.

### `common/journal_entries/00_ig_agendas.txt:255` and `events/agitators_events/dreyfus_events.txt:518` and other one-off unset saved scopes in vanilla events

```
Undefined event target 'government_petition_ig'
Undefined event target 'zola_asphyxiation_leader'
Undefined event target 'free_trade_ig'
Undefined event target 'trench_warfare_general'
Undefined event target 'general_1'
Undefined event target 'fascist_ig'
Undefined event target 'fascist_leader'
Undefined event target 'strike_state'
Undefined event target 'sapporo_partner_country_scope'
Undefined event target 'ferdinand_esterhazy_scope'
Event target link 'scope' returned an unset scope
Event target link 'scope' returned an invalid object
Invalid left side during comparison 'scope'
Wrong scope for effect: none
Wrong scope for trigger: none
Scoped object is not valid. Type: State NULL_STATE
```

Each saves a scope in `immediate` (or on activation) and reads it in an option or `on_fail` without `exists`, and the saved object can be gone by then. One to three lines each, 2026-10-10. The files: the petition agenda's `on_fail`, Dreyfus option b (`kill_character`), a later Dreyfus option at line 1589 that frees `scope:ferdinand_esterhazy_scope` from the void when nothing saved him (once, 2026-11-17, 1948), `events/japan_events/ep2_sakoku_events.txt:51`, `events/tech_events/trench_warfare.txt:123`, `events/fascism_events.txt:134, 164, 1451, 1462` and `common/journal_entries/00_fascism.txt:200` (Night of the Long Knives, the fascist takeover), and `events/strike_events.txt:110, 366` (the strike state, read through vanilla's strike effects). The Sapporo event (`events/japan_events/ep2_hokkaido_events.txt:873, 914`) saves its partner from a `random_country_in_americas` or `random_country_in_europe` whose limit (a friendly great power) can match no one, then reads it unguarded, and the `religion` and `create_diplomatic_catalyst` effects inside run on nothing: six lines on 2026-11-05.

### `events/agitators_events/paris_commune_events.txt:567, 573`, `events/brazil/vargas.txt:1043` and `events/fascism_events.txt:1421` — governments formed with an insurrectionary group

```
InterestGroup is insurrectionary
```

These options add or remove ruling interest groups without checking whether the group has joined a revolution. One line each, 2026-10-10.

### `events/amazon_events.txt:365, 366`, `events/iberia_events/ip4_monument_events.txt:813`, `events/iberia_events/dominican_events.txt:204` and `events/agitators_events/yeet_agitator_events.txt:92` — character and player effects on a character or player that is gone
- stack: vanilla only

```
kill_character effect [ Character is already dead. ]
kill_character effect [ Wrong scope for effect: none, expected character ]
Undefined event target 'hunter_character'
Event target link 'scope' returned an unset scope
kill_character effect [ Wrong scope for effect: country, expected character ]
play_as effect [ Failed to switch player to new country in play_as effect - no player for scoped country ]
is already exiled
```

The Amazon hunter dies twice, or is gone by the time `amazon.4.b` fires, so `scope:hunter_character` is unset (three lines, 2026-10-17); the Pedro Peláez event's `scope:relevant_character` holds a country; the Dominican event's `play_as = c:DOM` fails when no player is involved (an observer game); exiling an agitator through vanilla's `exile_character_with_role_cleanup` fails when the agitator was already exiled. One or two lines each, 2026-10-10.

### `events/soi_events/00_lobbies_events_01.txt:1223`, `events/soi_events/00_lobbies_events_04.txt:1808, 4942` and `events/india_events/india_home_rule_events.txt:799` — lobby membership and creation without checks

```
Attempting to add interest group that is already member of lobby to lobby
Attempting to create lobby targeting null country
Attempting to create lobby that already exists
add_lobby_member effect [ Invalid target interest group ]
```

`add_lobby_member` on a group already in the lobby or on a group the country lacks (`ig:ig_petty_bourgeoisie`), and `create_political_lobby` aimed at a country that has died, or creating a lobby the country already has (line 1808, once on 2026-10-17). One or two lines each, 2026-10-10. The last is followed in the same second by the `Attempted to create relations for invalid countries!` engine assert, which stays unregistered.

### `common/decisions/goods_ban_decisions.txt:66` and `events/soi_events/00_lobbies_events_04.txt:1670` — a market whose owner is no longer valid
- stack: vanilla only

```
Event target link 'owner' returned an invalid object
```

The Remove Opium Ban decision's is_shown checks `exists = market` and then reads `market.owner = root`, and lobby event 5's trigger reads `any_market = { NOT = { owner = root } … }`; both fail on a market whose owner is gone. 2026-10-29 (a game in 2010): 15 and 3 lines over 17 minutes, in the launch where the mod's monthly trade-partner refresh also met a market with no trade-center state (its `trade_center` link invalid, once a month; now skipped). The mod overrides neither file.

### `events/paralegal_discrimination_events.txt:115` and `events/india_events/jail.txt:59, 116, 173, 214` — an AI trigger's `has_journal_entry` read in a state or character scope (1.15)

```
has_journal_entry trigger [ Wrong scope for trigger: state, expected country ]
has_journal_entry trigger [ Wrong scope for trigger: character, expected country ]
```

The event calls a vanilla AI scripted trigger (00_ai_triggers.txt line 1304) whose `has_journal_entry` runs with a state as its scope. Vanilla 1.15; once at the start of the first 1.15 observer game (2026-11-05), and twice in a game as Britain the same night, once from line 115 and once from line 163 (00_ai_triggers.txt line 1313). The Indian jail events' option weights call the same two triggers (`ai_wants_radicals`, `ai_avoids_radicals`) with the prisoner, a character, as the scope: one line from each of the four options on 2026-11-05.

### `common/journal_entries/04_indian_famines.txt:225` — an outcome removes a timed modifier the country doesn't hold (1.15)

```
remove_modifier effect [ Timed modifier india_famine_radicals_modifier in scope object Country Great Britain (1) not found. Make sure the modifier is in the same scope as this effect is being run on. ]
```

The Indian Famines entry's completion outcome removes `india_famine_radicals_modifier` with no check that it is there; only the entry's `immediate` adds it (line 50), for a timed spell. 2026-11-05, a new game as Britain: 270 lines in sixteen minutes of January 1836 (86 and 184 across the two error logs), with the entry never concluding, so the line comes from the outcome being read, apparently for its tooltip, not run. The mod overrides neither file.

### `events/brazil/peru_bolivia.txt:793` — `change_relations` between a country and itself (1.15)

```
Trying to change relations between the same country
```

The Peru-Bolivia chain's `change_relations` lands on North Peru for both sides; the engine also asserts `Attempted to create relations between a country and itself` (below). Vanilla 1.15, once in the first 1.15 observer game (2026-11-05).

### `events/agitators_events/garibaldi_events.txt:1105` — an unset `garibaldi_scope` (1.15)

```
Undefined event target 'garibaldi_scope'
Event target link 'scope' returned an unset scope
add_modifier effect [ Wrong scope for effect: none
```

Lines 1105-1106 read `scope:garibaldi_scope` where it was never saved, so the `add_modifier` after it has no scope. Vanilla 1.15, once in the first 1.15 observer game (2026-11-05).

### `common/history/military_formations/01_military_formations_north_america.txt:391` — no land HQ for the Russian-American Company (1.15)

```
Cannot find land HQ for Russian-American Company
Failed to create army formation for Russian-American Company
```

History creates the company's army in `region_pacific_coast`, where it has no land HQ. Vanilla 1.15, once per new game (2026-11-05).

### `events/metro_events.txt:11` — an invalid `owner` (1.15)

```
Event target link 'owner' returned an invalid object
```

Vanilla 1.15's metropolis event reads `owner` of a scope that has none. Once in the first 1.15 observer game (2026-11-05). The mod has no file of this name.

### `common/journal_entries/09_forest_of_bayonets.txt` — involved-country iterators with no journal entry in scope (1.15)

```
random_scope_je_involved effect [ Wrong scope for effect: none, expected journal_entry ]
every_scope_je_involved effect [ Wrong scope for effect: none, expected journal_entry ]
```

The entry calls vanilla's ip5 scripted effects (00_victoria_ip5_scripted_effects.txt lines 770 and 781), which iterate the involved countries from no scope. Vanilla 1.15 (2026-11-05).

### `common/journal_entries/03_russia.txt` — `je:je_great_game_control` with no scope (1.15)

```
je:je_great_game_control effect [ Wrong scope for effect: none, expected country ]
```

Through the Great Game scripted effects (00_victoria_great_game_scripted_effects.txt line 83). Vanilla 1.15 (2026-11-05).

### `events/balkans_events/00_ip3_hungary_events.txt:768` and `events/soi_events/00_ep1_kazakh_events.txt:539` — `play_as` with no player

```
Failed to switch player to new country in play_as effect - no player for scoped country
```

The Hungarian event hands the player a new country; in an observer game there is no player to move. Harmless (2026-11-05). The Kazakh event's `play_as = c:KAZ` does the same when the country it fires for has no player: once the same night. The Dutch East Indies breakup in `events/dei_breakup.txt` (line 196, `play_as = scope:russian_evacuation_state.owner`) does it too when it fires for a country no player holds: once, 2026-11-08.

### `events/soi_events/00_ep1_caucasus_events.txt:85` — the failed-incursion option notifies an adversary the event never saved (1.15)
- stack: vanilla only

```
Undefined event target 'adversary_scope'
Event target link 'scope' returned an unset scope
post_notification effect [ Type mismatch, notification is incompatible with scope ]
```

`caucasuswar.1.a` runs `scope:adversary_scope = { post_notification = caucasus_russian_failed_attack_notification }` with no `exists` check, and the event can fire without that scope saved, so the option's choice logs the three lines together and posts nothing. Once, 2026-11-09. The mod doesn't override the file.

### `common/journal_entries/06_morocco_lands_of_anarchy.txt:99` — `owner = root` on an al-Rif state with no owner (1.15)

```
Event target link 'owner' returned an invalid object
```

The Lands of Anarchy monthly pulse reads `scope:al_rif_state_scope ?= { if = { limit = { owner = root } … } }`; the `?=` guards the saved scope, not the state's owner, so once the state has none the `owner` link errors each month. The `else` branch runs, as it would for a foreign owner. Vanilla 1.15 (2026-11-05).

### `events/iberia_events/ip4_portuguese_political_events.txt:140` — Devorismo's option cancels an enactment that isn't running (1.15)
- stack: vanilla only

```
cancel_enactment effect [ Country is not enacting any law ]
```

`devorismo.2.a` runs `cancel_enactment = yes` and then `start_enactment = law_type:law_wealth_voting` with no `is_enacting_law` test, so when Portugal isn't enacting anything the cancel errors. The start still runs. One line, 1836, in the first new game after #1410 (2026-11-05).

### `events/iberia_events/after_revolution_technical.txt:40` — `abandon_revolution` on a group with no revolution growing (1.15)
- stack: vanilla only

```
abandon_revolution effect [ InterestGroup's country doesn't have a valid growing revolution ]
```

The post-revolution cleanup runs `abandon_revolution = yes` on every interest group with `ig_to_take_power`, whether or not its country still has a revolution growing. The same message comes from vanilla's peoples_springtime.txt:1270 (its own entry above), which the morning's games logged too. One line in the same game (2026-11-05).

### `common/scripted_buttons/06_iberia_buttons.txt:39`, `common/journal_entries/05_prestige_goods.txt:126, 831`, `common/journal_entries/06_economic_regeneration.txt:1226`, `common/character_traits/skill_traits.txt:601, 618, 635, 652`, `common/treaty_articles/14_treaty_port.txt:151`, `events/law_events/unable_to_enact_events.txt:149`, `events/russia_events/ip5_revolutions.txt:47`, `events/election_events/election_contextual_events.txt:587` — links, variables and effects read or run without a guard (1.15.3)
- stack: vanilla only

```
Failed to fetch variable for 'iberia_shared_laws_var' due to not being set
Event target link 'global_var' returned an unset scope
Invalid left side during comparison 'global_var'
Got value of type 'none'
Failed to fetch variable for 'je_spa_economic_regeneration_modernise_agriculture_timer_var' due to not being set
Event target link 'var' returned an unset scope
Invalid left side during comparison 'var'
Event target link 'owner' returned an invalid object
Event target link 'input_state' returned an invalid object
Event target link 'currently_enacting_law' returned an invalid object
cancel_enactment effect [ Country is not enacting any law ]
set_as_interest_group_leader effect [ Character has a role that forbids them from becoming an interest group leader ]
```

One to ten lines each in the AI run of 1836–1935 (build `6e2ac79`, 2026-12-23), no mod file in any stack and none of these files overridden by the mod. Read in the script: the Iberian Union button compares `global_var:iberia_shared_laws_var`, the Spanish regeneration entry its agriculture timer and the clothes and fish prestige-good entries their timers with no `has_variable`; the commander traits read `owner` in their weight; the treaty port article reads `input_state` of other articles; the unable-to-enact event's cancellation reads `currently_enacting_law` after the law is gone; and the Russian revolution event cancels an enactment that may not be under way. Harmless.

### `common/journal_entries/00_communism.txt:1165` — the Five-Year Plan's monthly pulse reads its drafting timer after it lapses (1.15)
- stack: vanilla only

```
Failed to fetch variable for 'five_year_plan_drafting_var' due to not being set
Event target link 'var' returned an unset scope
Invalid left side during comparison 'var'
```

`je_five_year_plan`'s `on_monthly_pulse` compares `var:five_year_plan_drafting_var > 0` with no `has_variable`, and the variable is a timed one (line 1040 sets it with `months = 6`), so every monthly pulse after it lapses logs these three lines; the entry's own lines 1196 and 1211 do test `has_variable` (1.15.3's lines; the read was at 1092 in 1.15.2). 1,355 of each in the 1836–1935 run of 2026-12-23, that log's most frequent script error. 224 of each in the 2026-11-05/06 sessions, 1,090 of each in a 1946 start's twenty years (2026-12-31: 3,270 of that log's 3,568 script errors). The mod neither overrides the file nor writes the variable. Harmless: the decrement the comparison guards has nothing to do once the timer is gone.

### `common/laws/00_governance_principles.txt:131` — France holds Monarchy for a moment while a later start loads, before it has a ruler
- stack: vanilla only

```
Event target link 'ruler' returned an invalid object
```

`law_monarchy`'s `on_activate` runs `fra_handle_republic_monarch_assignment` (common/scripted_effects/00_victoria_scripted_effects.txt, lines 2372, 2414 and 2456) for France after 1836.1.1, and each of its three branches opens `ruler = { … }` with no `exists`. Every country holds Monarchy for a moment as a game loads, so a start dated after 1836 logs the three lines once. 1946 start, 2026-12-31, in the first second. No branch runs. The same `on_activate` also adds Divided Monarchists to France, which the 1946 start's own inventory covers.

### `common/scripted_effects/00_dynamic_state_names_africa.txt:309, 349` — South Cameroon's name check reads two island provinces that have no state yet
- stack: vanilla only

```
Event target link 'state' returned an invalid object
Event target link 'owner' returned an invalid object
```

`STATE_SOUTH_CAMEROON_state_name_assign` asks `p:x902089.state.owner = this` (Fernando Po) and `p:xC02050.state.owner = this` (Sao Tome) with no `exists`. One set of four lines in the first second of a 1946 start, 2026-12-31, from the code on_action at 00_code_on_actions.txt:4207; that start gives both provinces an owner, so by the timing the check ran before the states were made (inferred, not seen). Only those two islands' special names depend on it.

### `common/journal_entries/08_ip5_communism.txt:99` and `common/scripted_effects/00_victoria_ip5_scripted_effects.txt:28, 41, 143` — Reform or Revolution reads its own variables before it sets them (1.15)
- stack: vanilla only

```
Failed to fetch variable for 'num_involved_countries_var' due to not being set
Event target link 'var' returned an unset scope
Invalid left side during comparison 'var'
Got value of type 'none'
Div/0 near
```

`je_reform_or_revolution`'s `immediate` (line 99) runs the effect that fills the entry's variables, and that effect reads one before it writes it: the involved countries' population total, set first, counts only if `num_involved_countries_var > 0`, which the next `set_variable` sets, so the total comes out 0. Each involved country's share of it (`involved_country_percentage_of_total_involved_population`) has no value outside its `total > 0` branch, so the contribution at line 28 and the paramount socialist country's `order_by` at line 41 read `none`, and the factory-council share at line 143 divides by the 0. One burst when the entry starts: 280 `none` lines (274 at line 28, 6 at line 41), four Div/0 and the three-line `num_involved_countries_var` set, all in one second on 2026-11-05, beside vanilla's Karl Marx event. Later monthly updates, with the variables set, are clean. The mod overrides none of the script values or triggers the update reads.

### `common/script_values/00_diplomacy_values.txt:996` — a subject's weekly liberty desire tests a radical-left government in the pact's scope
- stack: vanilla only
- reviewed: helper anchor, signature cannot match a mod call (the mod reads only support_separatism_total_pop_support from 00_diplomacy_values, which calls no has_law_or_variant)

```
has_law_or_variant trigger [ Wrong scope for trigger: diplomatic_pact, expected country ]
```

In `liberty_desire_weekly_change` the communist-subject term's `limit` tests `ROOT.second_country` and `ROOT.first_country`, but the two `if`s inside its `add` call `has_radical_leftist_government` and `has_radical_leftist_economy` with no country in front, so their `has_law_or_variant` runs on the pact: the government half logs, and the economy half runs in the same scope. 150 lines in five minutes on 2026-11-06, from subject pacts with a radical-left subject under a non-radical overlord.

### `events/agitators_events/agitators_law_events.txt:274` — an agitator event hands a variant law to `has_law_or_variant`
- stack: vanilla only

```
has_law_or_variant trigger [ Given law is a variant, we expect the parent ]
```

The event's `trigger` asks whether a neighboring state's owner `has_law_or_variant = root.currently_enacting_law.type`, and the trigger takes a parent law, so while the law being enacted is a variant (Okhrana, Bakufu, Homesteading and the rest of vanilla 1.15's 22) every evaluation logs once. 55 lines in three minutes on 2026-11-05. The line predates 1.15; vanilla's variants made it reachable. The mod's only variant is vanilla's `law_official_nationality`, replaced in place.

### `events/law_events/law_events_01.txt:421` — the playwright event's cancellation trigger reads the enacting law after the enactment ends
- stack: vanilla only

```
Event target link 'currently_enacting_law' returned an invalid object
```

`generic_laws.4` (a play for the law being enacted, fired from `on_law_checkpoint_advance`, three days long) saves the enacting law in `immediate` and cancels on `NOT = { currently_enacting_law = scope:current_law_scope }`. Once the enactment has ended (passed, failed or cancelled) while the event waits, there is no enacting law to compare and the link logs; the event is cancelled either way, which is what the trigger is for. Vanilla's: the mod has no copy of `events/law_events/`, never fires `generic_laws.4`, and the line had no mod frame. One line, 2026-11-19 (1978.5.18, 1.15.2).

### `events/karl_marx_events.txt:428` — Marx's event makes an immortal character immortal again (1.15)

```
You cannot apply this effect when set_character_immortal is 'yes'
```

`marx_events.3.a` runs `set_character_busy_and_immortal = yes` on `global_var:big_communism_builder`, who can already be immortal, and the engine ignores it. Once on 2026-11-05, two seconds after Reform or Revolution started.

### `common/laws/00_army_model.txt:391, 392, 402` — Revolutionary Guard retires a commander who leads no formation (1.15)
- stack: vanilla only

```
Event target link 'commander_military_formation' returned an invalid object
Scoped object is not valid. Type: Military Formation
Scope commander is not assigned to a formation
```

The law's `on_activate` walks every general and admiral who doesn't back the council republic, saves `commander_military_formation` and, in the 75-weight branch, runs `unassign_from_formation`, with no check that the commander leads a formation. Three lines once, on 2026-11-06.

### `common/journal_entries/00_treaty_of_london.txt:249, 295, 313, 322` — the Conference of London's random votes read a voter that is none (1.15)
- stack: vanilla only

```
Got value of type 'none'
Error: Invalid right side during comparison 'scope'
```

When the conference assigns the votes of countries that haven't voted, each involved country saves itself as the temporary scope `voting_country` and one `random_list` branch adds `scope:voting_country.prestige` to a proposal's tally. Once, in June 1838 of the 2026-11-06 observer game, that read came back none at the fourth proposal's branch; the other branches read the same scope the same way and didn't log. The mod neither overrides the file nor writes its variables, and the line has no script frame. That proposal's tally misses one voter's prestige.

2026-12-05, 1838.7.1 of a new 1836 observer game, all in one second: the first and third branches' reads (lines 249 and 295) came back none, and the third branch's `every_country` over the German states compared each country with the unset scope, `NOT = { this ?= scope:voting_country }` (line 313), 31 lines, one for each country it read. Its `change_relations = { country = scope:voting_country value = 10 }` then logged the assert `Attempted to create relations for invalid countries!` in the same second (the watch-list entry for that assert, at the end of this file). No mod frame on any of them.

### `common/journal_entries/05_montenegro_je.txt:278` — the raiding entry's cleanup removes pacts that were never made (1.15)
- stack: vanilla only

```
pact was not found between
```

When Montenegro's raiding entry ends, `je_montenegrin_raiding_cleanup` runs `end_raiding_cleanup` from `00_chris_scripted_effects.txt`, whose `hidden_effect` has Russia remove its disapproval pact with Montenegro and the Ottomans their raiding pact, with no check that either pact exists. One line each, at 16:26:52 of the 2026-11-08 observer game, through `00_victoria_cleanup_scripted_effects.txt:1494`; nothing happens beyond the log line.

### `common/dynamic_country_map_colors/00_default.txt:315` — Feminist Britain's map color reads a ruler Britain may not have (1.15)
- stack: vanilla only

```
Event target link 'ruler' returned an invalid object
```

The `feminist_britain` color's `possible` checks `c:GBR ?= THIS`, then reads `ruler = { has_ideology = … is_female = yes }` with no `exists = ruler`. Two lines in one second, 16:37 of the 2026-11-08 observer game, while Britain had no ruler for a moment.

### `common/decrees/00_decree.txt:2639` — Establish Missions reads the religion of a merged-away state's owner (1.15)
- stack: vanilla only

```
religion_percent_state trigger [ Invalid target religion for
```

`decree_establish_missions`'s `state_trigger` runs `religion_percent_state = { target = owner.religion … }` with no `exists = owner`. When two parts of a split state merge, the absorbed part still resolves for a while with no owner, and the decree's state check reads it. Two lines in the 2026-11-08 observer game, each about 45 seconds after French Guinée took in more provinces (17:35:50 and 17:43:05, 1878 and 1880), on two different state ids that share an index. The mod doesn't touch this decree.

### `events/russia_events/russian_civil_war_events.txt:1012` — a new Transcaucasia is handed the Transcaucasian states it already owns
- stack: vanilla only

```
Error: set_state_owner effect [ Cannot set ownership of state Armenia to country Transcaucasia: Transcaucasia already owns Armenia ]
```

The civil war's national-state step (event line 1012) calls `create_russian_national_state_for_culture` (05_russia_scripted_effects.txt, line 1195), which runs `create_independent_national_state_in_russia`. Its Transcaucasia branch does `change_tag = CAU` and then hands `ROOT`'s Transcaucasian states to `c:CAU` (file line 862), and the country that has just become Transcaucasia owns one of them already. The log calls that line 846: in a scripted effect the engine counts from the definition's line (717) and skips blank and comment lines. One line, 1934.8.1 of a 1931–1938 game (2026-11-12), with no mod frame; nothing changes but the log line.

### `common/journal_entries/08_bolsheviks.txt:99` — the Bolshevik entry's weekly leader pick reads the owner of a stored faction leader
- stack: vanilla only

```
Event target link 'owner' returned an invalid object
```

`je_bolsheviks`' `on_weekly_pulse` runs `set_bolshevik_je_leaders_effect`, which calls `socialist_faction_pick_leader_effect` (05_russia_scripted_effects.txt, from line 1028) once per faction. Its `NOT = { var:$LEADER_VAR$ ?= { is_character_alive = yes  owner = ROOT … } }` reads `owner` on the stored leader even when `is_character_alive` has already failed, and a dead character has no owner. The log names file line 1048, counted from the definition the way § "Russia's civil war" above explains; the stack names the entry at line 99 and the call at line 1014. Once, 2026-11-17 (1944.4.18), no mod frame; the mod overrides neither file.

### `common/ai_strategies/00_default_strategy.txt:10563` — Russia's Balkan-client score asks whether a country is the Ottomans' subject after the Ottomans are gone
- stack: vanilla only

```
Error: is_subject_of trigger [ Invalid Country! ]
```

The default strategy's subject score adds 100 when Russia (`c:RUS ?= this`) looks at an Orthodox Balkan client that `is_subject_of = c:TUR`, with no `?=` on Turkey. With no TUR in the world the trigger logs. 29 lines between 1935.2 and 1937.1 of a 1931–1938 game (2026-11-12), none with a mod frame; that game's 1937.10.1 autosave has Russia and no TUR. `- stack: vanilla only` because mod effects can set off an AI evaluation.

### `common/journal_entries/00_player_objectives_great_game.txt:481` — the Great Game's outcome runs its cleanup in a scope with no variables (1.15)
- stack: vanilla only

```
Error: remove_variable effect [ This scope does not have variables ]
```

`je_great_game_control`'s `outcome` block (line 325) ends with `je_great_game_control_cleanup = yes` (00_victoria_cleanup_scripted_effects.txt), whose `hidden_effect` removes `great_game_no_longer_power_bloc_leader_var` and `great_game_subjected_var` in whatever scope the outcome runs it in, and that scope holds no variables. Which scope that is wasn't checked. Two lines, one per variable, 1936.7.14 of a 1931–1938 game (2026-11-12), no mod frame; the two variables stay set wherever they were set.

### `common/journal_entries/06_iberia.txt:296` — the Iberian entry's outcome runs its cleanup in a scope with no variables (1.15)
- stack: vanilla only

```
Error: remove_variable effect [ This scope does not have variables ]
```

The same fault as the Great Game's above. `je_iberia`'s outcome for nobody caring about Iberia (`nobody_cares_about_iberia_tt`) runs `je_iberia_cleanup = yes` (00_victoria_cleanup_scripted_effects.txt), whose `hidden_effect` runs `remove_variable = esperanto_var` in a scope that holds no variables. One line, 1968.10.16 of the owner's game of 2026-12-13, no mod frame. The mod neither overrides nor injects into the entry; its only reads are the culture merges' `has_journal_entry = je_iberia`.

### `events/russia_events/ip5_favorites_events.txt:267, 268` — a favorite's dismissal adds loyalists in the capital of a country that has none
- stack: vanilla only

```
Error: Event target link 'capital' returned an invalid object
add_loyalists_in_state effect [ Scoped object is not valid. Type: State NULL_STATE
```

`favorites.2`'s option b dismisses the current favorite, then runs `capital = { add_loyalists_in_state = { value = medium_radicals } }` with no `exists = capital`. One line each, 1936.11.11 of a 1931–1938 game (2026-11-12), no mod frame. Which country it was isn't checked: the game's autosaves from 1936 had rotated out. A country with no states is the likely case (the Italian unification entry below has one).

### `events/italian_unification.txt:226` — the Risorgimento's weekly event reads a stateless country's capital
- stack: vanilla only

```
Error: Event target link 'capital' returned an invalid object
```

`italian_unification.5`'s trigger (`je_risorgimento`, weekly) reads `capital = { radical_fraction = { value >= 0.10 } }` with no `exists = capital`. Seventeen lines, weekly from 1937.12.12 to about 1938.4.1 of a 1931–1939 game (2026-11-12), no mod frame. Modena held the only running `je_risorgimento` (1938.7.1 autosave); it owned Emilia on 1937.10.1, no state on 1938.1.1 and 1938.4.1, and Emilia again (a new state record) on 1938.7.1. So it lived through those months with no state and no capital.

### `events/poland_events.txt:148, 290` — Polish agitation sends its second event to a target it never found
- stack: vanilla only

```
Undefined event target 'polish_agitation_target_1_scope'
Event target link 'scope' returned an unset scope
random_scope_state effect [ Wrong scope for effect: none, expected country
```

`poland_events.1` picks up to four `random_country` targets that own a Polish homeland state and are not Polish themselves, and its option a (the default) runs `scope:polish_agitation_target_1_scope = { trigger_event = { id = poland_events.2 … } }` with no `exists`. With no such country the scope is unset (line 148, plus `Event target link 'scope' returned an unset scope` there), and `poland_events.2`'s `immediate` then runs `random_scope_state` in no scope (line 290). The same second logs two `Invalid owner for scope type 0` lines with no file (watch list). One firing, 1938.6.24 of a 1931–1938 game (2026-11-12), no mod frame. The mod's optional Pan-Slavic merge can take in Polish, but a merge would make more countries non-Polish owners of Polish homelands, not fewer; whether it ran in that game wasn't checked.

### `common/journal_entries/00_poland.txt:25` — Christ of Nations reads the culture of a ruler Galicia doesn't have
- stack: vanilla only

```
Error: Event target link 'ruler' returned an invalid object
```

`je_christ_of_nations`'s `is_shown_when_inactive` ends `AND = { c:GAL ?= this  ruler = { culture = cu:polish } }`, with no `exists = ruler`, so it logs when the trigger is read for a Galicia that has no ruler at that moment. One line, 1951.7.6 of a 1949–1957 game (2026-11-14, #1818), no mod frame. The mod has no copy of the file, the line reads no script value, and the mod's only uses of the tag are Galicia's country definition (an `INJECT`) and one `c:GAL ?= THIS` in te_formation_overrides.txt; a generated culture-merge trigger asks `has_journal_entry = je_christ_of_nations`, which reads none of the entry's triggers. The game's saves from either side show two different countries holding the tag: id 33554980 on 1947.1.15, and id 16777724 on 1958.2.27 with the marks of a revolution's regime (`ai_gendarme_revolutionary_regime_var`, an active `je_abolish_monarchy`). So a new Galicia was made in between, and the day it was made, before it had a ruler, is the likely moment, as with the countries the Single-Party State entry above finds without a ruler's group; no save from 1951 is kept to confirm it.

### `events/law_events/single_party_state_laws.txt:38, 39, 82, 83` — the Single-Party State enactment event reads the country's ruler from interest-group scope
- stack: vanilla only

```
Error: Invalid right side during comparison 'interest_group'
Error: Invalid right side during comparison 'party'
Error: Invalid left side during comparison 'party'
Error: Event target link 'party' returned an unset scope
does not belong to a party
```

`single_party_state.1` (from `on_law_checkpoint_advance`) looks, in its `trigger` and again in `immediate`, for an interest group at least neutral to the law that is not the ruler's own: inside `any_interest_group` / `random_interest_group` it tests `NOT = { this = ruler.interest_group  this.party = ruler.interest_group.party  OR = { … } }`. `ruler` is a country link (event_targets.log: input scope country), so from interest-group scope `ruler.interest_group` is invalid every time (lines 38 and 82), and so is `ruler.interest_group.party` (39, 83) whenever the left side is not what fails first: `this.party` on a group in no party logs `Scoped Interest Group <name> does not belong to a party`, `Event target link 'party' returned an unset scope` and `Invalid left side during comparison 'party'`. 36 lines in a 1949–1957 game (2026-11-14, #1818), none with a mod frame: the trigger read on four days from 1952.3.17 to 1955.1.31, one group each time (line 38 four times; at line 39 one group with no party and three with one), and the event's `immediate` once, on 1955.1.31, over eight groups (line 82 eight times; at line 83 five with no party and three with one). So every group the test reached failed it at line 38 or 82, whatever the mod's ideologies make of the law. The mod has no copy of the file, fires none of its events, and the lines read no script value. The same block is in `single_party_state.2` to `.5` only as the `ruler.interest_group ?= { has_party = yes }` line in country scope, which is sound.

### `events/japan_events/ep2_ezo_republic.txt:229` — the Ezo Republic's monthly trigger compares a civil war's origin with a Japan that is gone
- stack: vanilla only

```
Error: Invalid right side during comparison 'c'
```

`ezo_republic.2` is on vanilla's `on_monthly_pulse_country` list, so its trigger is read for every country every month. Its second branch opens `civil_war_origin_country ?= c:JAP`: the `?=` covers a country that is in no civil war, not a missing Japan, so with no JAP in the world the line logs once a month for each country that is a side in a civil war (the first branch's `c:JAP ?= this` is written the safe way round). 100 lines from 1955.7.18 to 1957.3.20 of a 1949–1957 game, over two launches, one to four at a time (2026-11-14, #1818), none with a mod frame and none before 1955.7, although other countries' civil wars ran all through that game and Japan fought one of its own in 1951. The mod has no copy of the file, no script that removes or re-tags Japan, and the line reads no script value. The game's saves agree as far as they go: JAP is a country on 1947.1.15 and no country holds the tag on 1958.2.27 (`save_country_probe.py --tag JAP`); none from between is kept.

### `events/balkans_events/00_ip3_hungary_events.txt:1294` — the Romanian revolt's monthly trigger looks for plays involving a Hungary that does not exist
- stack: vanilla only

```
Error: Invalid right side during comparison 'c'
```

`hungary_events.8` (the Romanian revolt) is read each month from the Hungarian revolution entry's pulse. Its trigger's first branch ends with `any_diplomatic_play = { OR = { AND = { target = c:HUN initiator = c:AUS } … } }`, which logs once for each play in the world while no country holds HUN, as before any Hungarian revolution. 2026-12-05, a new 1836 observer game: 33 lines on the last day of the month, one to five at a time (as many as there were plays), 1853.1 to 1853.10 and 1857.3 to 1857.6, the months the branch's earlier conditions held. No mod frame. The mod has no copy of the file, doesn't fire the event and doesn't touch the entry; HUN's absence is read from the line itself (`c:HUN` fails only when no country holds the tag).

### `events/law_events/citizenship_laws.txt:633, 634` — the crime-wave option adds a modifier to a movement the event never saved
- stack: vanilla only

```
Error: Undefined event target 'discrimination_movement'
Error: add_modifier effect [ Wrong scope for effect: none, expected country, building, character, institution, interest_group, journal_entry, political_movement, power_bloc, state ]
Error: Event target link 'scope' returned an unset scope
```

`citizenship_laws.5` (from `on_law_checkpoint_debate`) passes its trigger on a movement opposed to the law whose culture differs from one pop's, but its `immediate` picks a pop again, at random (`random_scope_pop`, the same limit, not always the pop the trigger found), and then saves as `discrimination_movement` only a movement whose culture differs from that pop's. When every opposed movement shares the new pop's culture, nothing is saved, and option b's `scope:discrimination_movement = { add_modifier = { name = crime_wave_panic … } }` logs the three lines, the first and last at line 633 and the `add_modifier` one at 634. Once, 1857.3.28 of a 2026-12-05 observer game, no mod frame; the enactment modifier `fear_of_crime_wave` in the same option still applies. The mod has no copy of the file.

## Expected mod-override noise

These warnings are emitted by the engine when this mod intentionally overrides vanilla content via the `localization/english/replace/` convention. They're not bugs — they're the engine reporting that an override is happening — but they dominate triage and should be filtered. Registered here so the autoflag system tags them as known noise.

### `localization/english/replace/*.yml` — intentional vanilla loc overrides
- reviewed: mod frame, the line reports the mod's own override file

```
'localization/english/replace/
```

Mod overrides hundreds of vanilla loc keys via the `replace/` directory convention. Files include `timeline_extended_override_l_english.yml` (goods, laws, concepts, modifiers, buildings, ships, companies, …), `headlines_overrides_l_english.yml` (notification text), `LARP_interfaces_l_english.yml` (radicals/loyalists/GDP tooltips), and similar. The engine emits a "Key X defined in multiple files" warning for each. Expected — not actionable. The signature substring matches any path under `localization/english/replace/`.

### `gui/companies_panel.gui:1` — vanilla GUI parse warnings

```
is outside of all descriptions
Could not find template ''
```

Vanilla `companies_panel.gui` line 1 emits `using '' is outside of all descriptions` and `Could not find template ''` warnings. The line is just a comment header, so this is the engine getting confused by something earlier in load order. Vanilla file, not in mod, not actionable.

### `gui/00_GDPPP_graph_tooltips.gui` and `gui/00_GDPPP_politics_panel_types.gui` — workshop mod (GDP-per-province) GUI overrides

```
gui/00_GDPPP_
```

Workshop mod 3190466673 ("GDP Growth Rate Improved" / GDPPP) registers GUI templates that collide with vanilla, emitting `Template 'X' already registered` and `Type 'X' already registered` warnings. Third-party mod, not ours — skip. Both basenames are also in `EXTERNAL_MOD_SOURCE_FILES` so error/debug triage drops them via the lower-level filter; the registry entry exists so they're tagged in gui.log too (where `include_external` defaults to `true`).

### `pdx_gui_factory.cpp:1293` — a vanilla GUI type or template the mod defines first
- source: `pdx_gui_factory.cpp:1293`
- source: `pdx_gui_factory.cpp:1445`
- reviewed: mod frame, the line names the mod file whose definition was kept

```
already registered at 'gui/00_te_
```

The mod replaces some vanilla GUI types and templates by defining them in a `00_te_*.gui` file, which the engine reads before vanilla's. It keeps the first definition of a name and logs each later one, here vanilla's: `gui/country_panel.gui:379 - Type 'country_panel_information_content' already registered at 'gui/00_te_country_panel_information.gui:19'` (gui_modding_guide.md, gotcha #30). Eight lines a launch on 2026-11-09 (three templates of 00_te_fullscreen_hide, four types of 00_te_law_effects, one of 00_te_country_panel_information), in gui.log only. Since 2026-12-04 `00_te_law_effects` redefines a fifth type, `RegularTooltip_LawEnactment` (#2367), so it logs five. The signature is the kept file's prefix, so the reverse stays visible: a line that starts with a `00_te_` file and ends `already registered at 'gui/<a vanilla file>'` means vanilla's was read first and the mod's override was dropped.

## Engine noise (source-anchored)

These entries are filtered via the `- source: \`<cpp_file:line>\`` registry mechanism. The parser indexes them by `entry.source` (the cpp emit point reported by the engine) instead of script-file basename, so messages that have no `entry.files` still get tagged. Each entry's signature substring narrows the filter to the specific message — different errors from the same cpp:line still surface.

### `pdx_persistent_reader.cpp:268` — stale save-game key references on load
- source: `pdx_persistent_reader.cpp:268`

```
in file: "save games/
in file: "" near line
```

Loading a save (e.g. `save games/autosave_exit.v3`) whose serialized data references keys that don't resolve in the current entity state — observed for `headlines_all_minor_events` and `superpower`. Save-migration noise from older-version or cross-mod-state saves; the engine falls back gracefully. Not a current-content bug. (`headlines_*` is the vanilla headlines system; `superpower` is a stale serialized reference.)

Most of these lines are one per concluded journal entry (2026-11-09, 1.15). A save keeps a record of each journal entry a country has finished, and every record carries a key field (binary token `0x551f`) that the engine writes empty; reading it back logs `Failed to read key reference: : , near line: 1" in file: "" near line: 1` to error.log and debug.log. A save with 897 such records logged 897 lines at its load, and the same game logged 201 and 847 at earlier loads. The records are nearly all vanilla's (254 `je_government_petition`, 214 `je_krakatoa`, since each revolt country copies its parent's entries; 22 of the 897 were the mod's `je_grand_monuments`), so the count grows with the game's length, not with anything the mod does. Each record also logs three lines of the PostInitAndValidate entry below. To count them in a save: `re.findall(rb"\x1f\x55\x01\x00\x0f\x00\x00\x00", gamestate)`, with `read_gamestate` of check_save_history_order.py.

The signature names the file a save load reports (a save, or none), not the message. The same source and message report a script file's literal-key field given something it can't read at load, and those are real. Until 2026-10-27 the signature was `Failed to read key reference`, which tagged `create_pop`'s `culture = scope:sr_evac_culture` in sr_colony_autonomy_effects.txt as save noise (#1194 found it through its PostValidate line instead).

### `pdx_named_index_impl.h:257` — engine `PdxDebugConstants` named-index lookup miss
- source: `pdx_named_index_impl.h:257`

```
NamedIndex 'PdxDebugConstants'
```

Engine-internal lookup for the `PdxDebugConstants` named index fails at startup (debug-build constants table). Not mod content — `PdxDebugConstants` appears in no vanilla or mod script file. Narrow signature (`NamedIndex 'PdxDebugConstants'`, not the bare `Could not find NamedIndex`) so a genuine mod-caused missing-index error still surfaces.

### `synchronizationmanager.cpp:447` — MP sync frame markers at startup
- source: `synchronizationmanager.cpp:447`
- source: `synchronizationmanager.cpp:451`

```
OOSFrame: 0
StartFrame: 0
```

Multiplayer synchronization manager logs frame markers at session init (frame 0). Benign startup instrumentation, not a desync. NOTE: a nonzero `OOSFrame` would be a real out-of-sync and must NOT be swept — these signatures match only the literal `: 0` startup lines.

### `building_manager.cpp:1792` — vanilla auto-charter duplicate building seeding
- source: `building_manager.cpp:1792`

```
Tried to create building of Type building_company_basic_
```

Vanilla company-charter auto-creation tries to create the same `building_company_basic_<good>` building twice on save-restore (or initial seeding). Engine skips the second create and logs informationally. Not a mod bug.

### `game_telemetry.cpp:451` — vanilla telemetry "Unknown tooltip type"
- source: `game_telemetry.cpp:451`

```
Unknown tooltip type
```

Vanilla analytics/telemetry message, not an error. Not actionable.

### `pdx_font.cpp:88` — informational font-load messages
- source: `pdx_font.cpp:88`

```
Loading Font File
```

Informational engine logging during font loading (~56 entries per session). Not errors. Anchor + signature ensures only literal font-load info is hidden — any genuine `pdx_font.cpp:88` error with a different message would still surface.

### `pdx_3dtypes.cpp:217` — mesh asset load timing instrumentation
- source: `pdx_3dtypes.cpp:217`

```
Total time "
```

Engine emits per-mesh load duration (e.g. `Total time "male_outfit_indian_tatya_tope_mesh" in 20 ms`) for every 3D model loaded at startup — ~671 entries per session, dominating debug.log if unfiltered. Pure asset-loading telemetry, not errors. Substring signature `Total time "` is narrow enough to avoid catching genuine future errors from the same source.

### `pdx_assert.cpp:637` — `IsWithinBounds( ProvinceIndex )` engine assertion
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Assertion failed: IsWithinBounds( ProvinceIndex )
```

Vanilla engine internal — fires during province-index lookups in some unspecified pathway. Not actionable from script, not mod-introduced. Recurs across sessions.

### `pdx_assert.cpp:637` — `_ProvinceSet.GetNumRanges() <= 1` engine assertion
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Assertion failed: _ProvinceSet.GetNumRanges() <= 1
```

Vanilla engine internal — `_ProvinceSet` accumulating more than one range during some province aggregation operation. Not actionable from script, not mod-introduced. Recurs across sessions.

### `pdx_assert.cpp:637` — int→float precision loss assertion
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Assertion failed: Possible loss of data when converting from int to float
```

Vanilla engine internal — numeric coercion safety check, fires during some unspecified vanilla calculation. Not actionable from script, not mod-introduced.

### `pdx_assert.cpp:637` — vanilla `building_company_basic_<good>` duplicate seeding
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Tried to create building of Type building_company_basic_
```

Vanilla company-charter auto-creation tries to create the same `building_company_basic_<good>` twice on save-restore or initial seeding (also reported separately from `building_manager.cpp:1792`, registered above). The assertion is the engine-side complaint about the duplicate. Different cpp source but same root cause — register both since either may surface depending on which subsystem the duplicate hits first.

### `pdx_assert.cpp:637` — `DownsizeMilitaryBuildingsToUnitCount` engine assertion
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Assertion failed: DownsizeMilitaryBuildingsToUnitCount
```

Vanilla engine internal — fires when the engine downsizes military buildings (conscription centers, barracks) to match unit count and an internal invariant is violated. Not actionable from script.

### `pdx_assert.cpp:637` — leader generation failure
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Assertion failed: Failed to generate leader for
```

Vanilla engine internal — character-generator failure when an IG needs a new leader (existing leader died, was retired, or the IG just spawned) but no eligible character template matches. Engine recovers by leaving the IG leaderless until a candidate becomes eligible. Not mod-introduced; depends on country/culture/religion availability.

### `pdx_assert.cpp:637` — `War.GetWarParticipant().IsValid()` engine assertion
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Assertion failed: War.GetWarParticipant
```

Vanilla engine internal — war participant lookup returns an invalid reference, typically during war start/end transitions. Not actionable from script.

### `jomini_scriptvalue.cpp:295` — anonymous Div/0 in script value
- source: `jomini_scriptvalue.cpp:295`

```
Div/0 in a script value. Sorry, we don't know where at this point.
```

The engine's own admission: it detected a divide-by-zero somewhere in a script-value evaluation tree but lost the call-site context. Same family as the `naval_battle_size` / `inherent_accept_score` div-by-zero bugs already registered above — script values that divide by an expression that's sometimes 0 (e.g. `divide = scope:X.something` where `something` can be unset/zero). Vanilla has many such sites; without a file path the entry can't be traced to a specific origin, so this catches the residual that the named-file div/0 entries don't cover.

### `common/journal_entries/06_cuba.txt:379` — script value tree-eval type-none
- `common/journal_entries/06_cuba.txt:379`

```
Value of wrong type in 'common/journal_entries/06_cuba.txt:379'. Got value of type 'none'
```

Same family as `command_values.txt:373` and `inherent_accept_score` (above) — vanilla script-value evaluation traverses the full tree before applying `if/limit` gates, producing a type-`none` read when the gated branch would have skipped at runtime. Reports the line of the containing script value block. Not actionable from this mod.

### `defines.cpp:230` — Jomini engine-shared `00_audio_persistent_objects.txt` define warnings
- source: `defines.cpp:230`

```
Define 'name' defined in 'common/defines/00_audio_persistent_objects.txt' not specified. Maybe a define macro is missing
Define 'scope' defined in 'common/defines/00_audio_persistent_objects.txt' not specified. Maybe a define macro is missing
```

The referenced file lives at `<install>/jomini/common/defines/00_audio_persistent_objects.txt` (Jomini engine-shared, not in the Victoria 3 `game/` tree), and the `'name'` / `'scope'` defines it declares are placeholder slots that the engine never resolves a macro for. Pure engine noise on every load — not vanilla-game and not mod-modifiable.

### `virtualfilesystem.cpp:388` — VFS "Done enumerating" trace, one line per directory at launch
- source: `virtualfilesystem.cpp:388`

```
Done enumerating '
```

Informational VFS trace (mis-tagged as `missing_file` by the categorizer because the wording overlaps with missing-file phrasing). Each launch logs one line per enumerated directory: 73 distinct directories per launch on 2026-09-26 (`common/*`, `events`, `gui`, `fonts`, `gfx/portraits/*`, …). This entry first covered only `gfx/frontend/interface/frontend/startscreen.dds`; it was broadened then, so a fresh launch in the window no longer floods triage. Not actionable. The companion `:420` "Starting pre-enumerating" line is registered separately below — different source token, same root cause.

### `virtualfilesystem.cpp:420` — VFS "Starting pre-enumerating" trace for `gfx/frontend/interface/frontend/startscreen.dds`
- source: `virtualfilesystem.cpp:420`

```
Starting pre-enumerating 'gfx/frontend/interface/frontend/startscreen.dds'
```

Companion to the `:388` entry above — same VFS pre-enumeration cycle, same harmless trace, different cpp emit point.

### `virtualfilesystem_physfs.cpp:460` — "Mounted Data", one line per mounted folder at launch
- source: `virtualfilesystem_physfs.cpp:460`

```
Mounted Data:
```

The virtual file system lists every folder it mounts at launch: the game, `jomini`, `clausewitz`, each DLC, each Workshop mod and this mod's deploy folder. 20 distinct lines per launch on 2026-09-26. Not an error. If a mod seems not to load at all, this is the list to read, so find the lines with `?mod_noise=show&vanilla_bugs=only&q=Mounted` rather than deleting the entry.

### `main.cpp:564` — engine startup trace (log system, worker threads, settings paths, SDK, checksum, texture lookup)
- source: `main.cpp:564`
- source: `jomini_game_setup.cpp:134`
- source: `pdx_task.cpp:87`
- source: `pdx_task.cpp:88`
- source: `systemsettings.cpp:332`
- source: `pdx_account.cpp:600`
- source: `pdx_matchmaking.cpp:62`
- source: `jomini_social.cpp:20`
- source: `application.cpp:925`
- source: `application.cpp:975`
- source: `application.cpp:983`
- source: `pdxassetutil.cpp:304`
- source: `pdxassetutil.cpp:313`
- source: `pdxfilewatcher_windows.cpp:363`

```
Total startup duration
Log system initialized
worker threads
is not defined in path.settings
Starting up PDX SDK
Matchmaking Interface:
Created Jomini Social
Starting checksum calculation
into checksum
ThreadedInitTextureLookup
Invalid path passed in Directories:
```

One line each, once per launch: the log system coming up, the worker-thread pools, the two settings paths falling back to their defaults, the Paradox SDK and matchmaking back ends, the checksum pass (with what it feeds in, `application.cpp:975` and `:983`), the texture lookup, and the total startup time. `pdxfilewatcher_windows.cpp:363` is the file watcher being pointed at a `tools_import` folder that doesn't exist in the user directory; harmless. (`application.cpp` also has a `:1861` "Quit from inside game" entry below, a different message.) None of these is an error.

### `gfx_dx11_master_context.cpp:149` — graphics adapter lines at launch
- source: `gfx_dx11_master_context.cpp:149`
- source: `gfx_dx11_master_context.cpp:296`
- source: `gfx_dx11_master_context.cpp:297`
- source: `gfx_dx11_master_context.cpp:298`
- source: `gfx_dx11_master_context.cpp:299`

```
Adapter
VendorId:
DeviceId:
SubSysId:
Revision:
```

The DirectX 11 back end lists each adapter it finds, the one it selected, and that one's vendor, device, subsystem and revision IDs. Machine description, not an error.

### `pdx_audio2.cpp:614` — audio engine startup lines
- source: `pdx_audio2.cpp:614`
- source: `pdx_audio2.cpp:540`
- source: `pdx_audio2.cpp:547`
- source: `pdx_audio2.cpp:554`

```
Creating FMOD sound engine
Legacy setting: audio_profile
```

The FMOD engine starting, and three notices that the user's settings still carry the old per-output `audio_profile_*_path` keys. Settings-file housekeeping, not a mod or game bug.

### `pdx_json_settings.cpp:325` — the settings file lacks a setting, so the default is used
- source: `pdx_json_settings.cpp:325`

```
file lacks
```

`[SPdxJsonSettingsIO] "pdx_settings.json" file lacks "<setting>" setting in "<category>" category.`: 16 settings per launch on 2026-09-26 (resolution, device, anti-aliasing, the audio device profile, …). The engine uses its defaults. It depends on the user's settings file, not on content. The shutdown-side `:425` notice is a separate entry below.

### `jominiapplication.cpp:698` — the launch's DLC list and third-party mod metadata
- source: `jominiapplication.cpp:698`
- source: `dlc.cpp:748`
- source: `pdx_json_doc_serialize.cpp:98`

```
DLC:
successfully matched game version
Skipped member:
```

The installed-DLC list, each playset mod whose `supported_game_version` matches the game, and the metadata reader skipping keys it doesn't know (`"victoria3"`, `"thumbnail.png"`). The **mismatch** line from the same checker (`dlc.cpp:753`, "does not match game version") is left visible on purpose. For this mod it means `.metadata/metadata.json` needs its version bumped (it did on 2026-09-26, 1.14.3 against 1.14.4). Only the third-party mismatch below is registered.

### `dlc.cpp:753` — a third-party playset mod declares an older game version (Headlines)
- source: `dlc.cpp:753`

```
Mod Headlines (
```

The Workshop "Headlines" mod declares `1.13.*` against the 1.14.4 game. That's its author's metadata, not this mod's. The signature names that mod alone, so this mod's own mismatch line still surfaces.

### `pdx_persistent_reader.cpp:268` — save-game scan key-reference and province-reference parse warnings
- source: `pdx_persistent_reader.cpp:268`

```
Failed to read key reference: : , near line:
Invalid read of province reference, no string & no number
```

The persistent reader scans every file under the saves directory at startup and emits this warning for entries whose key/value layout doesn't fit the expected schema (legacy save formats, partially-written autosaves, third-party tools' artifacts). The `entry.files` field is empty for the bare-line variants and references `save games/*.v3` for the named ones. The "Invalid read of province reference" variant fires from the same source for unset province-id fields encountered during the same save scan. Non-actionable from script — categorized as `script_parse_error` purely on the wording, but no mod (or vanilla) `.txt` is involved. ~1100/session in this user's setup; volume scales with how many save files exist on disk.

### `journal_entry_manager.cpp:370` — revolt-spawned countries duplicate every parent JE
- source: `journal_entry_manager.cpp:370`
- source: `journal_entry_manager.cpp:372`

```
already has a journal entry of type
```

When a revolt secession spawns a new secondary-formation country (e.g. "Swedish Liberal Revolt", "Indori Peasant Revolt", "Khairpuri Communist Revolt"), the engine seeds it with journal entries inherited from the parent country, then immediately re-runs JE-seeding on-actions that try to add the same entries again. The manager emits one warning per duplicate. Volume scales with how many JEs the parent country has — mod content (`je_banking_cycle`, `je_covert_warfare`, `je_global_warming`, etc.) appears alongside vanilla JEs (`je_sale_of_alaska`, `je_german_unification`, …) in the duplicate list, because both sets are valid on the parent. **The mod does not mass-add JEs via `on_country_creation` or any other revolt-related on-action** — verified by grepping `common/on_actions/`. Vanilla revolt creation is the source. Cosmetic — the engine de-duplicates and keeps the existing JE.

### `jomini_script_system.cpp:247` — invalid `religion` event-target in cross-religion comparisons
- reviewed: helper anchor, signature cannot match a mod call (the mod reads this file's mandate-progress and cohesion-cost values, none of which compares religion; `power_bloc_leverage_gain`, the one that does, is overridden in the mod's script_values/modified.txt; #730)

```
Event target link 'religion' returned an invalid object
```

Vanilla uses the pattern `religion = scope:X.religion` unguarded — `power_bloc_leverage_gain` (`01_power_bloc_values.txt:56`), the coat-of-arms religion-match template (`coa_templates.txt:141`), and the character "Convert" interaction (`00_character_interactions.txt:297`). When the right-hand scope evaluates to a country lacking a state religion (e.g. revolt-synthesized countries during their creation window), the engine emits `Event target link 'religion' returned an invalid object`. Mod's own treaty article common/treaty_articles/106_religious_mission_rights.txt was hardened with `exists = scope:target_country` / `exists = scope:source_country` guards (2026-05-10), and mod's override common/script_values/modified.txt:52 was hardened with `exists = scope:target.religion` (2026-05-10), so both are no longer in this list. Cosmetic — comparisons that fail simply don't fire their accept-score branch.

### `common/war_goal_types/00_annex_country.txt:93, :114, :148, :155` — invalid country/strategic-region scope
- stack: vanilla only

```
Scoped object of type 'country' is not valid
```

Parallel to the existing `03_conquer_state.txt:156-185` entry. `00_annex_country.txt` uses `scope:target_country` and `has_strategic_region_interest_tier` triggers without `exists = scope:target_country` guards; when the play-evaluation runs against an unset target (`Country  (4294967295)`), the cascade fires "Scoped object of type 'country' is not valid". Cosmetic — the trigger short-circuits to false.

### `common/journal_entries/00_east_indies.txt:7`, `:12`, `00_opium_wars.txt:7`, `01_ryukyu_rivalry.txt:16`, `02_acre_dispute.txt:8`, `00_german_unification.txt:12` — `c:XXX` unset-scope cascade

```
Event target link 'c' returned an unset scope
Invalid left side during comparison 'c'
```

Parallel to the existing `common/on_actions/00_on_actions_yearly.txt:559` entry — vanilla JE definitions reference country tags via `c:XXX` (e.g. `c:GBR`, `c:NDL`, `c:JAP`, `c:CHI`) at the top-level `possible` or `scope` block without `exists = c:XXX` guards. When the referenced country doesn't exist in the world (e.g. has been annexed or never spawned), the engine emits the paired "Event target link 'c' returned an unset scope" + "Invalid left side during comparison 'c'" cascade on the same line. Cosmetic — JE simply doesn't activate.

### `events/secession_situations.txt:418` — `Could not get leader of interest group 'Industrialists'` in revolt-synthesized country

```
Could not get leader of interest group 'Industrialists' in country
```

Parallel to the existing `events/slave_revolts.txt:38` entry. Vanilla secession event reads the Industrialists IG leader on a freshly-synthesized revolt country before its IGs have been populated with characters. Casts as a `leader returned an unset scope` cascade on the same line. Cosmetic — null leader is handled gracefully downstream.

### `events/secession_situations.txt:282` — a secession leader for an interest group the event never found

```
Invalid Interest Group scope when creating Character
```

The secession event's `immediate` saves `scope:secessionist_ig` from a `random_interest_group` whose `limit` takes only a group out of government (and, for the British East India Company, neither the Armed Forces nor the Industrialists). When no group qualifies, the scope stays unset and the `create_character` after it, `interest_group = scope:secessionist_ig`, has no group to give the politician. Once, 2026-11-08, three minutes before the Indian-revolution hack (the on_revolution_start entry above) fired for the Revolutionary East India Company.

### `jomini_mapobject_manager.cpp:3509` — invalid camera index 0
- source: `jomini_mapobject_manager.cpp:3509`
- source: `jomini_mapobject_manager.cpp:3549`

```
CMapObjectManager::GetVisibleObjects: invalid camera index 0 requested
```

Engine graphics noise emitted during early frame setup. No mod or vanilla script involvement.

### `pdx_assert.cpp:637` — "The null hierarchy will never have social classes"
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
The null hierarchy will never have social classes associated with it
```

Engine-internal assertion fired during pop-strata setup when an empty hierarchy is queried. `pdx_assert.cpp:637` is shared with several other distinct assertions (the `building_company_basic_*` duplicate-building entries above, the Mobilize-Army entry below) — the signature substring is what disambiguates this one. Cosmetic.

### `pdx_assert.cpp:637` — "Mobilize Army Commmand given an invalid army"
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Mobilize Army Commmand given an invalid army
Raise Conscripts Command given an invalid formation
```

Engine assertion (note the typo `Commmand` is in vanilla's source string — match it verbatim) fired when the AI sends a Mobilize Army command targeting an army that has since been disbanded or merged. Cosmetic. Its sibling for conscripts (spelled `Command`) logged in the same second on 2026-10-25, with no script frame (once before in the archived runs).

### `pdx_online_telemetry.cpp:25` — engine telemetry dump on graphics-settings init
- source: `pdx_online_telemetry.cpp:25`

```
[telemetry]
```

Informational dump of resolved graphics settings (quality, shadowmap_resolution, texture_quality, anti_aliasing, scale, …). Fires once per launch as the engine pushes settings to its telemetry sink. Not an error — the categorizer tags it `other` because there's no script context to classify against.

### `pdx_json_settings.cpp:425` — settings-write skip notice on shutdown
- source: `pdx_json_settings.cpp:425`

```
[SPdxJsonSettingsIO]
```

Informational `Category:"X" Setting:"Y" won't be written` lines emitted as the engine reconciles in-memory settings against disk on shutdown — entries marked transient are intentionally skipped. Not an error.

### `player.cpp:153` — `DeleteAllPlayers` shutdown trace
- source: `player.cpp:153`

```
CJominiPlayers:::DeleteAllPlayers
```

Engine shutdown trace logging the player cleanup count. Not an error.

### `application.cpp:1861` — "Quit: Quit from inside game" shutdown trace
- source: `application.cpp:1861`
- source: `frontendidlerlogic.cpp:70`

```
Quit: Quit from inside game
Quit: Idler message
```

Engine shutdown trace fired when the user exits the game via the in-game menu. Not an error. Quitting from the main menu logs `Quit: Idler message` from the front end's idler on the line before it, in the same second (2026-12-05, a launch quit from the menu after load).

### `pdx_transition_task.cpp:328` — game→empty transition timing trace
- source: `pdx_transition_task.cpp:328`

```
Transition Game->Empty took:
Transition Empty->Game took:
```

Engine trace logging how long the game↔empty-state transition took (shutdown and load). Not an error; a very long Empty→Game time just reflects a slow load (first launch after a patch or a large deploy).

### `pdx_assert.cpp:637` — "Trying to reposition an invalid formation"
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
Trying to reposition an invalid formation
Trying to reposition a dead formation
```

Engine assertion fired when a formation reposition is requested for a formation that has been disbanded. Same source-line as several other engine assertions (silk-and-dye / null-hierarchy / Mobilize-Army entries); the signature substring disambiguates this one. Cosmetic.

### `common/journal_entries/01_paris_commune.txt:234` — `current_value` references unset `global_var:paris_commune_progress_var`
- source: `jomini_scriptvalue.cpp:1659`

```
Value of wrong type in 'common/journal_entries/01_paris_commune.txt
```

Vanilla JE reads `global_var:paris_commune_progress_var` in its `current_value` before the variable has been initialized by any prior `set_global_variable`. Engine emits "Value of wrong type … Got value of type 'none'". The JE renders with 0 until the variable gets set later in the play. Cosmetic.

### `jomini_script_system.cpp:247` — `<unknown>:0` untyped-trigger country-not-valid noise
- source: `jomini_script_system.cpp:247`
- stack: vanilla only

```
untyped trigger [ Scoped object of type 'country' is not valid (Country  (4294967295))
```

Engine fires this when an untyped trigger reads a country target that has resolved to `Country (4294967295)` — i.e. a sentinel "not-found" value. Script location is reported as `<unknown>:0`, meaning the offending check sits in compiled engine code (typically AI evaluation against an in-flight diplomatic play whose target hasn't been resolved yet). Cosmetic.

The source anchor is every script error's, so the signature alone also matched the same message at a mod location: 1,787 lines at common/scripted_guis/te_system_tab_sguis.txt:214 (the Global Warming tab's `is_shown`) across the 2026-10-10 and 2026-10-11 observer runs. `- stack: vanilla only` (#863) keeps those visible; the 209 lines with no script frame stay tagged.

### `jomini_script_system.cpp:247` — `on_start_expanding_building` fired with a null building
- source: `jomini_script_system.cpp:247`
- reviewed: mod frame, the mod's three hooks on `on_start_expanding_building` are the only frames: each fails at its opening line (an `effect` or `immediate`, or the batch-investment hook's `trigger`), before any of its script runs, because the engine handed it the null building (read 2026-11-17: 6 lines, 3 pairs, each pair in one second; 2026-12-02: 3 lines, one per hook, in one second)

```
untyped effect [ Scoped object is not valid. Type: Building  (4294967295) ]
untyped trigger [ Scoped object of type 'building' is not valid (Building  (4294967295)) ]
```

Now and then the engine fires `on_start_expanding_building` (vanilla documents `Root = Building`) with a root that is the null building. Every hook on it then fails before its first line, which the engine reports at the hook's opening line: for the mod, `te_on_building_retooling_cleanup`'s `effect` (in te_construction_market_on_actions.txt) and `te_construction_market_building_events.1`'s `immediate` (in te_construction_market_building_events.txt), one line each, in the same second. Script cannot guard a root that is invalid before the block runs, and vanilla's own hook is empty. The mod paths are left unquoted on purpose: a backticked `.txt` path here would put that mod file in the registry's basename index, and a null building in the day-later `te_construction_market_building_events.3` would then be swallowed too. 2026-10-04: twice in about an hour of play. 2026-10-10: three times in six and a half hours; the first pair came in the same second as the engine assert `Failed creating backing building for Building Type building_coffee_plantation (30) in State 'Moluccas'`, so a failed placement is one way the engine gets a null building into this hook. What a miss costs is that one state's construction-market site (`te_construction_market_state_on_start` never runs for it); with no building to name, it can't be traced further from the log. Since #1721 the site waits for its owner's next recalc (a border change it takes part in, or its yearly pulse) where any country's recalc used to place it within days. Capacity is national, since `te_construction_market_site_throughput` splits the purchase over the site levels there are, so the miss shows only as a state with construction under way and no site.

Batched private investment added a third hook on the same on-action (te_bi_on_start_expanding, in te_batch_investment_on_actions.txt). Its opening block is a `trigger`, so the null root is reported in the trigger's wording, the second line above, at that block's line. 2026-12-02 (1.15.3): once, all three hooks in the same second as `Failed creating backing building for Building Type building_rice_farm (37) in State 'West Indies' (493)`. The batch hook loses nothing lasting by the miss: it tells who placed a level from the length of the owner's private queue, so its next call in a watched country counts what this one missed.

### `pdx_data_factory.cpp:1662` — vanilla NAVAL_BATTLE desc accessor requires non-const promote
- source: `pdx_data_factory.cpp:1662`

```
Invalid promote 'NAVAL_BATTLE'
```

Vanilla naval-battle UI loc accessors (`NAVAL_BATTLE.GetAttackerNumWantedShipsDesc`, `GetDefenderNumWantedShipsDesc`, `CalcCurrentAttackerCombatPower`, `CalcCurrentDefenderCombatPower`; before 1.14.4 `CalcCurrentAttackerPowerProjection` / `CalcCurrentDefenderPowerProjection`) are tagged const but the engine demands a non-const promote for the path it takes through them. Vanilla bug — fires once per UI render of the battle-ships breakdown panel. Cosmetic; the loc still resolves to fallback text.

### `pdx_data_callstack.cpp:16` — vanilla data context not supplied for chained loc accessors
- source: `pdx_data_callstack.cpp:16`

```
No context supplied (Use SetDataContext), wanted context of type
```

Vanilla loc strings (`INCORPORATION_TIME_SAME_TRAIT_GROUP`, `PRODUCTION_METHOD_OPTIONS_BULK`, etc.) read chained data-system functions (`DiscriminationTraitGroup.GetName`, `BuildingProductionMethodsEntry.GetBuildingType`) without first calling `SetDataContext` to bind the upstream object. Engine emits the context-missing error and falls back to the raw loc value. Cosmetic; loc still renders (with the placeholder visible to the player). A line whose key or data type the mod's own GUI reaches loses this tag and shows as the mod's (`untag_mod_gui_fetches`, #1269); an entry whose signature names the line's key, type or expression keeps it.

### `pdx_data_callstack.cpp:325` — vanilla new-data-types missing context registration
- source: `pdx_data_callstack.cpp:325`

```
New data types does not contain a
```

Companion to `pdx_data_callstack.cpp:16` — same root cause (vanilla loc context not registered for chained accessors), different cpp emit point. Most-frequent payload is `'DiscriminationTraitGroup'`. A line whose key or data type the mod's own GUI reaches loses this tag and shows as the mod's (`untag_mod_gui_fetches`, #1269); an entry whose signature names the line's key, type or expression keeps it.

### `pdx_data_localize.cpp:136` — vanilla "Data error in loc string" naval-battle UI
- source: `pdx_data_localize.cpp:136`

```
Data error in loc string
```

Downstream cascade from the `pdx_data_factory.cpp:1662` non-const-promote bug — the loc-string evaluator fails to resolve the call, then emits this generic "data error" for the affected key (`BATTLE_SHIPS_BREAKDOWN_HEADER_ATTACKER`, `BATTLE_SHIPS_BREAKDOWN_HEADER_DEFENDER`, with/without `_START_OF_BATTLE`). One vanilla bug, four log lines per render. A line whose key or data type the mod's own GUI reaches loses this tag and shows as the mod's (`untag_mod_gui_fetches`, #1269); an entry whose signature names the line's key, type or expression keeps it.

### `pdx_data_localize.cpp:151` — vanilla "Data error in loc string" incorporation tooltip
- source: `pdx_data_localize.cpp:151`

```
Data error in loc string
```

Downstream cascade from the `pdx_data_callstack.cpp:16` missing-context bug — vanilla `INCORPORATION_TIME_SAME_TRAIT_GROUP` loc string fails its chained `DiscriminationTraitGroup.GetName` lookup, then emits this generic data-error message. Cosmetic. A line whose key or data type the mod's own GUI reaches loses this tag and shows as the mod's (`untag_mod_gui_fetches`, #1269); an entry whose signature names the line's key, type or expression keeps it.

### `pdx_data_localize_helper.cpp:286` — vanilla "FetchData failed" cascade
- source: `pdx_data_localize_helper.cpp:286`

```
FetchData failed for
```

Final cascade step of the `pdx_data_callstack.cpp` context-missing chain — once the data lookup fails, the helper logs this summary message per failed loc fetch. Companion to the cpp:16 / :325 entries above. Cosmetic. A line whose key or data type the mod's own GUI reaches loses this tag and shows as the mod's (`untag_mod_gui_fetches`, #1269); an entry whose signature names the line's key, type or expression keeps it.

### `pdx_gui_data_model.cpp:95` — vanilla GUI reshape with negative offset
- source: `pdx_gui_data_model.cpp:95`

```
Trying to reshape data model with negative offset -1<end of line>
```

Vanilla GUI panel reshape logic occasionally hands the data-model layer a negative offset (typically `-1` from an empty list/sentinel index). Engine emits the warning and uses 0. Cosmetic.

**Any other offset is the mod's and is not tagged** (the signature ends the line after `-1`; #2041). Hundreds of the `-1` lines a second are the mod's too, and this entry does hide those. A mod `.gui` that asks `DataModelLast( <list>, '(int32)N' )` for more items than the list holds logs this line with the shortfall as the offset, every frame, for every widget that does. On 2026-11-24 the history charts' 5-year plots did so in every game younger than five years (`-60`: 300 to 430 lines a second with Banking's History open, and the tab took over ten seconds to open under the QA harness); the triage then read it as this vanilla entry. Fixed in `gen_te_history_charts.plot_layouts` (a store shorter than the range is read whole); the rule is in `docs/guides/gui_modding_guide.md`, the datamodel-slicing bullet. `DataModelSkipFirst` past a list's end logs its sibling, `pdx_gui_data_model.cpp:100`, `Trying to reshape data model with negative count -N`, the same way (seen 2026-11-24). Before filing a burst of either under vanilla, look at the number and at which panel was open.

### `pdx_gui_localize.cpp:140` — vanilla GUI loc fetch failure
- source: `pdx_gui_localize.cpp:140`
- source: `pdx_gui_localize.cpp:302`

```
PdxDataFetchLocalizedData failed for
```

Companion to `pdx_data_callstack.cpp:16` / `pdx_data_localize.cpp:151` — the GUI-side wrapper logs its own "fetch failed" message when the underlying data-system loc evaluation fails. Same root cause (vanilla loc-string context not set). Cosmetic. A line whose key or data type the mod's own GUI reaches loses this tag and shows as the mod's (`untag_mod_gui_fetches`, #1269); an entry whose signature names the line's key, type or expression keeps it.

### `pdx_data_callstack.cpp:16` — a "Go to market" button drawn with no market
- source: `pdx_data_callstack.cpp:16`
- source: `pdx_data_localize_helper.cpp:286`
- source: `pdx_gui_localize.cpp:140`

```
wanted context of type 'Market' for 'Market.GetName'
FetchData failed for 'Market.GetName'
PdxDataFetchLocalizedData failed for 'GO_TO_BUTTON_MARKET'
```

Vanilla's go-to button tooltip `GO_TO_BUTTON_MARKET` ("Go to [Market.GetName]") reads the market its button's `datacontext` names, and logs these three lines in one second when there is none. Vanilla draws the button in ten places (`country_panel`, `goods_panel` twice, `goods_state_panel`, `goods_local_prices_panel`, `goods_world_market_panel`, `states_panel` four times). Two of the states panel's, the go-to on the Market Capital status row (`STATE_MARKET_CAPITAL_STATUS`, vanilla lines 1321 and 3482, full and condensed), set no `datacontext` at all and pass the market only to their `onclick` (`OpenMarketPanelTab(State.GetMarket, 'default')`), so hovering either logs these lines every time; that is the likeliest source. The others fail only when their market comes back empty, as `CountryPanel.GetCountry.AccessFirstMarket` can. The mod's copies, in its overrides of the country panel (gui/00_te_country_panel_information.gui), the goods and goods-state panels and the states panel, keep vanilla's blocks for every button, the two context-less ones included (compared 2026-11-26), and no mod loc string calls `GO_TO_BUTTON_MARKET`. Once, 2026-11-26 (2046.4.27, paused). The specific signatures keep these lines tagged although the mod's own GUI reads the `Market` type (gui/te_trade_partner_tooltips.gui, for which the generic entries above give way); a mod line with no market for `Market.GetName` would hide here too, so a burst of them is worth a look at which panel was open.

### `navy_ai.cpp:3585` — no naval mission type possible for a country
- source: `navy_ai.cpp:3585`

```
No naval mission type possible for
```

Engine naval-AI complains that a country (commonly Great Britain) has zero currently-eligible naval missions — every mission's `possible`/`potential` triggers fail simultaneously for that AI's situation. Vanilla naval-AI noise, no script path. Cosmetic.

### `pdx_assert.cpp:637` — "dead Formation" exile/loiter/reposition asserts
- source: `pdx_assert.cpp:637`
- source: `pdx_assert.cpp:641`

```
dead Formation
Dead Military formation
Transfered unit does not have a valid current Military Formation
from an invalid formation
```

Engine assertions fired when formation bookkeeping (exile-status update, `loiter`, reposition) targets a formation that has already died (e.g. `Trying to update exile status for dead Formation '15th Prussian Army'`, `Trying to make dead Formation '6th Sicilian Army' loiter`, `Trying to reposition a dead formation`). Distinct from the `Trying to reposition an invalid formation` assert above; signature `dead Formation` disambiguates. Cosmetic. 2026-10-10 added three of the same family, once each: a dead formation that finished travelling, a unit transferred with no valid formation, and a unit removed from an invalid formation.

### `building_manager.cpp:1575` — building level reduced to fit support cap
- source: `building_manager.cpp:1575`
- source: `building_manager.cpp:1580`
- source: `building_manager.cpp:1579`
- source: `building_manager.cpp:1586`

```
and can only support
```

Engine reports that a state has more levels of a building type than the state can support (e.g. `Building in Natalia has 10 of building type Barracks and can only support 5, its level will be reduced`) and auto-downsizes. Normal vanilla rebalancing, not an error. Cosmetic. 1.15 logs it at `:1580` (2026-11-07). The mod's Grid Transfer Station shows up here when two parts of a split state merge: it is one level a state (a flat `state_building_grid_transfer_station_max_level_add = 1` in `base_values`), so the merged state holds two and the engine takes one away, once (Gujarat and Bundelkhand, 2026-11-07). 1.15.1 logs it at `:1579` (2026-11-12). The mod's Highway shows up here too: its cap is a per-state maximum that the owner's technologies, power-bloc principle and company raise (`state_building_highway_max_level_add`), so a state that changes hands or loses one of those keeps levels the new cap can't carry. Seven lines over four launches of one 1931–1938 game: Shanghai and Goa (6 of 5), Kyiv and Moscow (6 of 4) and Kazan (5 of 4), the Russian three in 1936–1937. 1.15.3 logs it at `:1586` (2026-12-02, 11 lines in a 2001–2003 game): Highway 5 of 4 in eight Indian states in one second, Grid Transfer Station 2 of 1 twice (Gelre; New South Welsh South Island as a secession ended), and Logging Camps 2 of 1 in Zanzibar the day its revolution won.

### `pdx_data_callstack.cpp:52` — vanilla GUI `interest_group_top` animation on missing widget
- source: `pdx_data_callstack.cpp:52`

```
FindChild('interest_group_top')
```

Vanilla GUI script calls `FindChild('interest_group_top').TriggerAnimation('show')` on a panel where that child widget isn't present in the current layout, so `FindChild` returns null. Not a mod widget (`interest_group_top` is absent from the mod's `gui/`). Cosmetic; the animation is simply skipped.

### `pdx_data_callstack.cpp:52` — vanilla power-bloc participant accessors return null
- source: `pdx_data_callstack.cpp:52`

```
GetParticipantWithLowestLeaderRelations
GetParticipantWithHighestLibertyDesire
GetParticipantWithLowestEconomicDependence
GetParticipantWithLowestEconomicDependenceOnLeader
GetParticipantWithHighestLeaderLawProgressivenessDifference
```

Vanilla power-bloc UI loc reads `GetPowerBloc.GetParticipantWith{LowestLeaderRelations,HighestLibertyDesire,LowestEconomicDependence,LowestEconomicDependenceOnLeader}.GetName` (the last two from vanilla `cohesion_levels_l_english.yml`), but the participant promote returns null when the bloc has no qualifying member (e.g. a single-member bloc, or none meeting the relation/liberty-desire/economic-dependence criterion). Same `pdx_data_callstack.cpp:52` source as the `interest_group_top` entry; the five `GetParticipant*` signatures disambiguate. Cosmetic. The fifth, `GetParticipantWithHighestLeaderLawProgressivenessDifference`, is the Ideological Union's cohesion line (`POWER_BLOC_COHESION_WORST_PROGRESSIVENESS_DIFFERENCE`, vanilla's 00_power_bloc_identities.txt, whose cohesion value the mod leaves alone: its override file only INJECTs a `leader_modifier`). On 2026-10-16 one hover logged the line's three reads through it (the member's name and two of its laws) 94 times each within two seconds, in both `debug.log` and `error.log`.

### `pdx_data_factory.cpp:1466`/`:1092` — vanilla `relevant_ig` custom-loc `GetFullName`
- source: `pdx_data_factory.cpp:1466`
- source: `pdx_data_factory.cpp:1092`

```
gsInterestGroup('relevant_ig').GetFullName
```

Vanilla custom-loc reads `SCOPE.gsInterestGroup('relevant_ig').GetFullName` where the `relevant_ig` data-system function isn't registered in the rendering context, emitting "Could not find data system function 'GetFullName'" (`:1466`) and the companion "Failed converting statement" (`:1092`). Not a mod loc (`relevant_ig` is absent from the mod's `gui/`, `common/`, `events/`). One vanilla root cause, two cpp emit points. Cosmetic.

### `pdx_data_statementparser.cpp:43` — sea-node ports tooltip breaks on apostrophes in state names
- source: `pdx_data_statementparser.cpp:43`
- source: `pdx_data_factory.cpp:1112`
- source: `pdx_data_factory.cpp:1092`
- source: `pdx_data_factory.cpp:1466`

```
Ports connected via this Sea Node
data system function 'skie'
```

New in 1.13.9: the shipping-lane/sea-node tooltip (vanilla `interfaces_l_english.yml`, "Ports connected via this Sea Node") builds a `ConcatIfNeitherEmpty('title …', 'tooltippable_name …')` data-function call with localized state names inlined into the single-quoted argument. A name containing an apostrophe (observed: dynamic "Russo-American Kuril'skie Ostrova") terminates the string early — "Expected ','" (`:43`), plus companion "Failed to convert statement" (`:1112`/`:1092`) and "Could not find data system function 'skie'" (`:1466`). Vanilla tooltip code + vanilla dynamic name; fires only while that tooltip renders. Cosmetic (tooltip truncates).

### `pdx_data_factory.cpp:1112` — a goods price tooltip quotes its own price range
- source: `pdx_data_factory.cpp:1339`
- source: `pdx_data_factory.cpp:1112`
- source: `pdx_data_factory.cpp:1092`

```
MIN_AFTER_PRICE_ICON -
```

New in 1.15: vanilla's state price tooltip, SINGLE_GOODS_STATE_PRICE_TOOLTIP in interfaces_l_english.yml, passes its market price line into `ConcatIfNeitherEmpty('\n', '$GOODS_MARKET_PRICE|q$')`, and that line is a formatted price range (`@money!` values, the arrow, the after-price macros) that the data system then fails to parse as a statement. Four lines per range: these three, the next entry's `:1155` and a `Data error in loc string 'SINGLE_GOODS_STATE_PRICE_TOOLTIP'` that the generic data-error entries already tag. The mod defines none of these keys. 2026-11-06: 252 of each in two seconds while a goods price was hovered; the tooltip loses its market line. The signature is the after-price macro the range ends in. The messages carry the `@money!` formatting bytes (`\x15`, `\x16`) between their words, so a signature must be a run of plain text between them: `money!v;` never matches.

### `pdx_data_factory.cpp:1155` — the same price range, read as a value
- source: `pdx_data_factory.cpp:1155`

```
COIN_STACK_TOOLTIP
```

The first of the four lines of the entry above, `Could not find converter for '<the range>'`, which holds only the two prices, so it is pinned on the money format's coin tooltip. A mod string with a money value in a quoted `ConcatIfNeitherEmpty` argument (the replace file's building tooltip passes `$PRODUCTIVITY|q$` that way) would also log here, but its `:1112` and `:1092` lines don't hold the after-price macro and still show.

### `pdx_data_statementparser.cpp:43` — government options break on an apostrophe in a party name
- source: `pdx_data_statementparser.cpp:43`
- source: `pdx_data_statementparser.cpp:230`
- source: `pdx_data_factory.cpp:1112`
- source: `pdx_data_factory.cpp:1092`
- source: `pdx_data_factory.cpp:1462`

```
DATA_PARTY_NAME_TOOLTIP,PartyTooltip
data system function 'Party!!'
```

The same kind of break as the sea-node entry above. Vanilla's `GOVERNMENT_OPTION_ENTRY` (`interfaces_l_english.yml:953`) is `[InterestGroup.GetName][AddTextIf(Not(StringIsEmpty('$PARTY$')),' ($PARTY$)')]`, so the party's tooltippable name is spliced into a single-quoted argument. Vanilla's own `party_peasants_party` ("Peasants' Party", `parties_l_english.yml:316`) ends the string at its apostrophe: "Expected ','" (`:43`), "Unexpected characters found at end of Statement" (`:230`), "Could not find data system function 'Party!!''" (`:1462`) and the companion "Failed to convert statement" lines (`:1112`/`:1092`). Eight lines once per render of the government options; the mod has no `AddTextIf` anywhere. Seen 2026-10-17 at 19:27 in the EU game. Cosmetic.

### `pdx_data_statementparser.cpp:230` — a vanilla loc string is missing a `.` before `GetCustom`
- source: `pdx_data_statementparser.cpp:230`

```
SCOPE.sCulture('newcomer_culture')GetCustom('getPluralDemonym')
```

Vanilla's content_304 English loc writes `SCOPE.sCulture('newcomer_culture')GetCustom('getPluralDemonym')`, with no `.` between the two calls, so the parser rejects the rest of the statement and the demonym comes out blank. Once per render of that text; 2026-10-07, twice.

### `virtualfilesystem.cpp:420` — VFS pre-enumeration progress lines
- source: `virtualfilesystem.cpp:420`

```
pre-enumerating '
```

Plain startup instrumentation ("Starting/Done pre-enumerating '<dir>'…") miscategorized as `missing_file` by the log reader (146 lines per launch). Never actionable.

### `jomini_trigger.cpp:102` — trigger added after PostInitAndValidate
- source: `jomini_trigger.cpp:102`
- source: `jomini_trigger.cpp:103`
- source: `jomini_effect.cpp:160`

```
Adding trigger after PostInitAndValidate
Adding effect after PostInitAndValidate
```

Engine-internal validation-timing notice fired once during load (vanilla emits it for its own deferred trigger registration; also fires on filewatcher reloads). No script path, no player-visible effect. 1.15 logs an effect twin, `jomini_effect.cpp:160`, twice a launch (2026-11-05). It is not once a launch: a save load logs a burst within one second, 996 lines at 16:13:25 and 2,415 at 17:48:52 on 2026-11-06 (805 trigger lines and 1,610 effect lines, exactly two per trigger), and 2,604 a file in the 2026-10-11 observer run, with a few single lines at other times (filewatcher reloads while the deploy watcher syncs). 2026-11-09: the burst is the save's concluded journal entries. A load of a save with 897 concluded-entry records (see the stale key references entry above for the count) logged exactly 897 trigger lines and 1,794 effect lines in its second, and the 2026-11-06 load's 805 and 1,610 fit the same three lines a record. Those records are nearly all vanilla journal entries (875 of the 897), so the burst is vanilla's and grows by three lines for each entry any country concludes.

### `savegamehelper.cpp:183` — save browser scanning uncompressed saves
- source: `savegamehelper.cpp:183`

```
is missing valid file magix, defaulting to TEXT
```

Logged once per `.v3` in `save games/` while the load-game browser scans the folder (observed for plain-text/debug saves). The engine reads them as text. Not an error.

### `pdx_account.cpp:461` — Paradox account online-service status lines
- source: `pdx_account.cpp:461`
- source: `pdx_account.cpp:1076`
- source: `pdx_social_profile.cpp:90`
- source: `pdx_social_profile.cpp:129`
- source: `pdx_legal_documents.cpp:110`

```
Login succeeded
GetAccountInfo succeeded
Getting social profile
legal docs to download
```

Launcher/account handshake status on startup. Informational only.

### `portraitmanager.cpp:1056` — portrait palette init trace
- source: `portraitmanager.cpp:1056`

```
Initializing portrait color palettes
```

Startup trace. Not an error.

### `portraitmanager.cpp:2198` — a portrait picks the same accessory twice
- source: `portraitmanager.cpp:2198`

```
selected multiple times for portrait ID
```

`Portrait accessory 'male_beard_african_01' selected multiple times for portrait ID '201328666'`: two lines a draw, four in all, while the game was paused at 1967.10.8 of the owner's game of 2026-12-13. The mod defines no genes or portrait accessories (no `common/genes`, no `gfx/portraits`), so the pick is vanilla's own. Cosmetic.

### `pdx_data_callstack.cpp:340` — a fleet's ship-count tooltip gets a const `MilitaryFormation`
- source: `pdx_data_callstack.cpp:340`

```
New data types contain a 'MilitaryFormation' data context, but the provided one has the wrong constness
```

Each comes with `Data error in loc string 'MILITARY_FORMATION_SHIPS_TOOLTIP'` and `FetchData failed` lines for `MilitaryFormation.GetShipList.GetNumShips` and its `AddLocalizationIf(LessThan_int32(MilitaryFormation.GetCommandLimitRaw, …))`, which the cascade entries hide. The string is vanilla's (`ships_l_english.yml`), reached through `MILITARY_FORMATION_TOTAL_NUMBER_OF_UNITS_TOOLTIP` or `FLEET_ENTRY_FORMAT`. The mod overrides two of the files that set that tooltip, `panel_military.gui` and `military_formation_panel.gui`, and keeps vanilla's three widgets as they are (diffed against 1.15.3 on 2026-12-13); the others, `military_panel_formations.gui` and `outliner_pinnable_types.gui`, are vanilla's own, and the mod has no loc for any of the three keys. 33 lines in one second at 1967.6.12 of the owner's game of 2026-12-13, with the game running: a hover over a fleet's ship count. If a mod-only fleet panel turns up near one, read it first.

### `gui_search_bar.cpp:78` — vanilla search bar without a named edit box
- source: `gui_search_bar.cpp:78`

```
Search bar could not find edit box
```

Fires from a vanilla panel's `search_bar` widget (1.14.2). Verified 2026-09-13 that every `search_bar` block in the mod's overrides (`building_browser_panel`, `market_panel`, `power_bloc_panel`) is identical to vanilla 1.14.2, so it is not mod-caused. Search still works.

### `lexer.cpp:285` — engine user-data custom files without BOM
- source: `lexer.cpp:285`

```
File 'messagetypes_custom.txt' should be in utf8-bom
File 'alerttypes_custom.txt' should be in utf8-bom
```

These files exist in neither the mod, vanilla, nor the Workshop folder — they are the engine's per-user message/alert settings. The signatures name the two files exactly so BOM warnings for mod `.txt` files still surface.

### `political_movement.cpp:731` — `lawgroup_navy_model has no active law`
- source: `political_movement.cpp:731`

```
This Law group lawgroup_navy_model has no active law
```

`lawgroup_navy_model` is the one vanilla law group with an `enable` gate (`any_scope_state = { is_coastal = yes }`, `common/law_groups/00_laws.txt:69`), so a landlocked country has no active law in it. Vanilla's political-movement code walks every law group regardless and warns when one comes back empty. The mod's two extra navy laws (`law_littoral_defense`, `law_auxiliary_fleet`) follow vanilla's own `is_visible = { any_scope_state = { is_coastal = yes } }` shape and don't change the group's membership rules. Six lines per session; cosmetic. The signature names the group so a *different* law group turning up empty still surfaces.

**Traced 2026-12-22 (#2211): a coastal country can also be left with no law in the group**, and the engine then logs about eight lines a day for as long as that country is enacting one. The mod mends it monthly. In the AI run of 1836–1900 (build `fb8763f`) Makran, made again about November 1847 on the coast of Baluchistan, held none; its AI started Professional Navy in January 1849 at the moment the flood began and passed it when the flood ended, 3,408 of the run's 3,452 lines. Poland, holding coastal Lithuania, had none in the 1858 save of an earlier run. `te_navy_model_backfill` (`extra_effects.txt`) now gives such a country Merchant Navy, the group's default, at its monthly pulse. Whether unmodded vanilla does the same hasn't been tested. The few lines before a country's first pulse and those of landlocked countries stay; a flood would mean the mend fails. The run of 1836–1935 (`6e2ac79`, 2026-12-23), the first with the mend, logged 12 lines, all in one second of 1836, and none after.

### `virtualfilesystem.cpp:569` — vanilla `gui/texticons.gui` references `alert_icons/repairing.dds`, which ships in no game files
- source: `virtualfilesystem.cpp:569`

```
gfx/interface/icons/alert_icons/repairing.dds not found
VFSOpen Error: gfx/interface/icons/alert_icons/repairing.dds
```

Vanilla's own `gui/texticons.gui` declares a text icon backed by `gfx/interface/icons/alert_icons/repairing.dds` — the missing `repairing.dds` is what the log names — and that file exists in neither the vanilla install nor this mod — the texture was renamed or dropped without updating the texticon. Two lines per launch. This mod does not override `gui/texticons.gui` (its own icon additions live in gui/zzz_extra_goods_texticons.gui) and references the path nowhere, so any `$repairing$` text icon simply renders blank in vanilla too.

Source-anchored rather than path-anchored on purpose: the registry's basename index only accepts `.txt` / `.gui` / `.yml` / `.yaml` paths (`_PATH_REF_RE` in `game_log_reader.py`), so a missing-asset entry whose only file reference is a `.dds` can never be tagged by basename. The signature pins it to this one texture, so any other missing texture still surfaces in triage.

### `virtualfilesystem.cpp:569` — vanilla's sway-offer icon set has no `puppet.dds`
- source: `virtualfilesystem.cpp:569`

```
gfx/interface/icons/sways/puppet.dds not found
gfx/interface/icons/sways/colony.dds not found
```

The sway panel resolves an offer icon per subject type from `gfx/interface/icons/sways/<subject_type>.dds`. The shipped folder has `protectorate.dds`, `tributary.dds` and a generic `subject.dds`, but no `puppet.dds` and no `colony.dds` (2026-11-17: two `colony.dds` lines beside a dozen `puppet.dds` ones in one second, all while paused), so offering a puppet in the sway panel logs three lines and renders no icon. `common/defines/00_interfaces.txt` only names the generic `SWAY_OFFER_BECOME_SUBJECT_ICON = "gfx/interface/icons/sways/subject.dds"`, so the per-type path is engine-side, not script-side. This mod adds no subject types (`common/subject_types/` is vanilla-only here) and references the path nowhere. Observed 2026-09-21, three lines when the sway panel opened.

Source-anchored for the same reason as the `repairing.dds` entry above — a `.dds`-only file reference can never be tagged by basename.

### `jomini_spline_network_graphics_old.cpp:991` — the map's road and rail graphics miss one strip of vanilla's spline network
- source: `jomini_spline_network_graphics_old.cpp:991`
- source: `jomini_spline_network_graphics_old.cpp:1015`
- source: `jomini_spline_network_graphics_old.cpp:1048`

```
hub anchor 303400 of type 1 to hub anchor 304700 of type 1 with type 2 was not found
```

The map draws roads and railways along the strips of `gfx/map/spline_network/spline_network.splnet` between state-region hubs, and one strip, between hub anchors 303400 and 304700, is missing: the engine logs `Spline strip …` (`:991`), `Upper Spline strip …` (`:1048`) and `Lower Spline strip …` (`:1015`) for it, the lower one most. 1,983 lines on 2026-11-17 in four bursts over two hours of a 1945–1952 game, up to 930 in one second, the third-largest class in that day's logs: a flood that rotates the logs. Vanilla's, as far as the mod can know: the mod ships no spline network, no `gfx/map/` road or rail data and no province map, and the city, port, farm, mine and wood hubs of its 782 state-region copies (`map_data/state_regions/`) match vanilla 1.15.1's exactly (compared 2026-11-17). Vanilla's `spline_network.splnet` changed with 1.15.1 (5 November). The signature names this pair on purpose: the mod's state-region files are copies of vanilla's, so after a vanilla patch that moves a hub, a stale copy could make a new pair go missing, and that one would be the mod's. A new pair: compare the hubs again (each state's `city`/`port`/`farm`/`mine`/`wood` against vanilla's `map_data/state_regions/`), then add the pair here if they match.

### `pdx_assert.cpp:641` — treaty-preview asserts fire with unbound countries while the power-bloc invite panel renders
- source: `pdx_assert.cpp:641`

```
Assertion failed: LeftCountry.IsValid()
Assertion failed: RightCountry.IsValid()
Assertion failed: Treaty.IsValid()
```

The three fire together, on the same second, interleaved into the `28_invite_to_power_bloc.txt:87` render burst — the engine evaluating a treaty preview before either party or the draft is bound. Engine-internal; nothing in script sets these. One line each per burst, cosmetic. Observed 2026-09-21. Registered as three signatures under one entry so a genuinely new `:641` assert still surfaces.

### `eventtargetlinks_country.cpp:98` — a revolution's government change finds no ruler for its new government type
- source: `eventtargetlinks_country.cpp:98`

```
Unable to scope to the new ruler for
```

The engine's half of the `get_ruler_for` entry above (00_government_type_change_effects.txt): `get_ruler_for:parliamentary_elective` on a revolutionary country (`Tunisian Uprising`) with no eligible character logs this line before the script error. Once, 2026-09-26.

> **Mod-side cosmetic noise lives in `docs/audits/mod_known_noise.md`** — those entries aren't vanilla bugs, they're mod issues filtered for triage cleanliness but tracked in `open_issues.md` so they remain actionable. Filter via `?mod_noise=hide|only|show` (parallel to `?vanilla_bugs=`). For a fully clean view: `?vanilla_bugs=hide&mod_noise=hide`.

### `pdx_assert.cpp:641` — `NBattles::CanSwitchStatus` battle-state assertion
- source: `pdx_assert.cpp:641`

```
NBattles::CanSwitchStatus
```

An engine assertion in the battle state machine, with no script frame attached. One line in a session with several naval battles (2026-09-26). Not actionable from script.

### `naval_battle_manager.cpp:452` — a naval battle not spawned because the units were not worth it
- source: `naval_battle_manager.cpp:452`
- source: `naval_battle_manager.cpp:450`

```
Failed to create battle in province
```

Logged with a `Script error:` prefix, but it reports a decision, not a failure: vanilla's `naval_battle_size` script value (`common/script_values/command_values.txt`) judged the available units too few to spawn a battle. One line on 2026-09-26; on 1.15 at `:450` (four lines, 2026-11-07).

### `controlcommands.cpp:470` — the load's set-playable step finds no player
- source: `controlcommands.cpp:470`

```
No player found for set playable command
```

One line a few seconds after loading a save (2026-09-27, 14:58), with no script frame. The engine's console/control layer logs it when a set-playable command has no player to assign; nothing in script issues that command. Not actionable from script.

### `pdx_assert.cpp:641` — `Goods transfer shipping lane with invalid treaty`
- source: `pdx_assert.cpp:641`

```
Goods transfer shipping lane with invalid treaty
```

An engine assertion with no script frame, about once a session shortly after load. It first appeared with 1.14.4 (issue #389) and is still there in 1.14.5 (2026-10-05, eleven seconds after loading a save). Not actionable from script.

### `pdx_assert.cpp:641` — `SecondBest.Lookup().IsValid()`
- source: `pdx_assert.cpp:641`

```
SecondBest.Lookup().IsValid()
```

An engine assertion with no script frame, once in a 27-minute session (2026-10-05). The same second error.log logged the registered `<unknown>:0` null-country line (`Country  (4294967295)`), so the engine was ranking against a country that no longer existed. Not actionable from script.

### `pdx_assert.cpp:641` — city hub asserts for a state that no longer resolves
- source: `pdx_assert.cpp:641`

```
Assertion failed: State.Lookup().IsValid()
Assertion failed: !PossibleHubs.IsEmpty()
Assertion failed: Hub != ECityType::Count
```

Three engine assertions in one second with no script frame: a state that doesn't resolve, so no city hub can be picked for it, and no hub type either. Once on 2026-11-07 (1.15 observer game, 2004); the same three, with `FirstBest.Lookup().IsValid()`, once in the 2026-10-12 overnight run, where error.log that second held only vanilla `capital` / `market_capital` / `owner` reads of a country that had just lost its last state (`00_canada_australia`, `00_corn_laws`, `goods_ban_decisions`, `05_struggle_for_the_highveld_buttons`). Not actionable from script. `FirstBest` is left out of the signature: it has come only with these, once, and stays visible.

### `pdx_assert.cpp:641` — `Country.IsValid()`
- source: `pdx_assert.cpp:641`

```
Assertion failed: Country.IsValid()
```

An engine assertion with no script frame, about once a session: eight seconds after loading a save on 2026-10-25, with nothing in error.log that second. Six occurrences in the archived runs, each in a second whose other lines are vanilla only (the default AI strategy's `Invalid right side during comparison 's'` for a stateless country, a Barracks downsize assert, a revolution's `get_ruler_for` with no ruler), never a mod frame. Not actionable from script. The `LeftCountry` / `RightCountry` asserts are a separate entry; this signature doesn't match them.

### `pdx_assert.cpp:641` — game-state access assert at the first ticks of a session
- source: `pdx_assert.cpp:641`

```
GameStateAccess._Value == EGameStateAccess::Interface
GetCurrentIdlerType() == EJominiIdler::INGAME
```

An engine assertion with no script frame, once, a few seconds after the observer harness ran its first console command (2026-10-10). Not actionable from script. On 1.15 it comes with an idler assert on the line before it, at the game's start, in every launch (2026-11-05).

### `pdx_assert.cpp:641` — pop employment and building placement bookkeeping asserts
- source: `pdx_assert.cpp:641`

```
Pop has incorrect employment
Failed creating backing building for Building Type
```

Engine assertions with no script frame, once each in a 300-year observer run (2026-10-10): a pop assigned to a building that does not list it, and a plantation the engine could not place in a state (Moluccas). The second is followed in the same second by the null-building `on_start_expanding_building` lines above. Not actionable from script.

### `pdx_assert.cpp:641` — an occupied state whose occupier no longer exists
- source: `pdx_assert.cpp:641`

```
Assertion failed: Attacker 'NULL_OBJ'
```

The engine's occupation check finds a state still occupied by a country that has been deleted, so the attacker prints as `NULL_OBJ (4294967295 (INVALID))`. No script frame, about once a session. Four times in the 2026-10-10 to 10-17 observer runs. Twice the state's owner was a revolt country during its civil war (`Italian Communist Revolt`, four seconds before that war ended, and `Siamese Fascist Revolt`). On 2026-10-17 (06:14:46, Denmark's state) it came in the same second as the engine creating the Hesse Uprising, before the mod's `on_revolution_start` line for it. Script can't set an occupation. The mod's annexations check that the target is not in a play or at war (subject annexation, voluntary unions, decentralized absorption, colonial collapse); only Operation Polo doesn't, and it runs for India alone. Not actionable from script.

The variant with a named attacker (`Attacker 'Lucca' (58) is not at war with the State owner 'Two Sicilies'`, once on 2026-10-10) stays unregistered. A live occupier at peace with the owner is what a mod transfer of an occupied state (`set_state_owner` in the mod's irredentism events) would produce.

### `console.cpp:1175` — console commands and their results echoed to the log
- source: `console.cpp:1175`
- source: `console.cpp:1203`

```
Running console command:
console_success:
```

Every console command and its result, one line each. The observer harness runs `observe` and the demographics census event this way (2026-10-10). Not an error; read them with `?vanilla_bugs=only&q=console` to see what was run.

### `hq.cpp:435` — an HQ region where the controller has no port travel position (1.15)
- source: `hq.cpp:435`

```
has a port travel position, so a coastal province in the region is missing its required naval connection
```

1.15's HQ placement logs this for a country (often a revolt) holding no coastal state with a port in a region: The Andes for Bolivia, Oceania for Noongar, Northern Europe for Sweden. Dozens a decade. The mod's `map_data/state_regions` match vanilla 1.15's in every geography field (782 states: ids, provinces, ports, naval exits, cities; 2026-11-05), so the gap is vanilla's.

### `pdx_assert.cpp:641` — relations between a country and itself
- source: `pdx_assert.cpp:641`

```
Attempted to create relations between a country and itself
```

The assert behind `events/brazil/peru_bolivia.txt`'s same-country `change_relations` (above). Once in the first 1.15 observer game (2026-11-05).

### `travel_network_definition.cpp:371` — Panama's port hub province lies outside its port spline anchor
- source: `travel_network_definition.cpp:371`

```
State Region STATE_PANAMA, port hub province xD0EF40 does not contain the port spline anchor, which lies in province x8A8A20
```

One line at every launch of 1.15.1 (three on 2026-11-12). The port (`xD0EF40`) and city (`x8A8A20`) are vanilla's: the mod's copy of 06_central_america.txt keeps STATE_PANAMA's provinces, city and port as vanilla has them (it adds deposits elsewhere in the file; diffed 2026-11-12), and the mod ships no map splines. Not seen in a mod-off launch yet. The signature names the province pair, so another state's line still shows up.

## Watch list (tagged, never hidden)

A message that is usually vanilla's and can also be the mod's, with nothing in the line to tell which: an assert with no script frame, a character or country the engine could not build. Registering it above would hide the mod's case. Leaving it bare makes each triage work out again why it is there. An entry here tags the line and leaves it in every view (`/logs` keeps it under `vanilla_bugs=hide`; `scripts/analysis/log_triage.py` prints it in its own section), and its `- check:` line, which is required, says what settles the question. Give the check the mod's case as well as vanilla's.

When a check has come out the same way often enough that the line no longer needs a look, move the entry up to a section that hides it, with the signature or stack line that keeps the mod's case out. When a line here turns out to be the mod's, fix the cause and write the tell into the check.

### `jomini_script_system.cpp:247` — `Invalid owner for scope type 0`, with no script location
- source: `jomini_script_system.cpp:247`
- check: read error.log at the same second for an unset scope that an effect ran in. Vanilla's when the only one is a vanilla file's (2026-11-12: two lines beside poland_events.txt line 148's unset `scope:polish_agitation_target_1_scope`, entry above); the mod's when a mod file's `scope:`, `var:` or saved scope is the one that came back unset.

```
Invalid owner for scope type 0
```

`Script location: <unknown>:0`: the engine names no file. Two lines, 2026-11-12, in the same second as a vanilla event ran its effects in an unset scope.

### `character_templates_utils.cpp:40` — `Invalid Culture scope when creating Character`
- source: `character_templates_utils.cpp:40`
- check: vanilla's when a revolution against the East India Company began in that second (tag BIC, which may be named Dominion of India): debug.log has `TE_CIVIL_WAR: <country> faces an uprising` and an `East India … Revolt` line beside it, or within a few seconds (the revolt's first election or tax-code line names it), and the Indian-revolution hack entry explains it. Otherwise the mod's until shown: a character made for a country whose culture is gone, as after a culture merge on a save older than the culture (scripting_best_practices.md, "loading a save adds none for a culture defined since").

```
Invalid Culture scope when creating Character
```

One line per character the engine tried to make for a country with no valid culture. The message names neither the country nor a file. 2026-10-07: the East India Company's rebels after vanilla's Indian-revolution hack stripped their cultures, in a game that ended with a country whose interest groups pointed at deleted leaders for nine years. 2026-11-09: twelve lines in the second a liberal revolution began against the Dominion of India (September 1871), the same hack; seven more the evening before stood beside a revolution event's errors in game.log, with the debug.log that would have named the country already rotated out. 2026-11-17: twelve again, in the second `Dominion of India faces an uprising` (July 1953), and five seconds later the uprising's first lines named it the East India Proletarian Revolt.

### `pdx_assert.cpp:641` — relations created with a dead country
- source: `pdx_assert.cpp:641`
- check: read debug.log of the same and the previous second for a country that has just died (`TE_CIVIL_WAR: … the loser resolves at on_civil_war_won and is dead`, a `<Party> Disbanded - <country>` run, an annexation). Then look for a mod effect that ran on it after its death: a `change_relations` or `set_relations` (over 300 lines in the mod's script, the decolonization and UN events most) or a `create_diplomatic_pact` naming a saved country that the effect doesn't check with `is_country_alive`. With none, it is the engine's own clean-up of the dead country.

```
Attempted to create relations with dead countries!
```

The assert names no country and no file. Once, 2026-11-17 (1947.4.17): a second after the Iberian Union won a secession war against Tunis, whose five parties disbanded in that second as the country died. The mod's `on_civil_war_won` repairs ran in that second too, and none of the 335 scripted effects they reach changes relations or creates a pact; 23 other civil-war endings that session, 8 of them secessions, logged no such line. On the watch list, not registered, because a mod `change_relations` on a country saved before it died would log the same line.

### `pdx_assert.cpp:641` — occupation data removed with a state
- source: `pdx_assert.cpp:641`
- check: read the debug.log trace lines and error.log of the same second for what took the state from its owner. A mod effect that moves land (`set_owner_of_provinces` in Seize Strait, `set_state_owner`, `create_dynamic_country` in decolonization, an annexation the mod scripts) makes it the mod's: move the transfer to after the occupation ends, or return the provinces first. With none, it is the engine's own release or peace deal.

```
Trying to remove occupation data without returning the occupied provinces to the owner of the removed state
```

Seen once, 2026-11-09 (July 1876 of an observer game): Goa, one of the mod's city-states, became a country in that second while Portugal, which holds it at the start, was at war, and no mod trace line or script error stood beside the assert. The mod only lists Goa as releasable (its country_creation file, through vanilla's release mechanism) and scripts nothing that releases it, so this one reads as the engine releasing a country out of an occupied state.

### `pdx_assert.cpp:641` — relations created for invalid countries
- source: `pdx_assert.cpp:641`
- check: read error.log at the same second. A `has_attitude trigger [ Invalid Country! ]`, or any script error with a mod file, makes it the mod's (international_relations_events.5 was, 2026-10-17). Vanilla's `create_political_lobby … targeting null country` in that second makes it vanilla's, and so does the Conference of London's `Invalid right side during comparison 'scope'` at line 313 of 00_treaty_of_london.txt. The assert does not log every time its cause runs, so its count is a floor.

```
Attempted to create relations for invalid countries!
```

Four occurrences across the archives by 2026-10-17: three followed a mod trigger reading the attitude of a country that no longer existed (fixed), one followed vanilla's lobby effect. 2026-11-26 (2046.5.12 of a 2045–2050 game): once, with neither tell in error.log at that second (only two zero-construction-speed lines) and that launch's debug.log already rotated out, so unsettled. 2026-12-05 (1838.7.1 of a new 1836 observer game): once, vanilla's, right after the Conference of London's vote compared 31 countries with an unset `voting_country` and then changed relations with it (the Treaty of London entry above).

### `pdx_assert.cpp:641` — a building auto-downsized that may not be
- source: `pdx_assert.cpp:641`
- check: read error.log and debug.log at the same second for a building whose level just fell: a mod effect that removes or sets building levels (`remove_building`, the construction market's sites, the AI construction passes' `te_ai_*` traces), or a mod building with `downsizeable = no` (the Strategic Reserve hub, the grand monuments, the wonders) in that state, makes it the mod's. With none, read a save from just after for which building lost a level, and whether vanilla's own `downsizeable = no` buildings (67 of them, 1.15.2) include it.

```
Assertion failed: IsAllowedToAutoDownsize()
```

The assert names no building, no state and no file. The engine auto-downsizes a building that has gone short of workers (the `AUTO_DOWNSIZE_BUILDING_*` defines), and this says it reached one it should not. Once, 2026-11-26, at 2049.12.19 of a 2045–2050 game, with no other line in that second of error.log and that launch's debug.log rotated out. On the watch list because a mod building that opts out of downsizing, or a mod effect that moves building levels, could reach it as well as vanilla's.

### `pdx_data_callstack.cpp:24` — the power bloc sentence's country is a script container
- source: `pdx_data_callstack.cpp:24`
- source: `pdx_data_localize_helper.cpp:286`
- check: hover-only (bursts of whole seconds, two or four lines a burst). Find which tooltip draws `POWER_BLOC_COUNTRIES_NOT_IN_THE_SAME_POWER_BLOC` in a script container's context: vanilla's when no Private Actors, Regional Blocs or covert window was open (the line names vanilla's own loc key, which the engine writes for a failed `is_in_same_power_bloc`); the mod's when the hover was on a row of the Private Actors window (whose rows are script containers) or a button whose `is_valid` reaches `is_in_same_power_bloc` (the protection candidates' weight `te_pa_pp_weight_value`, the bloc share terms in te_pa_abroad_values.txt and te_pa_rights_values.txt, `covert_is_friend`). Ask the owner which window was open, or read it from a screenshot of that minute.

```
wanted context of type 'Country' for 'Country.GetName', got context 'Container'
FetchData failed for 'Country.GetName'
```

`Data error in loc string 'POWER_BLOC_COUNTRIES_NOT_IN_THE_SAME_POWER_BLOC'` (vanilla's interfaces loc: "[Country.GetName] is not in the same [concept_power_bloc] as [TARGET_COUNTRY.GetName]") comes with them. The second signature is as wide as any failed `Country.GetName`: read the line beside it, and a `FetchData` line with no `Container` line in its second is not this entry's. The sentence's `Country` was a script container, the type the mod's actors and blocs are. 2026-12-13, the owner's 1957 game: eight lines in three bursts (12:17:46, 12:17:47, 12:19:20), the game running, nothing else logged in those seconds. The mod's loc never names the key; which tooltip drew it was not found.

## How to triage a new error-log entry

1. Note the file path and line number from the error.
2. If the path begins with `common/...` and the file does NOT exist in this mod repo, it's a vanilla file. Check `<vanilla_source_repo_path>/game/<path>` (typically `~/src/vic3/game/...`) to see if vanilla has the same buggy line.
3. If yes: it's a vanilla bug — record it here and skip.
4. If the file exists in the mod, it may still be a vanilla content via auto-generation (e.g. `common/ideologies/modified.txt`); read the first lines for `# AUTO-GENERATED` header and check the upstream source (`<vanilla_source_repo_path>/game/...`, typically `~/src/vic3/game/...`).

## Reporting

For each entry above, the mod team has the option to file a Paradox bug report. Suggested title format: `[1.13] <file>:<line> — <one-line cause>`.
