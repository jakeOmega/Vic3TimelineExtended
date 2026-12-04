# Social Movements and Religious Revival

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Social Movement Journal Entries (history)

This section originally documented eight social-movement JEs that all shared a passive-timer-plus-random-events shape. Four have since been deleted (LGBTQ+ Rights, Second-Wave Feminism, Decline of Religion, Environmental Crisis), **along with their dedicated event files** — the surviving content was folded into general-purpose event files with their own dispatch (see *Where the ex-JE content lives now* below). There is no `social_movement_orphans_on_action`; that on_action never shipped. Civil Rights was redesigned around a progress bar + buttons + path-dependent outcomes; see the Civil Rights section in `docs/systems/journal_entry_systems.md`.

### Currently active JEs of this family
- `je_civil_rights` — progress bar, 6 button toggle pairs, path-dependent victory/failure (see `docs/systems/journal_entry_systems.md`)
- `je_human_augmentation` — passive timer (legacy shape; not yet redesigned)
- `je_morphological_freedom` — passive timer, on the augmentation debate's pattern (era 13 phase 3; see [Morphological Freedom Debate and Bodily Autonomy](#morphological-freedom-debate-and-bodily-autonomy))
- `je_digital_rights` — passive timer (legacy shape)
- `je_post_scarcity` — passive timer (legacy shape)
- `je_mental_health` — passive timer (legacy shape)

### Where the ex-JE content lives now

`events/lgbtq_events.txt`, `events/feminist_events.txt`, `events/secular_events.txt` and `events/environmental_events.txt` **no longer exist**. What survived moved into shared event files, each with a real dispatch site:

| Movement | Tech gate | Events today | Dispatched from |
|---|---|---|---|
| LGBTQ+ rights | `LGBTQ_rights_movement` | `society_technology_events.7`–`.8` (§ 5 of that file) | `society_technology_events_on_action` in `common/on_actions/extra_on_actions.txt` |
| Second-wave feminism | `second_wave_feminism` | `society_technology_events.1`–`.2` (§ 1) | same on_action |
| Decline of religion | `decline_of_organized_religion` (OR `sexual_revolution` / `social_media`) | `social_tensions_events.13` (§ Category 7 — Religious Revivals), plus the 7-event `events/religious_revival_events.txt` counterbalance | `common/on_actions/social_tensions_on_actions.txt` random list |
| Environmental crisis | `environmental_movement` / `pollution_control` | `environmentalism_events.*` — warming thresholds `.1`–`.4` and `.22` (4.0°C), cooling recoveries `.17`–`.21` and `.23` | `gw_fire_warming_threshold_event` / `gw_fire_cooling_threshold_event` in `extra_on_actions.txt`, under `je_global_warming` |

The `.100` (failure) and `.200` (victory) capstone events for these four have been removed along with their JE-shape modifiers (`*_struggle_active`, `*_stagnation`, `*_triumph`, `*_crushed`, `*_paralysis`, `*_revivalism`, `feminism_emancipated_character_modifier`, `feminism_backlash_character_modifier`, `env_crisis_reform_window`).

### Summary Table (legacy-shape JEs still in the mod)

| JE | Trigger Tech | Law Group | Complete | Fail |
|---|---|---|---|---|
| Human Augmentation | `biohacking_and_human_augmentation` OR `brain_computer_interfaces` (via `has_augmentation_tech`) | `lawgroup_human_augmentation` | any of `law_regulated_augmentation_market` / `law_mandatory_augmentation` / `law_unrestricted_augmentation` | `law_human_purity` |
| Morphological Freedom | `morphological_freedom` (era 12) | `lawgroup_bodily_autonomy` | `law_morphological_freedom` or `law_clade_citizenship`; or `law_licensed_modification` in force for ten years of the debate, or at the timeout (settled by regulation) | `law_natural_form` at the timeout (a branch of the timeout outcome, not a failure outcome), or `law_prescribed_form` at any time (the failure outcome) |
| Digital Rights | `automated_surveillance` / `cybersecurity` | `lawgroup_privacy_rights` | `law_strong_privacy_rights` (unlocked by `cybersecurity`, needs `law_guaranteed_liberties`) | `law_intrusive_surveillance` + ministry of intel |
| Post-Scarcity | `post_work_society` (era 12; `universal_basic_income` until the era 13 split, 2026-10-31) | `lawgroup_welfare` | `law_post-scarcity` | no failure outcome — timeout only |
| Mental Health | `mental_health_awareness` | `lawgroup_criminal_justice` | `law_rehabilitation_focused_criminal_justice` + social_security ≥ 4 | `law_punishment_focused` or `law_penal_labor_camps`, once `journal_entry_age` ≥ 3650 days (10 years; timeout is 20) |

**After a revolution.** A revolution's winner gets fresh records of every finished journal entry (`scripting_best_practices.md` § "What a Civil War's Winner Inherits"). For Human Augmentation, Morphological Freedom, Mental Health and Digital Rights, `possible` is tech-only and the end conditions are laws, so a finished debate would re-activate on the winner. It would then end again at once and replay its outcome event, or, after a timeout, run another twenty years. Each sets a resolved variable (`human_augmentation_resolved`, `morphological_freedom_resolved`, `mental_health_crisis_resolved`, `digital_rights_resolved`) in the success, failure and timeout outcomes, and their `is_shown_when_inactive` / `possible` require its absence. Their `is_shown_when_inactive` also requires `is_revolutionary = no`, as civil rights' does. So rebels can't start their own debate mid-war, win, and keep a fresh outcome. The check is not in `possible`, so it can't affect an inherited active record. Their 10-year outcome modifiers are not rebuilt on the winner; civil rights' are (`journal_entry_systems.md` § Civil Rights). Digital Rights took the guard on 2026-11-04. Post-Scarcity took `post_scarcity_resolved` on 2026-11-12 (#471), set in its success and timeout outcomes: its completion was already blocked while the target law held, but on a winner a timed-out entry started a new timer.

**Switched off mid-game** (2026-11-08). A game rule can be changed mid-game, from the screen that changes country, and `disable_evaluation` touches only inactive records, so an active debate ran on with its modifier and its events after the Social Movements rule was switched off. Each of the six entries now has the rule in its invalid outcome, folded into the decentralized test with `OR`: the entry ends on its next update and takes its `modifiers_while_active` along. Civil Rights' invalid outcome also runs `cr_je_cleanup_effect`, which takes the six path modifiers and the cooptation marker off the country. The invalid outcomes set no resolved variable, as before. The modifiers the debates' events grant are all timed and stay. A country whose debate ended this way doesn't get it back if the rule is switched on again: a concluded entry leaves no inactive record, as the prune leaves none for other countries. Play-test: `docs/testing/rules-off-midgame-playtest.md`.

**Digital Rights' window (2026-11-04).** The entry opens in era 9, and until 2026-11-04 Strong Privacy Rights needed Universal Digital Identity (era 11), so the debate nearly always timed out: the cheapest route from a fresh Cybersecurity to Universal Digital Identity was roughly 3M society innovation (era 11's 800k plus the ahead-of-time penalty for the era 9 and 10 society techs skipped), more than the whole era 9 society tree, inside 15 years. It is the Post-Scarcity problem of the era 13 spec (§ 5.3) with a shorter clock. The law now unlocks with Cybersecurity, the technology that opens the debate, as Mental Health's law unlocks with its own; the slow half is political: Guaranteed Liberties (which needs Right of Assembly or Protected Speech) and a progressiveness-75 law that the Paternalistic, Patriotic and Traditionalist ideologies strongly disapprove of (Liberal, Radical, Particularist and Anarchist strongly approve). The timeout is 20 years, as the other debates settled by law have. The status line names the missing gate first (`je_digital_rights_status_needs_tech`, then `_needs_liberties`), and a timeout under Moderate Data Privacy adds the stagnation modifier at `multiplier = 0.5` and no academic radicals. Universal Digital Identity keeps Digital Currency and its principle slot. An entry already active in an old save may keep the 15-year timer it started with; as for Post-Scarcity (era 13 spec § 5.3), that is accepted, not repaired.

### Event Design Patterns

Each surviving JE has monthly pulse events plus a fail-state event (except Post-Scarcity, which has no failure outcome). Events follow these design principles:

- **Three-option structure:** Option A (progressive/reformist), Option B (moderate/compromise), Option C (regressive/oppressive). Most options have meaningful tradeoffs — treasury costs for spending decisions, opposition radicals for partisan choices.
- **Fire-once events:** the two AI policy debates, No Clerk on Duty (`post_scarcity_events.3`) and Before the Fact (`surveillance_events.4`), fire once per country through 1.15's `fire_only_once` (#1404). Their old country variables (`ai_bureaucracy_debate_happened`, `ai_predictive_policing_debate_happened`) are gone.
- **Law-gated options:** Some regressive options require specific laws to be available (e.g., surveillance expansion requires `law_intrusive_surveillance`). AI chance modifiers weight options contextually based on current laws.
- **Law-gated AI weights:** AI preference for certain options increases when the country has relevant laws (e.g., `law_laissez_faire` boosts "protect industry" choice, `law_outlawed_dissent` boosts "label as terrorists" choice).
- **Cooldowns:** Routine debate events use `normal_modifier_time`; serious incidents and fire-once events use `long_modifier_time`. Digital Rights also spaces its three leak stories (`surveillance_events.1`–`.3`): each sets `te_dr_leak_recent` for two years and none fires while it holds, and its pool's no-event weight is 400, not 200.

### Files

| System | JE Definition | Events | Modifiers |
|---|---|---|---|
| LGBTQ+ Rights | (JE deleted) | `society_technology_events.7`–`.8` | `common/static_modifiers/extra_modifiers.txt` (event-flavor only) |
| Second-Wave Feminism | (JE deleted) | `society_technology_events.1`–`.2` | `common/static_modifiers/extra_modifiers.txt` (event-flavor only) |
| Human Augmentation | `common/journal_entries/je_human_augmentation.txt` | `events/augmentation_events.txt` | `common/static_modifiers/extra_modifiers.txt` |
| Morphological Freedom | `common/journal_entries/je_morphological_freedom.txt` | `events/morphological_freedom_events.txt` | `common/static_modifiers/extra_modifiers.txt` (`morphological_freedom_*`, `natural_form_*`, `mf_*`) |
| Environmental Crisis | (JE deleted; folded into `je_global_warming`) | `events/environmentalism_events.txt` | `common/static_modifiers/extra_modifiers.txt` (event-flavor only) |
| Digital Rights | `common/journal_entries/je_digital_rights.txt` | `events/surveillance_events.txt` | `common/static_modifiers/extra_modifiers.txt` |
| Post-Scarcity | `common/journal_entries/je_post_scarcity.txt` | `events/post_scarcity_events.txt` | `common/static_modifiers/extra_modifiers.txt` |
| Mental Health | `common/journal_entries/je_mental_health.txt` | `events/mental_health_events.txt` | `common/static_modifiers/extra_modifiers.txt` |
| Decline of Religion | (JE deleted) | `social_tensions_events.13`; `events/religious_revival_events.txt` | `common/static_modifiers/extra_modifiers.txt` (`rre_*`) |
| Religious Revivals | — (no JE, event-driven) | `events/religious_revival_events.txt` | `common/static_modifiers/extra_modifiers.txt` |

## Morphological Freedom Debate and Bodily Autonomy

Era 13 phase 3 (`docs/superpowers/specs/2026-10-31-era-13-technology-tree-design.md` § 7.1, § 7.2, § 7.3). The **Morphological Freedom** technology (era 12, society; after Human Augmentation and the LGBTQ+ Rights Movement) opens a law group and a debate journal entry. The group is about how a body looks, chosen for self-expression: appearance, sex characteristics, fur, tails. What a body can do stays in Human Augmentation, a separate group, so the interest groups split differently on the two. **Self-Directed Evolution** (era 13, society; after Morphological Freedom and Rejuvenation Therapies) adds the fourth law, Clade Citizenship. The fifth, Prescribed Form (owner, 2026-11-04), comes with Morphological Freedom: the state's standard body.

**The law group.** `lawgroup_bodily_autonomy` (Human Rights, opinion impact 0.5, carried by regime change), in `common/laws/te_bodily_autonomy_laws.txt`:

| Law | Unlocked by | Modifier |
|---|---|---|
| `law_natural_form` | none; every country's law from 1836 | none |
| `law_licensed_modification` | `morphological_freedom` | authority +200, radicals from political movements −50%, migration pull +25%, acceptance without a shared heritage trait +5, assimilation across heritages +50%; institution bureaucracy cost +10% |
| `law_morphological_freedom` | `morphological_freedom` | migration pull +75%, services output +10%, cultural hegemony art +15%, acceptance without a shared heritage trait +10, assimilation across heritages +100%; assimilation −100%, Devout attraction +25% |
| `law_clade_citizenship` | `self_directed_evolution`; not under `law_ban_on_genetic_modification` | the census's work safety +0.05 and accidents-and-violence safety +0.15, space colony growth +0.1% a month, migration pull +50%, acceptance without a shared heritage trait +10 (Morphological Freedom's), then the heritage parity below, assimilation across heritages +100%; assimilation −300%, `state_bureaucracy_population_base_cost_factor_mult` +1 |
| `law_prescribed_form` | `morphological_freedom` | the heritage parity with no static line, assimilation across heritages +100%; authority +400, `state_bureaucracy_population_base_cost_factor_mult` +1, assimilation +200%, cultural hegemony art −25%, migration pull −50% |

**Four destinations, not a ladder** (owner, 2026-11-24). Until then each law was the one below it and more, at no cost: nobody had a reason to hold Licensed Modification, and Clade Citizenship was Morphological Freedom with +5% migration pull. What each law allows:

| | An adult may change their own body | A change may be inherited, or chosen for a child | The state builds for more than one kind of body |
|---|---|---|---|
| Natural Form | no | no | no |
| Licensed Modification | with a board's approval | no | no |
| Morphological Freedom | yes | no | no |
| Clade Citizenship | yes | yes | yes |

- **Licensed Modification is order.** The boards decide, so the state keeps its hand on the question (authority) and the argument cools (radicals from movements). It is an ending of the debate in its own right (below).
- **Morphological Freedom is a liberty of the person:** anything that ends with the person who chose it, while public life stays built for the standard human. People move to where they can be themselves and a trade grows around them (migration pull, services, art). It pays in cohesion (assimilation) and in the backlash: the Devout's attraction, which grows the one group that strongly opposes the law, as `morphological_freedom_events.5` shows it.
- **Clade Citizenship is the recognition of a people:** a lineage can be founded, its children are born citizens, and schools, workplaces, housing and medicine are built for them too. People born to a body, in workplaces and streets rebuilt around them, die less at work and by accident (`state_work_safety_add`, to the cap, and `state_external_safety_add`, 0.50 to 0.65; `demographics.md` § Modern safety), and settle worlds the standard body can't (`country_sr_colony_growth_add`, the space colonies' 0.2% a month to 0.3%). Its technology carried the work safety and the colony growth until this change; the technology now carries nothing, so the law is what turns the science into a population. It pays in the accommodation (the bureaucracy each head of population costs, Prescribed Form's line for the opposite reason) and in a people that doesn't assimilate. It has no art line: that is Morphological Freedom's. In `demographics_late`'s rich state under Biological Immortality the two safety lines take deaths from 0.69 to 0.52 per 1,000 a year.
- **Clade Citizenship and Ban on Genetic Modification bar each other** (`disallowing_laws` on both): a heritable change is genetic modification. A country that comes to hold both (a regime change) is moved to Morphological Freedom by `te_fix_inconsistent_lawgroup_bodily_autonomy` (`gen_law_consistency.py`).
- **Sizes.** A late-game law's percentage adds to a sum of hundreds of percent, so a line sized like an 1836 law's does nothing. In the owner's 2039 game New York's assimilation stood at +690% and its migration pull at about +194%, and the country's authority at 3,960: there Morphological Freedom's +75% migration pull is about a quarter more, its −100% assimilation an eighth less, and Clade Citizenship's −300% three eighths less. Clade Citizenship ends assimilation in a country with under +200% of its own, and Morphological Freedom in one with under +100%; whether the engine holds the sum at zero there is on the play-test list. The two safety shares are factors of their own with a cap, so nothing dilutes them. Prescribed Form's lines were resized by the same rule.
- **Natural Form first.** It is first in its file, so it is what any country without a law in the group gets: an old save loading the group, a country created later. `common/history/extra_history.txt` seeds it as well, beside `law_no_augmentation`.
- **Natural Form carries nothing, and every ideology is neutral on it.** Every country holds it for two centuries before the technology, so a modifier or a stance on it would apply all that time with no law to answer it. The groups that want it show it by opposing the others.
- **The acceptance hook** (`country_acceptance_no_shared_heritage_trait_add`) adds to the citizenship law in force. The mod's citizenship laws (`common/laws/modified.txt`) are not vanilla's: no shared heritage reads −20 to 0, and Civil Rights Movement and Social Justice Movements add +10 each, so by era 12, under four of the six, a pop with no shared heritage trait already gets +20, against +20 to +25 for one sharing a heritage trait or group. The bonus lifts no-shared above them; whether the engine then gives a shared-trait pop the higher figure is on the play-test list (`scripting_best_practices.md` § "Citizenship Acceptance: Read the Mod's Laws, Not Vanilla's").
- **Assimilation across heritages** (`country_cross_heritage_assimilation_add`, owner 2026-11-25; `assimilation_cultures.md` § The Laws): the share of the usual rate at which a pop joins a culture of another heritage group under the Hybrid Cultures and None settings of `assimilation_cultures_rule`. None under Natural Form, half under Licensed Modification (a board approves each change), all of it under the other three. Each law's own assimilation line moves that step with the rest, since the pass reads the state's assimilation sum: Prescribed Form's +200% makes it the fastest, and Clade Citizenship's −300% ends it in a country with under +200% of its own. Under Unrestricted, the rule's default, the line does nothing. Ancestral Citizenship shuts the step whatever the law (`country_cross_heritage_assimilation_blocked_bool`).
- **Stances** (`ideology_modifications.py`, `BODILY_AUTONOMY_LISTS` and `BODILY_AUTONOMY_STANCES`, applied by the loop at the end of the file; hand-written in `extra_ideologies.txt` for the mod's own ideologies). Seven classes, Natural / Licensed / Freedom / Clade / Prescribed: *traditional* N D SD SD D (the Devout's ideologies of every religion, patriarchal, traditionalist, reactionary, integralist, agrarian, isolationist); *uniform* N D SD SD SA (fascist, ethno-nationalist, and their movements; split from traditional on 2026-11-04 to carry Prescribed Form, with no other stance changed); *cautious* N N D SD N (paternalistic and its variants, particularist, patriotic, loyalist, populist, proletarian, communist); *statist* N N D SD A (jingoist and its leader, authoritarian, vanguardist; split from cautious the same day); *regulated* N A N D D (egalitarian, socialist, social democrat, reformer, plutocratic); *developmental* N A N A D (technocratic, positivist, meritocratic, modernizer; split from regulated on 2026-11-24: they follow capability, and being neutral on Morphological Freedom they back the step on from it); *liberal* N A SA SA SD (the Intelligentsia's liberal, liberal modern, anti-clerical and republican, radical, egalitarian modern, humanitarian, feminist, multicultural); *libertarian* N D SA SA SD (laissez-faire, individualist, market liberal, anarchist). The transhumanist leader (and `movement_transhumanist`, whose ideology it is) is N A A SA: a group backs enacting a law only when it ranks it above the law in force, so the classes at SA for Morphological Freedom can't carry the step to Clade Citizenship, and the transhumanists do. The custom religions' societies follow their class (traditionalist, imperial cult and theocratic SD; totalitarian SD; meritocratic A; inclusive SA); on Prescribed Form, totalitarian SA, imperial cult A, traditionalist, theocratic and meritocratic D, inclusive, the multicultural ideologies and the transhumanist leader SD.
- `gen_law_consistency.py` lists the group after Human Augmentation; its one constraint is Clade Citizenship's `disallowing_laws`, so the generated sweep checks that law alone.

**The journal entry.** `je_morphological_freedom`, on `je_human_augmentation`'s pattern: the Social Movements rule, not decentralized, `is_revolutionary = no` in `is_shown_when_inactive`, the resolved variable `morphological_freedom_resolved` set in the success, timeout and failure outcomes, and a 7,300-day timeout. While active, `morphological_freedom_debate_active_modifier` (+5% cultural hegemony art, +5% turmoil penalties).

| Ending | When | Result |
|---|---|---|
| Success (`.200`, popup) | `law_morphological_freedom` or `law_clade_citizenship` enacted | `morphological_freedom_embraced_modifier` (+10% art, +5% prestige) for ten years, decaying; small loyalists among academics |
| Failure (`.100`, popup) | `law_natural_form` in force at the timeout | Enforce (`natural_form_enforced_modifier`: −10% art, −5% migration pull; Devout and Rural Folk approve, Intelligentsia disapprove) or look away (`natural_form_tolerated_modifier`: +10% turmoil penalties, −2% prestige) |
| Settled (`.300`, popup) | `law_licensed_modification` in force for ten years of the debate in all (a second success outcome), or in force at the timeout | `morphological_freedom_settled_modifier` (−10% turmoil penalties, +5 legitimacy) for ten years, decaying; small loyalists among bureaucrats |
| Failure by decree (the failure outcome) | `law_prescribed_form` enacted | none: the law is the outcome (status line `je_morphological_freedom_status_prescribed`) |

**The ten years** are counted on the country: the entry's monthly pulse adds a month to `te_mf_licensed_months` while Licensed Modification is in force, and nothing removes it, so a spell under another law loses nothing (the design default against micromanagement) and a revolution's winner keeps the count. The settled outcome reads the law and `te_mf_licensed_months >= 120` (behind `has_variable`, in a `custom_tooltip`); it comes after the freedom-of-form outcome in the file, so `je_test_helpers`' first "complete" is still that one.

The deadline failure is a branch of the timeout outcome, not a failure outcome: the engine has no "failed at the deadline" hook (a timeout outcome takes no trigger, and an entry has one at most), and a failure outcome on the entry's age would race the timeout. Prescribed Form's is the failure outcome, since it ends the debate whenever it is enacted.

**Events** (`events/morphological_freedom_events.txt`, pooled at 240 = 0 beside six 10s): `.1` the first clinics, `.2` a television host's transformation, `.3` sport and eligibility, `.4` parents and children (not under Natural Form), `.5` a religious backlash against the clinics (a powerful Devout; not under Natural Form), `.6` a fashion that sweeps a generation (not under Natural Form). All six share a two-year lockout, `te_mf_event_recent`; `.1`, `.3`, `.4` and `.6` have a twenty-year cooldown (once per debate) and `.2` and `.5` a ten-year one, so a full debate brings about eight at most. Options trade the Devout and Rural Folk against the Intelligentsia, with small modifiers and treasury costs.

**Clade Citizenship and the heritage parity** (spec § 7.3). The fourth law, at progressiveness 80, lets a change of body be inherited and makes those born to it citizens (the table above), and it takes heritage out of acceptance. A static line can't do that here: with Civil Rights Movement and Social Justice Movements, a shared heritage trait, a shared trait group and none read 20 / 20–25 / 20 under Sovereign Subjecthood and Cultural, Assimilatory and Universal Citizenship, 40 / 30 / 10 under Ancestral and 60 / 60 / 0 under Racialized Citizenship, so the spec's +20 to no shared heritage alone would rank those pops 20 above a shared trait under the first four and leave 30 to 60 points of heritage under the other two. So the law keeps Morphological Freedom's +10 (no pop is worse off than under it), and `te_clade_parity_refresh` (`te_bodily_autonomy_effects.txt`, from `on_monthly_pulse_country` in `te_bodily_autonomy_on_actions.txt`, its one refresh site) lifts each of the three figures to the highest of them: `te_clade_parity_trait`, `_group`, `_none` (`te_bodily_autonomy_modifiers.txt`, one point of one figure each) at `multiplier = var:te_clade_lift_<trait|group|none>`. Each base (`te_clade_base_*_value`, `te_bodily_autonomy_values.txt`) is the `modifier:` read less last month's lift, subtracted only while its modifier is there (a revolution's winner keeps the variables, not the modifiers); the three lifts go into locals before any variable is overwritten; each modifier is removed before it is re-added; without the law the modifiers go before their variables. Every pop then reads one heritage figure, at least the shared trait's, and the inversion of the paragraph above can't arise under this law. The law's tooltip says so (`te_clade_law_parity_tt` from `on_enact`, as Automation Policy's laws do); the Nation tab lists the three modifiers under Society and the three heritage types as Acceptance rows (`gen_nation_tab.py`). Up to a month passes between enacting or repealing the law and the parity. Self-check `clade_heritage_parity` (`docs/testing/era-13-playtest.md`): once a game, the month after a country's parity closed a gap of at least 1, OK if the three reads are equal. `test_self_directed_evolution.py` pins the script's shape and runs the arithmetic on the citizenship laws' own figures. A sixth law goes last in the file, with a code in each `BODILY_AUTONOMY_LISTS` row and each hand-written block (`ideology_lawgroup_audit` names a miss), then `scripts/generators/regen_ideologies_offline.py`.

**Prescribed Form** (owner, 2026-11-04). The fifth law, last in the file at progressiveness 10 (below Natural Form's 20), from Morphological Freedom: the state sets a standard body and requires it, the dystopian end of the group. Nobody can be told apart by looks, so `te_clade_parity_refresh` runs under it too (its gate is either law) and lifts every heritage figure to the highest in force; with no static heritage line on the law, that is the highest the citizenship law and technologies give and no further. Under the inclusive citizenship laws it changes nothing, and under Racialized Citizenship it lifts everyone to 60: equality by erasure. The three parity modifiers are named Heritage Parity since. The government chooses the form, so authority +400 since 2026-11-24 (+50 before; twice the licensing boards' +200; positive `country_authority_add`, which is a boost, not the cost `CLAUDE.md` warns of), and its bureaucracy enforces it, through the population cost factor: the technologies add about +10.8 to it by era 12, so +1 is about 9% there, where +0.1 would have been under 1% (owner). It fails the debate at once (the failure outcome above). Its law tooltip is `te_prescribed_form_parity_tt`. Icon: its own since icon batch 10 (2026-11-06), a row of identical grey mannequins (`law_prescribed_form` in `icon_prompts.py`); it borrowed Mandatory Augmentation's until then. `test_bodily_autonomy.py` (`PrescribedFormTest`) pins it.

## The Mod's Political Movements

`common/political_movements/new_ideological_movements.txt` defines the mod's ideological movements: Environmental (`movement_environmental`), Civil Rights (`movement_civil_rights`), Anti-War (`movement_anti_war`) and Transhumanist (`movement_transhumanist`). The mod overrides none of vanilla's movements. What each forms on and wants is in the player guide (`06-politics.md` § New political movements); the AI agendas that list them, in [`ai.md`](ai.md) § Political agendas and the mod's movements; the Environmental Movement's activism, in [`global_warming.md`](global_warming.md).

| Movement | Civil wars it can start | Its own activism factors (`additional_radicalism_factors`) |
|---|---|---|
| Environmental | Revolution and secession, from 5% support | The Ministry of the Environment's funding gap, climate policies in force and those it could adopt |
| Civil Rights | Revolution and secession, from 5% support | None besides the damping below |
| Anti-War | None (`revolution` and `secession` are both `possible = { always = no }`) | Three ministries' funding gaps, subjects, war |
| Transhumanist | Revolution, from 5% support | The augmentation and genetics laws |

**What they share with vanilla's movements (2026-12-04).** Every vanilla ideological movement carries two pieces that the mod's lacked until 2026-12-04. Both are copied as vanilla writes them.

- **Suppression and bolstering.** `pop_support_weight` opens with vanilla's block. While the country suppresses the movement, each pop's weight changes by `suppression_base_value` (5) × (−0.5 + `country_suppression_attraction_factor`), so −2.5 with no modifier and −3 under Penal Labor Camps (−0.1). While the country bolsters it, the weight changes by `bolstering_base_value` (10) × (0.5 + `country_bolster_attraction_factor`), so +5 with no modifier and more with the Ministry of Propaganda (`country_bolster_attraction_factor` 0.1, `extra_institutions.txt`). The block comes first, as in vanilla, so the movement's own strata, literacy and technology multipliers scale it with the rest of the weight. Before, suppressing or bolstering one of these movements changed nothing in its support, so the AI agendas' lists had nothing to act through.
- **The same shift weighs more on the mod's movements.** Their base weights are smaller than most of vanilla's, so the fixed −2.5 is a larger share. For a middle-strata pop (not academic) in a half-urban state at full literacy: Transhumanist 8.3, or 4.5 suppressed (−45%) and 15.8 bolstered (+91%); Environmental with pollution at 50 of 255, 13.8, or 8.8 suppressed (−36%); Civil Rights 39 with its high-literacy and living-standard adds, or 34 suppressed (−13%); Anti-War at peace 8.1 with Social Justice Movements, or 5.0 suppressed (−38%), but 1.9 before that technology, which suppression takes below zero; vanilla's Feminist Movement 12.1, or 9.4 suppressed (−23%).
- **Post-defeat damping.** `additional_radicalism_factors` holds `add = movement_radicalism_suppressed_after_civil_war`, last and at movement scope. The script value reads `this.days_since_movement_defeated`, which inside `owner = { }` would be read on the country. It gives −1 activism on the day the movement loses a civil war, rising in a straight line to 0 over `very_long_modifier_time` (7,300 days). Without it a beaten movement could turn revolutionary again at once. Environmental, Civil Rights and Transhumanist carry it. Anti-War does not: it starts no civil war, so it is never defeated in one, and a comment in its block says so.
- **The guard.** `test_movement_vanilla_parity.py` holds every movement under `common/political_movements/` to both pieces: the block equal to vanilla's and first in `pop_support_weight`, and the line at movement scope and last in `additional_radicalism_factors`. A REPLACE is held as a whole movement; an INJECT, on the blocks it restates. A movement may go without a piece only through the test's `EXEMPT` table, with a reason the test checks against the file (Anti-War's: it can start no civil war). Vanilla's own movements pass the same checker, except the Carlist and Miguelist movements, which vanilla writes without the block. The last-entry rule is the mod's: the snapshot can't show a block's order, and vanilla's socialist and communist movements follow the line with adds. Rule: `scripting_best_practices.md` § "A Mod Political Movement Needs Vanilla's Suppression Block and Post-Defeat Damping".
- **In game, unverified:** [`docs/testing/mod-movements-playtest.md`](../../testing/mod-movements-playtest.md).

## Religious Revival Events

**Purpose:** Counterbalance the natural decline of the Devout IG caused by urbanization, literacy, and modernization techs. Inspired by 20th/21st century religious-political movements.

**Mechanism:** 7 events fire from the `society_technology_events_on_action` random list, each tied to a different social tech (eras 7–9). Each offers three options:
- **Strong option:** Adds a 20-year modifier (`very_long_modifier_time`) with large `interest_group_ig_devout_pop_attraction_mult` (0.25–0.50) and `interest_group_ig_devout_pol_str_mult` (0.20–0.50). Four hold at full strength for the 20 years (events 1, 2, 3, 5); three decay over them (events 4, 6, 7). Some include costs (authority, research speed, prestige). These stack — a player who embraces multiple religious movements will see a very strong Devout IG.
- **Moderate option:** Adds a decaying modifier lasting 20 years with moderate attraction/pol_str bonuses.
- **Secular option:** No devout boost or negative (radicals), with alternative benefits.

**Law Gating:**
- **State atheism** blocks events 1, 2, 4, 5, 6 (mainstream religious organizing implausible under state suppression).
- Events 3 (Liberation Theology) and 7 (Faith-Based Welfare) CAN fire under state atheism — representing underground religious movements for justice/welfare. They get special variant text describing clandestine faith communities.
- AI weights are modified by relevant laws: `law_ministry_of_religion` boosts embrace options, `law_total_separation` and `law_no_ministry_of_religion` favor secular options.

**Religion-Variant Localization:**
- Descriptions and flavor text use `first_valid`/`triggered_desc` blocks based on the country's religion heritage trait (`heritage_islamic`, `heritage_dharmic`, `heritage_jewish`).
- **Islamic variants:** Reference ummah, Quran, fatwas, zakat, masjid, khutba, dawah, Sharia.
- **Dharmic variants:** Reference dharma, swamis/gurus, ashrams, satsangs, seva, darshan, saffron, Hindutva.
- **Jewish variants:** Event 4 has a religious Zionist variant.
- **Default:** Covers Christian and other religions with generic or broadly Western religious language.
- Some events also have variant titles (e.g., "The Minbar on the Air" for Islamic event 2, "One Ummah, One Law" for Islamic event 4).

**Removal:** The "Secularization Campaign" decision (requires `decline_of_organized_religion` tech) removes all seven strong-option modifiers at once, with a radicals cost, instead of waiting out their 20 years.

**Events:**
1. **The Moral Majority** (`television_broadcasting`, era 7) — Religious political organizing via broadcast media
2. **Faith in Prime Time** (`pop_culture`, era 7) — Televangelism and megachurches
3. **Bread and Justice** (`civil_rights_movement`, era 7) — Liberation theology (fires under state atheism)
4. **Faith and Flag** (`globalization`, era 9) — Religious nationalism
5. **Faith Online** (`social_media`, era 9) — Online faith communities
6. **The Culture War** (`sexual_revolution`, era 8) — Religious conservative backlash
7. **The Faithful Hand** (`social_justice_movements`, era 9) — Faith-based welfare (fires under state atheism)

**Files:**
- Events: `events/religious_revival_events.txt`
- Modifiers: `common/static_modifiers/extra_modifiers.txt` (search for `rre_`)
- On_action: `common/on_actions/extra_on_actions.txt` (in `society_technology_events_on_action`)
- Decision: `common/decisions/extra_decisions.txt` (`secularization_campaign`)
- Loc: `localization/english/te_events_l_english.yml` (variant keys with `_islamic`, `_dharmic`, `_jewish`, `_atheism` suffixes)

---
