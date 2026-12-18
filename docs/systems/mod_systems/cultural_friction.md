# Cultural Friction

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Purpose and Design

**What it is:** a yearly national figure of the backlash among a country's primary cultures against arrivals, weighted
by how distinct the newcomers are. It raises support for the cultural majority and fascist movements, adds a term to
those movements' organizations' militancy, and opens a second path to the nativist event. It is F7 of the Byzantium
play-test feedback. The design is [`2026-12-07-pa-extremism-draws-design.md`](../../superpowers/specs/2026-12-07-pa-extremism-draws-design.md),
with the owner's answers to its § 10 (2026-12-07): every recommendation, except that the standard-of-living baseline
keeps SoL Expectations' ten-year half-life (decision 6) and Cultural Plurality takes a quarter off the heritage part
at every tier (decision 4).

**Its own system.** Variables `te_fr_*`, names `te_fric_*`, its own game rule. The organizations read only the stored
figure, `owner.var:te_fr_xe` (the identity bar of the design's § 8.1; `test_cultural_friction.py` holds every other
file to it), so `pa_identity_audit.py` has nothing of it to scan.

**Built in one PR, all four packages of the design's § 9:** the measure, the support modifiers, the organizations'
term and the nativist event's second path. The map (decision 13) is not built. The panel is the National Politics
tab's Cultural Friction card (2026-12-10, `te_np_card_friction`; [State Panel and Nation Tab](state_and_nation_panels.md)
§ National Politics Tab): the figure, its three parts, the standard of living's factor and the support, militancy
and nativist path it gives. The sizes are the
design's starting values; the yearly `TE_FRICTION` line is there to calibrate them from observer runs.

## The Measure

**Distance** (§ 4.1, `te_fric_walk_pop`), a pop not of a primary culture, 0 to 1. Each part is checked against any of
the owner's primary cultures:

| Part | Weight | A shared trait | A shared group | Neither |
|---|---|---|---|---|
| Heritage | 0.4 × the era factor | 0 | half | full |
| Language | 0.3 | 0 | half | full |
| Religion | 0.3 | the state religion: 0 | a religion sharing its heritage trait: half | full |
| Tradition | −0.1 | a shared tradition takes 0.1 off, never below 0 | | |

`python3 scripts/analysis/cultural_friction_model.py table` prints the design's table from the vanilla snapshot (the
United States in 1836: British 0.20, North German 0.35, South German 0.50, Irish and other Catholic Europeans 0.65,
Han, Japanese and Yoruba 1.00); `test_cultural_friction.py` fails if a patch moves one. The mod's hybrid and merged
cultures aren't in the snapshot; the engine reads their traits like any other.

**The era factor** (§ 4.2, `te_fric_heritage_factor`, country scope): 1, less 0.25 at Civil Rights Movement (era 7)
and another 0.25 at Social Justice Movements (era 9), plus `country_friction_heritage_weight_add`, never below 0.
Cultural Plurality gives that −0.25 at all five tiers (each tier restates it: principle tiers replace the one below).
The modifier type is script-only (`te_fric_modifier_types.txt`) so that a law or event can reuse it.

**The walk** (`te_fric_walk_init`, `_pop`, `_store`), three calls in Demographics' yearly walk
(`te_demog_walks`, beside the Map Room's), which runs under every Demographics rule. It counts only in an incorporated
state while the rule is on. It sums W (size × distance) and A (the same × acceptance) over the state's pops of no
primary culture. A primary culture's pop costs one test.

**A state's flow** (§ 4.3, `te_fric_state_flow`): F_s = W − W_prev × (1 + natural growth), over the months between,
scaled to a year. The natural growth is the walk's expected births less deaths (`te_dg_eb`, `te_dg_ed`, per census
step) over its people, taken per 100,000 first so the product stays inside the fixed point. Guards:

- **No reading a year old, no flow.** A reading younger than 11 months is kept and makes none, so fast mode's and the
  console's walks don't double a year (§ 11). A state's first reading makes none.
- **A change of hands starts again** (`te_fric_on_owner_change`, on `on_state_owner_change`): annexation is not
  immigration.
- **U3:** a year's flow beyond a quarter of the state's people, either way, is a change of the country's primary
  cultures (a formation, a law, an event). It counts as none and logs `TE_INFO friction_guard`.
- **Outside the count** (the rule off, a state not incorporated) the state's readings go.

**The country's yearly step** (§§ 4.3–4.6, `te_fric_country_step`, on `on_yearly_pulse_country`, AI countries too).
It takes its incorporated states' flows (each counts once) and sums their readings and people:

| Figure | Variable | Rule |
|---|---|---|
| f | `te_fr_f` | 1,000 × max(0, F) ÷ the incorporated people |
| B | `te_fr_b` | starts at f in the first full year of flows (every state with a reading gave one), then moves (f − B) × ln 2 ÷ 10 in a year with a flow |
| Acceptance | `te_fr_acc` | ΣA ÷ ΣW, 0 to 100 |
| S, s | `te_fr_s`, `te_fr_sp` | S × (1 − ln 2 ÷ h) + F, h = 25 − 0.1 × acceptance, held to 0 to ΣW; s per 1,000 |
| X | `te_fr_x` | 0.4 × f ÷ 5 + 0.3 × max(0, f − B) ÷ 5 + 0.3 × s ÷ 100, at most 3 |
| G, gap | `te_fr_g`, `te_fr_gp` | G follows `average_sol_for_primary_cultures` (P) at a ten-year half-life, starting at P; gap = P − G |
| m | `te_fr_sm` | 1 − 0.1 × gap, held to 0.5 to 1.5 |
| X_eff | `te_fr_xe` | X × m, at most 3: the figure |

The figures are country variables, so a revolution's winner continues them. With the rule off, or no incorporated
people, they go (`te_fric_country_clear`).

**The concept** `concept_cultural_friction` explains it and shows the player's figures (`te_fric_show_*`).

**The log line** `TE_FRICTION tag= f= B= s= acc= X= gap= m= Xe= date=` (`te_fric_country_log`), each year for the
player and the great powers. `cultural_friction_model.py log [debug.log]` tabulates it by country.

**The Python twin** is `scripts/analysis/cultural_friction_model.py`. `test_cultural_friction.py` runs the script in
an interpreter, in floats and in the engine's fixed point, against it, and holds the constants equal.

## What It Moves

**Four state modifiers** (§ 5.1, `te_fric_modifiers.txt`), from each incorporated state's yearly pulse
(`te_fric_state_refresh`, the one refresh site: removed, then added again at the multiplier). They read only the
owner's stored figures and shares, so the order against Demographics' own state pulse doesn't matter.

| Modifier | Multiplier | Cultural majority per unit | Fascist per unit |
|---|---|---|---|
| Cultural Friction (`te_fric_friction`) | X_eff, from 0.05 | +0.30 | +0.15 |
| Radical Mood (`te_fric_radical_mood`) | radicals − loyalists, from 0.01, at most 0.5 | +0.50 | +0.50 |
| Loyal Mood (`te_fric_loyal_mood`) | loyalists − radicals, from 0.01, at most 0.5 | −0.50 | −0.50 |
| Hard Times (`te_fric_hard_times`) | −gap, from 0.1, at most 5 | +0.03 | +0.03 |

Each multiplier is positive: the two moods are two modifiers so that neither needs a negative one (U4). The
cultural-majority lines are `te_fric_cm_*_unit` in the values too, for the self-check friction_support_read; the test
holds them equal. The cultural majority movement gets twice the fascists' friction: it is the primary cultures'
movement as such (§ 5.3).

**The organizations' term** (§ 8.1, F7's package 3): `te_pa_ml_friction_value`, 7 × X_eff, at most 21, on a cultural
majority or fascist movement's organization (`te_pa_org_friction_kind`), after `loyalty` in `ORG_MIL_TERMS`. See
[Private Actors](private_actors.md), Organizations.

**The nativist event's second path** (package 4, decision 10): `social_tensions_events.12` needs a pop below half
acceptance in an incorporated state and some nativist sentiment: a discriminatory law, the Rural Folk at 10% clout,
or now `te_fric_high` (X_eff 1 or more). The pop stays required on both paths, as the description speaks of "our
discriminated communities".

## The Rule

`cultural_friction_rule` (`extra_game_rules.txt`): Enabled (the default) or Disabled. Off, the walk counts nothing
and each state's readings go, each country's figures go at its next yearly pulse, each state's four modifiers come off
at its next yearly pulse, and the organizations' term reads 0 (no `te_fr_xe`). The event's second path closes with
the figure.

## Self-Checks

Each logs once a game (`TE_SELF_CHECK OK|BROKEN <name>`, CLAUDE.md § In-game checks); the play-test list is
`docs/testing/private-actors-playtest.md` § Cultural Friction.

| Check | What it reads | OK when | Fallback if BROKEN |
|---|---|---|---|
| `friction_flow_bounded` (U1) | The first state whose people grew by net arrivals of more than 1% in a year and whose newcomers weigh 5% of its people or more | The weighted flow is no larger than the state's own residual (5% over it, plus a thousandth of the people) | The census's own net migration × the state's weighted share of non-primary people |
| `friction_support_read` (U2) | The first refresh with X_eff 0.2 or more whose cultural-majority part moved by 0.05 or more; the verdict a week later through the owner (`te_fric.1`: a delayed state event never runs) | The state's `state_pop_support_movement_cultural_majority_mult` is the one before, less the last refresh's part, plus this one's, to 0.01 | A ladder of static modifiers at tenths, the census's pattern |

U3 (`TE_INFO friction_guard`) is a log line, not a check: each one is a flow that counted as none.

## Files

- Script values: `common/script_values/te_fric_values.txt` (every size, the era factor, X, m, the display values)
- Scripted effects: `common/scripted_effects/te_fric_effects.txt` (the walk's hooks, the flow, the step, the refresh,
  the self-checks; its header lists every variable)
- Scripted triggers: `common/scripted_triggers/te_fric_triggers.txt` (`te_fric_on`, `te_fric_high`)
- On-actions: `common/on_actions/te_fric_on_actions.txt`; the walk's calls in `te_demog_effects.txt`
- Static modifiers: `common/static_modifiers/te_fric_modifiers.txt`; modifier type
  `common/modifier_type_definitions/te_fric_modifier_types.txt`
- Event: `events/te_fric_events.txt` (`te_fric.1`, hidden, the self-check's verdict)
- The organizations' term: `te_pa_org_values.txt`, `te_pa_org_effects.txt`, `te_pa_org_triggers.txt`,
  `private_actors_config.py`'s `ORG_MIL_TERMS`
- Model and tests: `scripts/analysis/cultural_friction_model.py`, `test_cultural_friction.py`, `test_pa_org.py`

## Calibration and Later Work

- **The sizes are the design's starting values.** Read `TE_FRICTION` from an observer run before changing any: the
  design's three cases (§ 4.5) put a British trickle at X 0.31, the 1850s United States at 0.71 and the owner's
  doubled population at the cap.
- **Not built:** a map of friction by state and a line on the state panel (decision 13). The national figures are on
  the National Politics tab.
- **A blind spot:** the walk counts a state's people of no primary culture, so a newcomer people the country makes
  primary (a law, a formation) leaves the count at once, as a departure; U3 keeps a large change from reading as
  emigration.
