# Play-test notes of 2026-12-03: plan

> **For agentic workers:** each work package below is one pull request unless it says otherwise. Read the section
> of the system's doc each package names before writing anything, and run `python3 scripts/lessons.py <name>` on
> any effect, trigger or modifier the mod has not used before. Packages marked **Owner** wait for the owner's
> answer to a question in § Decisions; the rest can start now.

**Source:** the owner's notes from a play-test of a build from before the last few merges, which the owner doesn't
expect to change any of them. Each note is quoted at the head of the item that answers it.

**What this plan is:** for each note, what the script does now and why the note follows from it, the change, the
files, the tests and whether the player guide changes. It fixes no figures the owner has not seen. Where a note is
an idea rather than a defect (the colony fleet, Favor buying holdings), the package is a design spec for the owner to
approve before any code.

**Global constraints** (every package):

- The repository's rules hold: `CLAUDE.md`, `.claude/rules/script.md`, `.claude/rules/gui.md`,
  `.claude/rules/localization.md`. Never hand-edit a generated file (`te_pa_gen_*`, `te_pa_generated_l_english.yml`,
  `gui/00_te_law_effects.gui`); change its generator and run it.
- Private Actors stays behind `te_pa_on`; every new number is a named value in its area's values file, marked a first
  guess; a tooltip inside a row reads the row only (gotcha #24), so a new figure on the page is copied by
  `te_pa_row_sync`; secret holdings stay secret on every new surface (`private_actors.md` § The Window, "Secrets").
- A save from before a package must load and play without a script error: a new variable's reader treats unset as
  its fallback (`te_pa_v_<name>`).
- Each PR body carries the "Player guide" line; a package that changes what a player sees updates the chapter named
  under it at its present depth and rebuilds the PDF.
- `timeout 1500 .venv/bin/python scripts/preflight.py` green before each push.

## Contents

| Package | Note(s) | Kind | Size | Waits on |
|---|---|---|---|---|
| D1 | Subjects lose land to decolonization; subjects annexed without the overlord's say | rules | M | Owner (D-a) |
| D2 | Decolonization's criteria too aggressive (Corsica, the Balearics, Morocco) | rules | M | measurement |
| S1 | No alert when marines or ship crews go unreplenished | display | S | none |
| S2 | Space Marine tooltip says nothing of garrisons; Moon and Mars show no population | display | S | none |
| S3 | Colony fleets as real fleets with a colony ship type | design spec | L | Owner (S-a) |
| T1 | Treaty articles' AI value by treaty length | rules | M | none |
| P1 | Every firm wants Dominance | rules | M | measurement |
| P2 | Favor is hard to earn | rules + display | M | Owner (P-b) |
| P3 | Favor spent on holdings where the government wants them | design spec | L | Owner (P-c) |
| P4 | Giant firms hold too few holdings | rules | M | Owner (P-d) |
| P5 | Technology gates for the violent actions and their counters | rules | S | Owner (P-e) |
| P6 | Oversight doesn't reach organizations; per-actor toggles | rules + display | S | Owner (P-f) |
| U1 | A firm's page shows no support for interest groups | display | M | none |
| U2 | Aims and kinds as concepts; "Its Demand" names the demand | display | S | none |
| U3 | A holding's ceiling has no breakdown | display | M | none |
| U4 | The country's concessions abroad can't be collapsed | display | S | none |
| U5 | Posture wording, and a wording pass on the system's text | text | S | none |
| U6 | The law tooltip's Firms block formatting; the Enact button's tooltip | display | M | Owner (U-a) |

Order: the S-sized display and text packages first (U4, U5, U2, S1, S2, and P6's first step), which need no
answers; then the measurements D2 and P1 need, on the owner's saves; then the rules packages; the two design specs
whenever the owner wants to take them up. U3 and P4 both touch the strength step's ceilings: land U3 first so P4's
ceilings show their terms.

## D1. Subjects lose land to decolonization; subjects annexed without the overlord's say

> "Subjects losing land to decolonization, being annexed without player say is annoying"

**What the script does now** (`docs/systems/mod_systems/decolonization.md`):

- **A subject runs decolonization as if it were independent.** `je_colonial_empire`'s `is_shown_when_inactive` and
  `possible` (`common/journal_entries/je_colonial_empire.txt:17`) have no `is_subject` test, nor do the re-entry
  checks (`ce_reentry_due`, `ce_entry_unlocked` in `common/scripted_triggers/colonial_empire_triggers.txt`) or the
  monthly separation pass (`common/on_actions/colonial_geography_on_actions.txt:27`). An AI subject of the player
  therefore releases states through the three AI-only buttons (`ce_release_colonial_territory`,
  `ce_planned_decolonization`, `ce_round_table_conference`, `common/scripted_buttons/colonial_empire_buttons.txt:29`,
  `:71`, `:141`; Planned Full Decolonization gets +30 below great-power rank, which most subjects are), takes
  declarations of independence below 40 and the collapse wave at 0.
- **The overlord has no say.** `form_decolonized_country` creates the new country with `origin` the subject
  (`common/scripted_effects/decolonization.txt:545`). The overlord hears only the liberation-contagion notice, and
  only if it runs the entry itself, which then also gives it a year of `colonial_stability_negative_event`
  (`decolonization.txt:207`): it pays for its subject's release and could do nothing about it.
- **A subject's geography is read without its overlord.** The fill that decides "separated from the capital" crosses
  only the subject's own states (`owner = scope:ce_fill_country`, `common/scripted_effects/colonial_geography_effects.txt:78`),
  so a subject whose land is split by its overlord's states reads the far part as a colony.
- **Nothing in the mod annexes a subject unasked.** Every `annex` site excludes subjects or is the overlord's own
  choice: the colonial collapse (`is_subject = no`, `common/scripted_effects/colonial_collapse_effects.txt:59`),
  Operation Polo (`te_operation_polo_triggers.txt:52`), a voluntary union (`irredentism_triggers.txt:253`), the
  overlord's `annex_subject_peaceful`. The "annexed" the owner saw is most likely the subject's own AI carving new
  countries out of its land; if it was a true annexation, it came from vanilla or a war, and the save's log names it
  (the `log-triage` skill).

**Change** (rules, M; § Decisions, D-a):

- [x] **The fill counts the overlord's land.** At `colonial_geography_effects.txt:78`, a state links where its owner is
      the country, its overlord, or a direct subject of either; a subject's land joined to its capital through its
      overlord's is no colony. Cases in `test_colonial_geography.py`.
- [x] **The overlord decides for a subject it plays.** Recommended: while the subject's overlord is a player, the
      subject's AI release buttons and its release options are held (the civil-war hold's pattern,
      `colonial_ai_holds_colonies_in_civil_war`, `colonial_empire_triggers.txt:693`), and a release the subject would
      have made becomes an event to the overlord: allow it (as now), or forbid it (the subject's liberty desire and
      its bar pay). Declarations of independence in a subject's colonies go to the overlord too, with its concede,
      negotiate or fight. Alternative: a subject of a player runs no entry at all (a subject test in `possible` and
      the re-entry triggers, an invalid outcome, `test_colonial_empire_reentry.py`); simpler, but the subject's
      colonies then never feel decolonization.
- [x] Spare an overlord the contagion's year of crisis for its own subject's release (`decolonization.txt:207`: skip
      `scope:decolonizing_parent`'s overlord).

**Guide:** `12-decolonization.md`'s "Freeing colonial subjects" (about lines 370–391) says nothing of subjects running
their own entry; add how a subject's releases reach its overlord. Its AI-behaviour section (605–638) too.

## D2. Decolonization's criteria are too aggressive

> "Decolonization criteria seems aggressive - Italy loses Corsica, Balearic Islands, for example, Arabia loses Morocco
> when one state blocks full land connection"

**What the script does now.** A state is a colony (`is_overseas_colonial_state`,
`common/scripted_triggers/colonial_empire_triggers.txt:350`) when it is all of: not a homeland of the owner's
cultures; 100,000 people or more; separated from the capital (the monthly fill above, over land through its own
states; a strait counts only between two homelands of its primary cultures); distinct (a culture sharing no heritage
trait with its primaries is over 10% of it); held down (unincorporated, that people's acceptance under 60, or a
standard of living under 80% of the country's); and not settled land (its primaries not over half). There is no
distance test, no tolerance for one foreign state in the way and nothing for islands.

- **Corsica:** in the map's adjacency (`scripts/analysis/demographics_state_adjacency.json`) its only link is a strait
  to Sardinia, which has none to the mainland, so it is always separated. Corsican shares Italy's heritage, so it is
  distinct only through another culture over 10%, most likely French pops (not verified: the census event
  `te_debug_colonial_empire.4` on the owner's save will say).
- **The Balearics:** no land or strait link, so always separated; Catalan shares no heritage trait with Italian.
- **Morocco under Arabia:** Maghrebi and Berber homelands are not Arabia's until the `cm_arab` merge takes Maghrebi
  in (`common/cultures/te_merged_cultures.txt:1492`); Berber over 10% makes it distinct; and its land route east runs
  through Oran, the Sahara, Libya and Egypt, so one foreign state on it cuts Morocco off. A release also takes every
  connected state that is a homeland of the new country's culture (`decolonization.txt:572`), so neighbouring
  Maghrebi states go with it.

**Step 1, measure** (no PR): on the owner's save, the census event lists each colony and which signals hold. Record
which of the four changes below each wrongly counted state needs.

**Step 2, change** (rules, M; § Decisions, D-b picks):

- [x] **Near islands.** In the fill, a state with no land neighbour, in the capital's strategic region and sharing a sea
      node with a linked state of ours counts as linked (`any_sea_node_adjacent_state`, one hop only,
      `scripting_best_practices.md:666`). Corsica, the Balearics and Malta are in `region_southern_europe` with Lazio,
      so Italy keeps them; Britain's Malta, Cuba, Puerto Rico and Taiwan stay colonies of anyone whose capital is in
      another region.
- [x] **One state in the way.** A state of ours counts as linked when it borders a foreign state that borders one of
      our linked states, straits excluded, as `ce_protectorate_state_borders_linked` reads
      (`colonial_geography_triggers.txt:175`). That answers "when one state blocks full land connection". The owner
      may want the gap held to a state of a subject or an ally (D-b).
- [ ] **Kin count as ours** (owner's call): the settled-land test counts every culture sharing a heritage trait with our
      primaries, not only the primaries. Clears Morocco and Corsica, not the Balearics.
- [ ] **Distinct only at home** (owner's call): a distinct culture counts only where the state is its homeland, so a
      settler minority (French in Corsica) no longer makes a state a colony.

Recommended: the first two, which answer the note's geography, then the census again before taking the other two.
Tests: `test_colonial_geography.py`'s cases (its `CASES` table and the regex that reads the trigger).
**Guide:** `12-decolonization.md`'s colony test (about lines 33–56) and `17-reference.md` (line 43).

## S1. No alert when marines or ship crews go unreplenished

> "When you are not replenishing marines or ship crews due to lack of personnel, it should have an alert and/or red
> icon."

**What the script does now** (Full Colonies only; `docs/systems/mod_systems/space_race.md`). Space Forces Personnel
capacity comes from Space Forces Bases (`common/script_values/sr_fleet_values.txt:642`); in service is hull strength ×
100, 1,000 a marine battalion and 1,000 a personnel module level; the room is capacity less in service (`:732`). Hulls
in the reserve wait for crews while the room is short (`sr_pers_reserve_waiting`, `:759`), and a fleet's marines
refill only at Earth from the same room (`sr_fl_marines_refill_at`, `common/scripted_effects/sr_fleet_effects.txt:311`).
The Space Command's Crewed cell turns red only while the crewed share, capacity over in service, is below 1
(`sr_pers_short`, `common/scripted_triggers/sr_fleet_triggers.txt:662`). At exactly full capacity the share is 1 and
the cell reads a green 100% while hulls wait and marines go unfilled; the waiting hulls show only inside the Personnel
and Reserve hovers.

**Change** (display, S):

- [x] At the month's close (`sr_pers_close`, `common/scripted_effects/sr_space_forces_effects.txt:122`) and after a
      Launch click (`sr_reserve_launch`), store `sr_pers_unfilled`: hulls waiting (`sr_pers_reserve_waiting > 0`) or a
      fleet at Earth with room for marines while the room holds less than a battalion (a per-slot test generated by
      `scripts/generators/gen_space_fleets.py`). Cached, since an alert's `valid` may not walk lists
      (`test_top_bar_alerts.py`).
- [x] A top-bar alert reading only that flag (`common/alert_types/te_space_race_alerts.txt`, the pattern of
      `sr_earth_fleet_inbound`), its loc and its click to the Space Command (`gui/00_te_alert_clicks.gui`), and an icon
      drawn as an object on a transparent ground (`test_alert_textures.py`; `scripting_best_practices.md` § "An
      Alert's Texture Must Be an Object on a Transparent Ground…"). Its description gives no figure that can be gone
      by the time it is read.
- [x] The Reserve cell (`gui/journal_entry_widgets/space_race_widget.gui:10050`) red while the flag holds, its hover
      saying how many hulls wait; the fleet card's marines figure red where that fleet is short
      (`gen_space_fleets.py`).

*Done:* the Reserve figure is red while hulls wait (read live), not while the flag holds, since the flag also holds
for marines alone; the marines half shows on the fleet cards.
**Guide:** `16-space.md` § Space Forces Personnel: one sentence on the alert and the red Reserve cell.

## S2. The Marines concept omits garrisons; Moon and Mars show no population

> "Space Marine tooltip needs to explain garrison use too."
> "Moon and Mars should show total population of yours on bases there (relevant for garrisons)"

**What the script does now.** No key says "Space Marine"; the hover the marines figures link is the concept
`concept_sr_marines_desc` (`localization/english/te_concepts_l_english.yml:925`). It explains defence against seizure
and leaves out the two other uses: the Garrison order (option b of `space_race_events.94`,
`events/space_race_events.txt:4779`: two battalions within twelve months, `sr_garrison_marines_needed`, then −25
autonomy for ten years and the order's other terms, `sr_site_garrison_take_effect`), and holding a colony by force
(a battalion holds 100,000 people, `sr_fleet_values.txt:227`). Colony people are global variables a site
(`sr_site_pop_<key>`), not pops, and no value sums one country's people on one world: `sr_offworld_pop_total` is
every world's.

**Change** (display, S):

- [x] Two sentences in the concept: the Garrison order and what it needs, and the hold of a colony by force at a
      battalion a 100,000 people, each figure read from its script value rather than written in.
      `test_space_fleets.py` asserts the concept's Training Ground figures, so keep that text.
- [x] `sr_world_people_<moon|mars>` generated by `scripts/generators/gen_solar_sites.py` over the world's sites whose
      holder is the country and that are not occupied (the per-world terraforming values are the pattern), shown in
      the system map's Moon and Mars hovers (`je_space_race_widget_map_loc_tt_*`) and on the colony page's Defenses
      marines tile beside the battalions a hold needs. Read through `JournalEntry.GetCountry` (the tab shows in
      National Info). `test_space_race_map.py` holds the blocks.

**Guide:** `16-space.md`, the marines and garrison text (§ Blockade, seizure and destruction): one sentence on the
world's population figure and where it shows.

*Done:* the concept also reads the break level and the garrison's autonomy cut from their values. The page tile shows the world's people beside the marines figure, and its hover adds the battalions a hold of them all would need (`sr_world_hold_need_<world>`): the tile has no room for both figures.

## S3. Colony fleets as real fleets

> "Idea: make 'colony fleet' built in the solar colonization phase of the space race spawn actual fleets, with a
> special 'colony' ship type, and have it travel and colonize the same way as fleets travel and land troops."

**What the script does now.** A colony fleet is bought from the entry's progress and dispatched into one of six
abstract slots (`sr_cf_<n>_site`, `_depart`, `_arrive`; `common/scripted_effects/sr_colony_fleet_effects.txt:37`),
travels on the launch window's transit months and founds its site on arrival (`sr_cf_arrive_<key>`); it is never
intercepted. Fleets (Full Colonies only) are nine script slots with five roles (`gen_space_fleets.py:89`), moved by
`sr_fl_dispatch` and `sr_fl_arrive_at`, and land marines through the Marines popup (`sr_fleet_land_on_sgui` →
`sr_fl_land_pick_at`). Neither is a vanilla fleet on the map.

**Feasible, under Full Colonies only** (Simple Colonies and Races Only have no fleets and keep today's path). The lean
design follows Land: a colony fleet's dispatch under Full puts a colony ship into a fleet at Earth (a counted
per-slot variable rather than a sixth role, since roles are continuous strength and a colony ship is a whole thing),
the fleet travels with Go, and a Found row in a popup like the Marines one founds the site. What changes: `ROLES` and
its loops (the reserve, the orders, transfers, battle cuts, crews, the cards) or the new counted variable's own path;
the inbound record (`sr_cf_rebuild_inbound`); the Colony Fleets panel (`space_race_widget.gui:6658`); the AI, which has
no fleet path to colonize by; the fleets' twin tests. Two traps: a slot below `sr_fl_minimum_strength` is cleared each
month, so a fleet of colony ships alone needs an exemption; and a colony ship in a fleet can now be caught in battle,
which today's colony fleets never are.

**Package: a design spec** for the owner (§ Decisions, S-a): whether the abstract path stays for Simple Colonies,
whether colony ships can be lost in battle, what the AI does, and whether a fleet may carry both marines and colony
ships to seize and settle in one trip.

*Spec:* `docs/superpowers/specs/2026-12-04-colony-ships-design.md` (2026-12-04), with the owner's answers of the
same day: colony ships as a counted cargo shown as a ship type, Automatic and By hand dispatch, Found on the Marines
popup's pattern, the battle rules, the AI's dispatch-only path with its guards, and four PRs. Its § 13 records the
decisions (C-1 to C-10), S-a's among them.

## T1. Treaty articles' AI value by treaty length

> "Vanilla made some treaty articles AI value dependent on treaty length - we may want to do the same."

**What vanilla does** (1.15, `vanilla_parsed/common/`). Every length term sits in `ai = { contextual_accept_score }`,
the one AI field that has `scope:treaty` (`scripting_best_practices.md`, the bullet at line 2553; the mod's
earlier `scope:treaty` reads in `inherent_accept_score` never applied, per the comment at
`common/treaty_articles/05_transfer_money.txt:450`). Each is guarded by `NOT = { exists = scope:is_treaty_active }`,
so it weighs a proposal, not a treaty in force, and each uses the desc `DIPLOMATIC_ACCEPTANCE_BINDING_PERIOD`.
Three patterns:

- **A, a commitment one side gives:** the script value `treaty_binding_period_commitment_acceptance`
  (`script_values.json`): past five years, the giver −2 a year (at most −50), the receiver +1 a year (at most
  +25). Used by `guarantee_independence`, `support_independence`, `military_assistance` and `law_commitment`.
- **B, a mutual tie:** `alliance` and `defensive_pact`: both sides −(years × 5 − 25), at most −50: 0 at five years,
  −25 at ten, −50 at fifteen.
- **C, a sum paid over time:** `money_transfer`: past five years the payer −quantity ÷ 25 and the receiver
  +quantity ÷ 100 (at most +75), each scaled by (days − 1825) ÷ 3650, at most 1. The mod's copy of it is vanilla's.

Vanilla puts no length term on `treaty_port`, `foreign_investment_rights`, `trade_privilege`, `goods_transfer`,
`military_access` or `transit_rights`; `static_treaty_acceptance` already charges every treaty of 50 years or more.

**The mod now.** Only `money_transfer` scores in `contextual_accept_score`; every other mod article has fixed
`inherent_accept_score` terms and no length term.

**Change.** Add the vanilla term that fits each ongoing article, in a `contextual_accept_score` of its own:

| Pattern | Articles |
|---|---|
| A (the source commits) | `nuclear_guarantee` (`115_nuclear_guarantee.txt`), `nuclear_security_assistance` (`116_…`), `nuclear_basing` (`125_…`), `swap_line` (`111_…`), `lender_of_last_resort` (`112_…`); the aid articles in `extra_treaty_articles.txt`: `crisis_resolution`, `education_aid`, `healthcare_aid`, `security_aid`, `development_assistance`, `science_aid`, `science_aid_2`, `nuclear_program_aid`; `extend_influence`, `request_influence` |
| A (an imposed restriction, as `law_commitment`) | `enforce_privatization` (`105_…`), `demilitarized_zone` and `forced_disarmament` (`107_…`), `enforce_emissions_reduction` (`109_…`), `imposed_currency_peg` (`113_…`), `debt_receivership` (`114_…`), `nuclear_disarmament`, `nuclear_program_pause`, `suppress_subject_liberty`, `join_united_nations` |
| B (mutual) | `intelligence_sharing_pact`, `joint_military_exercises`, `nuclear_arms_limitation` (`117_…`), `grid_interconnection_agreement` (`123_…`), `cultural_exchange_program` (`108_…`); `currency_peg` (`110_…`) is directed, so A may fit it better |
| C (a quantity over time) | the five `te_seabed_lease_*` (`122_seabed_lease.txt`): the lessor already weighs `input_quantity` |

Left alone, as vanilla leaves its own: the concessions (`minority_protection`, `free_port_concession`,
`corporate_concessions`, `religious_mission_rights`, `archaeological_concession`, `excavation_permit`) and the one-off
articles (a company disbanded or seized, cultural property, a monument, `te_cede_colony`, `population_transfer`,
`te_reparations`).

**Steps.**

- [x] Check `treaty_evaluation_scope_audit.py` (and its test) accepts `scope:treaty`, `scope:is_treaty_active`,
      `scope:source_country` and `scope:other_country` in `contextual_accept_score`; extend it if not.
- [x] Add the terms, reusing vanilla's script value for A rather than a copy, and vanilla's desc key.
- [x] A test (`test_treaty_length_ai.py`) holds each article in the table to its pattern, so a new ongoing article
      is a decision rather than an omission.
- [x] Extend `scripting_best_practices.md`'s scope list (lines 2429–2435) with `contextual_accept_score`'s scopes.

**Guide:** `09-diplomacy.md` already says how the AI weighs several articles (its treaty tables): one sentence
there that the AI asks more for a longer commitment, and nothing per article.

## P1. Every firm wants Dominance

> "All 15 of my companies in 2020 want Dominance due to Market Power, even when they share their sector with
> another company (I am half the world economy and my foreign investment constitutes ~20% of the other half, so
> maybe fair?)"

**What the script does now** (`private_actors.md` § Goals, § Market Power). Dominance's pressure is Market Power ×
100; Market Power is Hold × Reach. Two causes are likely, and they need different fixes:

1. **Hold counts levels the firm owns abroad.** Hold's first factor is the firm's owned levels of its building types
   over its home market's levels of them (`te_pa_hold_own_ratio`, `common/script_values/te_pa_core_values.txt:357`).
   The owned levels are the headquarters' `"num_building_assets_of_type(building_X)"` summed over its types
   (`te_pa_gen_own_levels`, generated), and that count is worldwide: no value reads a company's levels in one
   country (`scripting_best_practices.md:1743`, "`num_building_assets_of_type` Counts a Company's Levels
   Worldwide…"). The cartel cut already holds each type's count to the country's levels of it (#2288); Hold only
   caps the whole ratio at 1. A firm of a country whose firms own a fifth of the rest of the world can read a Hold
   near 1 at home while sharing its sector, and two firms sharing it can read more than the whole market between
   them. This is a defect whatever the answer to the owner's "maybe fair?".
2. **Nothing else presses.** In a prosperous, stable, free-trading economy that leads in technology, most goals read
   0: Cheaper Inputs needs an input above its base price, A Protected Market an import below base, Survival a
   prosperity under 50, A Technical Lead a gap, Labor Peace turmoil. A goal with pressure 0 is out of the running, so
   Dominance wins at any pressure above 0, helped by the prosperous and boom weights. Reach's world share
   (the square root of the market's share of world production, 0.71 at half) is working as designed.

**Step 1, measure** (no PR): extend `scripts/analysis/pa_save_scan.py` to print for each firm its own levels, its
market's levels, Hold, Reach's three parts and all eight pressures and weights, and run it on the owner's 2020 save.
That shows which cause carries each of the 15.

**Step 2, change:**

- [x] **Hold by type, shared out.** For each building type t, a firm's count is min(its count of t, the market's
      levels of t); where the country's firms' counts of t together pass the market's levels of t, each is scaled by
      the market's levels over their sum, so firms sharing a type never hold more than the market between them. This
      is the owner's rule for cartels of 2026-12-02 ("strictly less than... the effect of a single firm formed from
      them combined"), and the cut's per-type sums (`te_pa_cut_refresh`) are the place to collect them. Generator:
      `scripts/generators/gen_private_actors.py` (`te_pa_gen_own_levels` a type at a time, and a country cache of the
      per-type sums written before the firms' turns read it). Tests in `test_private_actors_power.py` with a
      two-firm model; the self-check `power_parts` gains `over_market` per type.
- [x] **If step 1 shows cause 2 carries firms** after the Hold fix, one of these, the owner's pick (§ Decisions,
      P-a): (a) Dominance eases once the firm holds what it can: its pressure × (1 − its cartel's strength over its
      ceiling) while it holds a cartel, so a cartel at its ceiling stops crowding out other goals; (b) a pressure for
      A Technical Lead at the frontier (keeping a lead: research by foreign firms in its sector), so a leader has a
      second want; (c) accept it: a hegemon's firms seek dominance.
      *Measured 2026-12-04 (branch `pn-pa-hold`) on the 2020 Byzantium save: the Hold fix moves Hold by 0.03 at most
      there and the other goals don't read 0 (A Friendly Law 50 to 60 for fourteen, 30 for the fifteenth). The owner
      picked (a) on reading it ("they have achieved their goal so will attempt to improve their condition in other
      ways") and asked for Hold to count only levels inside the market (#2289: "this would be good"), but not for
      grouping by good. Both built on the same branch: projected on that save, nine of the fifteen stay on Dominance.*

**Guide:** `03-economy.md` § Firms and their goals states Market Power's formula; update its Hold sentence.

## P2. Favor is hard to earn

> "Favor feels hard to get from firms - I have free trade and antitrust, so I cannot move tariffs for them or grant
> charters. Law enactments in their favor (and tariff moves) are necessarily rare. Getting a legal basis they want
> seems rare (maybe I just don't know or am not paying attention to where they want it?), petitions are rare (they
> probably should be kinda rare, so the player isn't spammed with them)."

**What the script does now** (`private_actors.md` § Favor, F2). Favor is earned unasked by: a law the firm is for
coming into force (once a law group in ten years); a tariff moved its way (5; none under Free Trade); a legal basis
where it has an ask abroad (12); a charter granted (15; Grant a Charter needs Guilds and Chartered Monopolies); a
suit against the cartel that sells it an input (5); and a petition met pays twice. A Favored firm adds 1 a year below
20. Under Free Trade and Antitrust Enforcement, three of the five routes are shut, and the legal-basis route is
hidden: the firm's ask is stored (`te_pa_cn_ask`, `te_pa_cn_ask_host`) but shown nowhere a player looks for it.

**Change, in two parts:**

- [x] **Show what each firm would thank us for** (display; no owner's answer needed). A "What Our Firms Want" block
      on the Favors card of each page and a short list under the tab's overview (collapsed, as the ledger): each
      firm's open asks with the Favor each would pay: the law it campaigns for (`te_pa_camp_law`, else its best law
      pick), a legal basis in a named host (the ask above), a charter, a suit against its input's cartel, a tariff
      where one can collect. Each figure is the earn table's own value, read through the same script value the
      payment uses, so the two never drift. The host's country gets a line on its Abroad row ("Firm X would welcome
      a legal basis here").
      *Built 2026-12-04 (branch `pn-pa-favor`): the tab's section under Standing Orders (collapsed, our own country
      only) and the Favors card's "What It Wants", a line a want read live: the law (its best law pick), the legal
      basis it asks, investment rights for a concession it holds, an export market and a technology. Left out, for
      the owner's call: the charter, the suit and the tariff (each has its own button or petition), the campaign's
      law before the pick, and the host's line on its Abroad row.*
- [x] **New routes that fit a free-trade, antitrust government** (rules; § Decisions, P-b picks which and their sizes).
      Candidates, each once in `te_pa_favor_again_years` a firm as the existing routes are:
      - a trade agreement or customs union opening a market the firm exports to (`te_pa_trade` −1);
      - researching the technology a firm seeking A Technical Lead names (`te_pa_tech_pick`) while it seeks it;
      - a subsidy on its building types at its seat (vanilla's building subsidy), held a year;
      - an investment-rights treaty with a host where it holds or wants a concession (wider than today's legal-basis
        route, which pays only where it had an ask);
      - the Favored posture's yearly point raised, or paid up to 30 rather than 20.
      *Built 2026-12-04 (branch `pn-pa-favor`), P-b as recommended: an export market (trade privileges, a treaty port
      or no tariffs on its output; a country once a firm, at most once in five years), a technology it named while it
      seeks A Technical Lead, and investment rights where it holds a concession (once a host, on the legal basis's
      list), each 12. Ledger lines 460 to 462; play-test items 649 to 658.*

**Guide:** `03-economy.md` § Favor lists the earn table: add the new routes and the new block.

## P3. Favor spent on holdings where the government wants them

> "Favors from firms still feel kinda useless. Idea: use favors to have them establish holdings where you want (e.g.
> a company town here, concession there, etc.), with favor cost based on how far it deviates from the company's own
> criteria for establishing the holding there. Could also apply to other actors (e.g. ask unions to establish local
> union branch in New York, etc.)"

**What exists.** Invest Here (pa4) is the one request tied to a place: from a state's card, a firm's concession-family
pull on its type in that state for ten years (`private_actors.md` § The State Card, "Invest Here"; § Favor). Each
home holding is one variable on the firm (`te_pa_press`, `te_pa_found_state`, `te_pa_town_state`,
`te_pa_lab_state`), and a firm holds at most two concessions (P4; note of 2026-12-04: since P4's first step the cap
grows with the firm's profit, `private_actors.md` § Abroad, "Size and the cap").

**Package: a design spec** (`docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md`), for the owner to approve,
covering:

- **The requests**, from the state card's Invest Here section, which becomes "Ask a Firm…": Found a Company Town
  (mild) Here, Endow a Foundation Here, Found a Laboratory Here, and, from a foreign state's card where the home has
  a legal basis, Open a Concession Here. A firm that already holds that holding moves it (it keeps part of its
  strength; how much is the spec's).
- **The price:** base × (1 + deviation), deviation from the firm's own rule for that holding: the concession's site
  weight here over its best site's (`te_pa_cn_site_weigh`); for a town, its share of this state's building levels
  over its seat's (the town's ceiling reads that share); for a foundation, how far this state's literacy is from the
  lowest it would pick; for a laboratory, whether its types stand here. With the laws' discount and Grievance terms
  as every request has (§ Favor's price).
- **The AI government:** whether it asks, and when (pa4's Invest Here rule is the starting point).
- **Other actors:** "a local union branch in New York" needs an organization's holdings to stand in states, which
  they don't (the open body, network and armed wing are national). The spec says whether that is P3's second phase
  or waits for P4's option 3.

*Written:* the spec (2026-12-04) covers the requests (its § 3) and P4's third step with the local branches (its § 4);
it recommends shipping the requests first on today's storage (its § 5). Its § 9 holds the owner's decisions.

## P4. Giant firms hold too few holdings

> "I feel like giant companies, like mine, should have more holdings. My largest company is SAP, with a yearly
> profit of ~4.3 billion [...] It spent 67k on Points Bought and 128k on Upkeep, vs earnings of 114M. [...] This
> probably also applies to movements."

**What the script does now.** Four limits stack:

1. **One of each home holding a firm**: a single variable each (the cartel, the regulator, `te_pa_press`,
   `te_pa_found_state`, `te_pa_town_state`, `te_pa_lab_state`).
2. **At most two concessions** (`te_pa_cn_max_firm = 2`, `te_pa_abroad_values.txt:60`), looked for once in 24 months
   (`te_pa_cn_again_months`).
3. **The goal decides the verbs.** Dominance's list (`private_actors.md` § The Trust) holds the cartel (Market Power
   50 or more), the regulator, the press, expansion and campaigns, and the concession search is open only to
   Dominance and Cheaper Inputs. No company town outside Labor Peace; the foundation and the laboratory are
   opportunistic. With every firm on Dominance (P1), every firm builds the same few things.
4. **Prices don't scale with the firm.** A point costs £80 × the world factor on the curve (§ Strength), whatever
   the firm earns, and the Funds cap (five years' accrual) stops the keeping-back once reached. So a rich firm sits
   at its cap with nothing to buy; the investment pool loses nothing, but the money does nothing either.

**Change, in order of cost; § Decisions, P-d, sets how far to go:**

- [x] **The concession cap by size** (built by `pa-giants`, 2026-12-04, to the owner's ruling: ceil(500 × profit ÷ world
      GDP), at least 1, the wait a year above a cap of 2; `private_actors.md` § Abroad, "Size and the cap"):
      `te_pa_cn_max_firm` becomes a script value, 2 plus a step for each band of the
      firm's weight in the economy (`te_pa_funds_level_share`, or its owned levels), up to a ceiling (6 as a first
      guess); and the wait shortens for a firm at its Funds cap. Concessions live on the host's states (two slots a
      state), so only the firm's count and the walk's bound change; the card and the Abroad rows already list any
      number. Check the walk's cost on a large country (`te_pa_cn_site_weigh` runs a site a candidate).
- [x] **Rich firms diversify** (built by `pa-giants`, 2026-12-04: a firm whose size allows two concessions or more and
      whose holdings paid in Funds are all full, at each verb's own price; no seat-share gate on the town; and a
      concession under its cap for any goal; `private_actors.md` § Abroad, "Diversifying"): a firm at its Funds cap whose goal's list found nothing to do takes one opportunistic
      holding verb outside its goal (found a laboratory, endow a foundation, found a mild company town where it
      employs a large share of its seat), in that order, at its usual price.
- [ ] **Several towns, foundations and laboratories a firm** (the owner's choice; L): move each home holding from
      one variable on the firm to a record on its state, as concessions are, and count them on the firm. This touches
      the row sync, the cards, the state card, the strength step and its ceilings, the rivals, the teardown and resume
      sweeps, and the secrecy rules, so it gets a spec of its own, and P3's local union branch rides on it.
      *Spec:* `docs/superpowers/specs/2026-12-04-pa-holding-requests-design.md` § 4 (with P3).

**Movements:** an organization's three holdings are national. "More holdings" for a large movement means branches
in states, which is the same refactor as the third step; until then, larger movements already read larger reach
(strength ÷ 50) on the holdings they have.

**Guide:** `03-economy.md` § Concessions abroad states the cap of two; update it. (It stated only two a state, not a
firm's cap; `pa-giants` added the cap by size and diversifying there.)

## P5. Technology gates for the violent actions and their counters

> "Need to gate some actions with tech (e.g. Terrorism and Antiterrorism)"

**What the script does now.** No organization verb and no state's action against an organization reads a technology
(none of `te_pa_org*`, `te_pa_osa*` names one). The mod's `terrorism_and_anti_terrorism` (era 9,
`common/technology/technologies/era_9.txt:608`) unlocks only the Anti-Terrorism Campaign decree
(`common/decrees/extra_decrees.txt:431`), which the organizations' exposure reads (+10 in its seat's state).

**Change** (rules, S): a gate a verb, read in its `te_pa_orgv*_can_*` trigger and, for the state's actions, its
`te_pa_osa_can_*` trigger with a `custom_tooltip` naming the technology, so a greyed button says why. The owner's
design defaults allow a technology as a hard gate ("physical prerequisites"). A first table for § Decisions, P-e:

| Action | Gate proposed | Why |
|---|---|---|
| Attack, Sabotage of infrastructure, Sabotage (the Union's), Sabotage of a concession | `dynamite` | bombing needs explosives |
| The attack on civilians (B2) | none, or `mass_communication` | pogroms predate any technology; terror as a broadcast strategy does not |
| Assassinate, regicide | none | 1836 had assassins |
| Protect the State | none for its base; `terrorism_and_anti_terrorism` doubles its effect or halves its authority | the counter exists from the start, the modern doctrine improves it |
| Sweep | `identification_documents` | a sweep needs records of who is who |
| Exposure | `mass_surveillance` and `automated_surveillance` add terms | surveillance finds networks |

Each gate is also read by the AI's choice of verb, so an AI organization without the technology picks its next verb.

**Guide:** `07-social-movements.md` § Organizations and militancy ("What a Union does", "The Vanguard or
paramilitary", "The National organization") names each gate where it lists the action.

- [x] **Built** (2026-12-04, branch `pn-pa-gates`), as the table: Dynamite for Attack and the three Sabotages, with a
      fallback to Street Fight and terms for an Armed organization left with no verb; the attack on civilians
      ungated; Identification Documents for a Sweep; Terrorism and Antiterrorism halving Protect's authority; Mass
      Surveillance and Automated Surveillance +5 exposure each. `private_actors.md` § Organizations, "Technology gates".

## P6. Oversight doesn't reach organizations; per-actor toggles

> "I have Oversight on, and have the Socialist movement's organization under Restrained, but I can still run
> Inquiry - why? Maybe Oversight and Suits should have per actor toggles?"

**What the script does now.** The Oversight order walks `every_company` only (`te_pa_orders_month`,
`common/scripted_effects/te_pa_actions_effects.txt:616`), and only the firms' Inquiry is closed on an overseen actor
(`te_pa_sa_not_overseen_tt`, `te_pa_actions_triggers.txt:135`); the organizations' Inquiry
(`te_pa_osa_can_inquiry`, `te_pa_osa_triggers.txt:111`) has no such test. So Oversight never applied to
organizations, and their manual Inquiry stays open: working as built, but the order's text says "Restrained" without
saying "firms".

**Change:**

- [x] **Oversight covers organizations**: a sibling walk over the country's movement actors with an organization
      record and the Restrained posture, opening the organizations' own inquiry at its own price (`te_pa_osa`'s),
      with the ledger's "by standing order" mark; the organizations' Inquiry closed on an overseen one with the same
      tooltip. The order's row and hover say "Restrained firms and organizations". Bring Suits stays the firms' (an
      organization has no cartel).
- [x] **Per-actor override** (§ Decisions, P-f): on each page, beside the posture, "Standing Orders: Follow / Exempt",
      a flag on the record (`te_pa_ord_exempt`) read by `te_pa_ord_sues`, `te_pa_ord_inquires`, `te_pa_ord_audits` and
      the new walk. The posture stays the selector of who is overseen; the flag only takes an actor out. If the owner
      wants the reverse too (oversee a Tolerated actor), the setting becomes three-way: By Posture / Always / Never.

Tests: `test_private_actors_qol.py`'s `OrdersTest` gains the organization walk and the flag.
*Done (first step):* the walk, the closed Inquiry, the order's words and the guide's Oversight row; the ledger's
movement rows gain the "by standing order" mark a firm's had. The per-actor override waits for P-f.
*Done (second step, 2026-12-04):* P-f's recommended form, Follow / Exempt read by both orders, on each firm's and
organization's page under the posture; the flag rides an organization's mirror; the tab counts the exempt
(`private_actors.md` § The State's Actions, "The orders' exemption").
**Guide:** `03-economy.md` § Petitions and the state's actions describes the orders: one sentence each.

## U1. A firm's page shows no support for interest groups

> "The Politics box shows support by company, but a company has no display of support for IGs"

**What the script does now.** The tab's Politics section shows each law's sides and the money each firm put in. A
firm's page shows its executive and, under its goals, its campaign money in all; not which groups and parties the
money reached. The split is three ways (`private_actors.md` § Politics at Home, "The split": the law's side, the
owners' group `te_pa_own_ig`, the executive's group), and patronage is kept per group on the country
(`te_pa_pat_<group>`), not per firm.

**Change** (display, with a small rules part):

- [ ] *Not built* (the brief for U1 was display only: no new record): each spend adds its open parts to the firm's year tallies by role, each with the group it reached:
      `te_pa_cmg_<role>_ig` and `te_pa_cmg_<role>_acc` for the law, owners and executive roles, moved to `_y` at the
      turn as every tally is (`te_pa_tally_year`), copied to the row. Secret money stays out (§ 4.6).
- [x] A "Political Ties" block on the firm's page: its executive's group and its owners' group (each with whether it
      governs), then last year's money by group, and the group its wager rides on (`te_pa_bet_ig`). An organization's
      page gets the same block with its one group.
      *Done (2026-12-04), display only:* in place of last year's money by group (not kept), the groups the firm's open
      money gives patronage that still counts, with its part of each group's strength; the wager only from a spend
      open in part; the law it wants under A Friendly Law; an organization's page names its group in one line
      (`private_actors.md` § The Window, "Political Ties").

Tests: `RowsTest` and a model of the tallies in `test_private_actors_politics.py`.
**Guide:** below its level of detail (the guide describes the split, not the page).

## U2. Aims and kinds as concepts; "Its Demand" names the demand

> "'Aim: Its Demand' seems less than useful - aims should be concepts. Kinds probably should as well."

**What the script does now.** An organization's aims are plain names (`te_pa_org_goal_301` to `_308`,
`localization/english/te_miscellaneous_l_english.yml:12344`), the page line is "Aim: <name>" (`:12375`), and its kind
likewise (`te_pa_org_arch_1` to `_4`, `:12287`). The firms' goals are concepts with the three-part description
(`private_actors.md` § The Tab, "Goals as concepts"). The Demand's law is on the record (`te_pa_org_demand`, its
number in `ORG_DEMAND_LAWS`), but the aim's name doesn't say it.

**Change** (display, S):

- [x] Eight aim concepts (`concept_te_pa_org_goal_<key>`) and four kind concepts (`concept_te_pa_org_kind_<key>`),
      each with the firms' three parts: what it wants, what makes it want it more, its moves (the kit by stage). The
      page's line, the row and the tab's links read them, through link keys as the firms' goals do.
- [x] "Its Demand" names the law: "Aim: Its Demand (Universal Suffrage)", through a generated custom loc on
      `te_pa_org_demand` (the generator already numbers `ORG_DEMAND_LAWS`); "Its Demand" alone while none is set.

Tests: `GoalConceptTest`'s pattern for both sets.
*Done:* three kind concepts, not four: the Reform league (kind 4) is not built until slice D, so it keeps its plain
name and gets its concept with its kit. The row shows neither aim nor kind, so the page's two lines carry the links.
**Guide:** `07-social-movements.md` § Organizations and militancy names the aims; keep its names matching the
concepts', and name the Demand the same way.

## U3. A holding's ceiling has no breakdown

> "Reason for holding ceiling is not shown - should have a breakdown"

**What the script does now.** Each card's ceiling hover (`te_pa_aw_ceil_<h>_tt`,
`te_miscellaneous_l_english.yml:11031` to `:11042`) gives the ceiling and then its rules in words ("higher under
Protected Speech…"), not the firm's own terms in figures. The terms are computed in `te_pa_<h>_ceiling_value`
(§ Strength's table) and not kept.

**Change** (display, M), on Standing's pattern (`te_pa_page_term`, its terms `te_pa_r_sn_<term>`):

- [x] The strength step writes each ceiling term on the firm (`te_pa_ct_<h>_<term>`: base, posture, each law term,
      employment, rivals' pressure, the regulated-utilities cap), and `te_pa_row_sync` copies them
      (`te_pa_r_ct_<h>_<term>`); a concession's slot terms reach its Abroad row (`te_pa_ab_ct_<term>`); an
      organization's three holdings likewise.
- [x] Each ceiling hover becomes a signed list, "Base 40 / Favored +20 / Protected Speech +20 / Rivals' pressure −12 /
      Ceiling 68", a line a term that isn't 0, then a one-line rule for the terms in words.
- [x] A test holds the terms' sum to the ceiling for each holding (the strength values' arithmetic, in Python).

Secrecy: a secret regulator's terms read 0 on the row, as its ceiling does.
**Guide:** below its level of detail.

*Done:* every holding's ceiling is now built from its terms (`te_pa_ct_<h>_<t>_value`, summed in `te_pa_ct_<h>_raw`),
so the hover's figures and the ceiling cannot part; what the 0-100 bounds, an organization's stage and rivals'
pressure take are terms too (`held`, `stage`, `rivals`). One term a law, so a line names the law in force. All terms
are stored for every firm, not only the page's: about 35 copies a firm's row, 28 an organization's, 5 an Abroad row.
The sentence after the list is there only where a term needs one (a cap, a divisor), not a rule for every holding.
A new term is four lines (§ Strength, "The terms").

## U4. The country's concessions abroad can't be collapsed

> "Country's concessions abroad needs to be collapsible"

**Change** (GUI, S): in `te_pa_abroad_panel` (`gui/te_pa_widgets.gui:7278`), the list of `te_pa_ab_out` under a
client-side toggle `te_pa_ab_out_open`, on the ledger's pattern (`:7428` to `:7474`), collapsed by default, its
heading line keeping the count and the most troubled concession's name and Trouble so the closed list still warns.
Do the same for the foreign concessions in our states if that list can run long. Test in `test_private_actors_tab.py`.
**Guide:** below its level of detail.

*Done:* both lists collapse, closed at first, each header with its count. The most troubled concession is a line
under the list abroad, shown open or closed, rather than in the header beside the count.

## U5. Posture wording, and a wording pass on the system's text

> "Under posture: 'its holdings' ceilings but a cartel's are 20 higher' - this is confusing, say 'except' not 'but.'
> Similarly, say 'ceiling are 20 lower' not 'ceilings as much lower.' Others should be reviewed for wording as well."

**Where:** `concept_te_pa_posture_desc` and `concept_te_pa_ceiling_desc` (`localization/english/te_concepts_l_english.yml:978`,
`:962`), `te_pa_how_posture` (`te_miscellaneous_l_english.yml:11657`), `te_pa_posture_favored_does_tt` and
`_restrained_does_tt` (`:12674`, `:12682`), and the organizations' posture hovers they splice.

**Change** (text, S), with the `event-text` skill and `docs/guides/loc_style_guide.md`:

- [x] Rewrite those keys: "the ceiling of each of its holdings except its cartel is 20 higher"; "the same ceilings
      are 20 lower"; "its Connections grow 50% faster" for "half again as fast".
- [x] Sweep the system's 2,200 hand-written keys (`te_pa_*`, `concept_te_pa_*`) for the same habits: "but a/an X"
      meaning "except", "as much higher/lower", "half again", "a quarter a quarter", a figure named by its relation to
      another rather than given. Fix each in place.
- [x] Add the two habits to the loc style lint (the 2026-12-01 loc-ai-tells plan's checker) so they don't come back.

**Guide:** `03-economy.md` § Posture toward a firm uses the same sentences: change them alike.

## U6. The law tooltip's Firms block formatting; the Enact button's tooltip

> "Law enactment tooltips could use formatting to match others, Enact button tooltip and similar could use it added
> as well."

**What the script does now.** The Firms block in the player's law tooltip (`### MOD: Private Actors firms`,
`gui/00_te_law_effects.gui:258`, generated by `scripts/generators/gen_law_effects_gui.py`) is a `#title` heading and
For and Against lines with firm names, under vanilla's Movements and Agitators blocks, which use their own header
style, icons and spacing. The Enact button and the enactment-chance tooltips show nothing of the firms.

**Change** (display, M):

- [x] Restyle the Firms block to match its neighbors: the same header widget and delimiter as vanilla's endorsement
      block, each firm with its company icon, For and Against in the approve and disapprove colors, and the money put
      in where the sides are open.
- [x] Add a compact form (the counts for and against and the largest firm on each side) to the Enact button's tooltip
      and the other tooltips § Decisions, U-a, names. These are vanilla widgets in the law panel, so the change is an
      override of the panel's file, kept as small as the law tooltip's.

Tests: `test_gen_law_effects_gui.py` for the generator's output.
**Guide:** `03-economy.md` § Politics at home mentions the law tooltip: one sentence if the Enact button joins it.

## Decisions

The owner's calls, each with the plan's recommendation first. Packages not named here need none.

| Id | Question | Recommendation |
|---|---|---|
| D-a | When a player's subject would release a colony: the overlord decides by event, or a player's subjects run no decolonization at all? Do declarations of independence in a subject's colonies go to the overlord too? | The overlord decides, declarations included |
| D-b | Which colony-test changes: near islands in the capital's strategic region; one foreign state in the way (any state, or only a subject's or an ally's); kin as settlers; distinct only at home? | Near islands and one state in the way (any), then measure again |
| S-a | Take up colony fleets as real fleets now? If so: Simple Colonies keeps the abstract path; colony ships can be lost in battle; the AI's path; one fleet carrying marines and colony ships | Spec it after the space race's open work; yes, yes, a dispatch-only AI path, yes |
| P-a | If firms still all want Dominance after Hold is fixed: Dominance eases once its cartel stands at its ceiling, a Technical Lead pressure for a leader, or accept it? | Decide on the measurement; the first if Dominance still wins on 0s elsewhere |
| P-b | Which new Favor routes, and their sizes (an export market opened, a technology researched for a firm, a subsidy at its seat, investment rights, a larger Favored point)? | The first two and investment rights, each at the legal basis's 12 |
| P-c | Write the holding-requests spec? Do organizations' local branches belong in it? | Yes; branches wait for several holdings a firm (P4's third step) |
| P-d | How far for giant firms: the concession cap by size and rich firms diversifying, or several towns, foundations and laboratories a firm as well? | The first two now; the third as its own spec if the first two aren't enough |
| P-e | The technology gates (P5's table) | As the table |
| P-f | The per-actor override for standing orders: Follow / Exempt, or By Posture / Always / Never? Does Bring Suits honor it? | Follow / Exempt, read by both orders |
| U-a | Which tooltips besides the Enact button should show the firms ("and similar")? | The owner names them, or a screenshot |

## Index

On merge of this plan, its row goes under Active in `docs/superpowers/README.md` (done in the PR that adds it). Each
package's PR ticks its boxes here; once every package has shipped or been dropped by the owner, the plan moves to
`archive/` with its row.
