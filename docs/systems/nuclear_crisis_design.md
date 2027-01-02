# Nuclear Deterrence and Crisis Diplomacy — Design

> **Status: phases 1–3 implemented, phases 4–5 partly implemented (2026-09-25), all pending in-game verification.**
> Read [§0](#0-implementation-as-shipped) first: it is what the code does, the deviations from §1–§14, and the in-game checklist.
> Sections 1–14 remain the design (written 2026-09-24, baseline main at 4fbb27c67ce517dc9236233244548eecf6cb4f12); where they disagree with §0, §0 is what shipped.
> Companion work: [UN redesign, PR #411](https://github.com/jakeOmega/Vic3TimelineExtended/pull/411).
> The nuclear system must function with the UN, covert-warfare, and world-war systems disabled.
> **2026-09-25 (later):** owner items 4 and 7 — subjects under an armed overlord's **nuclear umbrella** (§0.5), a **Recessed** readiness and an **Automatic Retaliation** launch authority (§0.2) — per `docs/superpowers/archive/specs/2026-09-25-nuclear-umbrella-recessed-dead-hand-design.md`.
> **2026-09-26:** §0.10 step 2 (custody transfer) and step 3's outbreak event are built, per `docs/superpowers/archive/specs/2026-09-26-nuclear-custody-design.md`: an arsenal ledger that outlives its owner, one settlement for every way an owner can end, "Who Holds the Button?", a winning revolution's new regime, the price of striking one's own civil war, and the first loose-warhead counts.
> **2026-09-26 (later):** the rest of §0.10 is built, per `docs/superpowers/archive/specs/2026-09-26-nuclear-loose-warheads-design.md`: "Deny Them the Bomb" and the world's reaction to an armed civil war (step 3), the Budapest path (step 4), and loose warheads — plots from the terror pool, attribution, the reckoning, and recovery by inspection, a covert operation, a treaty article and a UN convention (step 5; buying warheads, its phase 2, is not built). Calls made without the owner are listed at the end of that spec.
> **2026-09-26 (taboo):** a world **nuclear taboo** (§0.11), per `docs/superpowers/archive/specs/2026-09-26-nuclear-taboo-design.md`: one score that scales every nuclear cost, makes possession a burden, feeds the AI, and adds unilateral dismantling and reduction. Phase 2 (arms control, the UN's terms, the Assembly's verdict) is built; phase 3 (a Prohibition convention) followed as UN phase 7 (#651).
> **2026-10-28 (rework phases 1 and 2 built, §0.12 and §0.13; phases 3–4 designed):** [`docs/superpowers/specs/2026-10-28-nuclear-crisis-rework-design.md`](../superpowers/specs/2026-10-28-nuclear-crisis-rework-design.md) changes §0.2–§0.5: survivability against the enemy's arsenal, payoffs for Delegation and Launch on Warning, accident risk calibrated to the Cold War, counterforce and decapitation, range, and new disputes.
> **2026-09-25:** posture and crises no longer have their own journal entry. `je_nuclear_deterrence` was merged into `je_nuclear_program`, shown as "Nuclear Weapons", to spend one journal slot instead of two; §0.1 and §0.7 say how the separation §2 and §10 asked for is kept.

## 0. Implementation as shipped

Built on 2026-09-25 in one pass from §1–§14. None of it has run in a game yet; §0.9 is the in-game checklist. Every number below is a first tuning value, and §0.8 says where they live.

### 0.1 Where it lives

| Piece | File |
|---|---|
| Journal entry `je_nuclear_program` ("Nuclear Weapons"): the programme, posture and crises in one entry, active with a programme, while armed, or in a crisis (`nuclear_program_entry_applies`). Posture and crises had their own entry, `je_nuclear_deterrence`, until 2026-09-25 | `common/journal_entries/je_nuclear_program.txt` |
| Posture, upkeep, capabilities, domestic stance, incidents, launch dispatch | `common/scripted_effects/nuclear_deterrence_effects.txt` |
| Crisis lifecycle, settlements, credibility, native-outcome observation, guarantor acts | `common/scripted_effects/nuclear_crisis_effects.txt` |
| Doctrine gates, eligibility, AI judgement, dispute tests, panel eligibility | `common/scripted_triggers/nuclear_deterrence_triggers.txt` |
| Tuning constants, costs, capability targets, danger, pressure, incident odds, display values | `common/script_values/nuclear_deterrence_values.txt` |
| Private warning, public ultimatum, repudiating a pledge | `common/diplomatic_actions/nuclear_crisis_actions.txt` |
| Guarantee treaty article `nuclear_guarantee` | `common/treaty_articles/115_nuclear_guarantee.txt` |
| Crisis events (`nuclear_crisis.*`) | `events/nuclear_crisis_events.txt` |
| Incident chains (`nuclear_incident.*`) | `events/nuclear_incident_events.txt` |
| Back-down hook; monthly clean-up after the entry closes | `common/on_actions/nuclear_crisis_on_actions.txt` |
| The delivery legs' one-time migration (§0.19) | `common/on_actions/nuclear_delivery_on_actions.txt` |
| Posture and crisis panels, and World Crises (every running crisis; `nd_world_crises_refresh` in the crisis effects writes its slots) | `gui/journal_entry_widgets/nuclear_deterrence_widget.gui`, `common/scripted_guis/nuclear_deterrence_sguis.txt`, `common/customizable_localization/nuclear_deterrence_custom_loc.txt` (op table: `journal_entry_systems.md` § Nuclear Deterrence Widget) |
| Static modifiers | `common/static_modifiers/nuclear_deterrence_modifiers.txt` |
| Console harness (`event te_debug_deterrence.1`–`.5`) | `events/te_debug_deterrence_events.txt` |
| Consistency tests (panel ops, fired events, loc keys, modifier families) | `test_nuclear_deterrence.py` |
| Existing strike actions, now doctrine-gated and recorded | `common/diplomatic_actions/nuke.txt` |
| Custody: the arsenal ledger, the settlement, the civil-war split and new regime, the price of striking one's own side (§0.10) | `common/scripted_effects/nuclear_custody_effects.txt`, `common/scripted_triggers/nuclear_custody_triggers.txt`, `common/script_values/nuclear_custody_values.txt`, `common/on_actions/nuclear_custody_on_actions.txt` |
| Custody events (`nuclear_custody.*`) | `events/nuclear_custody_events.txt` |
| Shared civil-war hooks (every system's civil-war repair hangs off these) | `common/on_actions/te_civil_war_on_actions.txt`, `common/scripted_effects/te_civil_war_effects.txt` |
| Loose warheads: the plot, attribution, the reckoning, recovery (§0.10 step 5) | `common/scripted_effects/nuclear_loose_effects.txt`, `common/scripted_triggers/nuclear_loose_triggers.txt`, `common/script_values/nuclear_loose_values.txt`; the pool entry in `common/on_actions/social_tensions_on_actions.txt` |
| Loose-warhead events (`nuclear_loose.*`) | `events/nuclear_loose_events.txt` |
| Security assistance treaty article `nuclear_security_assistance` | `common/treaty_articles/116_nuclear_security_assistance.txt` |
| Covert operation "Secure Loose Material" | `covert_secure_material_action` in `common/diplomatic_actions/covert_operations.txt` (every covert site: `test_covert_op_registry.py`) |
| UN Convention on the Physical Protection of Nuclear Material | topic `physical_protection`, agency `un_agency_cppnm`, `un_events.23`, chamber op 17 (the UN files; `journal_entry_systems.md` § Chamber Widget) |

Every country variable carries the `nd_` prefix. Posture, upkeep and incidents are gated on `nuclear_weapons_enabled` and on holding at least one warhead (`nd_is_armed`), so a country with no arsenal gets nothing. The shared entry is also active for a programme that has not built a warhead yet; every `nd_*` pulse effect is a no-op for such a country.

### 0.2 Posture (phase 1)

There are three independent axes, stored separately: `nd_doctrine` 1–5, `nd_readiness` 0–3 with `nd_readiness_target` (0 = Recessed), and `nd_authority` 1–4 (4 = Automatic Retaliation). Two investment steppers sit alongside them, `nd_safeguards` 0–3 and `nd_hardening` 0–3. Humans set all of these in the posture panel. The AI sets them in `nd_ai_review_posture`, which runs every sixth month from the entry's monthly pulse and again whenever a crisis opens (hidden event `nuclear_crisis.99`, so the AI's own country is ROOT). The AI review is scored, with inertia and a `random_list` tie-break. It does not use JE scripted buttons, because one weighted roll over a dozen posture buttons would turn the AI's doctrine into a lottery.

| Doctrine | First use is permitted against an enemy we are at war with when… |
|---|---|
| 1 No first use | never; retaliation only. Leaving it counts as a **repudiation**: credibility −20, infamy +10, a 10-year decaying `nd_pledge_broken_mod`, and dovish groups disapprove. A launch nobody ordered breaks the pledge without moving the doctrine (#448); `nuclear_incident.6` then lets the government reaffirm it or repudiate it at half price (#803, `mod_systems/nuclear.md`) |
| 2 Existential deterrence (default) | their side holds an annexation or subjugation goal against us (annex, reunify, protectorate, dominion, tributary, personal union, crown land, chartered company), or holds goals on our incorporated states while we are losing to them |
| 3 Flexible first use | any of the above, or we are losing to them, or they hold goals on any of our incorporated states |
| 4 Nuclear compellence | any of the above, or they defied a public ultimatum of ours (`nd_defied_us`), or they are the target of our crisis at stage 2 or higher |
| 5 Nuclear warfighting | always, in any war |

Retaliation against a country that struck us (`nuked_by_country`) is permitted under every doctrine. A bilateral non-use pledge, created by a reciprocal stand-down and held in the `nd_nonuse_pledges` list, blocks strikes on that partner until one side repudiates it with `nd_repudiate_pledge_action`. The humanitarian and limited-war law gates in `nuke.txt` still apply on top, so a strike needs both the law's permission and the doctrine's. An offensive doctrine (4 or 5) costs +5 infamy when adopted and −10 relations with every rival.

Doctrine changes need 24 months' tenure, and authority changes need 12. Readiness moves one step every two weeks toward its target, so going from routine to high alert takes a month. Strain only recovers month by month. Launch authority 2, conditional delegation, needs `radar`. Authority 3, launch on warning, needs `radar` and `ICBMs`. The tooltip for either one warns that an incident can then end in a launch with no player approval.

**Recessed** (readiness 0, since 2026-09-25): warheads stored apart from their delivery systems (India's and Pakistan's posture after 1998). It sits below Routine on the same two-week steps. Nothing launches from it — no strike action, no retaliation option, no crisis strike, no incident launch (`nd_forces_assembled`, readiness 1 or more, gates every path and both dispatch fences). Custody costs half, the incident base is 0.5 ‰, the crisis danger part for our readiness reads −8, and a recessed issuer's threat carries a −10 pressure part (`nd_yp_recessed`). It carries no static modifier (`nd_readiness_mod_on` uses 0 for "none"). A stand-down or concession sets the target to Routine only from above, and the lock lets Routine through, so it holds readiness *at or below* Routine. Struck while recessed, a country can mate its warheads and wait (`nuclear_weapon_events.1` option g, `nd_assemble_for_retaliation`): the week they reach Routine, if its war or peacetime exchange with the attacker is still open and it is still armed, `nuclear_weapon_events.24` "Our Forces Are Ready" offers the answer. The AI goes recessed at peace with nothing to deter and nobody to protect (`nd_protects_anyone`: a subject under its umbrella or a treaty beneficiary) when cautious, under No First Use or in default, and mates its warheads the month a war or crisis starts or it gains someone to protect. A country whose readiness reaches Recessed while it protects anyone gets `nuclear_crisis.23` "Our Allies Are Alarmed", whose option applies the cost (`nd_allies_alarmed`): credibility −5, relations −10 with each country it protects, +5 liberty desire for each subject under its umbrella — every time it goes to Recessed; the Recessed button's tooltip says so first. While Recessed, it protects at half weight in a crisis (below).

**Automatic Retaliation** (authority 4, since 2026-09-25; the Soviet Perimeter system): needs `radar`, `ICBMs` and `mainframe_computers`. A strategic first strike on us is answered in full — three warheads, fewer if fewer are left, sized from the stock before any flies — in `nuclear_weapon_events.1`'s only option ("The System Answered"). It fires only from `.1`, never when being answered (`.11`, or an answer to our launch on a warning, §0.25), and not twice against the same country within six months (`nd_auto_answers_strike`, `nd_auto_answered_months`), so two systems cannot empty each other's arsenals. Recessed and automatic, the warheads are mated first and `.24` answers by itself. In return, a strike on the capital can't cut the chain of command and the answer is certain; since rework phase 1 a threat against it is weighed by its survivors like anyone's (§0.12), not as if its forces were survivable. Early warnings go to the government as under Central Authorization, and Silence from the Capital does not apply. It costs 3 upkeep units; restraint groups dislike it; and a weapons accident can set it off (§0.4).

Capabilities run 0–100 and are updated monthly in `nd_monthly_update`:
- **Survivability** climbs toward a target set by its parts (`nd_survivability_target`, since 2026-11-20, §0.18): 100 × (1 − the product of the exposure factors), 0.75 for bombers, 0.80 for `radar`, 0.70 for fielded ICBMs, 0.50 for missile submarines with a coast and 0.85 for `missile_defense_systems`, so 25, 40, 58, 79 and 82 as each is added. Until then it was a cap of 25 + 15 + 20 + 25 + 10, at most 80 (95 until rework phase 1). Each hardening level closes 2 % of the remaining gap per month. With no hardening, survivability decays 1 % of the excess per month toward 30 % of the target.
  A crisis counts survivability at the country's readiness (`nd_effective_survivability`, since 2026-10-06): ×0.5 Recessed, ×0.8 Routine, ×0.9 Heightened, in full at High Alert (`nd_survivability_factor_*`), since bombers on strip alert, submarines surged to sea and dispersed launchers ride out a strike that catches them on the ground or in port. Since rework phase 1 it feeds survivors (§0.12), which every reader that drew a line at 50, 40 or 30 now reads instead. A calm posture therefore lowers the shared danger but makes the country easier to coerce. The AI's launch-authority choice reads survivors at Heightened with no launch credit, so neither standing down nor a fast authority's own credit pushes it towards Launch on Warning or Automatic Retaliation. The readiness choices' tooltips show the figure at each level (`nd_effective_survivability_at_readiness_0`–`_3`).
- **Reliability** moves a quarter of the way each month toward `55 + 12×safeguards + 5 (satellite_communications) − 0.4×strain`, minus 10 each for a punished sceptic, a concealed incident, and an enemy comms-disruption operation, clamped to 5–98.
- **Strain** rises 5 a month at high alert. At heightened readiness it rises 1.5, or falls 1 if it is above 40. At routine it falls 6.
- **Credibility** starts at 50 and drifts 2 % of the gap back toward 50 each month. Crises, pledges and guarantees move it.

Upkeep is a single JE-scoped modifier, `nd_upkeep_cost` (`country_expenses_add = 1`), at `nd_upkeep_charged_weekly`: the bill (`nd_upkeep_weekly_cached`, refreshed monthly and after every panel change) less the goods the Seat of Government buys for it. Since 2026-12-31 (owner: price things in real terms, not as a share of GDP) each part takes staff and goods (`nuclear_deterrence_values.txt`, UPKEEP):

| Component | Staff (thousands) | Goods sets |
|---|---|---|
| A warhead, every one | 1 | 0.25 |
| Missile submarines | 10 + 0.05 a warhead | 22 + 0.06 a warhead |
| Hardening level, Missile Field level (× remoteness), Automatic Retaliation | 1.5 | 2.5 |
| Safeguards level | 0 | 1 |

Readiness multiplies the warheads' part: 0.5 Recessed, 1.4 Heightened, 2.2 High Alert. A thousand staff cost 1.5 × GDP a head (`nd_upkeep_staff_price`); a goods set is 1,000 at base price, at the country's market prices (`nd_upkeep_goods_price`). There is no cap. The [Seat of Government](mod_systems/seat_of_government.md) buys the goods in the market, `nd_upkeep_goods_sets` in the exact amount for the true arsenal, and their cost comes off the money charged (owner, 2026-12-31: a rival who opens the building and does the sums may learn our warheads). The panel shows the whole bill. The AI starts no submarine project above 1.5% of GDP a year and keeps hardening to one level where a level costs over 0.5%.

The prices are fitted to 2025's real spending (ICAN's figures over the IMF's GDP), with the 2026 start's arsenals, one safeguards level, no hardening, Routine, and GDP from a 2026 test game (July: US 4,336, Russia 1,070, China 5,605, Britain 653, in millions):

| Percent of GDP a year | Real | Share-of-GDP formula | Staff and goods |
|---|---|---|---|
| United States | 0.22 | 1.01 | 0.14 |
| Russia | 0.37 | 1.04 | 0.53 |
| China | 0.07 | 0.73 | 0.04 |
| Britain | 0.31 | 0.34 | 0.24 |

Each AI's posture review logs `TE_NUCLEAR: type=upkeep` with the bill and its share of GDP, for the next tuning. Every armed country pays it, whatever the funding or rank of its programme, because the entry is gated on the arsenal.

Domestic stance (§7) is refreshed in one place, `nd_refresh_domestic_stance`. It gives each interest group at most one of four modifiers (`nd_posture_approval_plus_2`, `plus_1`, `minus_1`, `minus_2`). Since 2026-09-25 (`docs/superpowers/archive/specs/2026-09-25-nuclear-crisis-communication-design.md` §4) a group's class comes from its type or its Rules of War stance, which already folds in its leader's ideology:
- **Professional officers**: the Armed Forces, whatever their politics. They want flexible deterrence at heightened readiness, and dislike no first use, warfighting, Recessed readiness, routine readiness against a plausible attacker, and a high alert with strain of 50 or more.
- **Business**: the Industrialists. They dislike a high alert held three months or more, and any crisis at stage 2 or higher.
- **Militarist**: any other group whose stance on Total War beats its stance on Limited War and is at least approving. It wants compellence or warfighting and high alert, and dislikes Routine or Recessed readiness.
- **Restraint**: any other group whose stance on Limited War beats Total War. It rewards no first use and Recessed readiness, and punishes compellence, warfighting, high alert, launch on warning and automatic retaliation.
- Any other group has no view. Strongly approving makes a full view (±2), approving a mild one (±1).
- **Leans.** The Armed Forces and the Industrialists keep their own concerns, but a militarist or restraint stance of their **leader** replaces (officers) or adds (business) the doctrine terms of that class — so a jingoist- or fascist-led army wants compellence, and a pacifist-led one restraint. The lean reads the leader, not the group, because the Armed Forces' core ideology (patriotic) strongly approves Total War: a group-stance lean would make every army hawkish and the officers' own view would never apply.

`nd_ig_store_opinion` writes each group's class, lean, strength, terms and capped total on the group (`nd_ig_*`), the band is read from that total, and the At Home list (`nd_home_list_sgui`) prints the same numbers. Every term but the business ones waits for six months of doctrine tenure. Crisis outcomes pay `nd_ig_is_hawk` groups (a militarist class or lean, or the Armed Forces unless they lean restraint) and `nd_ig_is_restraint` groups; the incident events that please or anger "militarists" pay `nd_ig_is_militarist` (class or lean), not the Armed Forces as such.

Groups are judged on a posture held for months, not on a toggle, so the approval can't be farmed. The modifiers come off in `nd_country_monthly_cleanup` (`on_monthly_pulse_country`) once the entry is inactive.

### 0.3 Crises (phase 2)

A crisis is one pair of countries with one dispute. The record lives on the **issuer**, the country that warned, which is the only one that updates it. The target keeps a mirror: `nd_crisis_opponent`, `nd_crisis_role` 1 or 2, and a shared `nd_crisis_id` drawn from the global counter `nd_crisis_counter`. A country can be in only one crisis at a time, but different pairs run at the same time. Each target's monthly pulse runs a watchdog, `nd_crisis_target_watchdog`, that drops the mirror if its issuer's record has gone.

A crisis opens with `nd_nuclear_warning_action` (private: relations −5) or `nd_nuclear_ultimatum_action` (public: infamy +5, relations −20, and audience costs later). Both need:
- an arsenal;
- neither side already in a crisis;
- no crisis between the same pair in the last 24 months (waived in war);
- no non-use pledge between them;
- a **dispute**, classified by `nd_crisis_classify_dispute` in the order shown:

| Code | Dispute | The target's concession if it yields |
|---|---|---|
| 2 | We are at war | since rework phase 2: it drops its side's goals against us and loses 15 war support (−35 before) |
| 1 | We are enemies in a diplomatic play | `resolve_play_for` our side |
| 3 | The target is in a play or war against a country we guarantee (`nuclear_guarantee`), and that country didn't choose the quarrel (§0.5) | as for 1 or 2, for the beneficiary's side |
| 6 | Since rework phase 2: the target struck us, or a country we cover, outside a war in the last 24 months (`nd_peacetime_struck_by`) | reparations (`nd_loose_compensation_value`) and its custody opened to inspection for 20 years (`nd_crisis_concede_reparations`) |
| 4 | The target is proliferating, is believed unarmed (since rework phase 1), and is our rival, or we are antagonistic, belligerent or domineering toward it | `nd_crisis_programme_freeze`: 10 years of `country_nuclear_program_pause_bool` |
| 7 | Since rework phase 4b: the target's Nuclear Basing article in, or nuclear guarantee over, a country adjacent to us, or its missile defense in a state next to ours (`nd_dispute_deployment_by`) | it leaves each such treaty whole, with no break penalty, switches the missile defense off, and is barred from all three for 10 years (`nd_crisis_concede_deployment`, `nd_crisis_deploy_bar`) |
| 8 | Since 4b: the target claims one of our incorporated states (`nd_dispute_claims_by`) | `remove_claim` on each such region (`nd_crisis_concede_claims`) |
| 9 | Since 4b: the target runs a covert operation against us that we have caught (`nd_dispute_covert_ops_by`) | each caught one ended, and no hostile operation against us for 10 years (`nd_crisis_concede_covert_ops`, `nd_crisis_covert_bar`) |
| 10 | Since 4b: the target has an Orbital Battlestation construction site (`nd_dispute_orbital_by`) | the site and its progress removed, and no new site for 10 years (`nd_crisis_concede_orbital`, `nd_crisis_orbital_freeze`) |
| 5 | The target is our rival, is armed, and is at heightened alert or higher | readiness to routine, locked for 24 months |

One crisis opens without an action. When a peacetime launch is recalled (§0.4), the country it was aimed at gets `nuclear_incident.5`, and its option c, "warn them privately", opens a private crisis with itself as issuer. The option needs an arsenal, both sides free and no non-use pledge; it skips the dispute test and the 24-month cooldown, because the recalled launch is the grievance. With no weightier dispute it classifies as code 5. Nothing opens a crisis on a country's behalf.

A crisis has three stages: 1, a private warning; 2, confrontation (a public ultimatum, a rejected warning or a counter-threat); and 3, acute (from stage 2: danger of 70 or more, or the issuer at high alert while the target is at heightened readiness or higher; or the issuer holding firm past its deadline, a play that became a war, or an intercepted launch). Each week the issuer's entry runs `nd_crisis_weekly_tick`:
- revalidate the parties and the dispute;
- convert a play that became a war;
- compute `nd_crisis_danger` (0–100) and the target's `nd_yield_pressure` (0–100, the explanation the AI and the player both see);
- fire the issuer's deadline event (10 weeks private, 8 public);
- send the target a pressure event every six weeks from stage 2 on, unless talks are open;
- expire the crisis after 52 weeks.

**Talks (#1230, 2026-11-02).** Talks are open (`nd_crisis_talks_open`, on the issuer's record) in two cases. Either a proposal to stand down or to trade awaits an answer (`nd_crisis_talks = 1`), or an exercise notice opened them: the exerciser's own notice in its own crisis (`nuclear_incident.10.a`), or the issuer accepting the target's invitation (`.12.a`). A notice sets `nd_crisis_talks_weeks` to `nd_crisis_notice_talks_weeks_value` (6, as long as an exercise runs), and the weekly tick counts it down. Open talks pause the pressure events, take 15 off the danger and work as a hotline (hold +10, incident weight ×0.5). Only a waiting proposal blocks another (`nd_crisis_no_proposal_pending`), so either side can offer a stand-down or a trade while notice talks last. A refused proposal, or a trade that lapses, closes both kinds and restarts the pressure cadence. When notice talks run out, the cadence is not reset, so a pressure event that fell due during them goes out that week. Before #1230 a notice set `nd_crisis_talks = 1` and nothing cleared it: pressure stopped for the rest of the crisis, and so did every proposal.

**Transit and the notice (owner rulings 2026-10-06).** The opening threat reaches the target 14, 17 or 21 days after it is made (`nd_crisis_send_event_in_transit`, a literal delay per `random_list` branch: `trigger_event` takes one integer). For `nd_crisis_transit_weeks_value` (3) weekly ticks the clock waits: `nd_crisis_weeks` and `nd_crisis_pressure_weeks` don't advance, so the deadline, the pressure cadence and the year's expiry all start from the delivery. Revalidation, the figures and the acute check still run. Why: an AI target answered `nuclear_crisis.1` the moment it arrived, so in the 2026-10-06 observer run 23 of 31 yields came the same day, too fast for guarantors, the UN or a player to react. At the opening, every other armed country gets a notice (`nd_crisis_notify_nuclear_powers`): `nd_crisis_ultimatum_issued` for a public ultimatum, `nd_crisis_warning_reported` (an intelligence report) for a private warning. The notice names what a third party can do in the transit weeks: a Nuclear Guarantee for the target from an armed country lowers its yield pressure (`nd_yp_protector_value`, recomputed weekly). It can't open a crisis of its own against the issuer, which is already in one.

**The taboo in coercion and execution (owner rulings 2026-10-06).** Both opening actions' `evaluation_chance` is multiplied by `nd_taboo_ai_use_factor` (×2 at 0, ×1 at 35, ×0.3 at 100), as the strike actions' is; a dispute in defence of a guaranteed country, our survival or our core is exempt, as retaliation is from the strike actions' factor. `nuclear_crisis.4.g` (carry out the threat) applies the same factor in literal rungs, adds +6 more under Warfighting below a taboo of 25 (the owner: a power that had just built the bomb used it at once), and is ×0.2 against a revolutionary or secessionist target (the run's one deliberate use was Germany's on Revolutionary Senegal, 1986, taboo 22). `nd_log_strike_eligibility` records, once per enemy per war, the first week the AI's wartime strategic strike is open to an armed country: the run had no deliberate wartime first strike in 45 years, so the next run should show whether that path ever opens.

**The AI's threats that aren't in defence (owner, 2026-12-31).** Asked whether a claim on a nuclear power's land should be enough to open a crisis, after Russia's AI threatened Japan over Sakhalin in a 2026 test game, the owner kept it open to the player and ruled that the AI should do it "extremely rarely and only if everything else about the situation favors them/makes it likely to work". `nd_ai_would_warn` keeps its licences and then asks one of two things. `nd_ai_threat_is_defensive`: a guaranteed country, a peacetime strike, our existence (in a play or a war) or our core, which go out as before. Otherwise `nd_ai_coercion_favored`, for every other dispute, a play the target merely started included:
- the taboo, at our price, below `nd_taboo_ai_loosen_line` (30), or, for a threat over a program and nothing weightier (`nd_ai_threat_is_over_program`), the world's taboo at `nd_taboo_ai_nonproliferation_line` (50) or more. The owner the same day: "why not tie it to nuclear taboo? i.e. only make the threat at high taboo?" A freeze lasts ten years, so a threat in a new nuclear age decided who ever got the bomb. The AI's treaty and war-goal demands to end a program wait for the same 50;
- the target not believed armed, and with no armed friend (`nd_has_armed_friend_against`: the crisis's own protectors, or an armed ally, defensive-pact or bloc partner, subject, or country on friendly relations);
- the target's rank no higher than ours, our infamy below Infamous, no restraint government, no war with anyone else;
- the threat backed (`nd_threat_backed`; outside a war that takes Compellence or Warfighting), and the pressure on the target at `nd_ai_coercion_pressure_line` (55) or more before the crisis opens, about 65 once the backed threat's +10 counts;
- `nd_ai_coercion_window` set: a 180-day variable the monthly update rolls at `nd_ai_coercion_window_percent` (5%) after each half-yearly posture review. It is a variable, not a factor in `evaluation_chance`, because nothing shows that block can see `scope:target_country` (vanilla never reads it there).

The two events that let an AI open a crisis by choice, `nuclear_weapon_events.18` (a rival's bomb) and `nuclear_incident.50` (the monopoly window), read the same gate through `nd_ai_would_issue_ultimatum`. In the first it is in the option's trigger, since a weight of 0 didn't hold: in a 1946 test game the Soviet AI opened a crisis over Britain's program at a taboo of 22, its other answers weighing 0 or less too. That event's denunciation (`opt_a_sabre`) also waits for a taboo of 50 with the AI. The answer to a recalled launch (`nuclear_incident.5`), a guarantor's ultimatum after a strike and backing another country's demand don't.

Every decision event is keyed to the crisis it was sent for. The sender writes `nd_crisis_event_token = nd_crisis_id` on the recipient, the event's `trigger` requires the token to still match, and every option re-checks it (`nd_crisis_event_valid`), because a popup that has already fired is never re-triggered. The crisis buttons in the panel and the event options call the same effects, `nd_crisis_act_*`.

`nd_crisis_close = { OUTCOME = N }` records an outcome once, for each side's outcome notice to apply, and cleans up both sides. The outcomes are:

| Code | Outcome |
|---|---|
| 1 | The target yielded |
| 2 | The issuer backed down |
| 3 | Reciprocal stand-down |
| 4 | The target backed down natively: a play back-down, a programme stopped for good (`nuclear_program_has_stopped`), an alert target disarmed |
| 5 | The issuer's side backed down natively |
| 6 | The war ended |
| 7 | Nuclear use |
| 8 | Expired |
| 9 | Invalid: a party vanished. The record is dropped without consequences |
| 10 | The dispute ended with no clear winner |
| 11 | Since 4c: a trade, each side gave the concession the other demanded of the same kind (§0.17) |

Native outcomes come from `on_diplo_play_back_down` (`nd_crisis_on_back_down`), which reports who backed down. The weekly revalidation catches everything else, including a play that ended without the hook firing, a war ending, and a disarmed issuer. A native close must observe a state the observed side can't undo at will and at no cost, or the concession it stands for is free: a proliferation dispute ends as outcome 4 on a freeze or disarmament treaty, a dismantling, a treaty's or the UN ban's ceiling, or the loss of the standing to run a programme, but not on funding stepped to 0 or a ceiling the target set itself; an alert dispute ends as outcome 4 only when the target no longer holds warheads, not when it stands down to Routine on its own. Short of that the crisis runs on, and the target concedes (the freeze, or the 24-month lock), refuses, talks, or lets the year run out (2026-10-05: an AI that stepped its funding to 0 had ended a proliferation crisis as the issuer's win with no freeze, and could fund the programme again at once).

Credibility and audience costs:
- The issuer achieves its objective (1 or 4): +10, plus 5 more if the crisis was public; the target loses 5.
- The issuer backs down (2 or 5): −15 if public, −5 if private; the target gains 10 for facing it down.
- Reciprocal stand-down: +5 for both sides. Exception: an issuer that made a public, non-defensive demand loses 5 instead.
- A trade (11): +5 for both sides, with no climb-down, public or not.
- A public ultimatum left to expire: −10.
- Extending a deadline: −3. Declining to honour a guarantee: −15.

Domestic rewards are one-off decaying IG modifiers plus native lobby appeasement. The appeasement goes through `every_political_lobby` of type `lobby_anti_country` or `lobby_pro_country` whose `target` is the opponent, with factor `appeasement_special_events_*`. An IG in an anti-opponent lobby is paid through the lobby only. Opening a crisis earns nothing by itself.

**Follow-through (2026-09-25).** Whether the threatening side could carry its threat out is public, because doctrine is. `nd_crisis_classify_follow_through` records it on both parties as `nd_ft_reason`:

| `nd_ft_reason` | Meaning | Pressure on the target |
|---|---|---|
| 1 | at war, and the doctrine permits a strike now | +10 (backed) |
| 2 | Compellence or higher: a defied threat licenses a strike | +10 (backed) |
| 3 | not at war, Flexible first use | 0 (uncertain) |
| 4 | not at war, Existential deterrence with something at stake (a guaranteed country, our core, our existence) | 0 (uncertain) |
| 5 | the doctrine does not allow it | −25 (a bluff) |
| 6 | the Rules of War law forbids it (`nd_war_law_permits_strategic_strike`) | −25 (a bluff) |
| 7 | No First Use | −35 (a bluff) |

A public bluff that ends in a climb-down or lapses costs the issuer 5 credibility more. The AI never makes a public bluff (`nd_ai_would_issue_ultimatum`). Of its private warnings, only the coercive kind — a hawkish doctrine or regime against a target that cannot answer — needs a backed threat or an aggressive ruler (`nd_ai_would_warn`); a warning in defence of a guaranteed country, of its survival or core, or against a rival's bomb can still be a bluff.

**Figures.** `nd_crisis_refresh_figures` is the one writer of `nd_crisis_danger`, `nd_yield_pressure` and `nd_ft_reason`. Both totals are sums of named parts (`nd_cd_*`, `nd_yp_*` in `nuclear_deterrence_values.txt`), and every part is stored on both parties, so the panel's breakdowns print stored numbers that add up to the stored totals. The losing-war part reads the target through `nd_is_losing_war_to`: `is_losing_war_against` reads ROOT, and the old formula ran it in the target's scope with the issuer as ROOT. Rework phase 1 added `nd_yp_issuer_exposure` and `nd_yp_stakes` to the pressure and `nd_cd_vulnerability` to the danger, and rewrote `nd_yp_answer` (§0.12). Since 2026-09-25 the pressure has had an eleventh part, `nd_yp_recessed` (−10 while the issuer is Recessed); "can they answer in kind" (`nd_yp_answer`) scored a target under Automatic Retaliation as survivable until rework phase 1, which reads survivors instead (§0.12); and the protector part (`nd_yp_protector`) counts a protector whose warheads are all in storage at half, −10 instead of −20 (`nd_has_ready_guarantor_against`). Since 2026-11-18 (#1893) a fifteenth part, `nd_yp_forfeit`, weighs what the war concession would take from the target itself: its own goals against `scope:nd_forfeit_to` (the country the yield names: the protégé while `nd_crisis_beneficiary` is set, else the issuer) and those to free or take one of that country's direct subjects, the set `nd_holds_any_goal_against` reads. Weighed by type at half the stakes' scale (annexation −15 and nothing else counted, subjugation or regime change −10, −5 per state- or subject-taking type, −2 per lesser type), at most −20, then halved while the target is losing the war to that country. Only for disputes 2 and 3, or with no dispute stored (the AI's stake gate, where a war between the two is dispute 2). It sits in both the full and the unstaked total, so the stake gate still asks only about the issuer's demands: counting the target's goals there would stop a country threatening an aggressor whose goals put its survival at stake. The opening preview names it (`nd_tt_open_f_forfeit`, up to −20) when the target is at war with us and holds a goal against us.

**The outcome notice applies the consequences.** `nd_crisis_close` writes a pending record on each party (`nd_crisis_pending_*`) and fires `nuclear_crisis.6`, whose option runs `nd_crisis_apply_outcome_side`: credibility, the decaying modifier, the interest-group and lobby reactions. So the option's tooltip shows them. The concession itself (war support, the play, the freeze, the stand-down) still happens at the moment of yielding. If another crisis closes before a notice is answered, `nd_crisis_flush_pending` applies the older record first, and the stale notice's option does nothing — unless the second crisis was with the same country, in which case the stale notice applies that newer record under its own text and the newer notice says it was already settled. Nothing is lost or applied twice either way. If the other party no longer exists when the notice is answered (annexed after conceding a war), the notice still applies its record; the lines about the other party (lobbies, interest-group reactions) are skipped.

### 0.4 Incidents and peacetime exchanges (rebalanced 2026-10-05, review fixes 2026-10-06)

The weekly country update now performs one **meaningful** incident roll per
armed country, after the owner's crisis refresh. The monthly update never
rolls it. Routine mishaps are an independent monthly roll and are absent from
the meaningful family draw.

`nd_incident_weekly_permille` has two parts. The base part is the old monthly
readiness base (0.5, 1, 4, 10 per mille) divided by 52/12. The crisis part
(`nd_incident_crisis_weekly_permille`) is:

| Danger | High-alert weekly addition | Heightened | Routine |
|---|---|---|---|
| 0–24 | 0 | 0 | 0 |
| 25–49 | 5 per mille | ×0.6 | ×0.25 |
| 50–74 | 35 per mille (50 until rework phase 1) | ×0.6 | ×0.25 |
| 75–100 | 85 per mille (175 until rework phase 1) | ×0.6 | ×0.25 |

Since rework phase 1 the band is `nd_incident_band`, the higher of the crisis's
and the war's (`nd_war_danger_band`: 2 at war with an enemy believed armed, 3
when either side holds goals on the other's incorporated states, is losing, or
has been struck).

The crisis part is zero unless a misreading family (warning, exercise,
isolated commander) is eligible (`nd_incident_misreading_eligible`): crisis
danger drives misreadings, not handling accidents in a depot. Recessed is
never eligible, and Routine only through an isolated commander (delegated or
launch-on-warning authority). Both parts are multiplied by
`nd_incident_rate_multiplier`: `(1 + strain/100) × (1.5 − reliability/100)` and
the doctrine multiplier (1 for NFU/Existential, 1.15 Flexible, 1.35
Compellence, 1.6 Warfighting). The sum is capped at 350 per mille per week and
rolled once. `nd_fire_incident` then picks the part the incident came from in
proportion (`nd_incident_base_share`, `nd_incident_crisis_share`): the base
part draws from every eligible family, the crisis part only from the
misreadings (`nd_fire_incident_family = { CRISIS = yes }` zeroes the weapons
accident).

**Quiet weeks in a war (#1904).** Under an authority that leaves the decision to
the government, the surcharge of a war outside a crisis can draw only the false
warning, which came up to nine times a year. A warning that reaches the
government in such a war now sets `nd_warning_quiet` for 70 days, during which
the warning is not eligible, and the surcharge is zero if nothing else is. The
AI's launch order weighs 3 more there, so the war-year risk holds: 10.8% in band 2
and 19.1% in band 3 (8.7% and 19.3% before). Crises, and warnings the launch crews
execute, are unchanged.

Integer two-stage rolls retain small peacetime
chances; above 100 per mille the roll uses a rounded whole percent.
`nd_incident_permille` remains a monthly exposure equivalent for the UI
bands, not another probability roll. `nd_refresh_risk_band` projects it weekly
(before the roll) and on posture changes: under 2 per mille very low, under 5
low, under 12 elevated, under 100 high, 100 or more extreme (band 4, added
2026-10-06 so a dangerous crisis does not read like a strained peacetime High
Alert). Routine mishaps independently occur
with monthly chances 0.2%, 0.5%, 1%, 2% by readiness (halved 2026-10-16), and
none for 60 months after one (`nd_mishap_cooldown_months`, set in `.40`'s
`immediate`; the monthly roll and the warning fallback both skip `.40` while
it runs).

**Balance target (rework phase 1, §0.12):** the surcharge, the halt chance's
floor and the family weights are now set so the rework spec's §2.3 launch bands
hold (`test_nuclear_incident_risk.TestSpecBands`). Two countries at High Alert,
danger ≥75, no strain, reliability 60, Existential doctrine, two weekly checks
each: about 7.9% per country per week, 28% for any meaningful incident (50.2%
before). The weekly cap is 35%.
The [National Archives account of the Cuban crisis](https://www.archives.gov/publications/prologue/2012/fall/cuban-missiles.html)
describes multiple dangerous events and the role of independent choices; one
observed crisis cannot identify an exact accident probability.

| Meaningful family | Relative weight | Eligibility |
|---|---|---|
| Weapons accident (`.30`) | 5; 35 after prolonged alert/high strain | Any armed country |
| Unconfirmed warning (`.1`–`.5`) | 40; 60 at crisis stage ≥2 | Radar, readiness ≥2, plausible armed attacker |
| Exercise misread (`.10`) | 25 | Crisis stage ≥2, readiness ≥2 |
| Isolated commander (`.20`) | 25; 30 during war/acute crisis (5 and 30 until rework phase 1) | Authority 2/3, assembled weapons, and war, acute crisis or heightened readiness facing a plausible attacker |

The weapons accident is drawn only from the base part.

Central, Delegation and Automatic Retaliation send early warnings to the
government; Launch on Warning executes standing orders, and Delegation does
so only in a war with the suspect. Delegation means a commander who loses
contact may fire (`.20`), not that the warning decides; the PR that
introduced this section had extended it to acute crises and the 2026-10-06
review reverted that. Isolated commanders have residual peacetime exposure.
Automatic Retaliation can misread a bomber/silo accident during war, acute
crisis or High Alert against a plausible attacker. Containment remains
`nd_hold_chance`: 53 plus half the reliability (the reliability itself until
rework phase 1), +5 per safeguard −15 for punished skepticism −10 under Launch
on Warning, then a context term (the Petrov judgement: a warning weighed
against the moment): +25 at peace with no crisis, +10 at peace in a Warning or
Confrontation, nothing in an Acute crisis or a war. Since rework phase 1 the
suspect's posture (+20 Recessed, −5 High Alert, saved by each roll's caller as
`scope:nd_hold_suspect`), open talks (+10) and our own vulnerability (up to −10)
count too, and the ceiling depends on the moment: 97 at peace with no crisis, 92
in a Warning or Confrontation, 85 in an Acute crisis or a war (floor 20). `nd_roll_launch_hold` feeds the warning chain, Silence from the
Capital and `nd_system_reads_attack`, so the term covers all three. Government orders retain all ordinary
deliberate-use gates, except that since rework phase 1 the launch under attack passes the doctrine in a war or an Acute crisis with the suspect under every doctrine but No First Use. Permission for accidental use is not a doctrine exemption
for ordinary strike actions.

**Peacetime exchange:** `nd_launch_or_intercept` opens reciprocal country records
before dispatching a peacetime incident strike. The dispatch exception requires
that exact exchange and an incident launch scope or actual retaliation. Damage,
stockpile use, defenses, taboo/UN consequences and strike-response events reuse
the existing paths. `nd_was_struck_by` recognizes the actual striker within
this pair until settlement. Strategic response effects now identify their real
launcher when recording `nuked_by_country`; the first striker's saved scope
cannot substitute for the retaliator. Monthly cleanup preserves a live
exchange's response permission, and deferred assembly can answer during it.

Every salvo resets both countries' seven-day quiet clocks, clears their votes
and increments a mirrored revision; it also counts the launching side's
salvos (`nd_exchange_salvos`). After seven quiet days the initial launcher's
weekly update opens a two-step vote (#761), whether or not either side has a
warhead left. The launcher proposes in `.71`: full terms, a plain stand-down, or
war. The victim then answers in `.70`, which names what was offered. Each event
carries a saved numerical exchange ID and revision; every decision revalidates
both and the quiet clock, so a salvo during either step voids it and clears the
terms. A refusal at either step asks for war at once with the refusing country
as initiator (`nd_exchange_request_war`). Two acceptances close without
conventional war under a 60-month bidirectional truce. A proposal nobody answers
within its month goes out as a plain stand-down.

**Full terms** (`nd_exchange_terms` = 1 on the launcher) are carried out only when
the victim accepts (`nd_exchange_honor_terms`): reparations through
`te_pay_reparations_by_treaty`, launch authority back to Central Authorization
whatever its tenure, and −10% prestige fading over five years
(`nd_exchange_terms_accepted`). The sum is fixed when `.71` opens
(`nd_exchange_reparations_value`): a tenth of the launcher's yearly income, half
as much again for each struck state after the first (five at most), capped at a
tenth of the victim's GDP, and zero if reparations already settled the strike.
There is no counter-demand from the victim: it would be a third step.

Rule-off/orphan cleanup
removes the record. Peaceful settlement clears the temporary response licence;
existing wars keep their ordinary wartime licence.

**A war that has not begun keeps the exchange open.** If the war is not under
way when the refusal resolves, both sides get `nd_exchange_war_pending` (1 the
refuser, 2 the other) and `nd_exchange_war_requested_on`, and the record, with
the right to answer the strike, stays. The refuser's weekly update asks again
(`set_war` on the bilateral play if one exists, else a new play) and closes the
exchange as `exchange_end_war_started` once `has_war_with` holds; either side's
update closes it as `exchange_end_existing_war` if the war began elsewhere. After
14 days without a war it closes as `exchange_end_war_failed` and posts
`nd_exchange_war_failed` to both. A pending war blocks further offers, and a
salvo during it does not reopen the vote.

**The AI's stand-down.** The victim's accept: base 8, cautious +8, No First Use
+4, full terms +10, an enemy army half again ours +4. Its refuse: base 1,
aggressive +2, Warfighting +2, the victim +1, no salvo of its own +2 more, +1 per
own state struck (`nd_exchange_states_struck`, up to 5), an army half again the
launcher's +2. A neutral victim that absorbed three struck states without
answering accepts a plain stand-down about 53% of the time and full terms about
72%. The launcher offers full terms at base 4 (cautious +4, No First Use +2, three
or more states struck +4, an enemy army half again ours +4, aggressive halves it,
none in default), a plain stand-down at 8 (cautious +2) and war at 1 (aggressive
+2, Warfighting +2, +1 per own state struck).

**The AI's readiness in an acute crisis** (`nd_ai_review_posture`) is High Alert
only when its crisis opponent is at Heightened or higher, or its own forces
are vulnerable short of High Alert (since rework phase 1: fewer than three
survivors against an armed crisis opponent at Heightened,
`nd_survivors_main_r2`, without Automatic Retaliation;
read at Heightened rather than the current level so reaching High Alert does not undo the reason for it);
otherwise Heightened. A war with an armed enemy still means High Alert. A
player who stays at Routine is not met with High Alert at the AI's next review.

War creation uses the native, documented `create_diplomatic_play` with `war=yes`
and `initiator`, or `set_war=yes` on an existing bilateral play. The script-only
`dp_nuclear_exchange` has the non-territorial Humiliation goal. **This native war
transition needs in-game verification**, including same-effect timing and
subject/overlord cases. Debug records distinguish `exchange_war_started` from
`exchange_war_unconfirmed` (one per attempt) and `exchange_war_pending`; an
unconfirmed start keeps the exchange open as above rather than leaving the
strike unanswered. Peacetime damage is independent of this engine transition.

`nuclear_incident.50` remains a separate monthly 8% Monopoly Window check with
its 12-month cooldown. Its AI strike (`.50.c`) passes `nd_ai_nuclear_use_justified`
and the taboo's rungs like every other since 2026-12-25; the taboo had missed it.
The AI's ultimatum there (`.50.b`) passes `nd_ai_would_issue_ultimatum`, as `nuclear_weapon_events.18` does; a use
sets the AI's six-month pause (`nd_first_use_cooldown`) without shortening a longer one. Concealment exposure remains 3% monthly (`.60`).

**Offline balance:** run `python3 scripts/analysis/nuclear_incident_rates.py`.
It evaluates the actual script-value arithmetic and incident-family weights,
including integer rounding; tuning is not copied into the model. It reports
crisis benchmarks, fixed-posture peace decades (including unheld launch orders)
and worlds with 1, 2, 8 and 20 routine nuclear powers. Since rework phase 1 it also models the AI government's launch order on a
warning, an eight-week Acute crisis, a war-year and a peacetime pair-year
(§0.12); it excludes other incident choices and diplomatic feedback. High Alert held permanently remains dangerous:
with safeguards 3 and Launch on Warning, about 0.04 unheld orders over a decade;
with safeguards 0, about 0.49 (0.15 and 1.03 before rework phase 1's calibration;
0.44 and 1.31 before the peacetime hold-chance term). These are dispatched orders, not guaranteed hits
or conventional wars. Routine/central/safeguards 3 yields about 0.05 meaningful
incidents per country per decade, or 1.07 across twenty such countries.

**Observer balance:** `TE_NUCLEAR:` debug records include date, country, crisis
ID, exchange ID, openings, weekly crisis danger/pressure, all crisis actions and
event choices, weekly posture/risk samples, incident family, containment,
launch/strike results, crisis outcomes and exchange settlement. Every record is
a literal line at its call site (`nd_log_context = yes`, then `debug_log`): a
`$PARAM$` inside a `debug_log` string logs garbled, so names that depend on a
parameter are chosen by branching on the variable just set (`nd_log_doctrine_set`,
`nd_log_crisis_end`, …) or by dispatch (`nd_log_incident_launch_$KIND$`).
`test_nuclear_incident_risk.TestObserverRecords` fails on a `$` inside a record.
`nd_log_context` copies the record's crisis and exchange IDs, and the issuer's
stage, weeks and dispute, into global variables, and the wrappers read those.
Until 2026-10-08 the wrappers entered a saved scope instead, and a ScriptValue
read inside `debug_log` can't see a saved scope (`TE_PROBE_LOC 11` printed the
fallback), so every `crisis=` and `exchange=` printed 0. A global reads the same
under any ROOT, including a Diplomatic Play's. The issuer, target, opponent and
enemy names still print through `SCOPE.sCountry(<saved scope>)`, which printed
blank in that day's demographics probe; unconfirmed for these records.

The weekly `type=risk` and `type=crisis_tick` samples write only while the
global `nd_observer_logging` is set: `te_debug_deterrence.2`'s last option
toggles it. One line per armed country per week, always on, would cost about
200 KB of `debug.log` a year and push engine errors out of the files log triage
reads. Event-driven records stay on.

Run `python3 scripts/analysis/nuclear_observer_report.py /path/to/debug.log`
(or `--json`). The report separates meaningful incidents from routine mishaps,
counts containment/use/settlement actions, and sums expected incidents across
observed country-weeks by danger band. A partial log gives partial observation;
malformed or unresolved numeric templates are counted and excluded, not read
as zero. Outcome codes remain those in §0.3. Inspect `choice_*` for actual AI
choices and `exchange_answer_1`/`_2` for accepted/refused stand-downs.

**Console probes:** `event te_debug_deterrence.2` now offers an unheld peacetime launch against a randomly selected other armed country, a second choice to age a live exchange seven days and open both stand-down offers, and a third that toggles observer sampling. These choices are console-only and the first two can damage the test save.

**In-game checks still required:** read one `TE_NUCLEAR: type=action` line
during a crisis (a non-zero `crisis=`, and whether the issuer and target names
print); force an unheld peace warning, verify damage
and an available NFU response; repeat with Automatic Retaliation; accept both
stand-downs and confirm no war and the truce; refuse on either side and confirm a
native war (or, if it does not start, the `exchange_war_pending` record, the
weekly retry and the 14-day notice);
launch during an open offer and verify neither old vote settles the new revision;
spend the last warhead and confirm both offers still arrive; test a recessed
victim's deferred answer; inspect readable log IDs from a play back-down.

### 0.5 Guarantees (phase 4, partial)

`nuclear_guarantee` is a directed treaty article. The source is the guarantor, who must be armed and pays the maintenance, and the target is the beneficiary. It is modelled on vanilla `guarantee_independence`: `country_treaty_leverage_generation_add` sits on the beneficiary's `target_modifier`. Since 2026-10-05 a new guarantee also needs, in `can_ratify`, (a) the guarantor to hold more warheads than the world believes the beneficiary has (`nd_believed_stockpile`: the public estimate once it has tested, 0 before, so a refused article never reveals a secret arsenal) and (b) military ties: an alliance or defensive pact in force or in the same draft (`te_treaty_parties_have_military_ties`), or any shared power bloc. A Guarantee Independence from the guarantor to the beneficiary (vanilla's source is the guarantor too), in force or in the draft, also counts as a tie. Neither gate is in `requirement_to_maintain`, so guarantees already in force stay; a renegotiated treaty must pass them (owner ruling). The Budapest offer's guarantees skip both (a guarantor on the new state's `nd_bp_guarantors` list, through a `trigger_if` so the lines are left out rather than shown as met), since whether `create_treaty` runs `can_ratify` is untested. While it is in force:
- the beneficiary is spared the nuclear-shadow war-support drain (`zz_te_war_support_injections.txt`);
- AI strike decisions treat the beneficiary as covered by the guarantor's arsenal;
- the guarantor may open a dispute-3 crisis against the beneficiary's attacker;
- when the beneficiary is put under a nuclear warning or struck, the guarantor gets `nuclear_crisis.20`.

That event has three options:
- **Honour**: credibility +5; the target is backed. After a strike, a guarantor not yet in the beneficiary's war with the attacker **joins it on the beneficiary's side** (`nd_guarantor_join_war`, `join_war`; since 2026-09-25); with no war to join, a public crisis opens against the attacker.
- **Retaliate**: credibility +10; joins the war as Honour does, then strikes back a day later from the hidden `.22` — only if it is then at war with the attacker, as retaliation (`nuclear_response_strike`), not a first strike. Since 2026-09-25 it needs neither the guarantor's own doctrine's permission nor a war beforehand: a strike on a country we cover licenses the answer under every doctrine (`nd_was_struck_by` reads `nd_covered_country_struck_by`; the Rules of War law yields to it through `nd_war_law_exception`). Pledges still bind, and the forces must be assembled. A guarantor already fighting beside the beneficiary gets, from Honour, the public ultimatum it always did. The licence lasts as long as the war with the striker: `nd_country_monthly_cleanup` forgets `nuked_by_country` once that war is over, for every country (it was never cleared before, so a strike licensed retaliation in any later war with the same country). It forgets each struck state's `nd_struck_by` the same way (#526).
- **Abandon**: credibility −15, a 5-year `nd_guarantee_abandoned`, beneficiary relations −30 and every other beneficiary −10.

The beneficiary hears the answer through `.21`. Programme freezes and disarmament stay in the existing articles, and they can sit in the same treaty. Inspections and a breach lifecycle beyond the article's own are not built.

**A protégé that struck first (since 2026-09-25).** When the country a guarantor covers used nuclear weapons first and its victim answers — the answering country was itself licensed (`nd_was_struck_by` the protégé) — the guarantor gets `nuclear_crisis.24` "Our Protégé Struck First" instead of `.20` (`nd_guarantor_hears_of_strike`). It may still cover the protégé: stand by them (as Honour) or answer in kind (as Retaliate), each for +5 infamy. Or it may decline (`nd_guarantee_act_decline`, the default): no credibility lost, no `nd_guarantee_abandoned`, no word to its other protectees; the protégé takes −10 relations (a subject under its umbrella also +5 liberty desire) and hears it through `.21` ("Not Their War to Answer"). The guarantee stands. The AI usually declines, unless it is hostile to the answering country or close to the protégé.

**A quarrel the protégé chose (owner, 2027-01-02).** In a 2026 test game Turkey joined a war against Kordofan, and Britain, which guaranteed Turkey, opened a nuclear crisis over it. A treaty guarantee and the umbrella no longer cover a war or play the protected country began or joined by choice (`nd_chose_quarrel_with`). One is covered if the country, or a direct subject of it, is the play's target, or if it is a subject fighting beside its overlord, which decides for it. Coming to an attacked ally's aid is a choice, since the game asks. One covered war with an enemy is enough, whatever else the two are fighting over. In a chosen quarrel there is no dispute 3 (an open one lapses, outcome 10), no protector term or shelter from AI strikes, no `.20` or `.24`, no retaliation licence or Rules of War exception, and the nuclear shadow weighs on the country's war support. Two kinds of cover rest on no promise and stay: weapons based with the country (Nuclear Basing) and an armed co-belligerent, so a guarantor that fights beside an unarmed protégé in such a war is asked as a co-belligerent. Vanilla's Guarantee Independence already answers only for a country under attack.

**Co-belligerent cover (rework phase 1, 2026-10-28; owner call 11).** An unarmed country fighting a war beside a country believed armed is covered by it against their common enemy, for that war only (`nd_cobelligerent_cover_against`, `nd_cobelligerent_of`): the protector term, `.20` once (a treaty or umbrella that reaches the same protector goes first; each loop sets `nd_guarantee_basis` 1 treaty, 2 umbrella, 3 co-belligerent), the retaliation licence (`nd_covered_country_struck_by`), the Rules of War exception (`nd_covered_country_struck`) and no nuclear shadow on its war support. Walking away costs −5 credibility and nothing else; `.21` tells the ally (answers 3 and 4). A co-belligerent opens no dispute-3 crisis: at war with the attacker, its crisis classifies as dispute 2 first. Plays don't count.

**The nuclear umbrella (since 2026-09-25).** A **direct subject** of an overlord believed armed is covered as if that overlord had signed it a `nuclear_guarantee`, with no treaty (`nd_under_an_umbrella`) — except while the two are at war or on opposite sides of a play, as a treaty guarantee lapses in a war between its parties. Everything above applies: `nd_has_armed_guarantor_against`, `nd_is_guaranteed` and `nd_is_guaranteed_by` see it, and the three loops over guarantee articles (a crisis on the target, a strike on the victim, the abandonment ripple) have an umbrella branch beside the treaty one that skips an overlord a treaty already reaches, so `.20` fires once. The article itself refuses a guarantor's own subject. Abandoning a subject in `.20` also gives it +10 liberty desire; the umbrella stays. The overlord can withdraw the umbrella with **Withdraw Nuclear Umbrella** (`nd_withdraw_umbrella_action`, `common/diplomatic_actions/nuclear_umbrella_actions.txt`): +10 liberty desire and −20 relations at once, then a pact that grows the subject's liberty desire 0.1 a week while it stands (vanilla Raise Subject Payments' rate). **Restore Nuclear Umbrella** breaks it for free; only the overlord can (`target_can_break = no`, `is_two_sided_pact = no`), and the action is drawn only for an overlord believed armed or one with a withdrawal standing. The AI never withdraws. The posture panel shows "Nuclear umbrella: N subjects" while anyone is covered. Subjects of subjects are covered by their own direct overlord only; power-bloc members get nothing without a treaty.

### 0.6 Intelligence (phase 5, partial)

`nd_public_estimate` is re-observed every year for every armed country. The value is the true stockpile times a random factor of 0.6, 0.8, 1, 1.25 or 1.5. It snaps to the true count after a test or a strike, and is never rerolled on load or when a panel opens. The nuclear-powers leaderboard ranks and shows these estimates, marked "(estimated)", for every country including the viewer's own. The rival comparisons in the programme (`extra_script_values.txt`, `nuclear_program_buttons.txt`, `nuclear_weapon_events.txt`) read the estimate rather than the true stockpile. The posture panel shows the true count for our own arsenal. Espionage that reveals a rival's true count, exercise misreads beyond `.10`, and deeper covert integration are not built.

### 0.7 Deviations from §1–§14

- There is one crisis per country, stored in country variables rather than script containers (§11). Different pairs run concurrently, but a guarantor with two threatened clients can defend only one at a time.
- Crisis offers are fixed menus in events and panel buttons, not a free-form offer builder.
- Plays are settled with `resolve_play_for = <side>`. The engine documents it, but no vanilla script uses it (**verify in game**). Wars end natively after a war-support shock; there is no forced white peace.
- Since 2026-10-05, an unheld incident order can cause a peacetime strike and bilateral retaliation (§0.4), followed by a stand-down vote. This supersedes §8.3's original wartime-only boundary.
- The Unconfirmed Warning is always a false alarm; the genuine-warning variant is not built. Nothing in its text says "false alarm" before the inquiry.
- Exercises exist as an incident (`.10`) and as a crisis act, not as a standing action.
- Posture and crises share the programme's journal entry (§2 and §10 kept them apart). The separations those sections care about are kept without a second entry: arsenal ownership is still separate from programme eligibility — the entry's `possible` admits anyone armed, while the programme half of its weekly pulse runs only under `nuclear_program_has_programme`, so a demoted power keeps its posture, upkeep and accidents and stops building — and production still does not share a bar with the crisis: the native bar is warhead progress, and the crisis has its own panel.
- A strike through a crisis option (`.4.g`, `.7.a`, `.20.b`) now needs the Rules of War gate as well (`nd_war_law_permits_strategic_strike`). It used to check doctrine and pledges only, so a country under Limited War could strike through a crisis. The Monopoly Window's first use (`nuclear_incident.50.c`) had the same hole until 2026-09-26 and has the same gate; its ultimatum (`.50.b`) stays open under the law, as a crisis threat does. The government's order on an unconfirmed warning (`nuclear_incident.1.c`, "Give the launch order") passes the same gates as every deliberate launch since 2026-09-26 (owner ruling): doctrine, non-use pledge, Rules of War and assembled forces, shown greyed with the failing line when forbidden. The doctrine needed a war with the suspect, so outside a war that order could not be given. Since rework phase 1 (owner, 2026-10-28) the launch under attack needs a war with the suspect or an Acute crisis against it, and passes the doctrine under every doctrine but No First Use (`nd_launch_under_attack_context`, `nd_launch_under_attack_doctrine`); pledges, the Rules of War and assembled forces still apply. Only launches nobody in government ordered (launch on warning, delegation, the cut-off commander) skip the gates, as §8.1 and §8.3 intend.
- The AI's first use in `nuke.txt` used to test `scope:country` (the actor) and so probably never passed. It now tests `scope:target_country` and goes through `nd_ai_nuclear_use_justified`, so an AI warfighting monopolist **can** use weapons in an ordinary war, as §9 requires. Expect more AI nuclear use than before.
- Civil war, secession and annexation were not handled explicitly until 2026-09-26; §0.10 says what is built. What the engine did on its own, read from saves of a revolution the rebels won (2026-09-25): the winner received the loser's arsenal and posture through the variable merge, but not `nuclear_power` or the entry (`scripting_best_practices.md` § "What a Civil War's Winner Inherits"). An arsenal annexed any other way vanished with its owner.

### 0.8 Tuning constants

The tenures, deadlines, cooldowns and locks sit in the top block of `common/script_values/nuclear_deterrence_values.txt`. The costs, capability rates, incident odds, danger and pressure formulas follow in that file, each commented with the rule it implements.

### 0.9 In-game checklist

1. On a **new game**, "Nuclear Weapons" activates for a great power with the `nuclear_weapons` tech; the posture panel and the upkeep event appear the week its first warhead exists. A demoted power holding warheads keeps the entry and its upkeep, but its programme panel disappears and its funding (and the funding modifier) drops to zero. A non-nuclear crisis target gets the entry for the crisis and loses it when the crisis ends. The entry goes away on disarmament unless the country is in a crisis. In a save that had the old `je_nuclear_deterrence` entry, the posture modifiers (and upkeep) are back on the merged entry within a week (`nd_rebuild_posture_modifiers`), and in a save older than that, an armed country with the programme entry is put under a posture for the first time. The container-4 sections draw in the order `nuclear_layout_widget.gui` sets (crisis first while there is one, then posture, forces, at home, reputation, the taboo, delivery and defence, the nuclear powers; How Nuclear Weapons Work is the Help page, behind the "?").
2. The posture panel's buttons work, grey out with the right reason, and show the upkeep a change would cost.
3. The weekly figure on `nd_upkeep_cost`, plus the goods the Seat of Government buys for the deterrent, matches `nd_upkeep_weekly_cached` and follows a readiness change within the same month.
4. AI nuclear powers settle on varied postures, not all warfighting and not all routine.
5. A private warning over a diplomatic play reaches the target, and "yield" ends the play in our favour through `resolve_play_for`. **This is the one engine hook here with no vanilla precedent.**
6. `on_diplo_play_back_down` closes a play crisis with the right winner, and a play that turns into a war asks the issuer to honour a public ultimatum (`.7`).
7. A reciprocal stand-down locks both sides' readiness and records the pledge. A strike on a pledge partner is greyed out until the pledge is repudiated.
8. Doctrine gates: an existential-deterrence country cannot strike in an ordinary war, but a warfighting monopolist can, human or AI.
9. With the forced odds from `te_debug_deterrence.2`, a meaningful incident fires every week. Without them, acute high-alert crises have much higher weekly risk than ordinary peacetime postures; routine mishaps roll separately each month.
10. Under launch on warning, the Unconfirmed Warning resolves with no option to cancel. Under central authority it launches only if ordered.
11. An unheld peacetime incident order strikes its selected enemy when both countries can open an exchange. Retaliation remains licensed after the last warhead is spent. After seven quiet days, both receive `.70`: two acceptances keep the peace; either refusal starts conventional war after both have answered. Invalid strike contexts still produce an intercepted order (`.5`). Use the force-launch and age-exchange probes in `te_debug_deterrence.2` to check both outcomes, stale offers after another salvo, and native war creation.
12. `nuclear_guarantee` can be proposed, removes the war-support shadow from the beneficiary, and gives the guarantor the honour-or-abandon event when the beneficiary is threatened.
13. The leaderboard shows estimates that differ from the true counts, and they change only once a year.
14. `error.log` stays quiet while a crisis action's confirmation box is open, even though its tooltip re-walks `accept_effect` every frame.
15. The Exercise They Mistook (`.10`): an AI opponent's readiness target goes to High Alert at once. A player opponent that could raise its alert gets `.11` instead, and its readiness moves only if it picks "go to our highest alert"; `.10`'s text says it is deciding. An unarmed or locked opponent gets the variant with no alert claim.
16. In `.10`, "send them the schedule" from the crisis **target** sends the issuer `.12` (only while its talks are closed). Talks open, and the pressure events stop, only if the issuer accepts; from the issuer's side the option opens talks on its own record as before. Either way they last six weeks: "Propose a mutual stand-down" and "Offer a trade" stay available meanwhile, and the pressure events resume after them (#1230).
17. The ultimatum's confirmation box shows the infamy and relations, what the crisis is about and what conceding costs, whether the threat is backed or a bluff, the pressure factors, the stakes and "follow it in the journal entry"; `error.log` stays quiet while it is open.
18. Existential Deterrence in a minor war reads "A bluff", and the panel's pressure breakdown shows −25 for it.
19. Every crisis event's options show their numbers.
20. "The Demand Is Met" shows the credibility gain and the modifier in its option and the target's lost war support in its text; answering it applies them once.
21. The issuer's panel has no Concede row; a public crisis has no Go public row; the target's has no Back down row.
22. At Home lists the interest groups with the numbers their approval breakdowns show; a fascist-led Intelligentsia is militarist.
23. A country under Limited War has no "carry out the threat" option.
24. The accessors first used here render: `[THIS.ScriptValue(…)]` in the ultimatum's confirmation box (`nd_tt_open_f_credibility`), `[THIS.Var(…)]` in the panel breakdowns, `[ROOT.GetCountry.GetCustom('nd_crisis_concession_past')]` in the outcome notice.
25. With the target winning battles against us, the pressure breakdown shows no +15 "how the war is going" line for it (`nd_is_losing_war_to`).
26. Yield in a war crisis that carries an annexation goal, let the target be annexed before answering "The Demand Is Met", then answer it: the +15 credibility and the modifier still land.
27. A target's own exercise raises the crisis danger but not the pressure on itself.
28. At Home prints one pair of lines per interest group and nothing else between them (`every_interest_group` inside `ExecuteTooltip`; proven here before only for country iterators), and "Reviewed monthly." below the list.
29. A pacifist-led Armed Forces reads "officers, restrained", a moderate-led one "officers", and a fascist-led Intelligentsia "militarist" (the leader's ideology reaching `law_stance`).
30. A subject of an armed overlord is spared the nuclear-shadow war-support drain, and its overlord gets `nuclear_crisis.20` when it is warned or struck. An overlord that also signed it a `nuclear_guarantee` (before subjugating it) gets one `.20`, not two.
31. "Withdraw Nuclear Umbrella" appears among the overlord's actions on a direct subject (and nowhere else), without any DLC, and its confirmation box shows +10 liberty desire and −20 relations. The pact shows in the subject panel with +0.1 liberty desire a week; "Restore Nuclear Umbrella" ends it and the subject is covered again. The posture panel's umbrella line counts the covered subjects.
32. Under Existential Deterrence, a nuclear strike on a covered country offers `.20` "Retaliate". Choosing it, or "Honour", when we are not in the beneficiary's war puts us in it on their side — check whether a truce with the attacker blocks `join_war` — and the retaliation lands a day later, only if we are then at war with the attacker, with retaliation's UN and infamy costs (not a first strike's).
33. At Recessed, the strike actions and every retaliation option are greyed with the "warheads in storage" reason, and the upkeep drops. Struck while recessed, `nuclear_weapon_events.1` offers "Mate the warheads"; `.24` "Our Forces Are Ready" arrives the week readiness reaches Routine, and not if the war has ended.
34. Under Automatic Retaliation, `nuclear_weapon_events.1` has a single option and up to three warheads fly; its tooltip shows the same number the run fires. A second first strike by the same country within six months gets the ordinary choices. `.11` (being answered) never answers by itself.
35. Under Automatic Retaliation in a war, a `.30` bomber or silo accident rolls the hold and, unheld, launches through `nd_launch_or_intercept`; `nuclear_weapon_events.2` says the system answered an accident, and `.30`'s text says what came of it.
36. An AI subject keeps a withdrawal a player made (it cannot cancel the pact); a human subject sees no "Restore Nuclear Umbrella".
37. A subject at war with its own overlord (an independence war) is not covered: its war support takes the nuclear shadow, and a strike on it sends its overlord no `.20`.
38. A `.30` system launch shows one story: `.30`'s own text says whether the order was halted, struck, or recalled, and no `nuclear_incident.4` "unconfirmed warning" report follows it.
39. Struck while Recessed under Automatic Retaliation, `.1` offers only "The system waits for its warheads" (option h), and `.24` later answers by itself.
40. With a subject under our umbrella (or a treaty guarantee), the Recessed button warns of the cost; the week readiness reaches Recessed, "Our Allies Are Alarmed" applies credibility −5, relations −10 and +5 liberty desire, and a crisis against the protectee shows the protector line at −10. An AI with subjects never goes Recessed.
41. Nuke a country with our own protégé, answer, and check the guarantor gets "Our Protégé Struck First" (not "A Promise Called In"), that declining costs no credibility and sends `.21`'s "Not Their War to Answer", and that standing by them costs +5 infamy.
42. Under No First Use, force an unheld peacetime launch (`te_debug_deterrence.2` option j): "The Pledge After the Launch" (`nuclear_incident.6`) arrives three days later. Reaffirming shows No First Use Reaffirmed and +15 credibility; repudiating moves the doctrine to Existential Deterrence, shows +5 infamy and strikes a No-First-Strike Pledge amendment on file. A retaliation under No First Use, or a launch the government ordered, is never followed by it.
42. After an Automatic Retaliation launch from a `.30` accident, "Classify the whole affair" is not offered; after a halted one, it is.
43. **Custody (§0.10).** Every armed country and every great power with a programme gets a ledger record within a week (`debug.log` is quiet; `TE_CUSTODY:` lines appear only at custody changes).
44. A revolution breaks out in an armed country: "Who Holds the Button?" (`nuclear_custody.1`) arrives with the rebels' name and our stockpile, and each option's tooltip shows the warheads the rebels would take, the ones lost and the ones we keep. Hold the line: the rebels' stockpile matches the tooltip, their "Nuclear Weapons" entry appears within two weeks (the engine activates their inactive copy; `nd_custody_after_arrival` adds it only to a country holding no record, #1416) and `nuclear_power` within a week. Pull them back: readiness is Recessed at once, every raise is greyed with "No civil war holds our warheads in storage" failing, a strike on us offers no answer, and the lock is gone the month after the civil war ends. Dismantle: our stockpile is 0, `nuclear_power` is gone, relations +10 everywhere.
45. The revolutionaries win: `debug.log` has `TE_CIVIL_WAR:` lines saying who won and **whether the loser still resolves and its `te_cw_role` reads at `on_civil_war_won`** — record the answer in `scripting_best_practices.md` § "What a Civil War's Winner Inherits". The winner holds the old state's warheads less the lost ones and its own share, keeps the old doctrine and investments, has credibility 50, no pledges, and the old state's warhead progress back on the entry's first pulse; a human gets "The Old Regime's Arsenal" once.
46. The loyalists win: the rebels' warheads come back less the lost ones, and a human gets "The Arsenal Changes Hands".
47. A secession wins: the new country keeps its share. A secession is crushed: its share comes back. Check whether `on_civil_war_won` fires for a secession (the `TE_CIVIL_WAR:` lines say).
48. An armed country is annexed (war goal, diplomatic annexation, a formable): within a day, or at the latest the next month, the annexer holds its warheads less the lost ones, and `global_var:nd_loose_warheads` counts the lost ones.
49. Striking our own rebels (or, as rebels, the government): the strike's confirmation box shows "Nuclear Weapons Used on Our Own People" (−50 legitimacy) and the radicals, and they land. Check first whether the strike action can target a civil-war country at all. An AI does not strike its rebels unless 40 % of it is occupied under Outlawed Dissent or a Secret Police.
50. `error.log` stays quiet through all of the above; in particular `debug.log` has no "already has a journal entry of type je_nuclear_program" line: the add for a rebel or successor skips a country holding an inactive copy, which refused the add before #1416.
51. **Pull-back lock (behaviour change, 2026-09-26).** It lifted the month after the outbreak before: `any_civil_war` iterates civil wars still brewing, not one under way. Now `nd_in_civil_war` reads the rebel country: the lock holds for the whole war and lifts the month after it ends.
52. **Deny Them the Bomb.** Losing a revolution while armed (25 % occupied, or losing its battles), "Deny Them the Bomb" (`nuclear_custody.5`) arrives once, with the rebels' name and our stockpile. Take them apart: the tooltip's missing count matches the loose count added, stockpile 0, `nuclear_power` gone. With a custodian accepted, option b takes them apart with nothing lost and relations +15 with it. The question comes again in a later civil war, not this one.
53. **The world watching.** A week after an armed country's civil war breaks out, an armed major power gets "A Nuclear Power Divided" (`.6`) with both names. Backing a side moves relations ±20 and that side's war support in the civil war +5 (check the war's support tooltip shows it). An offer reaches the government as `.7`; accepting it names the custodian, and the helper hears the answer (`.8`). A second offer while one is pending or accepted is not offered.
54. **Secured custody.** With a custodian, inspection, the article or the convention, a settlement or hasty dismantling loses half as many (the `TE_CUSTODY:` settlement line and the tooltips).
55. **Budapest.** A secession wins holding warheads: armed great powers get "A New Nuclear State" (`.10`) a week later; a month after the first presses, the new state gets "The Budapest Offer" (`.11`). Trade: the diplomacy panel shows a treaty with the lead (disarmament + guarantee, 10-year binding) and a guarantee from each other presser; stockpile 0. **Verify whether `create_treaty` with `is_draft = no` ran `nuclear_disarmament`'s `on_entry_into_force`** (`te_nuclear_disarmament_ended_program` set). Keep: −20 relations with each presser, who hear it (`.12`).
56. **Loose-warhead plot.** Force one: set `global_var:nd_loose_warheads` and an `nd_ar_loose` on some live country's record, then `event nuclear_loose.1` on a terrorism-era country with radicals. A seized device (`.3`) or a detonation (`.2`: devastation, casualties, no `nuked_by_country`), the world notice (`.5`) for other humans, and `.4` a month later. The weighted pick is answered in part (2026-09-26): `weight = { value = var:nd_ar_loose }` was not a weight at all. It logged `unknown command 'value' for MTTH` at every launch and the block was dropped, and so was the city pick's. Both are now literal MTTH ladders. **Verify** that a forced plot still draws a line and a city at all, and that with two lines the one with more loose warheads is drawn more often.
57. **Attribution.** Over repeated plots: confirmed names the true origin; a shortlist of two or three includes it in a random place; unknown names no one. Hold to account sends `.6`; paying moves the treasury sum shown; inspection sets the 20-year secured custody and the modifier; denying costs −40 relations and +5 infamy. Name them all sends `.7` to each suspect; asking sends each `.6`'s request variant.
58. **Recovery.** "Secure Loose Material" is listed only against a country with a loose line, runs as a mild operation, recovers a warhead now and then once established (`nuclear_loose.9` for the operator; the panel's row falls for the target), and ends by itself at zero. `nuclear_security_assistance` can be proposed to an armed country or one with a loose line and recovers at about 6 % a month. The convention appears on the docket only after warheads have gone loose, passes, and gives parties the 3 % monthly search; its chamber row is hidden under the disabled nuclear rule.
59. The posture panel's "Unaccounted for" row shows our line's count and the world count in its tooltip, and disappears at zero.
60. **Guarantee gates (2026-10-05).** Item 55 (Budapest) now runs with the gates below; the pressers on the new state's `nd_bp_guarantors` list skip both, and their guarantees must still be created. Check also that a listed presser's guarantee tooltip leaves out the two gate lines rather than showing them as met.
61. **Outgun gate.** An armed guarantor proposing to a country believed armed with a larger public estimate is refused with "holds more warheads than the world believes"; a secretly armed target (never tested) counts as 0 and passes, and the tooltip shows no number.
62. **Ties gate.** A guarantee with no alliance, defensive pact, Guarantee Independence or shared bloc is refused. It passes for a fellow member of any bloc, with an alliance or a Guarantee Independence (guarantor as source) added to the same draft, and with either already in force.
63. **World Crises (2026-10-16).** `event te_debug_deterrence.3` option d opens a private crisis between two other countries: the World Crises section appears under our own crisis, names both countries with the stage, "(private)" and the danger, and its hover gives the dispute and the deadline ("has not reached its target yet" for the first three weeks). Opened again and again, the rows stay ordered by danger; a ninth crisis adds "And 1 more". The section disappears the day the last crisis ends. A crisis whose issuer is annexed loses its row at once; only the "And N more" count can lag, until the next monthly refresh.
64. **Who struck (#526).** Force a loose-warhead detonation on us (item 56), then go to war with a country that has never used the bomb: the Nuclear Weapon Industrial Strike's confirmation against it shows the first-use cost, not "An answer to a nuclear strike", and under No First Use the action is greyed out. Let an enemy strike one of our states: the confirmation shows the answer line against that enemy and against a co-belligerent of its in the same war, and the first-use cost against a country we fight in a separate war. Make peace with the striker and go to war with it again before the aftermath fades: from the month after the peace, the confirmation shows the first-use cost again.
65. **A strategic answer is retaliation for the UN (#527).** Answer an enemy's strategic strike through the Nuclear Weapon Industrial Strike action: the Our Record section shows 10 points of nuclear retaliation, not 40 of a first strike; the order ledger names "nuclear retaliation"; authority takes no direct shock; the struck country gets no Appeal to the Assembly over it; and its court records no crime. A first use through the same action still brings all of them.

### 0.10 Civil wars, custody and loose warheads (agreed 2026-09-25; built 2026-09-26)

The order agreed with the owner for closing the §11 gap ("handle annexation, civil war … explicitly") and extending it. §0.7 says what the engine did before. Each step starts with its own design pass. Steps 2 and 3's first event were built together on 2026-09-26 (spec: `docs/superpowers/archive/specs/2026-09-26-nuclear-custody-design.md`), and the rest of steps 3–5 later that day (spec: `docs/superpowers/archive/specs/2026-09-26-nuclear-loose-warheads-design.md`, which lists the calls made without the owner); nothing of them has run in a game yet (§0.9 items 43–59).

1. **Engine test — done.** A save pair of a revolution the rebels won showed what the winner inherits (`scripting_best_practices.md` § "What a Civil War's Winner Inherits"). The arsenal passes whole to the rebels through the variable merge, and `nuclear_power` comes back on the fresh entry's first pulse. So custody is an explicit transfer, not a rescue. **Still open:** whether the dead-but-undeleted loser resolves through a stored pointer at `on_civil_war_won`. Nothing built depends on it; the `TE_CIVIL_WAR:` log lines answer it on the first civil war in a test game (§0.9 item 45).
2. **Custody transfer — built.**
   - **The ledger.** Every armed country, and every great power with a programme, has a ledger record: a freestanding script container (tag `nd_arsenal`, global list `nd_arsenal_records`, the owner's `nd_arsenal_record`) with its count, warhead progress, capital region, posture and at-war flag, refreshed by the entry's weekly pulse, the country pulse and every launch. A container outlives its country.
   - **The settlement** (`nd_custody_reconcile`): a record whose owner no longer resolves or is not alive passes to the owner of the most populous live state in its capital region, less a lost fraction (`nd_ar_loss_rate`: 1 % + 2 % per missing safeguards level + 3 % under delegated authority or launch on warning, doubled if the holder was at war; stochastically rounded). One helper for every way an owner can end: it runs at `on_civil_war_won` and `on_secession_end`, a day after `on_wargoal_enforced`, `on_country_formed` and each of the mod's own `annex` sites (`nuclear_custody.9`), and monthly from `on_monthly_pulse` for every other path. The successor gets the entry at once, the posture initialiser, a snapped public estimate and, if human, "The Arsenal Changes Hands" (`.3`).
   - **At the outbreak** both sides hold their own stockpile variable and record, so the merge never hands a winner the loser's arsenal and nothing is counted twice. The rebel's share is decided by the event in step 3.
   - **A winning revolution is a new regime** (owner ruling 2026-09-26): it keeps the state's doctrine and investments with both tenures satisfied; credibility restarts at 50; the old regime's pledges and defiance records lapse (lists are not inherited; the settlement removes the dead owner from its partners' lists while it still resolves); an inherited crisis the other side no longer mirrors is dropped as outcome 9; warhead progress is carried over the entry's fresh activation (`nd_custody_restore_progress`); the AI re-reviews its posture at once, and a human gets "The Old Regime's Arsenal" (`.4`). Read from the old state's record, never from the dead loser.
   - **`can_revolution_inherit` stays `no`** (`je_nuclear_program.txt` says why).
   - **Shared infrastructure — built:** `te_civil_war_on_actions.txt` / `te_civil_war_effects.txt`. The rebel gets `te_cw_origin` at the outbreak; the end hooks record the pair; `on_civil_war_won` works out who won (`te_cw_rebels_won`, `scope:te_cw_loser`), runs each system's repair between `te_civil_war_resolve_sides` and `te_civil_war_clear`, and logs whether the loser still resolves. The fixes for `docs/audits/civil_war_inheritance_audit.md` (#460–#465) plug in there.
   - **Striking one's own civil war (owner ruling) — built.** `nd_record_nuclear_use`, outside its `hidden_effect`, applies `nd_struck_own_people` (−50 `country_legitimacy_base_add`, decaying over 20 years; a second strike renews it) and `add_radicals` of 0.2 × the law factors (Outlawed Dissent 0.5, Censorship 0.75, Right of Assembly 1.25, Protected Speech 1.5; Secret Police or a variant 0.75, Guaranteed Liberties 1.25). The same for every regime, and for rebels striking the government. `nd_ai_nuclear_use_justified` refuses a civil-war counterpart, retaliation included, unless 40 % of the country is occupied under Outlawed Dissent or a Secret Police. Before this, `dp_revolution`'s mirrored `annex_country` goal let both sides strike under Existential Deterrence and past the Rules of War at no cost.
3. **Civil-war events.**
   - **"Who Holds the Button?" — built** (`nuclear_custody.1`, to an armed original country at `on_revolution_start` / `on_secession_start`). The split is rolled once in `immediate`, so each option shows exact numbers. **Hold the line** (the default): the rebels seize `stock × their population share × 1.5 under delegated authority × (1 − 0.2 × safeguards)`, and of those twice the loss rate goes missing. **Pull them back**: Recessed at once and locked until every civil war of ours is over (`nd_cw_withdrawn`: the panel, the AI, the incident and crisis paths and the retaliation path all respect it); the rebels still take half their share under delegated authority. **Dismantle** (South Africa before its transition): stockpile 0, `nuclear_power` off, relations +10 with everyone, nothing seized or lost — the choice for a government that expects to lose, since a winning revolution inherits whatever it still holds.
   - **"Deny Them the Bomb" — built** (`nuclear_custody.5`): a government losing a **revolution** (not a secession, whose winner does not take the government's arsenal) while armed is asked once per civil war, from a monthly check: take the warheads apart now (the outbreak's chaos rate goes missing, rolled in `immediate`), let an accepted custodian take them apart with nothing lost, or keep them (default).
   - **Foreign reaction — built** (`.6`–`.8`): a week after the outbreak, every power believed armed that is a major power or borders the origin backs the government or the rebels (relations ±20, +5 war support in the civil war), offers to secure the arsenal (accepted: a custodian, whose presence secures custody — half the loss rate — for the war and enables Deny's supervised option), or stays out.
4. **Secession and the Budapest path — built** (`.10`–`.12`). Winning secessionists keep their share (step 2), and every armed great power may press them; a month after the first does, "The Budapest Offer" trades the warheads for treaties in force: `nuclear_disarmament` beside a `nuclear_guarantee` with the largest-economy presser, a `nuclear_guarantee` from each other (10-year binding; the warheads are also zeroed directly, since whether an in-force treaty runs `on_entry_into_force` is unverified). Refusing costs relations with each presser and raises AI disarmament demands for ten years. The upkeep of an arsenal it may not be able to replace is the pressure.
5. **Loose warheads.**
   - **The pool.** Every custody change loses a fraction (step 2). The world count is `global_var:nd_loose_warheads`; the count per origin is `nd_ar_loose` on the origin's ledger record, and passes to the successor's record when the origin dies.
   - **Detonation — built** (`nuclear_loose.1`–`.3`, `.5`): weight 3 in the social-tensions yearly terror pool, in the `terrorism_and_anti_terrorism` era, with the domestic terror attack's unrest gate. A device is real with 20 % per warhead in the pool (max 80); its line is chosen weighted by `nd_ar_loose` among live owners other than the victim; it leaves the pool at once, and the world waits a year. The victim's services seize it first with 10 % + 5 per intelligence-ministry level + 15 with `nuclear_weapons` (max 75); otherwise `nuclear_industrial_strike` hits a populous incorporated state, with no attacker.
   - **Attribution (owner ruling) — built** (`.4`, a month later): confirmed with 10 + 30/15 for one/two candidate lines + 15 `nuclear_weapons` + 10 armed + 15 an origin with `nuclear_power` + 15/25 a covert network there (its stored intelligence tier) + 20 a seized device, max 90; of the rest, 60 − expertise − network (10–90) % stays unknown and the others get a shortlist of the true origin and up to two decoys, in random order. The truth stays in the per-origin counts. **Blame means negligence** (`.6`): a confirmed origin pays compensation (the reparations formula), opens its custody to inspection (secured for twenty years, −5 legitimacy decaying over ten, a 50 % first search) or denies it (−40 relations, +5 infamy); a shortlisted suspect is only asked to cooperate; a suspect named in public is told (`.7`); the victim hears the answer (`.8`).
   - **Recovery — built:** inspection's search; the covert operation "Secure Loose Material" (mild; 3 % a month established, 6 % fully operational, more at higher priority); the `nuclear_security_assistance` article (6 % a month, and secured custody); the UN Convention on the Physical Protection of Nuclear Material (3 % a month for a party, and secured custody; on the docket only once warheads have gone loose). A recovered warhead is destroyed. The posture panel shows an "Unaccounted for" row.
   - **Phase 2 (owner ruling) — not built:** states buy loose warheads through a covert operation. The buyer is armed but undeclared (`nd_is_armed` without `nd_believed_armed`), so it must test or declare before it can threaten or strike. Without the `nuclear_weapons` tech its reliability target drops and a warhead can decay each year.

### 0.11 The nuclear taboo

One world score, `global_var:nd_taboo` (0-100), for how unthinkable nuclear weapons are: born at 20 with the first warhead, moved each month toward a target of named parts, knocked down by use and worn by threats, and scaling every nuclear cost up to making possession itself a burden. The design, with every owner ruling, is `docs/superpowers/archive/specs/2026-09-26-nuclear-taboo-design.md`; `mod_systems/nuclear.md` § Nuclear Weapons has the summary. Built 2026-09-26; nothing here has run in a game yet.

#### Where it lives

| File | Responsibility |
|---|---|
| `common/script_values/nuclear_taboo_values.txt` | every constant (the simulator parses them), the parts, the target and step, costs, possession, AI factors, display values |
| `common/scripted_effects/nuclear_taboo_effects.txt` | birth, seed, world step, snapshot, the writers, use/renunciation notes, the country half, exits, AI arsenal review, band events, option bodies, history, debug setter |
| `common/scripted_triggers/nuclear_taboo_triggers.txt` | dismantling/held/former-state tests, gates, AI judgements, band due/cooldown |
| `common/on_actions/nuclear_taboo_on_actions.txt` | the global monthly pulse |
| `common/static_modifiers/nuclear_taboo_modifiers.txt` | the six taboo modifiers |
| `events/nuclear_taboo_events.txt` | `nuclear_taboo.1`–`.8` (band crossings), `.20` (the last warhead) |
| `common/treaty_articles/117_nuclear_arms_limitation.txt` | the arms-control article: a mutual `quantity` ceiling |
| `test_nuclear_taboo.py` | static consistency checks + simulator tests |
| `scripts/analysis/nuclear_taboo_sim.py` | the monthly model, scenarios, band events |
| `organize_loc.py` | file `nd_taboo_*` whole |
| `common/scripted_effects/nuclear_weapon_effects.txt` | birth at the first warhead; status codes 4/5 |
| `common/journal_entries/je_nuclear_program.txt` | leaderboard off the weekly pulse; the country monthly call; comments |
| `common/scripted_effects/extra_effects.txt` | strike detonation sites: use notes, scaled infamy, world reaction |
| `common/scripted_effects/nuclear_deterrence_effects.txt` | tactical resolve, doctrine wrappers, pledges, law binding, readiness hold, AI review hook |
| `common/scripted_effects/nuclear_crisis_effects.txt` | crisis open/go-public ledger, preview infamy, stand-down, the pressure part |
| `common/script_values/nuclear_deterrence_values.txt` | `nd_yp_taboo_value`, `nd_ig_term_possession_value` |
| `common/scripted_triggers/nuclear_deterrence_triggers.txt` | readiness gate, AI use and ultimatum gates |
| `common/scripted_triggers/nuke_triggers.txt` | the entry applies to everyone once the taboo exists |
| `common/scripted_effects/nuclear_custody_effects.txt` | renunciation at `nd_cw_dismantle_as`, `nd_bp_accept` |
| `common/scripted_effects/nuclear_loose_effects.txt` | terror detonation ledger |
| `common/treaty_articles/extra_treaty_articles.txt` | disarmament article: renunciation, AI acceptance |
| `common/diplomatic_actions/nuke.txt` | strike confirmation lines; AI evaluation factor |
| `common/script_values/extra_script_values.txt` | desired stockpile × taboo |
| `common/scripted_buttons/nuclear_program_buttons.txt` | proliferation restraint |
| `common/decisions/extra_decisions.txt` | Resume the Nuclear Programme |
| `common/script_values/zz_te_war_support_injections.txt` | civil defence halves the nuclear shadow |
| `common/scripted_guis/nuclear_deterrence_sguis.txt`, `gui/journal_entry_widgets/nuclear_deterrence_widget.gui` | ops 60–66 and the Arsenal rows |
| `common/scripted_guis/nuclear_program_sguis.txt`, `gui/journal_entry_widgets/nuclear_program_widget.gui` | the taboo panel, breakdown (base/tradition/postures/restraint/UN/World Campaigns/ledger/target), chart |
| `common/customizable_localization/nuclear_program_custom_loc.txt` | status line, band name, burden hint, rate note, the Warheads row's treaty branch (`nd_taboo_arsenal_treaty`) |
| `events/te_debug_nuclear_events.txt` | `te_debug_nuclear.3` |
| `events/un_vote_events.txt`, `common/scripted_effects/un_docket_effects.txt`, `events/un_events.txt` | the Assembly's verdict: `un_vote.2` books it (`nd_taboo_verdict`); `un_docket_effects.txt` sets `nd_taboo_verdict_pending` (730 days) when the docket takes up a nuclear grievance; `un_events.2` option A tags the resolution `un_res_nuclear_grievance` |
| `localization/english/te_miscellaneous_l_english.yml`, `te_events_l_english.yml`, `te_journal_entries_l_english.yml`, `te_concepts_l_english.yml` | loc |
| `test_nuclear_deterrence.py` | pressure parts, IG vars, go-public pin |
| `docs/systems/nuclear_crisis_design.md`, `docs/systems/mod_systems/nuclear.md`, `docs/systems/journal_entry_systems.md`, `docs/README.md` | what shipped |

#### Deviations from the spec

- **Static-modifier names** carry the `nd_taboo_` loc prefix: `nd_taboo_renounced` (spec: `nd_renounced_modifier`), `nd_taboo_programme_held` (`nd_programme_held_modifier`), `nd_taboo_renunciation_prestige` (`nd_renunciation_prestige`), `nd_taboo_civil_defence` (`nd_civil_defence_modifier`). This lets `organize_loc.py` file each name with its `_desc`.
- **The possession cost is added once and its multiplier re-read live.** The engine re-evaluates `multiplier = root.var:X` on later ticks, which is exactly how `nd_upkeep_cost` works, so the monthly refresh only updates `nd_taboo_burden_cached` and adds or removes the modifier at the 0 boundary. The spec said "removed and re-added each month". It also uses `has_modifier` rather than a tracker variable, because it has one caller per month and self-heals after a revolution.
- **No chart markers.** The history store's pips are shared by every system on the month's container. The UN and global-warming charts hide them (`blockoverride "marker_pips" {}`) for this reason. The panel shows the year of the last use instead.
- **Tactical first use** costs world-reaction relations at 0.4× the strategic figure (−0.16 × taboo), the infamy ratio. The spec gave the strategic figure only.
- **Retaliation through the strike actions** now costs no infamy (it cost 25 through `nuclear_first_strike` before). The spec's table: "Retaliation's infamy: none — it is licensed."
- **What counts as an answer (#526).** `nd_was_struck_by` used to accept the aftermath of any strike on any of our states, whoever caused it: a loose warhead's terror detonation, a third country's strike, or one from an earlier war each licensed a cheap "answer" to anyone we were at war with, for the aftermath's 913 days. Each struck state now names its striker (`nd_struck_by`, timed like the aftermath, set by `nuclear_industrial_strike` and `nuclear_tactical_strike`; a terror detonation has no launcher and sets none), and the aftermath licenses an answer to an enemy only when that striker is the enemy or fights us in a war the enemy is in. `nd_country_monthly_cleanup` forgets the record once the striker's war with us is over, as it does `nuked_by_country`. The trigger still checks the aftermath itself, so the licence never outlasts it, whether or not a timed variable counts down on a state.
- **A strategic answer is retaliation for the UN too (#527).** `nuclear_first_strike` booked a first strike's UN record (the authority shock, −4 on the order ledger, 40 dossier points, a docket grievance, an ICC crime) even when the taboo half booked the strike as an answer. One `nd_was_struck_by` branch now decides both, and an answer is booked as `nuclear_response_strike` books it: −2 on the order ledger (reason 10), `un_dos_points_retaliation` (10), half the taboo knock, and no authority shock, grievance or crime. A tactical answer still takes the tactical UN record (`nuclear_tactical_strike`: 20 points, a grievance, a crime); there is no tactical retaliation figure to give it.
- **The strike confirmation** gains a line naming the infamy, because `nuclear_first_strike` hides its `change_infamy` inside a custom tooltip. It sits in the actions' `accept_effect`, where `scope:target_country` exists in the preview.
- **The leaderboard** (`update_nuclear_powers_ranking`, an `ordered_country` sweep) moves from every active country's weekly pulse to the world's monthly step. Otherwise making the entry active for everyone would run it about 200 times a week.
- **The world-reaction relations are applied at the detonation sites** (`nuclear_first_strike`'s success branch, `nd_tactical_strike_resolve`'s), not in `nd_record_nuclear_use` as the spec's §4.1 put it. So they follow a successful detonation only, beside the infamy they accompany. `nd_record_nuclear_use` runs before the dice and cannot tell strategic from tactical.
- **The entry-close fallbacks are kept, not re-keyed.** Spec §6.1 said every `NOT = { has_journal_entry = je_nuclear_program }` branch in `nd_country_monthly_cleanup` is re-keyed on `nd_is_armed` or removed. The plan keeps both: the domestic-stance clean-up and the custody-record refresh for a country without the entry. They remain right for a world where the entry never activated (the rule off, before the first warhead). The unarmed case they used to cover is handled by the entry's own pulses, which Task 5's tests pin, and the test whitelists exactly those two branches. The weekly disarmament block, which the rule missed because it isn't keyed on `has_journal_entry`, is fixed in Task 5.
- **Phase 2 walk-outs are booked for every party whose lowest treaty ceiling rose.** The monthly check cannot tell who withdrew, and the end of an arms-control regime erodes the norm whoever ended it. It is not booked when the partner no longer exists.
- **Walk-outs are booked for both parties when one side leaves.** The spec doesn't say who withdrew; the lowest-treaty-ceiling rule reads each party alone.
- **The AI's `evaluation_chance` reads only its own country** (vanilla `treaty_articles.md`: "Only has root scope"); `possible` checks that the other party is armed or runs a programme.
- **The AI's acceptance weighs the ceiling itself:** a growth term (0.5 per warhead of its desired arsenal the ceiling forbids) and a parity term (2 per warhead it would retire beyond what the other party retires). Spec §7.1's "parity" clause, made concrete; weights are a first estimate.
- **The treaty ceiling is read on the monthly country pulse**, so a new treaty holds the programme from its next monthly review, and a lapsed one releases it the same way.
- **The panel's Warheads row shows the treaty ceiling** when a treaty binds tighter than (or instead of) the unilateral one (" · treaty: N" after the count, since the 2026-10-27 GUI audit's NUC-12 moved the count beside the ceiling); our own ceiling is the stepper's value just below.
- **The Assembly's verdict is bound to the nuclear grievance:** the resolution carries `un_res_nuclear_grievance` and the culprit `nd_taboo_verdict_pending` (730 days); both are needed.
- **The UN part peaks at +18** (NPT 8 + CPPNM 4 + the Treaty on the Prohibition of Nuclear Weapons 6 at authority 100; the ban came with UN redesign phase 7, `un_redesign_design.md` §0.12), under a cap of 20 left as headroom (`nd_taboo_un_cap`); spec §7.2 says "0 … +15". A party to the ban is also held to its own ceiling, `nd_tpnw_ceiling`: its arsenal in its first month as a party, a fifth less every five years, so nothing after 25 years. The lowest of the unilateral, treaty and ban ceilings binds.
- **Dismantling runs its full length.** The plan rounded each month's retirements up and completed when the stock reached zero, which finished small arsenals early (6 warheads in month 6 of 12). The code paces retirements against the whole schedule — the start stock × months elapsed ÷ total months, rounded, less what is already retired, capped at the stock — and completes only when the months run out, the last month taking the rest (spec §5.2). (Until #528 it retired the remainder ÷ months left, rounded down, which retired nothing for the first half of a small arsenal's schedule.) A dismantling overtaken by another disarmament path (a treaty, a civil-war dismantle) stops without its voluntary rewards.
- **The pressure part keeps the `nd_yp_` prefix** (`nd_yp_taboo`, `nd_yp_taboo_line`): it is the twelfth member of the existing crisis-pressure family, whose tests and store effect address the parts by that prefix.
- **Dismantling pauses through a civil war, and credits only the warheads actually retired** (final-review.md I1). Spec §5.2 forbids dismantling through a civil war, but the monthly step only checked it at the start; custody's split can move warheads to rebels without setting `nd_renounced`, so the renunciation note used to book the start-of-dismantling stock even when the government no longer held it all. A new `nd_dismantle_retired` variable tracks the true count; the schedule resumes where it left off once every civil war of ours is over.
- **Resume the Nuclear Programme stays open to a renouncer without the standing to run one, with a warning** (final-review.md I2). `possible` is still just the game rule; `when_taken` now warns when `nd_taboo_has_programme_standing = no` that Resume only ends the renunciation. The AI's `nd_taboo_ai_would_resume` requires the standing.
- **Retaliation is exempt from the strike AI's taboo factor** (final-review.md M4; spec §8.1 "Retaliation unaffected"): `nuke_diplo_action` and `tactical_nuke_diplo_action` no longer multiply an answering strike's `evaluation_chance` by `nd_taboo_ai_use_factor`.
- **Champion the norm costs relations with the armed, not the unarmed** (final-review.md M6). Spec §6.3 has it gain relations with other unarmed countries; the code costs −5 with each armed great power, a lecture they don't appreciate. **Seek a protector's guarantee** picks a friendly armed power at random, not the strongest — the spec's "the strongest friendly armed power".
- **An arms-control ceiling can sit at most a quarter above the larger party's arsenal** (at least 5; `nd_taboo_arms_quantity_cap_value`), not up to a flat 500. A ceiling above every arsenal binds nobody yet would earn both parties full restraint credit (owner call, 2026-09-27). The article's quantity limit reads the other party from `scope:other_country` or `scope:source_country`/`scope:target_country`, whichever the engine binds.
- **A nuclear use is exempt from the condemn topic's cooldown** (owner call, 2026-09-27). `un_events.2`'s "Table a condemnation" normally waits out the worldwide cooldown that follows any condemnation vote (`un_res_cooldown_months_default`, 60 months). For a nuclear grievance (the accused's `un_dkt_cause` is 1) it does not, so the Assembly's verdict is never skipped for that reason.

#### Known roughnesses

- `nuclear_power`'s leverage *resistance* is not offset, only its generation (a burden on influence, not on standing firm);
- the civil-defence, renunciation-prestige and norm-champion modifiers are modifiers only, so a revolution's winner loses them (the renunciation itself is rebuilt from `nd_renounced_locked`) — final-review.md M10 flagged the norm-champion case, missing from this line until now;
- the taboo is global, with no regional or ideological layer;
- annexing the treaty partner makes leaving free (the "partner no longer exists" exemption covers it) — spec-mandated; the owner accepted it (2026-09-27);
- an appeal the AI turns into a sanctions vote books no verdict — spec §7.3 names the condemn topic only; the owner kept it (2026-09-27): a missed verdict moves the taboo a few points at most, against the use's own −15 shock and −10 ledger;
- a retaliation is judged by the Assembly at the same ±3 as a first use (the use note halves retaliation, the verdict does not);
- holding the programme reuses the pause flag (final-review.md M5): a country held at its ceiling or dismantling cannot be the source of a `nuclear_program_pause` article, cannot receive `nuclear_program_aid`, and ends a running `covert_nuclear_sabotage_action` against it (an AI trimmed to a ceiling reads as a programme that "has really stopped"). All three are decisions, not bugs;
- old saves don't mark countries disarmed before the taboo existed as renounced (final-review.md M9, parked): a country under a `nuclear_disarmament` article or `te_nuclear_disarmament_ended_program` at seed time gets no `nd_renounced`, so it is absent from the restraint part and books no breakout if it later rebuilds;
- the arms-control article's card doesn't show its ceiling (final-review.md M10). Its icon, a placeholder then, is the pipeline's balance scale with a missile on each pan (#535).

#### Expected curves

| Scenario | year 1 | year 10 | year 20 | year 35 | year 50 | year 75 | year 100 | band events |
|---|---|---|---|---|---|---|---|---|
| No use, no threats, no treaties | 20 (21) | 27 (30) | 37 (40) | 52 (55) | 55 (55) | 55 (55) | 55 (55) | 2 |
| A strategic first use in year 10 | 20 (21) | 27 (30) | 29 (33) | 47 (50) | 55 (55) | 55 (55) | 55 (55) | 2 |
| A strategic first use in year 40 | 20 (21) | 27 (30) | 37 (40) | 52 (55) | 44 (48) | 55 (55) | 55 (55) | 4 |
| Armed powers under No First Use, pledges, a renunciation in year 20 | 25 (39) | 45 (48) | 55 (58) | 71 (73) | 73 (73) | 73 (73) | 73 (73) | 3 |
| Warfighting doctrines and a strategic first use every 8 years | 17 (11) | 4 (9) | 8 (14) | 6 (13) | 5 (10) | 7 (13) | 9 (15) | 0 |
| A save seeded 40 years after the first device, no use | 55 (55) | 55 (55) | 55 (55) | 55 (55) | 55 (55) | 55 (55) | 55 (55) | 0 |
| No First Use, pledges, arms control, and the NPT and CPPNM at UN authority 80 | 29 (51) | 56 (60) | 67 (70) | 82 (85) | 85 (85) | 85 (85) | 85 (85) | 3 |

Re-run with python3 scripts/analysis/nuclear_taboo_sim.py after any retune; every constant is read from nuclear_taboo_values.txt.

#### In-game checklist

1. A new game reaching its first warhead logs `TE_TABOO: born`, and the panel shows 20, Normalised.
2. An existing save already in the nuclear age wakes at its target, not 20: `TE_TABOO: seeded`.
3. Every country's journal shows Nuclear Weapons after the first warhead, and the monthly pulse does not visibly slow the game (compare month-ticks before and after the first warhead).
4. The status line opens with the taboo sentence, and its number matches the panel.
5. The breakdown tooltip's lines add up to the target line.
6. A strategic first strike's confirmation names the infamy and relations; the strike charges exactly them. A licensed retaliation says no infamy and charges none.
7. `TE_TABOO:` after a strike shows the shock, and the target falls by the ledger and the halved tradition.
8. The prestige tooltip lists The Burden of the Bomb at the burden the panel shows; restraint groups' At Home terms show "the arsenal itself".
9. The ceiling stepper lowers the ceiling, warheads retire monthly, the programme reads "held", and lifting the ceiling releases it the same click.
10. Dismantling a small arsenal completes, fires "The Last Warhead", applies the prestige and relations, and the entry stays active with the Resume decision shown.
11. `event te_debug_nuclear.3` option b (85) then d (step) fires the Strong band event to every country, once; running d again does not fire it again.
12. An AI great power in a high-taboo world with no rival trims its arsenal to a ceiling within a year.
13. Civil defence halves the "Enemy nuclear arsenal" war-support line.
14. An eroding band event offers an unarmed country with an amicable armed neighbour "Seek the shelter of a friendly nuclear power" (the option's `relations:root >= relations_threshold:amicable` has vanilla precedent — `common/objective_subgoals/00_subgoals_tutorial.txt:1201` uses the mirror form, `relations:root < relations_threshold:amicable` — so if the option never appears, suspect the friendly-power search before the syntax).
15. A treaty-disarmed or renounced country's weekly pulse logs no `remove_modifier` error for `nuclear_power`.
16. A band event reaching an armed country that lets it time out picks a valid armed option (the default_option in every band event is an unarmed-only option; the engine should fall back to the first valid one).
17. The arms-control article asks for a ceiling. In force, warheads above it retire and the programme reads "held". Leaving it with no other treaty logs `TE_TABOO: an arms-control treaty was left` for both parties; leaving it while a stricter one stands logs nothing.
18. A nuclear strike taken up by the docket and condemned moves the taboo up (the vote's result tooltip says so); a vetoed or failed condemnation moves it down.
19. The breakdown's UN line reads +0 until the UN exists with a convention (the NPT or CPPNM) in force, then rises with UN authority — the line itself (`nd_taboo_bd_un`) renders every time the breakdown does, whatever its value.
20. The Forces section's Warheads row reads "N (est. M) · treaty: C" when only a treaty (or a tighter treaty) binds, and the count alone at our own ceiling.
21. An AI in a high-taboo or burdened world proposes the arms-control article to an armed partner (the evaluation now reads its own country only). Two equal arsenals proposed an equal ceiling show no "We would give up more warheads than they would" line in the AI's acceptance tooltip (it would mean `scope:article` was lost reading the other party).
22. Renegotiating a treaty's ceiling upward (30 → 50) logs `TE_TABOO: an arms-control treaty was left`; if it does not, the engine keeps the old article reachable and upward renegotiation goes unbooked.
23. A revolution's winner in a country bound by an arms-control treaty: does the treaty pass to the winner? If not, the winner is booked a walk-out it didn't choose (it inherits `nd_treaty_ceiling`) — note which.
24. The monthly `TE_TABOO: score …` line in debug.log prints numbers, not raw `[SCOPE.ScriptValue(...)]` text (it runs from the ROOT-less global pulse).
25. A condemnation of the culprit for an unrelated grievance (e.g. a later war) books no nuclear verdict.
26. A civil war breaks out mid-dismantle, the government holds: the dismantling pauses, then resumes after the war. "The Last Warhead" counts only the warheads actually taken apart.
27. A minor-power renouncer sees the no-standing warning on Resume. An AI minor renouncer does not take it.
28. A country that dismantled its arsenal reads "We gave up the bomb of our own accord".
29. An armed country that lets a `.5` band event time out gets a valid armed option.
30. In a high-taboo world, an AI that was struck retaliates as readily as before.
31. An AI that cut its arsenal in half through a band event keeps that ceiling through its six-monthly reviews in peacetime.
32. The arms-control article's ceiling input tops out a quarter above the larger arsenal (at least 5). If it tops out at 5 whatever the arsenals, the engine binds neither pair of party scopes in `quantity_max_value` and the cap reads only one side.
33. With the condemn topic on cooldown (a condemnation voted within five years), a nuclear strike taken up by the docket still offers the appellant "Table a condemnation", whose requirement reads "…or this is a nuclear use". A war-of-aggression appeal in the same window does not.

### 0.12 Crisis rework, phase 1 (2026-10-28)

Built from `docs/superpowers/specs/2026-10-28-nuclear-crisis-rework-design.md` phase 1 (plan: `docs/superpowers/plans/2026-10-28-nuclear-crisis-rework-phase1.md`). None of it has run in a game; `docs/testing/nuclear-playtest.md` items 28–33 and its Self-checks table are the checks.

- **Survivors** (`nd_survivors_vs_saved` and its variants, `nuclear_deterrence_values.txt`): stockpile − min(exposed, K × the enemy's believed stockpile) × (1 − launch credit), exposed = stockpile × (1 − effective survivability ÷ 100), K = 1, +0.5 ICBMs, +0.5 Precision Guided Munitions. `nd_refresh_main_rival` (monthly, and before the AI's posture review) picks the main rival (the armed crisis opponent, else the plausible attacker believed to hold most warheads) and stores survivors against it four ways: at our readiness, at Heightened, at Heightened with no credit, and at the technology ceiling at Heightened with no credit. The panel's Forces section shows "First-strike survivors". `scripts/analysis/nuclear_survivors.py` mirrors the formula.
- **Crisis readers:** `nd_yp_answer` is +20 unarmed, else −25 × min(1, survivors ÷ 3), with survivors counted at three quarters for a Central target whose issuer is believed to hold more than its `nd_redundancy`; `nd_yp_issuer_exposure` (armed target: 0 while the issuer keeps 3 survivors, to −15 at 0); `nd_cd_vulnerability` ((50 − effective survivability) ÷ 5 for the more vulnerable armed party, at most 10). The AI's counter-threat (`.1.c`, `nd_survivors_crisis`), walk-away (`.20.c`, `nd_survivors_vs_attacker`, stored by its `immediate`), the government's order (`nuclear_incident.1.c`, `nd_survivors_vs_suspect`) and High Alert (`nd_survivors_main_r2`, against an armed crisis opponent) read survivors an effect stored, not a trigger's temporary scope: whether a script value sees a scope a trigger saved as temporary is unverified (`TE_SELF_CHECK nd_trigger_temp_scope`), and only the opening preview's answer lines and the AI's stake gate rest on it.
- **Launch authority:** credit 0.25 Delegation, 0.6 Launch on Warning, −0.05 per safeguards level; Automatic Retaliation lost its blanket −25. The AI's safeguards start at 1, +1 cautious, +1 restraint government (`nd_regime_is_restraint`), +1 Delegation or Launch on Warning, −1 militarist or Warfighting, −1 in deficit. Its authority goes fast only when vulnerable (`nd_ai_vulnerable_to_main_rival`) and hardening can't close the gap (`nd_ai_hardening_cannot_close`), and back to Central half the time once it isn't.
- **Risk** (§0.4): the halt chance's floor, ceilings, suspect, hotline and vulnerability terms; war exposure; the surcharge and commander weights; the government's launch under attack and its AI weights. Calibrated offline: eight-week Acute crisis, both at High Alert, either side launches: Central 2.5% (safeguards 3) and 4.2% (0), Delegation 4.7% (3), Launch on Warning 8.5% (3) and 27.3% (0); a war-year with an armed enemy 8.7%, 19.3% when it threatens either side; a peacetime armed-rival pair-year at Heightened under Delegation 0.067%.
- **Crisis subjects:** stakes (`nd_yp_stakes`, at most −40, the demands of `scope:nd_stakes_demander`, counted by goal type: the 2026-10-28 probe showed `is_target_of_wargoal` can't count states in a play), and since #1893 their mirror, the forfeit (`nd_yp_forfeit`, at most −20, the target's own goals the war concession would drop; §0.3, "Figures"). A goal to free or take a subject targets the subject, so since #1895 the stakes read those two types on the target's direct subjects (`nd_side_holds_goal_on_subject_of`); before, they read them on the target, missing a demand on its subjects and charging −10 for a goal to free the target itself. A play's reading is `TE_SELF_CHECK nd_play_subject_goal`; `nd_core_threatened_by` now also needs a state-taking goal, since in a war that trigger flags the capital under any country-level goal; the AI's stake gate (`nd_ai_stakes_block`, line 40); co-belligerent cover (§0.5); proliferation needs a target believed unarmed.
- **Observer:** a `type=crisis_acute` record once per crisis; the report counts use per Acute crisis, near misses and launches nobody meant.

### 0.13 Crisis rework, phase 2 (2026-10-28)

Built from the rework spec's phase 2 (plan: `docs/superpowers/plans/2026-10-28-nuclear-crisis-rework-phase2.md`), after two engine probes (spec §12). Not run in a game; `docs/testing/nuclear-playtest.md` items 36–40.

- **The Suez concession** (`nd_crisis_concede_war`, `nd_crisis_drop_goals`): yielding costs 15 war support in each war the two fight on opposite sides. In each, the target drops every goal it holds itself against the other side (issuer or protégé), and every goal to liberate or take one of the other side's direct subjects, whose target is the subject (`targets_enemy_subject`), whether or not it leads its side (`nd_holds_any_goal_against`, `war_participant_has_war_goal_of_type_against`). Its allies keep theirs: a country gives up only what it holds, so a leader's yield doesn't strip its allies' goals and an ally's yield doesn't strip its leader's (owner, 2026-11-18). Before, only a war leader's yield dropped goals, meant for its whole side, and a co-belligerent's cost only war support (phase 2 final review). `remove_war_goal = { who = <country> type = <type> }` takes that holder's first goal of the type, whatever it targets (in game, 2026-11-18), so `nd_crisis_strike_goals` names the yielder and repeats the call, at most 30 times, while a goal against the other side is left; same-type goals against third countries that come first go too, as the tooltip says. The trigger reads every war while the call acts in one, so a holder that also fights the other side in another war gets one call per type in each war rather than the loop, which could strip every goal of the type without reaching the one in the other war. The drop sits behind a click-only marker (`nd_crisis_drop_click`), since the yield's tooltip walks its hidden effects every frame. Until 2026-11-18 one call per type named only the leader, which removed the wrong goal or none (France kept its goal against the United States). A once-a-game `TE_SELF_CHECK nd_suez_goals`, read a day later in hidden `nuclear_crisis.25`, which names both countries and re-arms if the war has ended.
- **Dispute 6** (`nd_dispute_peacetime_strike_by`): the target struck us or a country we cover outside a war in the last 24 months; `nd_record_nuclear_use` sets `nd_peacetime_struck_by` (730 days) on the struck country, but not on a first striker that the victim answered (§8.5's "an exchange between us" read as the struck side's grievance only; final review). Classified after a guarantee; the concession pays reparations and opens custody to inspection with the Custody Inspections modifier, which settles the grievance; so does paying in `.27`; a war turns it into dispute 2. Honor after a peacetime strike on a protégé now opens its crisis (`nd_has_crisis_dispute_with`). A crisis the strike itself ended (outcome 7) leaves the issuer's 24-month cooldown on the striker, so `nd_crisis_cooldown_clear` waives it while the record stands and the last outcome is still 7.
- **Claims** (`nd_record_claim`, in `nuclear_first_strike` before `nuclear_weapon_events.1`): once per strike, first uses only; true after an unordered launch, false under **Disavow our strikes** (Posture, ops 70/71, `nd_disavow_strikes`; owner, 2026-10-28) or an AI lie after a strike on a country believed armed (`nd_ai_lies_value`: 15, ×2 aggressive, ×1.5 Ruthless or Grifter, ×0.25 Honorable, ×0.5 Direct, ×0.5 from a taboo of 50). The victim keeps `nd_claim_by`, `_true`, `_id`, and the strike's count (`nd_last_striker`, `nd_struck_count`, 30 days) and claim (`nd_strike_claim_id`, 30 days, 0 for none), which `nd_strike_carries_claim` matches so a later strike that made no claim does not read as the old one. The body runs behind a click-only marker, since the strike action's confirmation box walks the hit branch.
- **The victim's answer**: `.1` shows the claim; option k accepts it, holds back and demands reparations (`.27`, the launcher pays or refuses), once per claim (`nd_claim_accepted` holds the claim id) and not where absorbing is hidden (Automatic Retaliation answering). An AI rolls belief once per claim (`nd_claim_belief_value`).
- **Not built from spec §5.4**: accepting while "answering with one warhead" (only holding back is offered; the existing one-warhead answer stays separate); and a truth event after a strike that made no claim (plan E6: the truth answers a claim). The AI's lie limited to a single warhead came with phase 3's salvos (§0.14): a salvo's claim is decided once after its last warhead and counts them all, the victim's belief roll follows it in `.1`, and the AI lies only when one warhead landed.
- **The truth** (`nd_claim_schedule_truth`): `.28` (true; a reconciliation option if it was rejected) or `.29` (false; the launcher's `.30` pays −20 credibility, taboo-scaled infamy (`nd_taboo_infamy_threat`), −50 relations and a `nd_false_claims` mark), 180–545 days later, 90–270 with intel tier 1 in the launcher.
- **Observer**: `type=claim`, `claim_belief`, `claim_truth` records; the report counts them.

### 0.14 Crisis rework, phase 3: the exchange (2026-10-28)

Built from the rework spec's phase 3 (§6, §9, §10, §14.3–§14.5; plan: `docs/superpowers/plans/2026-10-28-nuclear-crisis-rework-phase3.md`). Not run in a game; `docs/testing/nuclear-playtest.md` items 41–46 and the `nd_salvo_count` and `nd_salvo_targets` self-checks.

- **The salvo** (`nd_order_salvo`, `nuclear_deterrence_effects.txt`): several warheads at one enemy by mission, Cities (1), Forces (2) or Leadership (3), behind a click-only marker and `nd_can_order_salvo` (armed, assembled, `nd_planner_candidate`, doctrine, pledge, Rules of War, `nd_command_intact`). `while = { count = nd_salvo_count_value }` fires the count fixed before the first warhead; each is rolled as the strike action's (`nuclear_strike_success_chance`). Warheads spread by marks (`nd_salvo_target` on each state aimed at): an `ordered_*` position is a literal, so each pick is position 0 among the unmarked states, then among all. Forces aims at a state with a military target (`nd_state_has_military_target`), else the capital's region, else the capital, and does `nd_counterforce_strike_damage` (2.5% killed, devastation 25, the aftermath modifier); Leadership takes the capital with the first warhead and every second one, and puts the others one each on other states (`nd_salvo_pick_command_site`: a military target first, then the capital's region, then any state in reach; the capital once none is left; owner, 2026-11-19, not all of a government sits in its capital). The city and counterforce strikes share `nuclear_strike_attribute`.
- **Not through `nd_launch_or_intercept`** (ruling; spec §6.1 said the order goes through its dispatch): that effect is the incident path, and it marks a launch as nobody's order (`nd_incident_launch_*`, `nd_last_launch_kind`), which the claim and the strike events read. An ordered salvo saves the strike scopes itself.
- **The aftermath**, once a salvo: the victim's redundancy is read before the loop; if anything landed, `scope:target_state` is put back on a state a warhead hit (the capital first, `nd_salvo_hit_capital`, else `nd_salvo_hit_state`; final review: the loop leaves it on the last state aimed at, which that warhead may have missed, and the events, notifications, `.15` and the UN subjects read it), then counterforce, decapitation, the claim, the record, the victim's 30-day summary (`nd_salvo_seen_by`, `_landed`, `_destroyed`, `_mission`) and `.1`, the attacker's `.2`, `.17` and `.15`, `nd_record_nuclear_use`, and last a Launch on Warning victim's first fire. That fire comes after the attacker's record and events (ruling): its hits would make the attacker's own salvo read as an answer to it (`nd_was_struck_by`), waiving the attacker's pledge and peacetime records, and `nuclear_response_strike` re-saves the scopes the events read. Nothing landed: the failed strike's −10 relations, 5 infamy and `.3`/`.4`. A single strike clears `nd_salvo_seen_by` before its `.1`, so it never reads as an old salvo.
- **Counterforce** (`nd_salvo_counterforce`, only on an armed victim): `nd_counterforce_destroyed_raw` = min(exposed, K × Forces warheads landed) × (1 − credit), floored, then rounded up with the chance of its fraction (`nd_cf_round_up_chance`), never more than the stockpile. Under Launch on Warning `nd_counterforce_saved_raw` (the credit's share, read before the destroyed warheads leave the stockpile, so it is of the arsenal the salvo met), rounded and at most three, fire back through `nuclear_response_strike` when `nd_retaliation_permitted` allows, recorded as the victim's use; the rest stay. K stays 1, +0.5 ICBMs, +0.5 Precision Guided Munitions (owner, 2026-10-28, checked here). Warheads left after a Forces salvo landing half as many as the victim holds, Central Authorization (`scripts/analysis/nuclear_survivors.py`):

| Warheads | Effective survivability | K 1 | K 1.5 | K 2 |
|---|---|---|---|---|
| 5 | 0 | 2.5 | 1.2 | 0 |
| 5 | 40 | 2.5 | 2 | 2 |
| 5 | 72 | 3.6 | 3.6 | 3.6 |
| 10 | 0 | 5 | 2.5 | 0 |
| 10 | 40 | 5 | 4 | 4 |
| 10 | 72 | 7.2 | 7.2 | 7.2 |
| 20 | 0 | 10 | 5 | 0 |
| 20 | 40 | 10 | 8 | 8 |
| 20 | 72 | 14.4 | 14.4 | 14.4 |

  One warhead destroys at most two of twenty, an unhardened small arsenal can be disarmed, and a force at the hardening ceiling keeps nearly three quarters at any K: exposure, not K, decides. K matters only against an unhardened force, where the full 2 of a power with both technologies disarms it with half as many warheads.
- **Decapitation** (`nd_salvo_decapitation`): only against an armed country under Central Authorization (`nd_authority_central` also holds for a country that never set an authority, so the aftermath adds `nd_is_armed`), chance `nd_decapitation_chance_value` = max(0, 1 − (R ÷ L)²) for L warheads on the command (`nd_salvo_command_landed`: the capital's, from any salvo, and every Leadership warhead that lands, owner 2026-11-19), R the redundancy before the salvo (owner, 2026-11-19; until then (L − R) ÷ (L + R), at most 72% from 25 warheads on any power with both technologies). R (`nd_redundancy`) is 1 + stockpile ÷ 10 + `nd_redundancy_command` (+2 Satellite Communications, +1 Mainframe Computers, survivability ÷ 20, `sr_mod_bunker_redundancy`: +2 a staffed Nuclear Command Center level, at most +6) + (command reliability − 50) ÷ 10, never below 1; `nd_redundancy_believed`, the AI's, puts the believed stockpile in place of the true one and leaves reliability out. The player reads it as the Command Redundancy concept (`concept_command_redundancy`), which the Leadership, Command Reliability and Survivability tooltips and both Command Center tooltips link. Cut off: `nd_decapitated` for 13, 20 or 27 days, `nd_pending_retaliation` = the attacker and `nd_restored_from_decapitation` (60 days). `nd_command_intact` gates every ordered launch: `nd_retaliation_permitted`, both strike actions, both dispatchers, `nuclear_crisis.4.g`, `.7.a`, `.20.b`, `.24.b` and `.22`, `nuclear_incident.1.c` and `.50.c`, and the salvo. Only Central is ever cut off and every launch it makes is ordered, so no unordered path changes; a cut-off country can't change its launch authority either (`nd_can_set_authority` and the AI's review read `nd_command_intact`), or a new authority's unordered launch would be narrated and then refused by the dispatchers. Accepting a claim (`.1.k`) drops `nd_pending_retaliation`: holding the answer back includes the one the decapitation kept. `.1` offers `.1.cut_off` (the default; absorbing and mating are hidden), and the victim's text puts a salvo's variants first, each with a `_claim` twin that adds the hotline sentence (`$nuclear_weapon_events.1.claim_word$`); the attacker's `.2` says whether the government went silent (`.2.d_salvo_cut_off`) or held (`.2.d_salvo_leadership`), and the weekly block sends `.24` once the command is back, titled "Command Restored" while `nd_restored_from_decapitation` holds (removed in its `after`).
- **The record** (`nd_salvo_record_use`, owner 2026-10-28): the single strike's UN entries, infamy, world relations and taboo knock, each × √(warheads landed) (`nd_salvo_*` values, `te_set_sqrt`), once. `nd_taboo_note_use_scaled` takes the scale; the clock of quiet years falls once.
- **The claim** (H9): `nd_record_claim` runs once after the salvo; `nd_struck_count` adds `nd_strike_landed_count_value` (the salvo's landed warheads, 1 for a single strike), and the AI lies only when that is 1.
- **The Strike section** (`te_nuclear_sec_strike`, ops 72–79 on `nd_posture_sgui`): shown while armed with an enemy picked (`nd_plan_shown_sgui`). The enemy is the `nd_plan_index`-th country in `every_country` order that `nd_planner_candidate` accepts (`nd_plan_refresh`: a counting pass that wraps the index, then a picking pass; weekly for a human and on the target stepper's two ops), named through `nd_plan_enemy_sgui`. Order sends the Launch Order, `nuclear_weapon_events.31`: Launch shows the single strike's first-use or answer cost and how the square root scales it, and re-checks `nd_can_order_salvo`; Stand down is the default. Every planner op runs behind a click-only marker (`nd_plan_click`). A single city stays `nuke_diplo_action` (spec §6.1's fallback: the panel lists no states).
- **The AI** (`nuke_diplo_action`'s `accept_effect`, `nd_ai_salvo_*` values, owner 2026-10-28): Leadership (3) against an enemy believed armed under Central when its spare warheads × `nd_ai_capital_hit_share` exceed the enemy's `nd_redundancy_believed`; Forces (2) at Flexible First Use or above against an enemy believed armed; else the single strike. Spare keeps a third, at least one; Forces size ⌈believed ÷ K⌉, Leadership ⌈2R ÷ capital hit share⌉ (final review: plan H14's ⌈2R⌉ expected fewer than R on the capital when the hit share is under a half), each within the spare. A salvo needs a warhead to spare.
- **Self-checks** (`nd_salvo_targets_self_check`, final review): `nd_salvo_count`, once, at the first salvo ordered with two or more warheads, any mission, gated on the count rather than the warheads fired so a short loop reports BROKEN, and reachable by the AI's Forces and Leadership salvos; `nd_salvo_targets`, once, with its own flag, at the first Cities salvo that fired two or more on a victim of two states or more (a player's: the AI orders no Cities salvo), whether the marks spread the warheads. `.15` reads the salvo summary too (`.15.d_salvo`).
- **Observer**: `type=salvo` (mission, size, landed), `counterforce` (destroyed), `fire_first` (fired), `decapitation` (result, and since 2026-11-19 landed, r and chance) records; `nuclear_observer_report.py` counts salvos by mission, warheads landed, warheads destroyed, warheads fired first and decapitations.

### 0.15 Crisis rework, phase 4a: range (2026-10-28)

Built from the rework spec's §7 and §14.6 (plan: `docs/superpowers/plans/2026-10-28-nuclear-crisis-rework-phase4a.md`; phase 4 split in two, 4b being the new disputes and trades of §8.5–§8.6). Not run in a game; `docs/testing/nuclear-playtest.md` items 47–52 and the `nd_reach` self-check.

- **Nuclear Basing** (`common/treaty_articles/125_nuclear_basing.txt`): a directed article, the source (guest) stationing its weapons in the target (host). Guest pays maintenance; the host's leverage line sits on the host; once per side; not in a direct subject of ours (its states are already in reach), not at war, relations not Poor; kept while the guest is believed armed and the two are at peace. It counts for the host as a ready guarantee at full weight (`nd_has_armed_guarantor_against`, `nd_has_ready_guarantor_against`) and licenses the guest's answer when the host is struck (`nd_covered_country_struck_by`); not yet a dispute 3 subject or a `.20` guarantor (4b). The AI guest offers it next to a rival of its own; the AI host weighs an armed rival, its own arsenal and the taboo. Since 2026-12-01 either side's acceptance stops at +10 (`nd_ai_basing_cap`), so a deployment can't pay for hefty concessions. `nd_hosts_weapons_of = { GUEST }` (host scope) is the host test; a guest walks its hosts with `every_scope_treaty = { every_scope_article = { limit = { has_type = nuclear_basing source_country = <guest> } target_country = { … } } }`.
- **Reach** (`nd_reach_refresh`, weekly first thing in `nd_weekly_update`, and a day after an article starts or ends through hidden `nuclear_weapon_events.32`, since article hooks run in treaty-article scope where variable reads fail; the end hooks guard `scope:article_options` with `?=` and also name both parties, as the monetary articles do): an armed country without ICBMs keeps `nd_reach`, a list of countries rebuilt from scratch: every country strategically adjacent (`has_strategic_adjacency`: land and sea-coast neighbors and war-goal adjacency, probed; military access too, per the 1.14.5 engine docs, unprobed) to us, to a direct subject of ours or to a host, and every owner of a state in a strategic region where we, a subject or a host holds a state. Delivery comes from the arsenal, not a technology. `nd_state_in_reach_of = { COUNTRY }` (state scope): ICBMs reach everything, the list its countries, Advanced Submarine Technology every coastal state. `nd_reaches_country = { TARGET }` is the same per country, without walking states. Both also read our own `has_strategic_adjacency` live (final review), so a war begun mid-week brings its war-goal adjacency at once. War-goal adjacency makes nearly every enemy reachable in a war, so range bites mostly in peacetime crises and against distant enemies of a war's allies. **Military access out since 2026-12-01** (the owner's ask: it made basing worth little): peacetime adjacency is `is_adjacent_to_state` / `is_adjacent_to_country`, and `has_strategic_adjacency` is read only against a country the base is at war or in a play with (`nd_base_adjacent_to_state`, `nd_base_adjacent_to_country`). **Per state since 2026-11-30** (the owner's ask): the list holds states, `nd_reach_states`, with `nd_reach` their owners; a country next to us or sharing a region is in reach only in the states next to us or in the region (nuclear.md § Range).
- **Its readers:** both strike actions (`possible` with `nd_tt_in_reach`, `second_state_trigger`; `will_select_as_second_state` sees the state alone, so it is unchanged), both dispatchers, every salvo pick (`nd_salvo_aim_here`; a warhead flies only once aimed, `nd_salvo_aimed`, so a salvo with nothing in reach stops), the `.1`/`.11`/`.24` answers, Launch on Warning's fire-first, the guarantor's `.22`, `nd_retaliation_permitted`, `nd_planner_candidate`, `nd_ai_nuclear_use_justified`, and every ordered-launch option phase 3 gated on the command (`nuclear_crisis.4.g`, `.7.a`, `.20.b`, `.24.b`, `nuclear_incident.1.c`, `.50.c`). A test scans every `ordered_`/`random_scope_state` that aims a warhead in the deterrence effects and the weapon and crisis events. Leadership needs the capital in reach (`nd_leadership_in_reach`): the mission row greys, the order refuses it, the AI never picks it. An unordered launch at a country out of reach is caught in `nd_launch_or_intercept` before an exchange opens or a strike is dispatched, and takes the intercepted branch: recorded and narrated as a recall (`action=out_of_reach`). The target's counter-threat (`nuclear_crisis.1.c`) needs reach too. `nd_plausible_attacker_of` and `nd_faces_retaliation_from` are unchanged: the reach list comes from the true arsenal, and the AI's fear of an answer reads belief.
- **Follow-through reason 8:** a threat from a country that can't reach its target is a bluff (−25, the `>= 5` band), classified after No First Use and the law, before 1 (`nd_tt_open_bluff_reach` in the preview, `nd_ft_reason_8`). `nd_threat_backed` and `nd_threat_uncertain` read reach, so the AI never opens a public crisis on a bluff, and `nuclear_crisis.2.a` (going public after a rejected warning) has no AI weight while the follow-through is a bluff (reasons 5–8; final review).
- **Warning time** (§7.4): `nd_based_near` (an armed country's list of the armed guests whose host `is_adjacent_to_country` it, weekly) takes 10 from effective survivability against a listed guest, never below zero. Penalties `nd_warning_penalty_saved/_issuer/_target` and five exposure variants (our readiness, Heightened and the ceiling at Heightened against the saved enemy; our readiness against the issuer and the target) feed every survivors value, both counterforce values and the panel's main-rival exposure. A neighbor's own arsenal doesn't count, only basing. `scripts/analysis/nuclear_survivors.py` mirrors it (`based_near`).
- **A host's accidents** (§14.6, owner 2026-10-28): with any host, a third of a guest's bomber and silo accidents (kinds 1, 2) fall in a random host's random incorporated state (`nd_accident_site_abroad`, `nd_accident_abroad`), contamination there. The guest's `.30` names the host (`_abroad` texts), can't be concealed, and is never read as an attack by its own Automatic Retaliation. A lost warhead stays off the guest's stockpile: no custody risk. The host gets `nuclear_incident.31`: order the weapons out (leaves the whole treaty holding the article; the tooltip says so), protest (−30 relations, the default) or say nothing (+10 relations with the guest, −3 legitimacy, decaying). Ordering them out applies no break penalties, even inside vanilla's five-year binding period: script `withdraw` applies them only with `apply_break_penalties = yes` (engine docs: optional, default no), and the tooltip says so; that `withdraw` is honored inside the binding period is play-test item 53.
- **The panel:** a Reach row in Forces after Survivors, while armed without ICBMs: the count, "and coasts" with submarines, the hover listing the countries, each host marked.
- **What 4b consumes:** the article type and the host walk; `nd_reach` and `nd_reaches_country` for a deployment dispute's "reach"; "next to us" is `is_adjacent_to_country`, as in warning time.

### 0.16 Crisis rework, phase 4b: four new disputes (2026-10-28)

Built from the rework spec's §8.5 codes 7–10 and §9 (plan: `docs/superpowers/plans/2026-10-28-nuclear-crisis-rework-phase4b.md`). Trades (§8.6, outcome 11) came in 4c (§0.17). None of it has been run in a game. The play-test list has items 55–60 and the `nd_concession_<N>` self-check.

- **Classification order** is 2, 1, 3, 6, 4, 7, 8, 9, 10, then 5 as the `else`. `test_nuclear_disputes.py` holds the codes in one table (`DISPUTES`). It checks that every dispatcher names every code: the classifier and the preview in order, the weekly revalidation, the yield and its lines, the six custom loc blocks, the eligibility OR, the defensive codes, the AI's warning, and the two prose lists. A dispatcher without a code falls back silently to the alert's texts and concession, so a new code goes into the table first.
- **Deployment (7).** The trigger reads the target's `nuclear_basing` and `nuclear_guarantee` articles live: those whose source is the target and whose target `is_adjacent_to_country` us, not us ourselves. It also reads either Missile Defense method in a state next to ours (`nd_state_has_missile_defense`). The concession leaves exactly those treaties, whole and with no break penalty. It switches the missile defense to `pm_no_missile_defense` (`nd_missile_defense_off`) and sets `nd_crisis_deploy_bar` (the issuer, 3,650 days). It also drops the target from our `nd_based_near` at once and rebuilds its reach a day later. The bar has three readers: both articles' `can_ratify` (`nd_tt_deploy_barred`), and `nd_deploy_bar_enforce` in `nd_weekly_update`, which switches missile defense next to the barred country off again, since a production method has no script gate.
  - **Not counted:** an overlord's umbrella. Every armed overlord's subjects are under it by default, and the AI's `will_break` restores a withdrawal at once.
- **Claims (8).** The test is the claimer's `has_claim` against each region where we hold an incorporated state, as the decentralized-claims sweep does, not `has_claim_by`. The concession is `remove_claim` on those regions, so a region shared with a third country loses the claim on all of it, and the texts say so. There is no bar: nothing lets a country claim a neighbor's land at will. So the dispute ends with no winner (outcome 10) when no claim is left.
- **Covert operations (9).** The dispute reads our own `iw_known_ops` records naming the target as attacker, Counterintelligence Support aside. A record goes with its operation, so it means running and caught. The concession calls `nd_crisis_end_known_op` once per hostile type (17), with `remove_diplomatic_pact` then `covert_op_destroy`. It never walks `iw_ops`, the list `covert_op_destroy` changes. It then sets `nd_crisis_covert_bar`, which each hostile action's `possible` reads (`nd_tt_covert_conceded`). Operations we haven't caught go on.
- **Orbital weapons (10).** The battlestation gives every state its owner holds nuclear defense, which is the spec's "design pass": the dispute is the construction site. The concession removes the site and zeroes `orbital_battlestation_progress_var`, in the order of `generic_wonder_construction_base`'s own completion. It then sets `nd_crisis_orbital_freeze`, read by the site's `possible` (`nd_tt_orbital_frozen`). Finished levels stay.
- **Native closes.** A war between the two turns codes 7–10 into dispute 2. Code 8 ends with outcome 10 when no claim is left. Codes 7, 9 and 10 run on when the target pulls back itself, because it could start again at once. As with the alert, what the issuer demands is the concession and its bar.
- **Bars** are timed variables holding the issuer. A revolution's winner inherits variables, not modifiers, and a timed variable needs no Nation tab row. A second concession to another issuer overwrites the first. A war between the two ends all three (`nd_crisis_bars_void_in_war`, weekly, before the enforcement). A player whose missile defense the enforcement switches off is told (`nd_deploy_bar_enforced`). The script-created guarantees, the proliferation offer (`nd_proliferation_guarantee_candidate`) and the Budapest offer (`nd_bp_guarantor_valid`), read the deployment bar too: whether `create_treaty` runs `can_ratify` is untested. The covert concession acts on the record alone: it removes the pact if one is left, then `covert_op_destroy` and `covert_watch_forget`. A record whose pact already ended goes too.
- **The AI.** It warns over codes 7, 8 and 9 only against a rival, and never as a cautious ruler. It warns over code 10 only as a great power against a rival, or a country it is antagonistic, belligerent or domineering toward. All four licences need two more things. First, no dispute that classifies first (`nd_dispute_weightier_than_7`, and for code 10 none of 7–9), since the crisis would then be about that, past its own licence. Second, a threat that is backed or uncertain: under an Existential or No First Use doctrine all four are bluffs, since none threatens survival, so such an AI never opens one. The taboo damps all four, and none gets a `propose_score` bonus. Codes 7, 8 and 9 are defensive (`nd_crisis_issuer_is_defensive`); code 10 is not. None has a stakes part. An AI target never concedes code 7 when conceding would end a treaty that holds an alliance or a defensive pact (`nd_concession_costs_an_alliance`, `factor = 0` in `nuclear_crisis.1.a` and `.5.a`). A site on its Paused method isn't a dispute.
- **Self-check:** `nd_crisis_concession_check_schedule` fires hidden `nuclear_crisis.26` a day after a yield over 7–10, once a game per code. It runs only when the dispute held at the yield, before the concession. It logs `TE_SELF_CHECK OK|BROKEN nd_concession_<N>`.

### 0.17 Crisis rework, phase 4c: trades (2026-10-29)

Built from the rework spec's §8.6 (plan: `docs/superpowers/plans/2026-10-28-nuclear-crisis-rework-phase4c.md`, rulings R1–R7). None of it has been run in a game. The play-test list has items 61–64 and the `nd_trade_<N>` self-check.

- **What trades.** Only the same-code mirrors: in a crisis over deployment, claims, covert operations or orbital weapons (7–10), either side may offer its own concession of the same kind while the other holds that same grievance against it, the dispute itself still holding (`nd_crisis_trade_holds`, both directions). Neither side may hold that kind's ten-year bar from an earlier crisis: a bar holds one country, so the trade's bar would overwrite one held against a third country and free its holder at a moment of its choosing (final review). A trade is a base for a base, a claim for a claim, operations for operations, a site for a site. The spec's "stand-down for a stand-down" is outcome 3, already built. Its "freeze for a freeze" is read as code 10's: a proliferation dispute's target is unarmed and its issuer armed, so code 4 has nothing to mirror. Codes 1–3 and 6 have no matching concession. `test_nuclear_disputes.py` checks that every code in `DISPUTES` is either in `TRADES` or in `NO_TRADE`.
- **The offer is talks with terms.** `nd_crisis_act_offer_trade` (op 6 under Our Moves, or the issuer's deadline option `nuclear_crisis.4.h`) sets the issuer's `nd_crisis_talks` and sends `nuclear_crisis.8` with the token. Pressure pauses and the danger eases while it waits, as for a stand-down. A refusal, or the timeout, is `nd_crisis_act_refuse_trade`, which closes talks as a refused stand-down does (`nd_crisis_talks_refused`), so giving something up takes a click. One proposal waits at a time (`nd_crisis_no_proposal_pending`).
- **Accepting** re-reads both halves, since an offer can go stale before its answer. While both hold, `nd_crisis_trade_halves` runs the target's existing concession (`nd_crisis_concede_<what>`), swaps `scope:nd_issuer` and `scope:nd_target` (`nd_crisis_swap_parties`), runs the issuer's, and swaps back before `nd_crisis_close = { OUTCOME = 11 }`. A stale offer lapses as a refusal: no concession runs, and the crisis goes on. Each concession bars its giver for ten years, as a yield does, so both sides are barred.
- **Outcome 11:** +5 credibility each, no climb-down, no pledge, no stand-down, no taboo ledger points; the issuer's cooldown as usual. The outcome notice and the panel's Outcomes table name it ("A Bargain Struck"; the Trade row, shown only in a crisis that can trade).
- **The AI.** It offers only as the issuer, at its deadline: base 2, +3 at danger 40 or more, +2 cautious. It never offers when it would give more than it gets, end an alliance of its own, or be refused by the AI's own rule applied to the other side, since a refused deadline offer spends the deadline. An AI target never offers, so between two AIs a trade arises only at the issuer's deadline. It accepts on the spec's rule. As the target it accepts at pressure 40, the line where it starts to yield (`nd_ai_concession_line`). As the issuer it accepts at danger 40 (`nd_ai_trade_danger_line`), and only once its threat is 8 weeks old (`nd_ai_trade_min_weeks`, a public ultimatum's first deadline): a public ultimatum opens near danger 40, so danger alone let a human target trade out in the first week, as accepting at low pressure would have. Either way it accepts only if it gives no more than it gets and its own half ends no alliance (`nd_trade_costs_us_an_alliance`). Size is one number, `nd_trade_balance_value`, what the target gives less what the issuer gives, on §8.2's scale. A basing or guarantee treaty counts 10, like a state, and a missile-defense state 4, a lesser goal. A claimed incorporated state counts 10, a caught operation 4 and an active site 10. Within codes 8–10 only the counts matter.
- **Self-check:** `nd_crisis_trade_check_schedule` fires hidden `nuclear_crisis.27` a day after the first trade of each code, which logs `TE_SELF_CHECK OK|BROKEN nd_trade_<N>`. The BROKEN line names the half that survived and, for the matching half, whether the swap took (`nd_tc_swap`, set between the swaps). The accept logs `type=trade` with `balance=`, since the code-7 treaty count rests on `every_scope_treaty` in a script value.

### 0.18 Delivery and survivability, phase 1: the model and the display (2026-11-20)

Built from the delivery spec's §3 and §5.2 (`docs/superpowers/specs/2026-11-20-nuclear-delivery-and-survivability-design.md`; plan: `docs/superpowers/plans/2026-11-20-nuclear-delivery-phase1.md`, Tasks 1–4, decisions D1–D9). Not run in a game; the play-test list has the `nd_icbm_force_sum` self-check and the display's checks. PR 1a, the model (D1–D9), is the first half below; PR 1b, the display (D10–D18, Tasks 5–9), the second.

- **One trigger per delivery leg** (D2, D3). `nd_fields_icbms` and `nd_fields_missile_submarines` (country scope) answer "does this country have that leg?" for every reader: the three reach triggers and the weekly reach rebuild, Launch on Warning and Automatic Retaliation, the survivability factors, the ICBM force, the incident unit and the silo explosion, the Delivery and Defence line and the Reach row. In phase 1 they read the technologies; submarines also need a coastal state, which fixes a landlocked armed country reaching every coast and counting the submarine factor. `test_nuclear_delivery.py` fails on any other read of `ICBMs` or `advanced_submarine_technology` unless its allowlist names the site and why it is knowledge, not hardware (a Major Power's programme standing, tech spread, the AI probe, the old submarine's obsolescence, the naval AI, the generated theft and research-commons files).
- **Survivability as a product** (D4). Five factors, `nd_exposure_factor_bombers` 0.75, `_radar` 0.80, `_icbms` 0.70, `_submarines` 0.50, `_missile_defense` 0.85, each 1 while its part isn't held; `nd_survivability_exposed_share` is their product and `nd_survivability_target` 100 × (1 − it). It replaces `nd_survivability_cap` at every reader, with no `max`. The value `nd_exposed_warheads_ceiling_r2` (and `_vs_saved`) became `_target_r2`, `nd_survivors_ceiling_bare_r2_vs_saved` `_target_`, `nd_display_survivability_cap` `_target`; the stored `nd_survivors_main_ceiling_bare_r2` keeps its name. A save above its new target settles through the existing step.
- **Precision weapons** (D5, D7). `country_nd_k_ratio_add` and `country_nd_silo_penetration_add` (script-only numbers, `nuclear_program_modifier_types.txt`); Precision Guided Munitions carries +0.5 and +0.15. `nd_k_ratio` is 1 + the first's sum. `nd_accuracy_mult_saved` / `_issuer` / `_target` are (0.70 + the enemy's penetration) ÷ 0.70 while we field ICBMs and the enemy has any, else 1; each of the five `_vs_` exposure values multiplies its exposed share by its scope's factor after the warning penalty and holds it at 1 or less, and the salvo's counterforce gets it through `nd_exposed_warheads_vs_saved`. A full triad with missile defense goes from 17.9 % to 21.7 % exposed, silos without submarines from 35.7 % to 43.4 %.
- **The ICBM force** (D6). `nd_icbm_force` (+0.5 nuclear attack success, moved off the `ICBMs` technology, and +0.5 counterforce ratio) is declared on `je_nuclear_program` with `nd_icbm_force_value` (1 while `nd_fields_icbms`), not gated on a posture. Whether a script-only number in a declared modifier reaches a `modifier:` read is the one unprobed fact: the readiness levels' attack success already rested on it. Self-check `nd_icbm_force_sum` (`nd_icbm_force_selfcheck`, from the entry's weekly pulse rather than the plan's hidden event: the same once-a-game line with less wiring) reads it on a country's third weekly pulse in a row with ICBMs and unchanged precision weapons, against the force's figure plus the technology's, with `scaling_live` as the control. The fallback is one switch: `nd_icbm_force_declared_reads` (`always = yes`) to `always = no`, and `nd_k_ratio`, `nuclear_strike_attack_rating` and `nuclear_program_display_attack_rating` add `nd_icbm_force_k_ratio` / `_attack_success` from the trigger; the declaration then reads 0, so nothing counts twice.
- **The world's view** (D8, D9; owner call 13). `nd_seen_stockpile` (the shown estimate, 0 until seeded), `nd_seen_survivability` (the target), `nd_seen_launch_credit` (`nd_launch_credit_unguarded`: the authority's credit before safeguards), `nd_seen_readiness_factor_saved` / `_target` (Heightened, or the country's readiness factor, `nd_readiness_survivability_factor`, while it is in a crisis with the observer, `nd_seen_in_crisis_with`), and from them `nd_seen_exposed_warheads_vs_*` and `nd_seen_survivors_vs_saved` / `_vs_target`, at the country observed. The target's pressure part for the issuer's exposure (`nd_yp_issuer_exposure_value`) and the opening preview's survivable line read the seen survivors; `nd_redundancy_believed` reads `nd_seen_stockpile` and `nd_redundancy_command_seen` (the command's public terms, `nd_redundancy_command_public`, and the target ÷ 20). A side's own survivors stay true. The AI's Leadership thresholds rose with it: an enemy's command now counts at least the bombers' 25 ÷ 20. The preview's two lines and the pressure line say what they assume; the shared `nd_tt_worlds_view` hover and every displayed range come with PR 1b. `TestWorldsView` walks each seen value through script values and triggers and fails on a read of the true state outside the crisis gate.
- **What phase 2 consumes:** the two triggers, whose bodies swap to the fielded variables; `nd_icbm_force_value`, which already reads the trigger; the seen family, to which fielded legs add nothing new since they are public.

**The display (PR 1b).** Every value a decision in spec §5.3 rests on is now shown where the decision is made, except the rows that need the projects (the Focus, others' delivery), which phase 2 brings.

- **Forces** (D18, §5.4). The survivability target's hover gives the chain: each part's factor or what it lacks (`nd_display_exposure_factor_*`), the share left exposed, the target and the floor. It sits in the target line's hover, not the bar's, which was at 473 of `long_tooltip_audit`'s 500 characters; a new Target and floor row under the bar prints both with the same hover. A Launch credit row follows Survivors (`nd_display_launch_credit`; the authority's credit, what safeguards take, `nd_launch_credit_safeguards_cut` a level). The Survivors hover breaks the rival's reach into the world's estimate of its warheads times its counterforce ratio and the ratio's parts, with a silo line while its precision weapons multiply our exposure; `nd_refresh_main_rival` stores them (`nd_main_rival_warheads`, `_k`, `_pgm`, `_k_force`, `_accuracy_mult`, through `_saved` values). Reach shows while armed and reads "Every country" with ICBMs; `nd_reach_limited_sgui` is gone and the `nd_reach_limited` trigger has no readers left. Known roughness: the warheads line reads `nd_seen_stockpile`, but the reach still multiplies `nd_believed_stockpile` (D9), so in an arsenal's first days, before its estimate is seeded, the line can read 0 under a reach above 0.
- **Posture** (D10–D13). `nd_refresh_main_rival` also stores the strike per choice: `nd_lost_main` now, `nd_lost_main_auth_1`–`_4`, `nd_lost_main_ready_0`–`_3` and `nd_lost_main_safeguards_up`, each `nd_lost_vs_saved_at_*`, which a test holds to `nd_lost_vs_saved` with that choice made. It runs after every posture op (11–64) behind the click-only `nd_posture_click`, so they follow a click the same day. `nd_hold_chance` and `nd_reliability_target` now clamp `_unclamped` values, so the per-authority halt chance (`nd_hold_chance_at_authority_2` / `_3`) and the per-level reliability target stay exact at the clamps; each per-level figure is a named value (`nd_safeguards_reliability_per_level` 12, `nd_safeguards_halt_per_level` 5, `nd_hold_launch_on_warning_cut` 10, `nd_hardening_rate_per_level` 0.02, `nd_survivability_erosion_rate` 0.01) that the display modifier `nd_safeguards_level_terms` (with the new display type `country_nd_reliability_target_add`) and the hovers are tested against. Hardening gives this month's step and the months to close half the gap, 34, 17 and 11 (constants, pinned to `round(ln 0.5 ÷ ln(1 − 0.02 × level))`); its buttons give the step one level up or down. Each readiness level's figure is in its own hover, not a new column. The ceiling's − and + give the burden and upkeep at the stepper's own next step (1, 5 or 25), not ± 1. That a ceiling holds warheads only, not a project, waits for phase 2.
- **Strike previews** (D14). Each mission has an Estimate row for the salvo set. Expected landed runs the salvo's own picker, `nd_salvo_pick_target`, once a warhead for each mission at each picked state's `nuclear_strike_success_chance` (`nd_plan_preview`, the end of `nd_plan_refresh`), then clears the marks, the working figures and the scopes it read, and puts the mission back; the capital-odds fallback wasn't needed, since the preview is script, run weekly and behind `nd_plan_click`. Forces gives destroyed, left to them and flown first as ranges (D8), the counterforce ratio and its parts and the silo line; Leadership the warheads on the command, the redundancy and the decapitation chance as ranges (the redundancy at the floor is the other end); all three give deaths. Cities' figures rest on public states and odds and carry no world's-view hover. Ops 72/73 run the full refresh, 74–78 the preview alone (a full refresh recounts the candidates, so the enemy could change under the click), 79 nothing. Not previewed: a Cities or Forces warhead on the capital can also cut a Central command. `test_preview_reads_only_the_worlds_view` walks every preview value's reads of the target.
- **Crisis and events** (D16). The opening preview ships D16's fallback: a tooltip walk has no crisis record, and the target's readiness and exposure are private until the crisis opens, so it gives the danger from our side alone (`nd_cd_ours_at_open_private_value` / `_public_value`) and says the Nuclear tab shows the full danger and pressure once the crisis opens. The pressure breakdown prints the survivors behind its two survival parts, per viewer (`nd_cs_*`, stored by `nd_crisis_refresh_figures`): the answer part's true count on the target's own panel and the world's view on the issuer's (`nd_seen_survivors_vs_issuer`, new, with `nd_seen_exposed_warheads_vs_issuer` and `nd_seen_readiness_factor_issuer`), the exposure part's the world's view on both, each with a precision-weapon line while its factor is above 1. Go public names the stage it moves to and its danger rise with the parts (`nd_cd_stage_points`, `nd_cd_public_points`, `nd_cd_dampened_factor`). `nuclear_incident.1.c` gives our survivors against the suspect if we hold, and a false warning's price (the strategic first use's infamy and world relations, plus 30 credibility and 10 infamy under No First Use, held to `nd_record_nuclear_use`). The disavowal gives the main rival's chance of believing a claim after a single warhead (`nd_claim_belief_vs_saved`, the victim's own named terms) and the price of a lie found out (held to `nuclear_weapon_events.30`).
- **Articles and the counterforce row** (D15). Nuclear Basing's and Nuclear Guarantee's descriptions carry their figures, held by `test_nuclear_basing.TestArticleFigures`; breaking either treaty costs nothing of its own, and they say so. Delivery and Defence has a counterforce ratio row with its parts.
- **Launch authority is public** (D17). `nd_authority` is off `test_nuclear_layout.py`'s `TRUE_VARS`, citing the owner's ruling (rework spec §14.2). Nuclear Powers shows it beside the doctrine, and another country's National Info has a Row 3 with both once the world believes it armed.
- **The rival's name.** Every hover that names the main rival reads it through its capital, `nd_main_rival_capital` (`gui_modding_guide.md` gotcha #11); a layout test fails on `Var('nd_main_rival').GetCountry`.
- **Review fixes (PR 1b).**
  - **Qualifiers:** our own losses to a rival's full strike, and the rival's reach in the Survivors hover, read "about" with `nd_tt_worlds_estimate`. They count our true forces against the rival's estimated arsenal, so the world's-view hover's assumptions don't apply, and "up to" was no bound. A preview range whose ends agree keeps "at least" (destroyed, the cut-off chance) or "up to" (kept, flown first, redundancy).
  - **Launch under attack:** against a suspect that has already struck us, `.1.c` says the launch counts as an answer, at neither price.
  - **Crisis lines:** a pressure part with warheads under it prints at +0 while they are set (`nd_crisis_breakdown_part_line`). The target's line prints its true survivors, with the three quarters the part counts under Central Authorization (`nd_yp_answer_discounted`, `nd_cs_answer_counted`).
  - **Freshness:** the readiness walk's step reruns `nd_refresh_main_rival`. The weekly update also reruns it when the stored rival has no `nd_main_rival_capital` (a save from before 1b) or its capital has changed hands, and the Survivors row waits for the capital. The previews print the salvo size they were stored for (`nd_plan_pv_size`).
  - **The ceiling:** the stepper's lowered figures count the arsenal the lowered ceiling leaves (`nd_taboo_arsenal_at_ceiling_lowered`).
  - **The counterforce ratio:** its base is `nd_k_ratio_base`.
  - **Hover lengths:** the hovers that ran past 500 rendered characters with their splices expanded were cut back.
- **§5.5's visibility audit is closed** for phase 1: its corrected "Today" cells are each now shown as §5.3's "This spec" column says, apart from the Focus, the Programme funding's focus and others' delivery (phase 2) and the opening preview's totals (D16's fallback above).

### 0.19 Delivery projects, phase 2a (2026-11-21)

Built from the delivery spec's §4 (`docs/superpowers/specs/2026-11-20-nuclear-delivery-and-survivability-design.md`; plan: `docs/superpowers/plans/2026-11-20-nuclear-delivery-phase2.md`, Tasks 1–4, decisions D1–D15). After the first device a programme chooses what its funding builds, and ICBMs and missile submarines are hardware it fields, not something a technology switches on. Not run in a game; the play-test list's phase 2a items are what only the game shows, and no engine fact in script is new and unverified, so there is no new self-check. PR 2b (D16–D19: what each focus grants in figures, others' delivery in Nuclear Powers and National Info) follows.

- **The focus and parked progress** (D2, D3). `nd_prog_focus` is 2 (ICBMs) or 3 (missile submarines), unset for Warheads (`nd_focus_is_warheads` / `_icbms` / `_submarines`, `nd_focus_is_project`). The native bar reads `nuclear_weapon_program_progress`, the progress of what is in focus; what isn't waits in `nd_proj_warhead_progress`, `nd_proj_icbm_progress` or `nd_proj_sub_progress`. `nd_focus_set = { F }` parks the live figure in the old focus's slot (`nd_focus_park_into`), loads the new one's (`nd_focus_restore_slot`) and calls `nd_taboo_refresh_held` once. The entry's `immediate` parks first (`nd_focus_park_live`, into the focus's own slot) and then zeroes, and the weekly pulse loads it back (`nd_focus_restore`, raising only) after `nd_custody_restore_progress`: a re-activation now keeps warhead progress too, which it used to lose. The click goes through `nd_focus_choose` behind the click-only `nd_focus_click`, which also refreshes the status code. `nd_focus_check_available` returns the focus to Warheads, keeping its progress, when its project stops being available (a lost coast).
- **The projects** (D4, D6). A project runs at the first device's rate: the ×10 of `nuclear_weapon_program_monthly_progress` applies to Warheads only, so 5 funding steps take 80 weeks (about 18½ months; the panel's months are calendar months, `nuclear_program_pulse_month_factor`), and aid, sabotage, inspections and The Bomb Has Been Used apply as to warheads. `nd_proj_icbms_available` (a programme, the first device, the `ICBMs` technology, not fielded) and `nd_proj_subs_available` (also `advanced_submarine_technology`, `guided_missiles` and a coastal state) print each missing requirement in its own `custom_tooltip`; both are on `test_nuclear_delivery.py`'s allowlist, since a project's prerequisite is knowledge. At 100, `nd_field_leg = { LEG }` sets `nd_icbms_fielded` / `nd_subs_fielded` to the year, returns the focus to Warheads with their slot loaded (the week's overflow is dropped), refreshes the hold, the reach, the upkeep cache and the main rival's figures, logs `TE_NUCLEAR: type=leg_fielded` and sends the notices.
- **The holds** (D5). `nd_taboo_programme_should_be_held`'s ceiling half and `nuclear_program_ai_at_stockpile_cap` gain `nd_focus_is_warheads`, so every arsenal ceiling (our own, Nuclear Arms Limitation's, the UN ban's) and the AI's stockpile cap hold only a Warheads focus. A freeze, a crisis freeze, disarmament, dismantling and lost standing still hold a project.
- **The legs follow the fielded variables** (D7, D8). `nd_fields_icbms` reads `nd_icbms_fielded`, and `nd_fields_missile_submarines` reads `nd_subs_fielded` and still asks for a coastal state, so a leg without a coast lapses and returns with one. Each keeps a bridge to its technology until the global flag `nd_delivery_migrated` is set, so a save's ICBM powers keep reach, Launch on Warning and the ICBM force until the migration runs. `nd_delivery_migrate` runs once, from the new `common/on_actions/nuclear_delivery_on_actions.txt` on the global `on_monthly_pulse` (rule-gated). It gives `nd_icbms_fielded` to every country with `ICBMs` and `nd_subs_fielded` to every one with `advanced_submarine_technology` and a coast, armed or not, except a country that gave its arsenal up and hasn't armed again (`nd_delivery_given_up`: renounced, or under the Nuclear Disarmament article). A migrated leg drops a project for it in focus. If any leg migrated it sets the headline flags, since the world already had the leg, and it logs `TE_NUCLEAR: type=delivery_migrated` with both counts. The phase 1 self-check `nd_icbm_force_sum` is unaffected: it waits on `nd_fields_icbms`, true on both sides of the migration.
- **A treaty destroys the warheads over time** (#286). `nuclear_disarmament`'s entry into force calls `nd_treaty_disarm_begin`: the launchers, progress, funding and `nuclear_power` go at once, and the stock follows on a voluntary dismantling's schedule (12 to 36 months) in `nd_treaty_disarm_step`, from the country pulse because a disarmed country may not have the entry. `nd_is_armed` reads the treaty's `country_nuclear_disarmament_bool`, so no warhead can be used or counted meanwhile; the entry's weekly cleanup leaves the stock alone while `nd_treaty_disarm_left` stands. Inspections are the article's −5 legitimacy and a public estimate kept exact each month. If the treaty ends early, what is left is an arsenal again, and the next monthly pass books the breakout; the disarming side breaking it in the binding period also writes `un_dos_points_npt_breach`. The UN's own disarmament still takes the warheads at once.
- **Removal and the authority fallback** (D10). `nd_delivery_remove_legs` removes both legs, the parked project slots and a project focus, loading the warheads' parked progress back to the bar; the Nuclear Disarmament article's `on_entry_into_force` (before it zeroes progress) and the end of a dismantling call it (owner call 9). `nd_authority_bind_check` is the one writer of the fallback: Launch on Warning or Automatic Retaliation without what it needs goes to Central through `nd_set_authority = { A = 1 DELEGATED = no AUTOMATIC = no }`, with `nd_authority_months` put back as it was, and a human gets `nd_authority_bound_by_delivery`. The removal calls it, and so does `nd_weekly_update`, as a backstop.
- **Submarine upkeep** (D9; repriced 2026-12-31, the upkeep table above, so the units and the cap here are gone). `nd_upkeep_units_submarines`, `nd_upkeep_size_factor` × 6 while `nd_fields_missile_submarines` (2.4–6 units, about 0.12–0.3% of GDP a year; owner call 11, to tune), is part of `nd_upkeep_units_fixed`, so every per-level preview counts it. The cap is the named value `nd_upkeep_units_cap`, raised from 40 to 46 (the sum of the parts), at all seven clamps; the ceiling stepper's previews take the submarines at their own size. The Upkeep row's hover names their part (`nd_upkeep_subs_line`).
- **Custody and revolutions** (D13) need no code: the legs, the focus and the slots are country variables, so a revolution's winner keeps them, and warheads seized, annexed or handed on arrive without delivery (owner call 3). A test holds that nothing in the custody and civil-war files writes them.
- **The panel** (D11). "What Funding Builds" at the end of The Programme, from the first device on: three `nd_choice_row`s (ops 1–3 of `nuclear_program_focus_sgui`, `ai_is_valid = { always = no }`), the focus tinted, each giving its share and months to finish at current funding (`nd_display_proj_share_*`, `_months_*`), "held at our ceiling", "not available" with the grayed button listing why, "not progressing" (`nuclear_program_display_progressing`), or the year a leg was fielded. The rate and time rows, their hovers and the bar's label (`progress_desc`, `je_nuclear_program_progress`, through the accessor-free `nd_prog_focus_object`) follow the focus. Status codes 9 and 10 are the ICBM and submarine projects, on the developing icon; the hold (4), the freeze (3) and dismantling (5) are now read from their causes (`nd_taboo_programme_should_be_held`, the new `nuclear_program_is_frozen`, `nd_taboo_is_dismantling`), not from the hold's modifier or the pause flag, which a click changes in its own block. The ceiling's hover, the held status and the Help page's programme topic say a ceiling holds warheads only.
- **The notices** (D12). `nuclear_weapon_events.35` ("Missiles in Their Silos", `missile_parade.dds`) and `.36` ("Submarines at Sea", `missile_launch_crew.dds`, a stand-in: there is no submarine picture), through `nd_leg_notices_icbms` / `_subs`. The fielder gets its own text at once; a week later its rivals either way, every country believed armed and its neighbors get the world's text. The world's first fielder of each leg also posts a headline to every human (`headlines_nd_icbms_fielded`, `headlines_nd_subs_fielded`, `extra_messages.txt`), under `nd_headline_*_fielded`. Neither writes the taboo's ledger: deployment isn't use.
- **The AI's focus** (D14, D15). `nd_ai_choose_focus`, from `nd_ai_review_posture` after the rival is refreshed, from the first device on. The range score, `nd_ai_range_score`, is the weighted share of the countries it must strike that `nd_reaches_country` misses: 3 (`nd_ai_range_weight_must`) for a rival either way, a war enemy or the crisis opponent, 2 (`_should`) for an armed country antagonistic or belligerent toward it, 0 with none. Range is the submarine project when every such country out of reach has a coast and the project is open, or when no ICBM project is open and one out of reach has a coast; otherwise ICBMs. The order is the spec's §4.5 with its tie rule; step 4's precision test reads `nd_main_rival_accuracy_mult`. The submarine test sits in the effect, since a `local_var` read in a scripted trigger is unprobed. Every review logs `TE_NUCLEAR: type=ai_focus` with the score, the focus (its op code) and a reason: `range_first`, `range_urgent`, `warheads_short`, `tie_range`, `tie_submarines`, `range_half`, `submarines_survival`, `range_some` or `warheads`; `nuclear_observer_report.py` counts the choices, the reasons and the legs fielded. Funding: the increase button gains +35 while a project is in focus, and none of the three at-the-desired-stockpile terms counts then: the decrease button's +35 and +15, and (a departure from the spec) the increase button's −45, without which an AI at its desired stockpile would net −10 and never fund a project.
- **The review's fixes** (2026-11-21, two reviewers on Tasks 1–4, one fix pass):
  - **Calendar months.** The weekly step adds a quarter of the monthly figure at 52 pulses a year, so every month the panel prints (the rate row, the time to the next warhead, the Focus rows' months, in tenths) divides by `nuclear_program_pulse_month_factor` (52 ÷ 48), which a test holds to the step's ÷ 4. The rate of play is unchanged.
  - **Lost standing holds a project** (spec §4.1, §4.4). `nd_focus_check_available` reads `nd_proj_icbms_lasting` / `_subs_lasting`, the availability triggers less the programme and migration lines, so a programme lost and regained keeps its project in focus; `nd_ai_choose_focus` does nothing without a programme.
  - **The AI under arms control.** Step 2 (warheads below half the desired stockpile) is skipped while a ceiling would hold a Warheads focus, so the walk goes on to range and submarines, the one thing a ceiling doesn't bind (spec §2).
  - **One hold refresh a block.** The AI's pick goes through `nd_focus_set_core`, which leaves the hold to the monthly pass its review runs in; `nd_focus_set` (the click, a fielding, the weekly check, the migration, the removal) refreshes it and marks the block (local `nd_focus_hold_refreshed`). Status 4 follows the hold in force (`has_modifier`, on a Warheads focus) except in a marked block, where it reads the hold's cause.
  - **Before the migration** no project is offered: both availability triggers ask for `nd_delivery_migrated` (its own requirement line). A migrated leg holds 0, not the update's year, and its row prints no year.
  - **The rows and texts.** The Warheads row says "held at our ceiling" whatever the focus; a submarine leg with no coast reads "in port, no coast". `.35`/`.36` no longer say the missiles are "on alert" (readiness is tracked) and say when a ceiling holds the warheads the focus returns to (`d_own_held`); `.35`'s flavor splits as its text does. The Help topic no longer says a leg is kept "for good"; the funding hover follows the focus. `.36` has a pending picture entry (`missile_submarine_departure`).
- **What phase 2b consumes:** the fielded variables (public), `nd_reach_refresh` for the stored reach counts, and the Focus rows for what each focus grants in figures.

### 0.20 Delivery projects, phase 2b: what the panel tells (2026-11-21)

Built from the delivery spec's §5.3 Programme focus row and §5.4's Nuclear Powers and National Info changes (plan: `docs/superpowers/plans/2026-11-20-nuclear-delivery-phase2.md`, Tasks 6–7, decisions D16–D19). Nothing here changes play. Not run in a game yet; the play-test list has the rows (`docs/testing/nuclear-playtest.md`, "Delivery projects, phase 2b").

- **What each focus grants** (D16). The ICBM and missile submarine rows' hovers (`nd_w_focus_2_tt`, `_3_tt`) list what fielding the leg would change as never-added display modifiers:
  - `nd_focus_terms_icbms`: −30% share exposed to a first strike (`country_nd_exposure_mult`, from the named factor `nd_exposure_factor_icbms_held`), reach to every country (`country_nd_reach_every_state_bool`), and the two authorities it opens (`country_nd_unlocks_launch_on_warning_bool`, `_automatic_retaliation_bool`, each with what else it needs);
  - `nd_focus_terms_submarines`: −50% (`nd_exposure_factor_submarines_held`) and reach to every coastal state (`country_nd_reach_every_coast_bool`).
  The ICBM row adds `nd_icbm_force`'s own lines (attack success, counterforce ratio). Then the survivability target now and with the leg (`nd_survivability_target_with_icbms` / `_with_submarines`), the countries in reach now and with it, the submarines' upkeep at sea in money a week (`nd_display_upkeep_submarines_with_weekly`, from the warheads and `nd_upkeep_weekly_submarines_base`; the spec's display type for upkeep units was dropped for the money figure, as the Upkeep row prints), and the warheads the months in focus won't build (`nd_proj_forgone_warheads_2` / `_3`: the months to finish × the Warheads focus's warheads a month, capped at the weekly limit's 13 a month and by the room under an arsenal ceiling). A fielded leg's figures give way to "these terms are in force", or for submarines with no coast, that they are in port. "At the first device's rate" moved off these hovers to fit 500 characters; the rate row and the Choose button say it.
- **Reach counts** (D17). `nd_reach_refresh` stores `nd_reach_count_now`, `_with_subs` and `_every` on a human's country, from the first device on (the AI never reads them), weekly and at fielding; the hovers read them through `nd_display_reach_count_*`. On an AI country the refresh removes them, so a country a player takes later, or a save from before 2b, shows the `_uncounted` form of the hover (no reach line; "counted at the next weekly update") rather than 0 or the counts from the last time a human held it. The Nuclear Disarmament article runs the refresh again once the stockpile is zeroed, since `nd_delivery_remove_legs` runs before the zeroing (phase 2b review). A country with no coastal state gets no submarine figures at all (`nd_w_focus_grants_no_coast`).
- **Privacy** (D18). The focus and the project slots are the country's own until it fields: `test_nuclear_layout.py`'s `TRUE_VARS` gains `nd_prog_focus` and `nd_proj_\w+`, so `PrivateTest` holds another country's panel off them and everything that reads them (`TestProjectsArePrivate`). The fielded legs are public, as missile tests and boats at sea are (spec §2), and so are the reach counts, which follow from the legs and the map.
- **Others' delivery** (D19). `nd_display_leg_icbms` and `_subs` (1 or 0) read only `nd_fields_icbms` / `nd_fields_missile_submarines`, so a leg shows from the bridge or the fielded variable and a submarine leg lapses without a coast.
  - **Nuclear Powers' rows** (`nuclear_program_power_row`) show the legs after the launch authority, in three fixed 24 slots with the technologies' own icons (`bombing_aircraft`, `ICBMs`, `advanced_submarine_technology`): bombers always, since every listed country is believed armed, and ICBMs and missile submarines while the row's country fields them, each with its own hover (`nuclear_program_power_leg_*_tt`). The estimate narrowed from 110 to 80 and the name column from 240 to 220, which still holds about 25 characters ("United States of America"), by taking the spacing to 4, the flag box to 30, the doctrine and authority slots to 24 and the legs' spacing to 0 (476 of 480); the head's columns follow (254 and 80, its width 350), and its Warheads hover names what comes after the estimate.
  - **Another country's National Info** gains Row 4, shown under Row 3's gate (believed armed, not the local player): one Delivery cell with the farthest-reaching leg's icon, its legs in a word (`nd_delivery_word`: Bombers only, Bombers, ICBMs, Bombers, subs, Full triad), what they reach (`nd_delivery_reach`: Bomber range, Every coast, Every country) and a hover listing each leg's reach (`je_nuclear_ov_delivery_tt_theirs`). The player's own panel has Delivery and Defence and gets no cell.

### 0.21 Backers (2026-12-01)

Design: `docs/superpowers/specs/2026-12-01-nuclear-crisis-backers-design.md`; plan `docs/superpowers/plans/2026-12-01-nuclear-crisis-backers.md`. The one-crisis-per-country rule of §0.7 stays; a third power joins the threatening side as a **backer**, the mirror of the guarantor on the defending side (§0.5). The owner chose a supporter, not a co-issuer: a backer adds pressure and stakes credibility, and gets no deadline, no strike or carry-out option, no talks, no trade and no concession of its own; it adds nothing to danger. Who may back, the pressure part `nd_yp_backers`, the lapse, the settlement and the stale cleanup are in `mod_systems/nuclear.md` § Backers.

The panel's World Crises row carries a Back / Withdraw button for the local player (§0.9 item 63's list, now with actions). The AI backs through two hidden scripted buttons on `je_nuclear_program` that call the same effects, by the owner's choice over a script roll: a journal entry takes its buttons at activation, so an armed AI in a save from before them may never back, which the owner accepted ("they can just not use them, that's fine"). The buttons join the entry's weighted roll with the funding buttons only while a backable crisis runs. The proliferation alert (`nuclear_weapon_events.18`) offers to back only a crisis over the bomb (dispute 4): another dispute would freeze nothing.

Calls made in the build, each to revisit if play says so: magnitudes (+15 / +5 / cap 25; a ready protector who honours, −35, outweighs every backer, a Recessed one, −25, matches them); a bluffing backer at half weight rather than barred (the owner's soft-caps default); the quarrel as a gate on entry only; one backing at a time and no second backing of a crisis withdrawn from; relations −15 / +10 on backing, −10 with the issuer on withdrawing; the AI's back gate the complement of its withdraw test after backing's own relation changes (target below Cordial, issuer above Poor; final review); credibility +5 / −5 / −3 at the close, −5 for withdrawing.

### 0.22 An enemy that can answer (2026-12-02)

The owner: intentional first use against a nuclear power, at a high taboo, without a high chance of destroying its capacity to respond, should be quite rare above about 30. Before this, from 30 to 70 the AI could strike an armed enemy first, its doctrine allowing, whenever the enemy held an annexation or subjugation goal against it (even in a war it was winning), whenever its core was threatened while losing, or under Flexible First Use while losing with an aggressive ruler.

- **The restraint** (`nd_ai_answer_restrains`, deterrence triggers): the taboo at or above `nd_taboo_ai_answerable_line` (30), not an answer to the enemy's strike (`nd_was_struck_by`), and the enemy able to answer (`nd_faces_retaliation_from`: its own arsenal or an armed guarantor). `nd_ai_nuclear_use_justified` then needs one of two ways out, in its first-use branch after the six-month pause and the 70 line: a disarming strike (`nd_ai_could_disarm`) or the last resort (`nd_ai_last_resort_against`: the enemy threatens our existence and we are losing the war to it, `nd_is_losing_war_to`, which reads the scoped country, not ROOT). An unarmed enemy whose ally in the war is armed is not covered, as `nd_faces_retaliation_from` never covered it.
- **Quite rare:** a last resort multiplies both strike actions' `evaluation_chance` by `nd_taboo_ai_last_resort_factor` (0.1), the strategic one only when the enemy can't be disarmed, and is a literal `factor = 0.1` in `nuclear_crisis.4.g` and `.7.a`.
- **What disarms:** `nd_ai_disarm_survivors_vs_saved` (victim scope, the attacker as `scope:nd_sv_enemy`) is `nd_seen_survivors_vs_saved` with the attacker's spare warheads (`nd_ai_salvo_spare_value`) × K × the chance one gets through the victim's capital defence (`nd_ai_disarm_hit_share_vs_saved`) in place of its whole believed arsenal. At most `nd_ai_disarm_survivors_max` (0.4) expected survivors passes: the counterforce roll then takes the last warhead at least three times in five at the cautious end of the world's view. With the world's survivability never below 22.5 % (36 % with radar), that is a fledgling arsenal: one warhead with no ICBMs, submarines or missile defense under Central Authorization or Automatic Retaliation, two only for a power without radar next to which the attacker bases weapons. Decapitation doesn't count: a cut command answers once restored (`nd_pending_retaliation`).
- **Stored, not read from a trigger:** `nd_ai_refresh_disarmable` (end of `nd_weekly_update`, before `nd_log_strike_eligibility`) rebuilds the list `nd_ai_disarmable` for an armed country at war with a spare warhead, from enemies believed armed with a seeded public estimate (`nd_seen_stockpile` reads 0 until then and would pass anyone) and no armed guarantor, then clears `scope:nd_sv_enemy`. A script value reading a trigger's temporary scope is still unverified (`nd_trigger_temp_scope`).
- **A strike that can't disarm takes only the last resort:** the tactical action's `will_propose`, and `.4.g` / `.7.a` (one warhead on the top-scored state), refuse a restrained first use that isn't one. A disarming strike is a Forces salvo whatever the doctrine (`nd_ai_strike_must_disarm` in `nd_ai_salvo_mission_value`, which also keeps it from Leadership), of `nd_ai_disarm_need` = ceil(Forces need ÷ `nd_ai_capital_hit_share`) within the spare, so the warheads expected to land cover the believed arsenal. `nd_order_salvo` sets no doctrine limit on the mission.
- **The existence bug** (owner, 2026-12-02): `nd_enemy_threatens_existence` held on the goal alone, so a war we were winning read as one for our survival in the doctrine licence (Existential Deterrence), the AI's reserve and cautious-ruler rules, its crisis warnings and ultimatums, the 70 line, and the halt to dismantling. It now also needs the enemy not to be losing the war to us. The crisis pressure keeps an annexation at −30: the war part drops its −15 and the stakes part keeps its full figure. The Rules of War exception still reads the goal alone (`nd_fighting_for_existence`), as its law text says.
- **Tests:** `test_nuclear_taboo.TestAnswerableEnemy` (structure), `test_nuclear_survivors.TestDisarmingStrike` and `TestAiSalvo` (figures through `RiskModel`, which answers `nd_ai_strike_must_disarm` from the posture's `must_disarm`). In-game: `docs/testing/nuclear-playtest.md`.

### 0.23 How often the AI strikes first (2026-12-31)

The owner: nuclear use should be somewhat rare, not extraordinarily rare: about 1% a year that anyone uses a weapon, averaged over decades (10% is too high, 0.1% may be too low), with calm years below it and crisis years above. The restraint should come from the taboo, the target's guarantors, the Non-Proliferation Treaty and rivals' arsenals, for every country, so that no start date needs a hold of its own.

- **Before:** `nd_ai_nuclear_use_justified` was a yes or no. Once it held, the strike actions asked it many times a year and the Monopoly Window every month at 8%, so a war that passed it soon saw a strike. The world's odds were then the odds of such a war, by estimate 2 to 10% a year (one deliberate use in the 45 years of the 2026-10-06 observer run, through a crisis; one in the first month of a 2026 test game).
- **Now a first use is decided once, on a rare roll.** `nd_ai_first_use_open` keeps every old condition: the line the AI does not cross. `nd_ai_first_use_monthly` (from `nd_monthly_update`) rolls `nd_ai_weigh_first_use` for each enemy that passes it, at `nd_ai_fu_month` in 100,000. A success sets `nd_ai_first_use_on` to the enemy for two months, which `nd_ai_nuclear_use_justified` now also needs. The strike actions may act on it at once; if none has by the next monthly update, the script gives the order itself, so a decision is a strike and the total can be computed. Retaliation needs no decision.
- **A crisis's deadline** (`nuclear_crisis.4`, and `.7` when the target chose war) rolls once more, at `nd_ai_fu_deadline` (25 times the month's chance, 50% at most). The options' `ai_chance` only reads the result: the taboo rungs and the insurgency's fifth moved into the value.
- **The chance** (`nuclear_first_use_values.txt`): what is at stake, times the taboo's use factor squared, times the target's guarantor or armed friend, the treaty on either side (`un_nonproliferation_modifier_on`), everyone's arsenals that might answer (`nd_ai_fu_rivals_factor`), the last resort's tenth (§0.22), and who decides.
- **The total** (`scripts/analysis/nuclear_first_use_odds.py`, which `test_nuclear_first_use.py` holds to the script and to the 1%): about 0.8% a year, 0.25% of it deliberate and 0.6% launches nobody meant (§8's incidents); 0.3% in a calm year, 6% in a year with an Acute crisis between nuclear powers, 15% in a year of war between two; about 2.5% in the bomb's first decade, at a taboo of 20. The 6% and 15% are for the missile age, and the 15% for two sides under Central Authorization; §0.24 has the bomber age and delegation in a war. The chance per war is read from the script. How many wars, crises and rivals a world has is a guess, and moves the total from 0.2% to 2.5%.
- **The rarer threats of 2026-12-31** (`nd_ai_coercion_favored`) take away most uses through a coercive crisis. They don't push the total too low, since most of it comes from wars and from launches nobody meant.

### 0.24 False alarms in the bomber age (2026-12-31)

The estimate in §0.23 first assumed missile-age forces on both sides and nobody delegating in a war. Before missiles few of an AI's warheads would survive a strike, so it delegated and its government gave the order more readily, and no satellite could check a warning: the risk was several times the estimate, highest in the years when a warning leaves the most time to check it. The owner, for every start date: turn false alarms down there, not off.

Against an attacker with neither missile leg (`nd_has_only_bombers`), an AI:

- never delegates: `nd_ai_review_posture` takes neither Delegation nor Launch on Warning while the main rival has only bombers (`nd_ai_main_rival_only_bombers`) and returns from them to Central. Automatic Retaliation stays open, since it answers a strike and not a warning. An AI that has delegated for another rival's missiles still decides on a warning of bombers itself (`nd_start_unconfirmed_warning`);
- orders a launch on a warning a fifth as often (`nuclear_incident.1.c`'s `ai_chance`).

A player's choices are unchanged. Either side launching at a false alarm, both at High Alert with one level of safeguards, no satellites and two surviving warheads (a guess):

| Bombers only | Year of war | War that threatens either side | Eight-week Acute crisis |
|---|---|---|---|
| Before, neither had delegated | 27% | 44% | 9% |
| Before, one had | 36% | 63% | 10% |
| Before, both had | 45% | 75% | 12% |
| Now | 6.5% | 11.5% | 2% |

A bomber age with a war between nuclear powers every 14 years and an Acute crisis every 10 (a guess for a 1946 start) then has about 0.8% a year of false-alarm launches, where it had about 4.5%.

**Since 2027-01-01** §0.25 replaces these rates, moves the fifth from the order's weight to the filter, and settles the missile age too.

### 0.25 Warnings rare, dangerous and sometimes true (2027-01-01)

Supersedes the rates of §0.12 and §0.24. The owner wanted far fewer false
warnings, a quarter to a half of them ending in a launch, since only the most
credible-looking alarm is worth an event; and about one warning in four to be
true, so that waiting isn't always right.

- **The filter.** The weekly roll and its weights are unchanged. A false warning
  or an isolated commander drawn from it reaches anyone only
  `nd_alarm_credible_percent` of the time: 12 in calm, 6 in a crisis, 2 in a war
  outside one, times `nd_alarm_credible_bombers_percent` (20) when the suspect has
  only bombers. That last replaces §0.24's fifth on the order's weight. An alarm
  filtered out does nothing and logs nothing.
- **The danger.** The order (`nuclear_incident.1.c`) weighs 55 and up against 80
  for its rivals, may be given at peace, and a halt (`nd_hold_chance`) runs from
  23 plus half the reliability to 75 at most.
- **Calibration.** The 1946 game of 2026-12-31 drew 20 warnings in 73
  country-months of a US-Soviet war, 3.3 a year for each side, where the model
  gives 1.1 to 2.1 for a rested force under Existential Deterrence. Strain near 75
  and Compellence or bolder bring it to what was seen (`RiskModel.as_played`), so
  the filters are set for that. A calmer force runs at about half the risk.

| Two AI powers, as played, central authority | Warnings | Launched on | Risk | Before |
|---|---|---|---|---|
| Calm year at Heightened | 0.016 | 26% | 0.4% | 0.13 warnings, 0% |
| Acute crisis, eight weeks | 0.09 | 33% | 2.9% | 1.5 warnings, 7% |
| War-year, neither side threatened | 0.14 | 29% | 4% | 4.2 warnings, 23% |
| War-year, a side threatened | 0.34 | 29% | 10% | 6.4 warnings, 34% |
| War-year, both delegated | 0.08 to 0.2 | 42% | 6 to 14% | 4 to 10 warnings, 66 to 93% |
| War-year, bombers only | 0.03 to 0.07 | 52% | 1.5 to 3.5% | 4.3 to 6.7 warnings, 13 to 20% |

World total, with `nuclear_first_use_odds.py`'s guesses at how many wars and
crises there are: about 1.3% a year that anyone uses a weapon (0.3 to 4%).

**True warnings.** `nd_launch_on_warning` replaces the immediate strike when the
target would see it coming (`nd_sees_incoming`: armed, command intact, Radar,
Heightened or higher, no warning already open). Hidden `nuclear_incident.7` warns
the target a day later with `nd_warning_cause` 9, through the same
`nd_answer_warning` as a false warning; `.8` lands the strike on day 5. An AI
answers at once; a player has until then, and a `.1` still open closes
(`nd_warning_over`, its `cancellation_trigger`: `duration` is in months). The target's own launch lands on day 7, never
before the strike, so it books as an answer, and the launcher's Automatic
Retaliation doesn't fire at it (`scope:nd_answered_launcher`). Waiting costs warheads
when the strike hits (`nd_true_warning_losses`): half of what a full strike would destroy, a quarter
after option b, none after a launch; the launcher spends half as many. The stake
is shown for every warning, true or false. Nothing the player can read before the
strike tells the two apart, and `test_nuclear_incident_risk.TestTrueWarnings`
holds `.1`, `.2` and `nd_answer_warning` to that.

## 1. Intent and owner requirements

Make nuclear possession change peacetime bargaining, domestic politics, and conventional wars. The central decision is how much risk to accept for a specific objective, and what settlement is preferable to escalation.

The owner selected this ahead of a climate rework and requested:
- Meaningful doctrine, readiness, security guarantees, intelligence, and negotiated exits.
- Aggressive postures with tangible international AND domestic benefits: an anti-rival lobby or influential Armed Forces can reward a hard line.
- Event chains around dangerous postures, including a Petrov-inspired false alarm; some occur during crises, others during prolonged peacetime alert.
- A real possibility of things going wrong, including nuclear use. Risk must not be cosmetic or invariably rescued by a final veto.
- Alternate history as a first-class case. A fascist nuclear monopolist may regard nuclear weapons as usable in ordinary wars, rather than reserve them for national survival.

All mechanisms, numbers, and phase boundaries below are proposed defaults. The requirements above are accepted direction; this document is not evidence that any proposed engine hook exists.

### Desired experience

A threat can extract a concession, reassure allies, and satisfy domestic supporters while making the next crisis harder to control. Restraint can preserve security and political support when it achieves the stated objective. Greater caution has opportunity costs; greater aggression has consequences beyond a generic infamy bill.

Success is not measured by how often bombs fall. It is measured by varied, understandable decisions before use, with rare but consequential failures and deliberate first-use paths.

## 2. Existing implementation and seams

Read [mod_systems/nuclear.md](mod_systems/nuclear.md) and [journal_entry_systems.md](journal_entry_systems.md) before implementation.

| Existing component | Evidence / reuse |
|---|---|
| Programme, funding, first weapon, stockpile, programme and deterrence widgets | `common/journal_entries/je_nuclear_program.txt`, `common/scripted_buttons/nuclear_program_buttons.txt`, `gui/journal_entry_widgets/nuclear_program_widget.gui` |
| Eligibility and treaty gates | `common/scripted_triggers/nuke_triggers.txt`: great powers, majors with ICBMs, or programme-aid recipients; disarmament excludes eligibility |
| Strategic and tactical strike actions | `common/diplomatic_actions/nuke.txt`, `common/scripted_effects/nuclear_weapon_effects.txt`, `events/nuclear_weapon_events.txt` |
| AI severe-threat, personality, and retaliation checks | `enemy_has_existential_war_goal`, `is_losing_war_against`, `was_nuked_by_enemy`; current AI strike actions require severe threats |
| Play escalation | `common/scripted_effects/dp_escalation_effects.txt` and `common/script_values/dp_escalation_script_values.txt`; verified existing pattern adds escalation, not pauses or reverses it |
| Covert networks and programme sabotage | `common/scripted_effects/covert_warfare_effects.txt`, `common/diplomatic_actions/covert_operations.txt` |
| Nuclear aid, pause, disarmament articles | Existing treaty system; new agreements should share its lifecycle where feasible |
| UN response | #411 introduces nuclear-use authority-ledger hooks; call the eventual shared interface once per qualifying incident |
| Domestic political channels | Vanilla foreign pro-/anti-country lobbies and IG approval; see [politics reference](../vanilla/vanilla_politics_reference.md) |

Preserve current programme progression and stockpiles initially. Separate arsenal ownership from programme eligibility: a rank loss can deactivate production without deleting existing weapons or making their owner immune to upkeep and incidents.

The current AI severe-threat requirement is a baseline to replace, not a permanent universal restriction. Existing humanitarian/limited-war law gates must be reconciled explicitly with new doctrine permissions on both human and AI surfaces.

Custom domestic lobby definitions are not a dependency. Their previous implementation was reverted after a new-game crash; see [archived lobby design](../archive/political_lobbies_design.md).

## 3. Three independent policy choices

Do not put minimum deterrence, no first use, and launch on warning on one upgrade ladder. They answer different questions. Show recommended combinations as presets, but store the three choices separately.

### 3.1 Doctrine: when we say we will use nuclear weapons

| Doctrine | International benefit | Domestic constituency | Costs and limits |
|---|---|---|---|
| Assured retaliation / no first use | Reassures neighbors; strengthens reciprocal restraint and defensive guarantees | Restraint-oriented IG leaders, peace constituencies, pro-partner lobbies | Weak coercion in ordinary conventional disputes; breaking the pledge carries a distinct credibility cost |
| Existential deterrence | Credible defense against annexation, imposed subjugation, and regime-destroying threats | Security-oriented coalitions without a blanket offensive commitment | Does not promise nuclear rescue for peripheral wars |
| Flexible first use | May deter a superior conventional attacker or support limited coercion | Hawkish Armed Forces and anti-target lobbies | Alarm, arms racing, and escalation exposure; limited use never guarantees a limited response |
| Nuclear compellence | Stronger threats over explicit concessions, backed by willingness to initiate use | Militarist or expansionist coalitions | High reputational and alliance costs; opponents may resist, proliferate, or seek protection |
| Nuclear warfighting | Nuclear use is an available instrument in any otherwise legally eligible war | Highly militarized/expansionist regimes; particularly attractive during a monopoly | No severe-threat prerequisite, but still weighs retaliation, military utility, political costs, and scarce weapons |

No doctrine is exclusive to a tag, ideology, or historical bloc. Fascist/expansionist leadership strongly increases warfighting preference, especially without an opposing nuclear arsenal; it does not force every fascist government to launch. Democracies can choose first use, and dictatorships can rationally exercise restraint.

“No first use” is a political commitment, not a magical protection. Deliberate breach requires an explicit repudiation/violation choice, subject to binding laws and treaties. AI uses the same gate and pays the same costs. An unauthorized incident can violate a pledge and causes consequences even if the government did not order it.

### 3.2 Readiness: how quickly forces can respond

| Readiness | Benefit | Recurring cost / risk |
|---|---|---|
| Routine | Low expense and crew strain | Slower crisis response; weaker immediate threat |
| Heightened | Stronger immediate credibility and prepared response | Additional upkeep; manageable fatigue and incident exposure |
| High alert | Best short-term response and perceived survivability | High upkeep, fatigue accumulation, heightened misinterpretation and accident exposure |

Readiness transitions take time. Raising alert is observable only to the extent justified by intelligence and signaling; public alerts are clearer signals and stronger domestic commitments. Standing down starts recovery rather than instantly clearing strain.

Use GDP-scaled costs with arsenal-size/capability components and affordability caps to be calibrated. All annual budget shares must be converted to the engine's weekly expense units consistently. Show the actual budget cost before confirmation.

Readiness changes do not silently create a universal combat bonus. Their benefit acts through crisis threat credibility, response preparedness, and defined survivability abstractions.

### 3.3 Launch authority: who may act under uncertainty

| Authority | Benefit | Failure mode |
|---|---|---|
| Central authorization | Strongest political control; lowest unauthorized-use risk | Vulnerability to disrupted command and delayed decisions |
| Conditional delegation | Retaliation remains more credible when communications are disrupted | Local commanders may misread whether authorization conditions are met |
| Launch on warning | Strong response credibility for vulnerable forces with suitable warning technology | False warning can become an authorized mistaken launch under standing orders |

Launch on warning requires appropriate warning/delivery capabilities; it is not available to an early bomber-only arsenal. Conditional delegation can have an earlier, technologically appropriate variant.

Choosing delegated or warning-based authority explicitly authorizes the game's possibility of a subsequent launch without another player confirmation. Display that consequence, affected circumstances, and current risk before adoption. Central control can still produce accidents, breakdowns, and deliberate mistaken decisions, but does not spontaneously delegate launch authority.

## 4. Capabilities, upkeep, and intelligence

Track a small number of abstract capabilities:
- Arsenal size, reusing the existing stockpile.
- Delivery capability, derived from relevant researched technology and paid capacity.
- Survivability, developed through sustained investment with diminishing returns.
- Command reliability, improved by safeguards/training and eroded by fatigue, institutional disruption, or relevant sabotage.

A small survivable arsenal can deter better than a larger vulnerable one. Additional warheads have diminishing deterrence returns but real upkeep. Readiness and safeguards compete with production for resources; minimum deterrence is a viable spending strategy, not a required doctrine.

Avoid detailed targeting or a separate nuclear combat simulation. Use capability bands and verified existing strike outcomes. Distinguish what the simulation knows from what each decision-maker believes.

The owner sees its exact stocks and internal condition. Opponents normally see estimated bands, confidence, and last observation date. Integrate existing covert networks when enabled; use public tests, visible deployments, known strikes, and coarse diplomatic estimates when disabled. AI must use the same information model rather than read hidden true stockpiles.

Audit existing public nuclear-power rankings/widgets so they do not disclose exact arsenals while this feature claims uncertainty. Debug views may reveal truth and must be clearly marked. Incomplete estimates cannot reveal whether an event warning is genuine through a tooltip or option condition.

Bluffing can influence beliefs temporarily. Repeated unsupported threats reduce credibility. Uncertainty must not mean arbitrary random facts: observations update persistent estimates; opening a panel or reloading a save never rerolls intelligence.

## 5. Crises belong to disputes

A crisis references principal opponents, participants/guarantors, a cause, stated objectives, and the originating play or war when resolvable. Nuclear monopoly produces an asymmetric coercion crisis; two nuclear states produce a reciprocal escalation problem.

Entry conditions include:
- A nuclear warning during a diplomatic play.
- An existential or major conventional defeat involving a nuclear state.
- An attack on a country covered by a relevant nuclear guarantee.
- An exposed programme or sabotage incident followed by an explicit ultimatum.
- An alert incident that develops into a diplomatic confrontation.

Possession alone does not open a crisis for every small dispute. Warfighting doctrine can enable deliberate use in ordinary wars without waiting for a crisis severity threshold.

### 5.1 State and timing

Proposed lifecycle: **warning → confrontation → acute crisis → settlement / stand-down / conventional war / nuclear use → aftermath**.

These are states, not an automatic ladder. Conventional war can remain non-nuclear or host continuing negotiation. Nuclear use enters aftermath and reassessment; it does not cause every power to launch automatically.

Each side has its own:
- Stakes and declared red line.
- Resolve and domestic pressure.
- Threat credibility and perceived opposing retaliation.
- Readiness and available settlement offers.

A shared escalation assessment describes danger; reaching a number does not automatically fire weapons. Resolve is willingness to bear costs, not the probability of an accident.

Use weekly updates for active crises and monthly upkeep elsewhere. Event narration can describe minutes of deliberation without pretending the engine provides a real-time command simulation. No unverified promise to freeze a diplomatic play while a popup is open.

### 5.2 Player actions

| Action | Benefit | Exposure |
|---|---|---|
| Private warning naming a red line | Signals resolve while retaining room to compromise | Less domestic reward; may be dismissed |
| Public ultimatum | Stronger bargaining signal and anti-target political support | Creates an audience cost if abandoned without achieving the objective |
| Heighten readiness | Makes the warning credible and improves response preparedness | Expense, fatigue, reciprocal alert |
| Conduct a demonstration/exercise | Clarifies capability and may reassure a protected state | Misinterpretation incident; consumes actual resources |
| Open a hotline / request verification | Reduces misperception | Staff/resources and possible political criticism; does not reduce true enemy resolve |
| Offer reciprocal stand-down | Exchanges costly readiness for reduced risk | Opponent can refuse; terms must apply to both sides on acceptance |
| Seek mediation | Access to additional settlement options | Diplomatic concessions; no guarantee a mediator can impose terms |
| Hold position | Preserves the demand without a new signal | Ongoing costs and risk; not a free pause button |

Every ultimatum records what counts as fulfillment, the intended target, expiry, and any promised response. The player sees these before committing. Do not infer that a new war goal against a different state fulfills an old threat.

## 6. Settlements and guarantees

A settlement must transfer something the game can actually enforce. Initial options: reciprocal readiness reduction, a bounded non-use pledge, an existing programme-pause or disarmament agreement, and existing diplomatic concessions where verified.

For demand withdrawal, white peace, or forced play termination, first prove the specific engine hook and both-side semantics. If unsupported, keep the native play/peace interaction and recognize its observed outcome; do not show a “settled” badge while the war continues. A reciprocal readiness agreement can reduce nuclear danger without resolving the underlying territorial dispute; label that distinction.

Both parties explicitly accept. Revalidate all terms on acceptance, apply once, and log success/failure. A delayed event cannot settle an ended war or spend an arsenal twice.

Credibility follows objectives and commitments:
- Achieving the defensive objective through compromise can be a success.
- Honoring reciprocal restraint improves reliability with relevant observers.
- Abandoning an unfulfilled public ultimatum can disappoint its supporters.
- Aggression has a separate reputation from reliability: successful bullying can demonstrate resolve while making others form a coalition.
- A defensive pledge does not obligate support for unrelated offensive demands.

### Extended deterrence

Guarantees name beneficiary, guarantor, covered threats, duration, and termination terms. Begin with defense against annexation/subjugation, with broader coverage later. Threats are checked against the actual beneficiary and actual attacker.

A guarantee increases perceived response risk; it is not invulnerability or an automatic declaration of war. The guarantor must choose whether and how to honor it. A beneficiary may become more assertive, while an unsupported offensive adventure gets no automatic protection.

Abandoning a covered commitment affects other beneficiaries' confidence. Nuclear disarmament for a guarantee is an exchange with ongoing verification and breach consequences. Multiple guarantors must not grant additive unlimited deterrence.

## 7. Domestic incentives that matter

Use current political actors and their actual targets. An anti-Soviet lobby is one instance of an anti-country lobby; localization names whichever rival exists in this campaign.

| Constituency / condition | May reward | May punish |
|---|---|---|
| Strong, hawkish Armed Forces | Funded readiness, delivery investment, credible commitments | Hollow threats, underfunding, an embarrassing retreat |
| Anti-target foreign lobby | A credible warning or achieved concession against its target | Unreciprocated concession to that same target |
| Pro-target foreign lobby | Hotline, détente, verified settlement | Threatening its partner |
| Restraint-oriented IG leaders | Safeguards, reciprocal restraint, avoided war | Pledge-breaking or unnecessary first use |
| Economic interests exposed to mobilization/trade disruption | Timely settlement, predictable policy | Sustained alerts and economic losses |

Armed Forces preferences depend on ideology, leadership, resources, and outcomes. They need not always prefer maximum danger. A successful defensive compromise can satisfy professional officers, while a warfighting faction demands more.

Concrete initial reward channels are bounded, temporary IG approval and existing lobby appeasement where engine support is verified. These already affect domestic politics; do not add an unexplained universal legitimacy bonus. A real domestic incentive can make a player tolerate higher costs and risks.

Avoid double-paying the same IG through direct approval and lobby membership for one action. Keep per-actor reward records and caps. Rewards accrue for maintaining a credible funded commitment or achieving an objective, not every time posture is toggled. Cooldowns, minimum policy tenure, decaying audience pressure, and target-specific memory prevent farming.

Native lobby membership/appeasement hooks require a runtime probe. Fallback: clearly labeled temporary approval effects on verified relevant IGs. Do not pretend that this fallback changed a lobby's actual appeasement, and do not revive the crashing custom domestic-lobby framework.

## 8. Incidents: real risk, legible causes

Separate incident frequency from catastrophic outcome probability. High alert produces more incidents; poor command reliability, ambiguous information, acute crises, and delegated authority make an incident harder to contain.

Prototype model, not final balance:
- One meaningful-incident budget per country per week, shared across all crises; no duplicate monthly roll. Routine mishaps have their own monthly budget (§0.4).
- Peacetime base probabilities: routine 0.1%, heightened 0.4%, high alert 1.0% monthly equivalents before modifiers. Crisis exposure is the separate weekly addition in §0.4.
- Strain, capability maturity, institutional disruption, and crisis exposure adjust risk within explicit caps.
- Most incidents end in expense, temporary readiness loss, injury, diplomatic alarm, or scandal.
- Unauthorized/mistaken use is a conditional terminal branch, requiring eligible weapons, delivery, targets, and prior authority choices or a documented loss-of-control chain.

At 1% monthly incident probability, twelve months imply about 11.4% chance of at least one incident. This is NOT an 11.4% chance of nuclear use. Show incident and use risks separately; simulate global campaign incidence before selecting final numbers. Do not assign a flat independent launch roll to every country every month.

Safeguards reduce risk but cost money and can reduce rapid-response benefits. Peacetime high alert carries risk without a crisis. A monopolist can suffer mishaps and command failures even when it has no plausible nuclear attacker.

### 8.1 Event chain: The Unconfirmed Warning

Historical inspiration: Stanislav Petrov's handling of a Soviet warning-system false alarm in September 1983. The adaptation models uncertainty and institutional judgment, not an assertion that Petrov personally controlled a launch button. See §14.

Eligibility: appropriate early-warning capability, operational arsenal, heightened/high alert, and a plausibly capable opposing actor according to available intelligence. Crisis tension increases weight. An early bomber-era force gets different incidents.

1. **Conflicting indications.** Reports suggest an attack; another channel has not corroborated it. Present evidence, confidence, and current authorization policy without labeling the event a false alarm.
2. **The officer's objection.** A duty officer or command staff questions the interpretation. Options: demand independent verification, maintain alert while using the hotline, or execute existing warning-response orders. Verification risks a temporary preparedness disadvantage if the threat is genuine; it must not invent a real enemy launch solely to punish caution.
3. **Resolution.** A false alarm can be contained, trigger a costly scramble, or lead to a mistaken launch through risky orders. A genuine attack variant must be backed by an actual incoming incident/action if the engine supports linking it. Otherwise ship this as an ambiguous false-alarm family without falsely claiming a simulated incoming attack.
4. **Inquiry.** Reward professional skepticism, conceal the failure, or punish disobedience. Each changes reliability, political support, or future reporting behavior. Concealment risks later exposure; dismissal of competent staff can worsen future incidents.

A launch-on-warning or delegated choice can resolve into a launch without another last-second veto. Under central authorization, the player must explicitly order the mistaken launch. AI evaluates the same evidence and its standing doctrine.

### 8.2 Event chain: The Exercise They Mistook

Eligibility: public exercise/high alert during an active confrontation, with a named opponent.

The opponent interprets the exercise as preparation for attack and responds. Choices include advance notification, observers, scaling back, or continuing for domestic/strategic benefit. A hotline can uncover the mismatch; deliberately exploiting the confusion may win concessions but raises incident exposure. Ending the exercise does not immediately erase the other side's alarm.

### 8.3 Event chain: The Isolated Commander

Eligibility: conditional delegation, an eligible deployed force abstraction, and disrupted communications during war/crisis.

Local command believes a red line has been crossed. Prior safeguards determine whether orders are held, verification attempted, or weapons used. A launch is possible after the player knowingly delegated authority; attribution and responsibility remain with the owning country. The aftermath includes opponent reassessment, command reform, and domestic blame.

The original proposal restricted launch-capable outcomes to an existing war. §0.4 supersedes that boundary: a peacetime exchange can inflict damage and permit a nuclear response, then both governments choose whether conventional war follows.

### 8.4 Event chain: The Cost of Permanent Alert

Eligibility: prolonged high alert, including peacetime and monopoly worlds.

Fatigued crews, maintenance failures, budget demands, or a weapons-handling accident force choices between temporary stand-down, costly replacement/training, and accepting degraded reliability. Consequences can include stockpile loss, local damage where supported, and scandal; never fabricate a foreign attacker merely because no rival exists.

### 8.5 Event chain: The Monopoly Window

Eligibility: warfighting/compellence doctrine, a nuclear monopoly or credible local monopoly without effective opposing guarantees, and an ordinary war.

Military leaders argue for nuclear use to end the war or demonstrate supremacy. Alternatives: maintain conventional operations, issue a costly warning, seek a settlement, or authorize first use. A fascist expansionist government with strong military support is especially receptive. The non-nuclear opponent can resist, concede, or seek external protection.

Actual use pays all existing weapon, damage, diplomatic, and later UN consequences. It can stimulate foreign proliferation and balancing; it is not free victory.

## 9. AI and alternate-history rules

Evaluate each decision using:
1. Binding law/treaty eligibility and available capabilities.
2. Doctrine and the specific objective.
3. Perceived retaliation, including relevant guarantors.
4. Conventional position and expected military utility.
5. Domestic support, leadership, and ideology.
6. Diplomatic reputation, costs, and settlement alternatives.
7. Uncertainty and current incident/command condition.

Use a shared decision explanation for AI and player tooltips. Personality adjusts decisions; it does not bypass every constraint.

A warfighting monopolist is allowed to choose use while winning an ordinary war. Remove the current mandatory existential/losing-core-territory gate for this branch. Keep stricter gates for other doctrines. Conversely, nuclear possession by an opponent is not an absolute no-use rule.

Monopoly is a strategic assessment, not a permanent flag awarded to the first builder. Recompute it when arsenals, intelligence, guarantees, or reach change. An unseen second arsenal can make perceived monopoly wrong; do not give the AI privileged access to that secret.

No hardcoded USA/USSR, NATO/Warsaw Pact, 1945/1983 trigger, mandatory bipolar world, or inevitable liberal international order. Reputation and nuclear taboo emerge from use, pledges, opposition, and institutions, with configurable decay. No first-use immunity merely because the UN has not formed.

## 10. UI and player agency

Extend the existing nuclear programme interface with:
- Doctrine, readiness, authority, change restrictions, and current recurring costs.
- Domestic supporters/opponents, named lobby targets, and why they care.
- Capability bands, reliability, fatigue, and investment choices.
- Incident exposure, catastrophic-use conditions, and available safeguards.
- Active crises, red lines, offers, deadlines, relevant guarantees, and action history.
- Observed foreign capability with confidence and observation date.

Keep production funding separate. The next warhead and the current crisis should not compete for the same progress bar.

Before a risky authority change, state plainly that an incident may cause use without further approval. Every incident explains the relevant choices and conditions in the aftermath. Avoid fake precision in hidden-risk estimates.

Human and AI actions share effect/eligibility helpers. Retain JE scripted buttons as the AI path where required by the current architecture; GUI-only controls must not silently exclude the AI.

## 11. Implementation architecture and capability gates

Suggested new files: `nuclear_crisis_*` scripted values, triggers, effects, events, and widget; names are proposals, not registered engine APIs.

Country state: doctrine, readiness/current transition, authority, reliability, strain, investment, cost cache, cooldowns, and incident ownership. Persistent crises/guarantees use script containers and country lists where validated, following covert-network patterns.

One canonical crisis record owns each dispute. Participants reference it; they do not independently roll duplicate incidents or apply settlement effects. Deterministically choose one update owner. Keep pair/dispute identity, offer revision, consumed-outcome flag, and event generation/version. Revalidate scopes and generation on every delayed response.

Phase 0 must prove:
| Question | Existing evidence | Required fallback / boundary |
|---|---|---|
| Can a play/war be persistently identified, including its target and goals? | Current scripts iterate plays and test roles; direct target hopping has restrictions | Verify container references/lifetime; otherwise use a country-pair crisis with one selected dispute and explicit revalidation |
| Can script pause/reverse a play or remove a demand? | Existing code only adds escalation | Do not depend on it; native settlement observation and nuclear-only stand-down |
| Can guarantee/treaty terms and native lobby appeasement be changed safely? | Existing articles and vanilla lobby channels | Probe exact scopes; use bounded agreements/IG effects only where honestly labeled |
| Can a peacetime mistaken launch create the proper war and response context? | Existing launch actions require wartime targets | Use the pair-scoped peacetime exchange in §0.4; play-test the native war transition after a refused stand-down |
| Can incoming attacks support a genuine-warning event variant? | Not established by this design | False-alarm family only, without invented incoming attacks |
| Can doctrine govern every launch entry point? | Strategic/tactical actions and effect helpers already exist | Enumerate events, UI, AI, retaliation, and incident calls; route through one authorization/dispatch layer |
| Can covert intelligence hide exact stockpiles consistently? | Existing networks plus public ranking widget | Audit all ordinary UI/loc surfaces; use an explicit public-information first phase if hiding is not yet complete |

Do not promise nuclear alerts will change vanilla war-declaration or backdown AI without a proven modifier/hook. Scripted crisis offer AI can respond to deterrence independently; extending native AI behavior is a separate verified integration.

All actual launches reuse one dispatch path: revalidate ownership/stock, consume once, apply existing strike outcome, record attacker/victim, notify response systems once, and log the incident. Failed dispatch cannot consume a second weapon or award political success. Existing effect ordering must be audited before factoring it.

Bound automatic retaliation by available stock, valid enemies, incident IDs, and response cooldowns; no recursive effect loop that instantly empties world arsenals. A retaliatory decision can still escalate severely.

Handle annexation, civil war, rank changes, regime changes, capitulation, and removed targets explicitly. No automatic duplication of arsenals into both civil-war successors. A disappearing guarantor ends or invalidates the guarantee; a regime change reevaluates policy after initialization rather than resetting stockpile.

Old saves retain arsenals and gain conservative defaults: existential deterrence, routine readiness, central authority, no unresolved incidents. Start upkeep after initialization with a visible notice. Disarmament removes armed readiness and pending launch eligibility directly, even if the programme JE deactivates before its pulse.

Keep persistent armed-country upkeep outside the production JE. If the nuclear rule is disabled, stop new crises/incidents and clear this system's costs and temporary effects safely; do not destroy saved stockpiles or duplicate existing rule cleanup.

Cache display values on pulses. Iterate active records, not all possible country pairs. Safely clean orphaned containers, offers, and pending incident tokens. UN events are conditional hooks, not a requirement; world-war mechanics are optional; no covert network is required to open a crisis.

## 12. Delivery phases

| Phase | Deliverable | Exit condition |
|---|---|---|
| 0 — engine probes | Validate §11 capabilities in console harnesses; record supported effects and limitations | Working dispute identity, one valid offer lifecycle, launch-call inventory, and political-hook evidence |
| 1 — posture and incentives | Three policy axes, upkeep, domestic rewards/costs, AI choices, doctrine-aware launch eligibility, migration | Same rules for human/AI; monopolist ordinary-war use possible; posture toggles cannot farm rewards |
| 2 — bilateral crisis | One existing play/war, named objective, warning, reciprocal stand-down, native outcome observation, UI | A complete playable crisis can de-escalate, continue conventionally, or reach use without unsupported settlement promises |
| 3 — dangerous posture chains | Unconfirmed Warning, Cost of Permanent Alert, and an in-war delegated-command failure; shared launch dispatch | Costly near misses and genuine adverse branches work, with clear prior authorization and no duplicated launch |
| 4 — guarantees and arms control | Defined defensive coverage, programme freeze/security exchange, inspections and breach lifecycle | Small-state gameplay; guarantor refusal and agreement expiry have coherent consequences |
| 5 — intelligence and wider incidents | Consistent uncertain arsenals, exercise misinterpretation, monopoly event, covert and UN integration | No exact-information leaks or mandatory UN/covert dependencies; global campaign risk calibrated |

Phases are implementation slices, not reasons to postpone the owner's risk requirement indefinitely: do not call the posture rework complete before phase 3. Phase 1 must already advertise the limited implemented behavior honestly; dormant incident-risk UI must not claim actual hazards.

Doctrine/capability decisions precede adding dozens of events. First prototype one full crisis and one full failure chain, then expand.

## 13. Validation and balance acceptance

Implementation requires in-game verification; this documentation PR does not claim it.

Required scenario matrix:
- Two cautious nuclear peers settle a crisis without loss of credibility for fulfilled objectives.
- A militarist/fascist sole nuclear power chooses first use in an ordinary war; another declines because costs outweigh utility.
- A democratic monopolist can adopt first use; a fascist power facing assured retaliation can exercise restraint.
- A conventionally weak state with a small survivable arsenal deters a stronger aggressor.
- A non-nuclear beneficiary is protected against a covered threat but receives no automatic offensive guarantee.
- A strong anti-target lobby rewards credible pressure only against its named target; a pro-target lobby objects.
- Strong Armed Forces produce meaningful posture incentives without universal maximum-alert preference.
- A verified compromise satisfies some hawks; repeated empty ultimatums lose credibility.
- High-alert peacetime produces maintenance/false-alarm chains; routine countries are not constantly interrupted.
- Central authorization contains a false alarm; warning/delegated authority can produce actual use under eligible conditions.
- A failed incident can occur without a crisis; a nuclear monopolist never receives a nonsensical known-rival missile alert.
- No UN, no covert system, no world-war system, no native lobby, and technologically early nuclear games remain playable.
- Annexation, civil war, disarmament, save/reload, simultaneous crises, duplicate event responses, and destroyed targets leave no orphan costs or duplicate arsenals.
- Human and AI legality match; paused/funding-zero programmes cannot evade armed-country upkeep.

Simulate peace decades and clustered crises for worlds with 1, 2, 8, and 20 nuclear powers. Report incident frequency, near-miss/use branches, first-use reasons, time at each posture, political rewards, costs, and successful settlements. Calibrate the world's aggregate risk, not just a single country's monthly chance.

Acceptance goals: no posture dominates across threat and domestic conditions; routine central control has very low catastrophic risk; prolonged risky postures have measurable risk and useful benefits; informed investments reduce risk; no launch from an empty arsenal; no guaranteed compliance merely because an ultimatum is nuclear.

Run existing CI/audits for implementation, add meaningful lifecycle/dispatch and probability checks, and use dedicated in-game harnesses for scope behavior. Record observed outcomes, not just parse-clean status.

## 14. Historical inspiration and remaining design choices

Historical references inform event structure, not tag/date requirements:
- Geoffrey Forden, [False Alarms on the Nuclear Front, PBS NOVA](https://www.pbs.org/wgbh/nova/missileers/falsealarms.html): the 1983 warning incident and other warning failures suggest independent corroboration, professional judgment, and institutional follow-up. The game branches are fictional; historical near misses are not proof a launch was inevitable.
- [US Office of the Historian, document 91, FRUS 1981–1988 volume I](https://history.state.gov/historicaldocuments/frus1981-88v01/d91): contemporary discussion illustrates the changing credibility of nuclear threats and competing response doctrines. Game mechanics are abstractions, not a reproduction of a national war plan.

Implementation decisions to settle through phase 0/prototyping:
- Exact supported settlement and peacetime-launch hooks.
- Final numerical upkeep, approval, fatigue, credibility, and risk values.
- Whether capability investment uses a dedicated programme allocation or existing buildings/modifiers.
- The first viable uncertain-intelligence model and public ranking migration.
- Scope of guarantee chains and maximum concurrent crises.

Until resolved, the conservative fallbacks in §11 govern. Do not silently replace actual accident risk with harmless flavor, hardcode historical blocs, or restore the universal severe-threat gate that excludes the requested monopoly scenario.
