# Byzantium play-test feedback, wave 1: plan

> **For agentic workers:** each package below is one pull request, in the order given; each starts from `main` with
> the one before it merged, since all of them touch `private_actors.md` and the player guide's PDF. Read the section of
> the system's doc each package names before writing anything, and run `python3 scripts/lessons.py <name>` on any
> effect, trigger or modifier the mod has not used before. Every figure here is the owner's unless marked a first
> guess.

**Source:** the owner's play-test feedback of 2026-12-07 (`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md`,
F1 to F7), a review of it against the script the same day, and the owner's answers to the review's questions. The
feedback doc records each decision under its note.

**What wave 1 is:** the parts that are small and decided: F3's resting level and grace period, F6's laboratory
research (a rule change and its display), F5's strength shading, F7.2's term for a loyal following, and F7's design
spec. Wave 2 (below) holds what needs scoping or measurement first.

**Global constraints** (every package):

- The repository's rules hold: `CLAUDE.md`, `.claude/rules/script.md`, `.claude/rules/localization.md`,
  `.claude/rules/gui.md`. Never hand-edit a generated file (`te_pa_gen_*`, `te_pa_generated_l_english.yml`); change
  `scripts/generators/private_actors_config.py` or `gen_private_actors.py` and rerun it.
- Private Actors stays behind `te_pa_on`. A tooltip inside a row reads the row only, so a new figure on a page is copied
  by `te_pa_row_sync`. Secret holdings stay secret on every new surface.
- A save from before a package loads and plays without a script error: a new variable's reader treats unset as its
  fallback. A new month stamp moves with the rule's pause (its section's `te_pa_<section>_resume`, or
  `MA_MONTH_STAMPS` for a movement actor's) and is dropped by the clear; `test_private_actors_resume.py` and
  `test_pa_actor_reach.py` catch one that isn't.
- New in-game text follows `docs/guides/tooltip_style_guide.md` (the `event-text` skill); run `organize_loc.py` after.
- Each PR body carries the "Player guide" line, and a package that changes what a player sees updates the chapter at
  its present depth and rebuilds the PDF.
- `timeout 1500 .venv/bin/python scripts/preflight.py` green before each push.

## Contents

| PR | Package | Note | Status |
|---|---|---|---|
| 1 | Favor's resting level and grace period, and the feedback doc's corrections | F3 | Built 2026-12-07 |
| 2 | Laboratory research: a quarter grant every year, Firm Research, what it last funded, the country total | F6 | Built 2026-12-07 |
| 3 | The Concessions map shaded by strength | F5 | Built 2026-12-07 |
| 4 | A loyal following's term on organizations' militancy, and the sentence that explains a stage | F7.2 | Built 2026-12-07 |
| 5 | F7's design spec: radicalism at large, immigration's friction, the primary cultures' standard of living | F7 | Written 2026-12-07 |

## PR 1. Favor's resting level and grace period (F3)

**The rule** (the owner, 2026-12-07): Favor at or below 20 never fades. Above 20, 5% of the excess fades a year at
the actor's turn. None fades for 10 years after the government last earned or spent Favor with the actor. A loss (a
refusal, a broken pledge, a hostile action) ends the grace at once; the Favored posture's yearly point doesn't restart
it. Organizations follow the same rule. A save from before the change starts with no grace.

**As built:**

- `te_pa_favor_values.txt`: `te_pa_favor_rest` (20), `te_pa_favor_grace_years` (10); `te_pa_fv_by_fade` takes 5% of
  the excess over the rest outside the grace; `te_pa_fv_v_touch`, `te_pa_fv_grace_cut`, and the row's
  `te_pa_row_fv_grace_year`.
- `te_pa_favor_triggers.txt`: `te_pa_fv_in_grace`, and one trigger a cause (`te_pa_fv_why_restarts_<why>`,
  `te_pa_fv_why_ends_<why>`), since `te_pa_favor_set`'s `WHY` is a token.
- `te_pa_favor_effects.txt`: the one writer stamps `te_pa_fv_touch` (the month) after an earn, a petition kept or a
  spend, and removes it after a loss; `te_pa_fv_turn` fades only above the rest and outside the grace, and sets
  `te_pa_fv_quiet` around Favored's point; the resume shifts the stamp and the clear drops it.
- `private_actors_config.py`: `te_pa_fv_touch` in `MA_MIRROR_FIELDS` and `MA_MONTH_STAMPS`, `te_pa_fv_quiet` in
  `MA_STAGED_FIELDS`; generator rerun.
- `te_pa_core_effects.txt`: both row syncs copy the stamp (`te_pa_r_fv_touch`).
- Text: Favor's concept, the Faded hover, the firm's and the organization's Favor hovers, and a line naming the year
  the grace runs out (`te_pa_row_fv_grace_line`).
- Tests: `test_private_actors_favor.py` (`FadeGraceTest`, the clear and the resume), `test_private_actors_resume.py`
  (the row's copy is not moved).
- Docs: `private_actors.md` § Favor; the player guide's § Favor (`03-economy.md`) and the PDF; the feedback doc's
  corrections and the owner's decisions of 2026-12-07.

**Player guide:** § Favor, updated.

**Play-test list** (`docs/testing/private-actors-playtest.md`, items 774 to 779, and item 317 brought up to date): a
firm earning Favor shows "Its Favor won't fade before <year>" ten years on; a refusal removes the line; past the year,
a firm at 30 loses 0.5 at its turn and one at 20 loses nothing.

## PR 2. Laboratory research (F6)

**The rule** (the owner, 2026-12-07): a firm with a laboratory funds a quarter of the full research grant each year,
whatever its goal. Under A Technical Lead it funds the full grant, as now. The laboratory's lift (up to double at
strength 100, and a quarter more under the open IP laws) applies to both. Theft stays with A Technical Lead. The quarter
grant is paid from the laboratory's upkeep, with the firm's Funds making up any shortfall.

**What the script does now** (read 2026-12-07): research runs only from `te_pa_act`'s goal-7 branch
(`te_pa_trust_effects.txt`, `te_pa_tech_pick` then `te_pa_act_tech`: theft first, else research). Nothing inside
`te_pa_tech_pick`, `te_pa_can_research` or `te_pa_do_research` checks the goal, and `te_pa_gen_assess` writes the
candidates (`te_pa_g_tech_cur`, `_c1` to `_c3`) at every turn whatever the goal. `te_pa_rs_steps_value` is 8 ×
`te_pa_v_rs_size` × the lift (× 1.25 open), floored, on the generated ladder's 20 rungs; a size of 0.25 gives 2 steps
for a new laboratory, 4 at strength 100 and 5 with an open law, so no generator change is needed for the ladder.

**Upkeep against the price.** A laboratory's upkeep is `te_pa_lab_upkeep_value`, 20 × (1 + strength/25) × the world
factor a quarter (`te_pa_tech_values.txt`), so 96 to 400 × the world factor a year from strength 5 to 100 (more with
several laboratories). The full grant costs half a year's accrual, at least £250 (`te_pa_research_cost_value`), so a
quarter grant costs an eighth of a year's accrual, at least £62.5. A median firm's quarter price is about 88 × the
world factor, under even a new laboratory's upkeep; an upper-quartile firm's is about 971, over a full laboratory's
400. So the shortfall is real for large firms.

**Steps:**

1. **The pick.** Split `te_pa_tech_pick`'s research part (the current research for a Favored firm or under State
   Intellectual Property, else that research while on the firm's list, else the earliest on its list) into its own
   effect, which both the goal-7 branch and the new grant call; the theft stays in the goal-7 path.
2. **The grant.** After the goal's branch in `te_pa_act` (beside the laboratory's founding), a firm with a laboratory
   whose goal isn't A Technical Lead, and whose laboratory was paid at its last quarter (`te_pa_lab_st` not unpaid),
   picks and funds at `te_pa_rs_size` = `te_pa_research_lab_share` (0.25, a new named value in `te_pa_tech_values.txt`).
3. **The price.** The quarter grant costs a quarter of the full price; the credit is a year of the laboratory's upkeep
   (4 × `te_pa_lab_upkeep_value`, first guess). The firm pays any part of the price above the credit from Funds
   (`te_pa_spend_funds`, `USE = tech`), and funds nothing that year if it can't.
4. **The record.** `te_pa_do_research` stamps what the firm last funded: `te_pa_rs_last_tech`, `te_pa_rs_last_amt`,
   `te_pa_rs_last_month`. `te_pa_tech_clear` drops them, the resume needs none (a date in the record), and
   `te_pa_row_sync` copies them (`te_pa_r_rs_last_*`; `te_pa_rs_*` reach no row today).
5. **The country total.** No country tally of a year exists (the `_acc`/`_y` tallies are each firm's, moved at its own
   turn). As built: no new country variable. A firm funds one grant a turn, once a year, so the total over the last
   twelve months is the sum of the firms' last grants made within them (`te_pa_rs_country_year_value`, from each
   firm's `te_pa_rs_last_amt` and `_month`), with no January reset to keep. On the Private Actors page's overview box
   (`te_pa_overview_panel`), one `te_pa_line` under the kept-back total (`te_pa_ov_kb_line`).
6. **Generator.** One `NameLoc` in `private_actors_config.NAME_LOCS`, beside `te_pa_fw_tech_name`, naming the
   technology from `te_pa_r_rs_last_tech`; rerun `gen_private_actors.py`.
7. **Text.** A new concept, Firm Research (`concept_te_pa_firm_research`, `common/game_concepts/extra_concepts.txt`,
   under 500 characters rendered, `test_private_actors_window.py`): a firm pays for progress on one of the country's
   technologies, the full grant in a year it seeks A Technical Lead and a quarter in any year it keeps a laboratory;
   which technology; the laboratory's lift; the ledger line. Linked from A Technical Lead's concept, the laboratory card
   (`te_pa_chip_lab_tt`) and the research line of the firm's page.
8. **Where it shows.** The laboratory card (`te_pa_card_lab`, its `card_effects`, where the Research figure already
   sits): what the firm last funded, the technology, the progress and the year, or that it has funded nothing yet. The
   firm's page for every firm, a laboratory or not: the same line in the hover of the year's research spend
   (`te_pa_page_currencies`, `te_pa_aw_out_tech_tt`).
9. **Tests.** `test_private_actors_tech.py`: its dispatch test (`test_a_technical_lead_dispatches_after_the_pick`) and
   its one-caller test (`test_the_per_technology_rules_sit_behind_the_gate`) change with the split pick; the quarter
   branch (no theft, a paid laboratory), the share, the price and credit, the stamp and its clear, the row copies, the
   `NameLoc`, the country tally and its January move.
10. **Docs.** `private_actors.md` § Technology; the player guide's § Technology (`03-economy.md`): a laboratory always
    funds some research, the full grant only under A Technical Lead, and where the player sees what it funded; the
    PDF.

**Player guide:** § Technology, updated.

**Play-test list:** a firm with a laboratory and another goal funds a quarter grant at its turn (ledger line 80); the
card's and the page's last-funded line and the overview's total match the ledger.

## PR 3. The Concessions map shaded by strength (F5)

**The change:** on map 92, the three concession colors (ours, foreign, other) run from a pale tint to today's color by
the strongest concession of that class in the state, on a fixed 0 to 100 scale. The home color stays flat, since its
holdings' strengths are not kept on the state. Only the Map Room paints map 92 (Private Actors has no journal entry of
its own), so there is one `map_color` to change.

**The pattern to follow:** the Ownership map (36), which grades each category's color from a pale tint at the same
hue: `lerp = { min_color = "te_jmap_own_priv_pale" max_color = "te_jmap_own_priv" factor = te_jmap_own_factor }`, its
factor a fixed row (no selector) in `scripts/generators/gen_journal_map_scales.py`, which keeps it out of the Color
option's ramps; `test_journal_map_modes.py` pins those lerps and their pale ends.

**Steps:**

1. Two factors on the state, the strongest concession of the viewer's firms and the strongest of other countries'
   firms, from the two slots (`te_pa_c<N>_str` over 100, with the tests of `te_jmap_pa_ours_slot` and
   `te_jmap_pa_foreign_slot`, quiet concessions left out as now), as fixed rows in `gen_journal_map_scales.py`.
2. Three pale named colors in `common/named_colors/te_journal_map_colors.txt` beside `te_jmap_pa_ours`, `_foreign`,
   `_other`, each at its color's hue.
3. The three branches of `je_te_map_room`'s `map_color` (`te_journal_maps.txt`, map 92) become `lerp`s; the hover is
   unchanged (it already names each slot's strength).
4. Tests beside Ownership's in `test_journal_map_modes.py`; `journal_map_modes.md`'s row 92, and its sentence that
   every map but the Seabed's and the Power Grids' is drawn twice, which is stale for 91 and 92; a play-test line (the
   look at strengths 5 and 100).
5. If the scales generator can't take a factor read from a state's slots, stop and report before widening the change.

**Player guide:** the sentence on the Concessions map, if the guide describes its colors; otherwise none.

## PR 4. A loyal following's term on organizations' militancy (F7.2)

**The rule** (the owner, 2026-12-07): a signed term on every organization's militancy, −35 × (loyalist share −
radical share), with the country's loyalist and radical shares standing in for the following's own until script can
read those. The Byzantine organization, 70 with a following about 95% loyal, would read about 37: Militant.

**What the script does now:** militancy's 18 terms (`ORG_MIL_TERMS`, `private_actors_config.py`, in the hover's order)
are hand-written, not generated: each is `te_pa_ml_<term>_value` in `te_pa_org_values.txt`, written by
`te_pa_org_mil_write` and summed by `te_pa_org_mil_raw`, copied to the row by `te_pa_org_row_copy`, and listed in the
hover `te_pa_org_mil_tt`. `test_pa_org.py` holds the write and the sum to the config's order and checks a Python model
of the sum against the script's.

**Steps:**

1. **Reading the shares.** `loyalist_fraction` and `radical_fraction` are comparisons only, so the term reads them
   through a ladder: a script value stepping 0 to 1 by 0.05, one `if` a step on each share, in the organization's
   country. Named values: `te_pa_ml_loyalty_weight` (35) and the step. Both shares run 0 to 1
   (`trigger_range_report.md`).
2. **The term.** `loyalty` in `ORG_MIL_TERMS` after `activism`; `te_pa_ml_loyalty_value`, signed, −35 to +35; a line in
   the write, the sum, the row copy and the hover ("A loyal or radical country"); the model and readings in
   `test_pa_org.py`; `private_actors.md` § Organizations' count of terms.
3. **The explanation.** One sentence on the organization's page naming its two largest terms ("Armed despite a loyal
   country: its leaders' temperament and its years shut out of government drive it"). At the militancy write, the
   organization notes the codes of its two largest positive terms (a walk over the terms keeping the top two), and a
   generated custom localization names a term from its code; the sentence says "despite a loyal country" when the
   loyalty term is below −10 (first guess).
4. **Docs.** `private_actors.md` § Organizations (the term and its stand-in); the player guide's organizations section
   (`07-social-movements.md`, where militancy's terms are listed); the PDF; the feedback doc's F7.2 (built).

**Self-check:** none needed; the shares are vanilla's documented triggers. The play-test list gets the Byzantine case:
an organization with exclusion and repression in a loyal country reads Militant, not Armed.

**As built (2026-12-07).** Three changes from the steps above:

- **No ladder.** Vanilla reads both shares as values in a country (`forest_of_bayonets_radicalism`,
  `war_support_from_loyalists`), so the term reads them straight (`te_pa_org_loyal_net_value`) and is exact, not in
  steps of 0.05.
- **The top two are found at the row copy, not at the militancy write.** The row holds every term already
  (`te_pa_r_ml_<term>`), so `te_pa_org_row_top_terms` walks them there, and the record gains no field. It leaves the
  kind out: every organization of its type has it, and the sentence says what moves this one (play-test item 791 asks
  the owner whether to name it).
- **The sentence shows from Militant up** (`te_pa_org_page_why`), where the question of why it is so militant arises.

**Player guide:** § Organizations (`07-social-movements.md`), updated.

## PR 5. F7's design spec

A design spec, `docs/superpowers/specs/2026-12-07-pa-extremism-draws-design.md`, for F7.1 (radicalism at large), F7.3
(immigration's friction: the flow against an adaptive baseline and per capita, the stock not yet accepted, a cultural
distance of our own scaled by era, laws as a secondary factor) and F7.4 (the primary cultures' standard of living
against a generation ago). It answers the feedback doc's "F7: open for the design": the weights between support and
militancy, the components of distance, the era factor, how script reads arrivals by culture (the Demographics census or
a yearly comparison), the identity bar (friction computed outside the organizations' roots and handed to them as a
number), and the support lever (`state_pop_support_movement_cultural_majority_add` and `_fascist_add` from a state
pulse, on the dynamic-modifier pattern). "Nationalist" is the cultural-majority movement. The owner reviews it before
any build; the build is wave 2.

**As written** (2026-12-07):

- **The measure.** Cultural friction is a yearly national figure with three parts:
  - arrivals weighted by distance, read as each state's year-on-year change in its distance-weighted people, less
    natural change, since the engine counts no arrivals;
  - their surprise against a ten-year usual level;
  - a stock of newcomers that fades by acceptance.

  The primary cultures' standard of living against a 25-year baseline scales it, between 0.5 and 1.5.
- **Distance** is heritage, language and religion, by trait or group, with the heritage part fading at the era 7 and
  era 9 social technologies. Traditions count only as a step closer, since most vanilla cultures carry none.
- **F7.1's organization half is already built.** Activism and PR 4's term read radicalism there, so radicalism at large
  moves only support.
- **The support lever** is four state modifiers from the state pulse: Cultural Friction, Radical Mood, Loyal Mood and
  Hard Times.
- **The engine facts are in § 2.** Two are unread, each behind a self-check.
- **Seventeen decisions are in § 10, and four packages in § 9.** The first package moves nothing until its figures are
  read in a game.

## Wave 2: notes for the next session

**Where wave 1 left things** (2026-12-07). PRs 1 to 4 are merged: #2443 (F3), #2444 (F6), #2445 (F5) and #2446
(F7.2); PR 5 is the F7 spec, `docs/superpowers/specs/2026-12-07-pa-extremism-draws-design.md`, which the owner reviews
before any of F7's build. Nothing of wave 2 is started. Play-test items 774 to 793 (`docs/testing/private-actors-playtest.md`)
wait for the next play-test, and two of them ask the owner something: whether the militancy sentence should name an
organization's kind when it is the largest term (791), and whether 35 points and the country's mood as the stand-in
feel right (793). Read their answers before F7's build, since F7.1 adds to the same terms.

| Item | Why it waits | What's decided | First step |
|---|---|---|---|
| F4, A Friendly Law's clock | It changes the generated law pick and adds a stamp per law | The clock: years a law has been within reach and not enacted, from the first month a firm named it, reset when its group changes (`on_law_activated`). Organizations' Demand: a weak discount at low militancy, none higher | A short scope, then one package |
| F7's build | Built 2026-12-07, all four of the spec's packages in one PR (the owner's review of #2447: every call but decisions 4 and 6) | Cultural Plurality −0.25 off the heritage factor through a script-only modifier type; the SoL baseline at ten years | Play-test items 794 to 805; calibrate from `TE_FRICTION` (`cultural_friction.md`) |
| F1, event frequency | A counting hook in every mod event, an unproven way to count vanilla's, and a harness run | The measurement's shape (feedback doc § F1) | Find how to count vanilla's events |
| F2, privileges, with F3's passive bonus and a resting level set by attitude | Spec written 2026-12-07 (`specs/2026-12-07-pa-privileges-design.md`), for the owner's review | F3's wave 1 rule stays; privileges raise the resting level, and the passive bonus is a Boldness term from Favor | The owner's answers to the spec's § 15; then its package 0, the rename |
| F5's brainstorm | Nothing blocks it; the owner wants ideas before a build | Strength shading (PR 3) is built | A short list for the owner, F7's organizations among it |

**The order suggested** (the owner sets it): F4 first, as the smallest and fully decided; F7's build once its spec is
reviewed, since the owner calls F7 the most important; F1 when the owner can run a harness play-test; F2 with F3's two
parts; F5's brainstorm beside F7 (an organizations map, idea 6, needs F7's figures to be worth drawing).

**F4.** Read `private_actors.md` § Goals (A Friendly Law's five terms) and § Politics at Home, "Which law a firm names"
(pa5: both law picks weigh each law by its chance to advance, `te_pa_gen_law_pick_open` and
`te_pa_gen_labor_pick_open`, generated from `private_actors_config.py`; a firm's choice is `te_pa_want_law`, its stake
`te_pa_stake_pick`). The scope decides:

- **The stamp.** A country variable per law the table numbers, set the first month any of its firms names that law
  (`te_pa_want_law`) and dropped for every law of the group when one of them comes into force. P3's per-law-group Favor
  stamp (`te_pa_fv_lg_<n>`) is the precedent for a family of per-law variables. A month stamp moves with the rule's pause
  and is dropped by the clear (the plan's global constraints).
- **The factor's shape.** 1 for a fresh clock, falling over decades to a floor above 0. The owner set no figures; the
  scope proposes them.
- **Where it applies.** The worst law in force (×25) and the best law to move to (×15), not a law being enacted
  (×35, ×20): the government opened that question itself.
- **The open question.** Whether a law that drops out of every firm's pick for some years keeps its clock or starts
  again.
- **Organizations' Demand.** The provisional rule: a weak discount at Moderate and Militant, none at Underground and
  Armed.

**F7's build.** The spec lists its packages and what each needs (§ 9). The engine facts it rests on are in its § 2;
any it marks unverified gets a `TE_SELF_CHECK` line, per `CLAUDE.md` § In-game checks.

**F1.** The mod's events can be counted by a generated `debug_log` line in each event's `immediate`; vanilla's can't
without overriding them. Candidates to try in a harness session (the `game-qa` skill; the owner's go-ahead first): the
console's `log list` for a category that logs each event fired; failing that, the harness's `events` verb, which lists
the player's pending events with their ids, polled as days advance, counts the popups the player sees, mod and vanilla
alike, which is what the note complains of. Neither is verified.

**F2.** The feedback doc's § F2 holds the frame, the examples and four open questions; § F3 the passive bonus's
examples. The spec answers those and keeps the owner's defaults: soft caps (slots as a rising price, not a ban), and
revoking at a cost, so a privilege isn't free to toggle.

**How wave 1 ran, for the next session.** Each package was a branch on the one before and a PR against `main`; the
owner merged the first and Claude the rest, each after its parent's squash by the refresh in `git_workflow.md`
§ "Merging a stack of squash-merged PRs" (done with `git commit-tree`, so no checkout). A full preflight takes about
fifteen minutes and a CI run about the same; edit nothing while a preflight runs, since it reads the tree. Fetch named
branches (`git fetch origin main <branch>`): a bare `git fetch origin` took over two minutes here.

## Decisions (the owner, 2026-12-07)

- F3: resting level 20; grace 10 years; Favored's point doesn't restart it; a loss ends it; 5% of the excess;
  organizations too; no grace for a save from before.
- F6: a new concept, Firm Research; the last funded on the card and the firm's page; a quarter grant every year from a
  laboratory, paid from its upkeep plus Funds; a country total on the Private Actors page in research points.
- F5: shading now, by the strongest concession.
- F7.2: −35 × (loyalist − radical), on every organization, the country's shares as the stand-in.
- F7: "nationalist" is the cultural-majority movement; the spec in wave 1, last.
- F4: the "within reach" clock; organizations' Demand as provisional.
- F1: deferred.
- The feedback doc's corrections land in PR 1.
