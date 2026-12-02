# Demographics: 20th-century mortality (#2234) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The census's life expectancy between 1880 and 1980 should come closer to history. Four changes do it: a public-health factor on infection; more health-care access under Charitable and Private; medicine that reaches past formal care; earlier work safety. A Demographics event also offers a health-insurance law.

**Architecture:** Every mortality input is a script-only state modifier type, which the census reads with `modifier:`. Each cause's multiplier is a product of factors, which `scripts/generators/gen_demographics.py` writes as `te_demog_f_<cause>_<factor>`. `scripts/analysis/demographics_model.py` mirrors that arithmetic, and `test_demographics_registry.py` holds the two equal. Each change lands in the model and the generator together, with its carriers in the game files. The harness (`demographics_harness.py`) is fitted against anchors that stage 1 adds.

**Tech Stack:** Paradox script (Victoria 3, Clausewitz), Python 3.11+ (unittest/pytest), the repository's generators and audits.

**Spec:** `docs/superpowers/specs/2026-12-02-demographics-20th-century-mortality-design.md` (owner-approved 2026-12-02). Cited below as "spec § N".

## Global Constraints

- **Four stages, four PRs, in order.** Each gets a branch from `origin/main` in a sparse worktree (`docs/guides/git_workflow.md`; no `POST /reload` from a worktree):
  - `demog-2234-anchors`: Tasks 1–3;
  - `demog-2234-public-health`: Tasks 4–6;
  - `demog-2234-access-reach-safety`: Tasks 7–9;
  - `demog-2234-health-report`: Task 10.
  
  The PRs target `main`. Stage 1 commits the spec and this plan.
- **Nothing changes outside Full.** Every new type is `script_only = yes` in `common/modifier_type_definitions/demographics_modifier_types.txt`. The event runs only under `te_demog_wave_runs`.
- **1836 is unchanged.** No 1836 country holds Modern Sewerage, Pasteurization, Modern Vaccines or the three era 3 technologies. The harness row "Britain 1836" keeps its figures exactly.
- **INJECT, never REPLACE, and a technology keeps one INJECT.** Put a line into the INJECT the technology already has: `pasteurization` and `dynamite` in `common/technology/technologies/modified.txt`, `electrical_generation` in `te_local_climate_tech_injections.txt`. `modern_sewerage` and `steel_railway_cars` get new INJECTs in `te_demog_tech_injections.txt`. `modern_vaccines` carries its line in its own definition (`era_6.txt:421`).
- **Generated files are never hand-edited.** After editing the generator, run `python3 scripts/generators/gen_demographics.py`, and commit its two outputs with it (`--check` must pass).
- **Starting values from the spec, fitted in Tasks 6 and 9 within § 6's neighbourhood.**

  | Change | Values |
  |---|---|
  | Public health | Modern Sewerage 0.25, Pasteurization 0.15; full reach at an urban share of 0.6; cap 0.5; drift 0.05 of the gap a year |
  | Access a level | Charitable 0.06, Private 0.08, Public 0.10 (unchanged) |
  | Access caps | 0.80 under No Health System and Charitable, 0.90 under Private, 1.0 under Public |
  | Reach (k) | Modern Vaccines 0.25, × literacy, infection only |
  | Work safety | Dynamite 0.07, Electrical Generation 0.07, Steel Railway Cars 0.06 |
  | The event | Gate: Antibiotics researched by any country. Hold: 10 years. Infant-deaths trigger: 1.5 times a neighbour's or a bloc member's. AI: a law two times in three when it can afford the bill |
- **Loc.** American English, written with the `event-text` skill. Run `python3 organize_loc.py` after adding keys and commit what it changes. `.txt`, `.gui` and `.yml` files keep exactly one BOM; script uses tabs.
- **Python.** It must also run on 3.11: no PEP 701 f-strings. Compare floats with `assertAlmostEqual`.
- **Every PR body:**
  - a "Player guide" line;
  - every anchor's figure before and after (spec § 5);
  - an "Intended balance" section naming the bands or golden values that moved on purpose.
- **Tests while working:** the files named in each task, run with `timeout 300 .venv/bin/python -m pytest <file> -q`. Before each push: `timeout 600 .venv/bin/python scripts/preflight.py --quick`. CI runs the rest.
- **Commit messages** follow the repository's style, for example "Demographics: … (#2234)", and end with the session's attribution lines.

## Review Focus

1. **A state whose last step predates a stored input.** A state without `te_dg_ph` or `te_dg_in_reach` (an old save, or before the state's next step) reads public health 1 and reach 0, never 0 or an error. The drift then starts it at its target. Tested in Tasks 5 and 8.
2. **Urban share at the edges.** With none stored, or 0, public health is 1. At 0.6 or above, the full sum applies and no more. Tested in Tasks 4 and 5.
3. **A health law's variants and the caps.** The script reads the law with `has_law_or_variant`, so a variant of Public Health Insurance gets Public's cap. In the model, a state whose owner holds no health law gets the 0.80 cap. Tested in Task 7.
4. **The event against an enactment under way.** Choosing a law cancels an enactment only in the health-system group. An option whose law's gates are missing is shown and greyed, never hidden. Tested in Task 10.
5. **The infant-deaths trigger without both figures.** It fires only when both countries have a positive `te_dg_imr`. A neighbour with no census, or a figure of 0, never counts. Tested in Task 10.

---

## Stage 1: anchors and tooling (no gameplay change)

### Task 1: The census-history decoder

**Files:**
- Create: `scripts/analysis/demographics_history.py`, from `~/.claude/projects/-home-jakef-src-Vic3TimelineExtended/memory/observer_baselines/dg_hist.py`
- Test: `test_demographics_history.py`

**Interfaces:**
- Consumes: `save_country_probe.read_gamestate`, `country_headers`, `parse_block`, `read_lists`, `read_variables`; the synthetic-save builders in `test_save_country_probe.py` (`country`, `variable_block`, `write_save`, `U32`, `EQ`, `OPEN`, `CLOSE`).
- Produces: `history_rows(save: str | Path, tag: str) -> list[dict[str, float]]`, a country's `te_dg_hist` samples sorted by `te_hist_i`, with raw variable names. It raises `KeyError(tag)` if the tag is absent. Also `main(argv=None) -> int`, the CLI: `demographics_history.py SAVE TAG [TAG ...]`.

- [ ] **Step 1: Write the failing tests.** Build a container record as `U32 + struct.pack('<I', cid) + EQ + OPEN + variable_block(vars) + CLOSE`, passed through `write_save`'s `records`.

```python
def test_reads_a_countrys_samples_in_order(self):
    # GBR (id 7) lists containers 12 then 11; 11 is sample 1, 12 is sample 2
    rows = DH.history_rows(path, "GBR")
    self.assertEqual([r["te_hist_i"] for r in rows], [1, 2])
    self.assertAlmostEqual(rows[0]["te_dg_h_e0"], 40.5)

def test_skips_samples_it_cannot_read(self):
    # the list holds 11, 99 (no such record) and an item whose id reads '?' (its value token left out)
    self.assertEqual([r["te_hist_i"] for r in DH.history_rows(path, "GBR")], [1])

def test_an_absent_tag_raises(self):
    with self.assertRaises(KeyError):
        DH.history_rows(path, "FRA")

def test_the_cli_prints_each_tag_and_absent_ones(self):
    # main([path, "GBR", "FRA"]) == 0; output holds "== GBR" and "FRA absent"
```

- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_history.py -q`. Expected: FAIL, because the module doesn't exist yet.
- [ ] **Step 3: Implement `history_rows` and `main`** from `dg_hist.py`'s logic: the container search pattern, skipping ids that aren't digits or have no record, sorting by `te_hist_i`. The module docstring says what the samples are and points to `te_demog_history_effects.txt`.
- [ ] **Step 4: Run the tests and watch them pass.** Same command; expected PASS.
- [ ] **Step 5: Add a line to `docs/guides/python_tools.md`** beside the other Demographics analysis tools, then commit: "Demographics: the census-history decoder as a tool (#2234)".

### Task 2: A country's stored census inputs from a save

**Files:**
- Modify: `scripts/analysis/demographics_save_inputs.py` (a `census` subcommand in `main`, line 571)
- Test: `test_demographics_save_inputs.py`

**Interfaces:**
- Consumes: `read_save_variables(path, country_vars, state_vars)`, which reads plain-text and binary saves alike.
- Produces:
  - `CENSUS_STATE_VARS: tuple[str, ...]`, which is `te_dg_acc`, `te_dg_trt_inf`, `te_dg_trt_chr`, `te_dg_trt_mat`, `te_dg_in_sol`, `te_dg_in_lit`, `te_dg_in_crowd`, `te_dg_urban_share`, `te_dg_m_inf`, `te_dg_m_chr`, `te_dg_m_ext`, `te_dg_m_work`, `te_dg_m_mat`, `te_dg_e0`, `te_dg_imr`;
  - `census_inputs(path, tags) -> dict[str, dict[str, float]]`, the people-weighted mean of each variable over the states the tag owns, weighted by `te_dg_people`, plus `"people"`, the sum. Tags without states are left out.

- [ ] **Step 1: Write the failing tests**, building the fixture the way this file's other tests do:

```python
def test_census_inputs_weight_by_people(self):
    # GBR owns two states: 1M people at te_dg_acc 0.4, 3M at 0.8; a third state holds no te_dg_people
    got = SI.census_inputs(path, ["GBR"])["GBR"]
    self.assertAlmostEqual(got["te_dg_acc"], 0.7)
    self.assertAlmostEqual(got["people"], 4_000_000)

def test_census_inputs_leave_out_absent_tags(self):
    self.assertNotIn("FRA", SI.census_inputs(path, ["GBR", "FRA"]))

def test_the_census_command_prints_one_line_a_tag(self):
    # main(["census", path, "--tag", "GBR"]) == 0, and the line holds "people=" and "te_dg_acc="
```

- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_save_inputs.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement `census_inputs` and the `census` subcommand** (`census SAVE --tag X [--tag Y]`). It goes before the `read_sections` call, since it reads binary saves too.
- [ ] **Step 4: Run the tests and watch them pass.** Same command; expected PASS.
- [ ] **Step 5: Add a line to `python_tools.md`, then commit:** "Demographics: a country's stored census inputs from a save (#2234)".

### Task 3: The anchors

**Files:**
- Modify: `scripts/analysis/demographics_harness.py`: new lists after `MEDICINE_GAPS` (line 739), a `cmd_anchors`, and a subparser beside `medicine` (line 2711).
- Modify: `scripts/analysis/demographics_observer_report.py`: the `ANCHORS` tuple (line 107).
- Test: `test_demographics_harness.py`, `test_demographics_observer_report.py`
- Commit as well: the spec and this plan.

**Interfaces:**
- Consumes: `life`, `scenario_inputs`, `MED_*`, `CHS`, `PHI`, `HEALTH`.
- Produces:
  - `HISTORY_ANCHORS: list[tuple[str, dict, dict[str, tuple[float, float]]]]`, shaped like `MEDICINE_SCENARIOS`;
  - `AS_PLAYED: list[tuple[str, dict, str]]`, each a label, inputs and history's figure as text;
  - `anchor_rows(carriers=None) -> list[tuple[str, dict]]`;
  - `cmd_anchors(args) -> int`, which always returns 0. These rows report and never gate. A history row moves into `MEDICINE_SCENARIOS` in the stage that brings it inside its band (Tasks 6 and 9).
  - `PH_TECHS = frozenset({"modern_sewerage", "pasteurization"})` and `EARLY_SAFE = frozenset({"dynamite", "electrical_generation", "steel_railway_cars"})`. Stage 1 gives these technologies no lines; later stages give them their lines.

- [ ] **Step 1: Write the failing tests.**

```python
def test_anchors_print_every_row_and_never_fail(self):
    out = io.StringIO()
    with redirect_stdout(out):
        self.assertEqual(H.main(["anchors"]), 0)
    for label, *_ in H.HISTORY_ANCHORS + H.AS_PLAYED:
        self.assertIn(label, out.getvalue())

def test_britain_1836_is_untouched_by_the_new_techs(self):
    # Britain 1836's inputs with PH_TECHS | EARLY_SAFE added give the same e0 and imr as without them, to 1e-9
```

  In `test_demographics_observer_report.py`:

```python
def test_anchors_hold_1950_and_1980_for_six_countries(self):
    for tag in ("FRA", "GBR", "GER", "ITA", "JAP", "USA"):
        for year in (1950, 1980):
            for field in ("people", "e0"):
                self.assertTrue(any(a[:3] == (tag, year, field) for a in R.ANCHORS), (tag, year, field))
```

- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_harness.py test_demographics_observer_report.py -q`. Expected: FAIL.
- [ ] **Step 3: Add the rows.**
  - **`HISTORY_ANCHORS`, from history's inputs.**
    - West 1930: `sol=20, literacy=0.9, urban_share=0.65`; techs `MED_1900 | PH_TECHS | EARLY_SAFE | {"combustion_engine"}`; laws `{"law_private_health_insurance"}`; `{HEALTH: 3}`. Bands: e0 (58, 62), imr (60, 75).
    - West 1975: `sol=33, literacy=0.98, urban_share=0.72`; techs `MED_1950 | {"antibiotic_mass_production"} | PH_TECHS | EARLY_SAFE`; laws `{PHI, "law_dedicated_police", "law_regulatory_bodies"}`; `{HEALTH: 6, "institution_workplace_safety": 3, "institution_police": 3}`. Bands: e0 (71, 74), imr (12, 18).
    - Before writing the bands, check them against Clio Infra through `scripts/analysis/fetch_history_anchors.py`, for the United Kingdom and France.
  - **`AS_PLAYED`, from the saves:** Britain 1927, France 1927, France 1969 and Britain 1976 (the Romans game); India, Turkey and Egypt in 1977 (the USA game). Copy them from the `ROWS` of `/tmp/claude-1000/-home-jakef-src-Vic3TimelineExtended/9610ad8e-792d-47ec-bafe-2b3e3a7d0c01/scratchpad/calib.py`, with history's figures as text.
    - If that file is gone, rebuild each row from the save with Task 2's `census` command.
    - Add "Germany 1932 (Singapore game)": the early adopter, read with Task 2's `census` from the owner's 1932 Singapore save. History: about 61.
  - **`cmd_anchors`** prints the history rows in `cmd_medicine`'s format, marking IN or OUT. It then prints the as-played rows as e0 and infant deaths beside history's figure.
  - **The observer `ANCHORS`** get 1950 and 1980 rows for `people` and `e0`, with no bands (None, None). Each figure is "about", with its source, checked against `fetch_history_anchors.py` or the UN's World Population Prospects. The rough figures:

    | | People 1950 | e0 1950 | People 1980 | e0 1980 |
    |---|---|---|---|---|
    | FRA | 42M | 66 | 54M | 74 |
    | GBR | 51M | 69 | 56M | 74 |
    | GER (both states) | 68M | 67 | 78M | 73 |
    | ITA | 47M | 66 | 56M | 74 |
    | JAP | 84M | 60 | 117M | 76 |
    | USA | 152M | 68 | 227M | 74 |
- [ ] **Step 4: Run the tests and watch them pass.** Same command; expected PASS.
- [ ] **Step 5: Record the anchors.** Run `.venv/bin/python scripts/analysis/demographics_harness.py anchors` and paste the output into the PR body as stage 1's "before".
- [ ] **Step 6: Commit and open the PR.** Commit "Demographics: anchors for 1930 to 1980 (#2234)". Run preflight `--quick`, then open PR 1. Its Player guide line: "no player-facing change".

## Stage 2: public health (spec § 4.2)

### Task 4: The public-health factor in the model

**Files:**
- Modify: `scripts/analysis/demographics_params.py`. Put the constants by `SAFETY_TYPES` (line 638), add the type to `DEMOG_TYPES`, and add `"public"` after `"medicine"` in `CAUSE_FACTORS["infection"]` (line 606).
- Modify: `scripts/analysis/demographics_model.py`: an `Inputs` field, two functions beside `medicine_drift` (line 125), and a branch in `cause_factors` (line 147).
- Test: `test_demographics_model.py`

**Interfaces:**
- Produces:
  - `P.PUBLIC_HEALTH_TYPE = "state_public_health_add"`, `P.PUBLIC_HEALTH_URBAN_FULL = 0.6`, `P.PUBLIC_HEALTH_MAX = 0.5`, `P.PUBLIC_HEALTH_DRIFT = 0.05`;
  - `Inputs.public_health: float | None = None` (None means at the target);
  - `M.public_health_target(inp) -> float`: clamp(type, 0, MAX) × clamp(urban_share / URBAN_FULL, 0, 1);
  - `M.public_health_drift(prev: float | None, inp) -> float`: (target − prev) × DRIFT + prev, snapping within `P.MEDICINE_SNAP`. None returns the target.
  - `cause_factors(inp)["infection"]["public"] = 1 - (inp.public_health if not None else public_health_target(inp))`.

- [ ] **Step 1: Write the failing tests.**

```python
def test_public_health_reaches_as_far_as_the_towns(self):
    t = lambda u, s=0.4: M.public_health_target(M.Inputs(urban_share=u, mods={P.PUBLIC_HEALTH_TYPE: s}))
    self.assertAlmostEqual(t(0.3), 0.2)
    self.assertAlmostEqual(t(0.9), 0.4)
    self.assertEqual(t(0.0), 0.0)
    self.assertAlmostEqual(t(0.9, s=0.9), P.PUBLIC_HEALTH_MAX)

def test_public_health_arrives_slowly(self):
    inp = M.Inputs(urban_share=0.6, mods={P.PUBLIC_HEALTH_TYPE: 0.4})
    self.assertAlmostEqual(M.public_health_drift(0.0, inp), 0.02)
    self.assertEqual(M.public_health_drift(None, inp), 0.4)
    x = 0.0
    for _ in range(10):
        x = M.public_health_drift(x, inp)
    self.assertLess(x, 0.2)   # under half the target after ten years
    # a state whose new owner lacks the techs drifts down slowly, never in a jump
    self.assertAlmostEqual(M.public_health_drift(0.4, M.Inputs(urban_share=0.6)), 0.38)

def test_the_public_factor_reads_the_held_share(self):
    inp = M.Inputs(urban_share=0.6, mods={P.PUBLIC_HEALTH_TYPE: 0.4}, public_health=0.1)
    self.assertAlmostEqual(M.cause_factors(inp)["infection"]["public"], 0.9)
    self.assertEqual(M.cause_factors(M.Inputs())["infection"]["public"], 1.0)
```

- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_model.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement the constants, the field and the two functions.** Give each constant a comment citing spec § 4.2 and its reasons: the urban limit, and the slow drift (London's drainage took 1859–1875).
- [ ] **Step 4: Run the model and harness tests and watch them pass.** `test_demographics_model.py` and `test_demographics_harness.py`; expected PASS. No carrier has a line yet, so every harness band holds.
- [ ] **Step 5: Commit:** "Demographics: public health in the census model (#2234)".

### Task 5: Public health in the script, its carriers and its row

**Files:**
- Modify: `common/modifier_type_definitions/demographics_modifier_types.txt`: `state_public_health_add`, as `state_work_safety_add` is, plus its name and description loc.
- Modify: `common/technology/technologies/te_demog_tech_injections.txt`, a new `INJECT:modern_sewerage` holding 0.25.
- Modify: `common/technology/technologies/modified.txt:193`, adding 0.15 to `INJECT:pasteurization`.
- Modify: `scripts/generators/gen_demographics.py`:
  - `_factor_body` (line 1671): a `"public"` branch;
  - `medicine_target_values` (line 1728): `te_demog_public_health_target`;
  - the drift block (line 1093): `te_demog_medicine_at_target` sets `te_dg_ph`, and `te_demog_medicine_drift` drifts it;
  - a constant `te_demog_k_public_health_drift`.
- Regenerate: `common/script_values/te_demog_generated_values.txt`, `common/scripted_effects/te_demog_generated_effects.txt`.
- Modify: `localization/english/te_miscellaneous_l_english.yml`: a Public Health line in `te_demog_st_dc_inf_tt` (line 9300), after `$te_demog_st_med_inf$`.
- Test: `test_demographics_registry.py` (`TestCauseFactorsScript`, line 7365; `_stored`, line 858), `test_demographics_modifiers.py`, `test_demographics_golden.py`, `test_release_census_inputs.py`

**Interfaces:**
- Consumes: Task 4's `P.PUBLIC_HEALTH_*`, `M.public_health_target`, `M.public_health_drift`.
- Produces:
  - the state variable `te_dg_ph` (the held share);
  - the script values `te_demog_public_health_target` and `te_demog_f_infection_public`;
  - `te_demog_mult_infection`, which now includes the public-health factor.

- [ ] **Step 1: Write the failing tests** in `TestCauseFactorsScript`:

```python
def test_the_public_factor_matches_the_model(self):
    for urban in (0.0, 0.3, 0.6, 0.9):
        for s in (0.0, 0.25, 0.4, 0.9):
            inp = demographics_model.Inputs(sol=12, literacy=0.5, urban_share=urban,
                                            mods={P.PUBLIC_HEALTH_TYPE: s})
            eng = self._eng(inp)
            want = demographics_model.cause_factors(inp)["infection"]["public"]
            # te_demog_f_infection_public == want (places=9); te_demog_mult_infection == the model's (places=6)

def test_the_drift_moves_te_dg_ph_as_the_model_does(self):
    # te_dg_ph 0.0, target 0.4: after te_demog_medicine_drift it holds M.public_health_drift(0.0, inp)

def test_a_state_from_before_holds_no_te_dg_ph(self):
    # with te_dg_ph deleted the factor reads 1.0, and the next drift sets it to the target

def test_no_urban_share_means_no_public_health(self):
    # with te_dg_urban_share deleted, te_demog_public_health_target reads 0
```

  The late game's sweep (`gen_demographics_lx.py`) reads `te_dg_m_*` and `te_dg_inf_ad`, not the factors or `te_dg_acc` (checked 2026-12-02), so it takes the new factor with no edit. Confirm with `grep -n "te_dg_acc\|te_demog_f_" scripts/generators/gen_demographics_lx.py` (no hits).

  In `test_demographics_modifiers.py`, pin the two carriers:
  - `DM.totals(DM.load_carriers(), {"modern_sewerage"}, set(), {})[P.PUBLIC_HEALTH_TYPE] == 0.25`;
  - the same for Pasteurization at 0.15.
- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_registry.py -k "public or drift" test_demographics_modifiers.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - **The factor** reads `var:te_dg_ph`; with no `te_dg_ph` it reads 1, as the safety branch does.
  - **The target** reads `modifier:state_public_health_add` (min 0, max `PUBLIC_HEALTH_MAX`) × `var:te_dg_urban_share` / `PUBLIC_HEALTH_URBAN_FULL` (0 to 1). With no `te_dg_urban_share`, the target is 0.
  - **The drift:**
    - Set `local_var:te_dg_diff` to `te_demog_k_public_health_drift` before calling `te_demog_medicine_drift_one = { VAR = te_dg_ph TARGET = te_demog_public_health_target }`.
    - Do it outside the medicine's `has_variable` limit, so a state without `te_dg_ph` takes its target without resetting its medicine.
    - Confirm in the generator's comment whether `te_dg_urban_share` holds this year's walk or last year's at `te_demog_step_begin` (`te_demog_effects.txt:1920`).
  - **The loc line:** " Public health: ×#v [State.MakeScope.ScriptValue('te_demog_f_infection_public')|2]#!", worded with `event-text`, naming `$modern_sewerage$` and `$pasteurization$`.
  - **Regenerate** both generated files and run `python3 organize_loc.py`.
- [ ] **Step 4: Run them and watch them pass.** Same command, then the whole of `test_demographics_registry.py`; expected PASS.
- [ ] **Step 5: Fix the golden and release tests.**
  - Run `timeout 300 .venv/bin/python -m pytest test_demographics_golden.py test_release_census_inputs.py -q`.
  - In the golden file's docstring, add a #2234 paragraph naming the blocks this task rewrote: the factor bodies, the drift effects and the infection multiplier. Put their digests in `MORTALITY_2234_DIGESTS`, as `ADULT_INFECTION_DIGESTS` does.
  - Re-record only the cases whose numbers move on purpose, those holding the two technologies: `TE_RECORD_GOLDEN_FULL=1` for the Full cases.
  - Update the release test's file lists if they name the touched files.
  - Expected: PASS.
- [ ] **Step 6: Commit:** "Demographics: public health on infection, from Modern Sewerage and Pasteurization (#2234)".

### Task 6: Fit public health; stage 2's docs

**Files:**
- Modify: the two carrier values (Task 5), and `P.PUBLIC_HEALTH_URBAN_FULL` and `P.PUBLIC_HEALTH_DRIFT` if the fit asks for it.
- Modify: `demographics_harness.py`. Add the year AI Britain researched Modern Sewerage, as `BRITAIN_SEWERAGE_YEAR`. Find it from the earliest Romans-game save that holds the technology, and cite the save in a comment; if no save brackets it, say so in the comment and use the earliest save that holds it. The "Britain 1900" row gets `techs=MED_1900 | {"modern_sewerage"}` and `public_health=` the share after (1900 − that year) steps of `M.public_health_drift`, starting from 0 (before the research its target is 0). Move "West 1930" from `HISTORY_ANCHORS` into `MEDICINE_SCENARIOS` once it passes.
- Modify: `docs/systems/mod_systems/demographics.md`: § Causes of Death (the factor, its reach, its drift) and the calibration table's row for #2234.
- Modify: `docs/player_guide/08-states.md`: the life-expectancy passage, line ~925. Add one sentence: sewers and safe milk cut infection in towns over decades, from Modern Sewerage and Pasteurization. Then rebuild the PDF.
- Modify: `docs/testing/demographics-playtest.md`: a "## Public health (#2234, <date>)" section listing the hover row, the share drifting in after Modern Sewerage, and the 1836–1900 gate run.

- [ ] **Step 1: Fit.** Run `demographics_harness.py anchors` and `medicine` across § 6's neighbourhood. The targets: Britain 1836 unchanged; Britain 1900 inside 44–52 after the drift; West 1930 inside 58–62; India 1975 inside 46–56. If 1900 and 1930 pull apart, 1930 wins: take Modern Sewerage down and lean on Pasteurization (spec § 4.2).
- [ ] **Step 2: Estimate the world multiple offline.** Use `demographics_harness.py history` (or `predict`) on the last 1836–1900 gate run's saves, as `docs/testing/demographics-history-check-2026-10-10.md` did. Pass: inside ×1.40–1.65. If it leaves the band, lower Modern Sewerage first and re-fit.
- [ ] **Step 3: Run the tests and watch them pass.** `test_demographics_harness.py` (its `test_medicine_anchors_hold` now gates West 1930), `test_demographics_model.py` and `test_demographics_registry.py`. Expected: PASS.
- [ ] **Step 4: Rebuild the guide.** Write the docs above, then run `timeout 300 .venv/bin/python scripts/build_player_guide.py`.
- [ ] **Step 5: Commit and open the PR.** Commit "Demographics: public health fitted; docs and the play-test list (#2234)". Run preflight `--quick`, then open PR 2 with the anchors before and after, the world multiple, and a Player guide line naming 08-states.

## Stage 3: access, reach and early safety (spec §§ 4.3–4.5)

### Task 7: Health-law access and its caps

**Files:**
- Modify: `common/laws/modified_health_system.txt`: Charitable 0.03 → 0.06, Private 0.06 → 0.08.
- Modify: `demographics_params.py`: `ACCESS_CAP_BY_LAW = {"law_public_health_insurance": 1.0, "law_private_health_insurance": 0.9}` and `ACCESS_CAP_OTHER = 0.8`.
- Modify: `demographics_model.py`: `access_cap(inp) -> float`, which `medicine_targets` uses in place of the cap of 1.
- Modify: `gen_demographics.py`: a script value `te_demog_access_cap` (by the owner's law, through `owner ?= { has_law_or_variant = law_type:<law> }`), which `te_demog_access_target` uses as its `max`. Before relying on it, check with `python3 scripts/lessons.py max` that `max =` takes a script value; if not, clamp with an `if`.
- Test: `test_demographics_harness.py`, `test_demographics_registry.py`, `test_demographics_modifiers.py`

**Interfaces:**
- Produces: `M.access_cap(inp) -> float`, and `te_demog_access_target` capped by the law.

- [ ] **Step 1: Write the failing tests.**

```python
def test_only_public_reaches_everyone(self):   # in test_demographics_harness.py, which has H
    lvl9 = lambda law: M.medicine_targets(H.scenario_inputs(H.DM.load_carriers(), techs=H.MED_1950,
                                          laws={law}, institutions={H.HEALTH: 9}))["access"]
    self.assertAlmostEqual(lvl9(H.CHS), 0.80)
    self.assertAlmostEqual(lvl9("law_private_health_insurance"), 0.90)
    self.assertAlmostEqual(lvl9(H.PHI), 1.0)
    self.assertAlmostEqual(M.access_cap(M.Inputs()), 0.80)   # no health law
```

  - `test_demographics_modifiers.py` pins the per-level lines: 0.06, 0.08, 0.10.
  - The registry test checks the script's `te_demog_access_target` against the model under each law.
  - It also checks a variant of Public Health Insurance: give the owner a fixture whose `has_law_or_variant` answers yes for Public, and expect a cap of 1.0.
- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_harness.py test_demographics_modifiers.py test_demographics_registry.py -k "access or public" -q`. Expected: FAIL.
- [ ] **Step 3: Implement; regenerate the generated files.**
- [ ] **Step 4: Run them and watch them pass.** Same command; expected PASS.
- [ ] **Step 5: Update the docs and commit.**
  - In `demographics.md` § The Healthcare principles, rewrite the "Access" bullet with the new figures and the caps. Private now stops at 90%, so the note "Private Health Insurance 94% to 100% (from level 8; owner: fine)" is replaced and the reason given: owner, 2026-12-02, on the caps.
  - Commit: "Demographics: more access under Charitable and Private; only Public reaches everyone (#2234)".

### Task 8: Medicine past formal care (reach)

**Files:**
- Modify: `demographics_modifier_types.txt`: `state_medicine_reach_add`, with its loc.
- Modify: `common/technology/technologies/era_6.txt:421`: `modern_vaccines` gets `state_medicine_reach_add = 0.25`.
- Modify: `demographics_params.py`: `REACH_TYPE = "state_medicine_reach_add"`, added to `DEMOG_TYPES`.
- Modify: `demographics_model.py`. Add `reach(inp) -> float`, which is clamp(type, 0, 1) × clamp(literacy, 0, 1). In `medicine(inp, cause)`, infection only, the formula becomes 1 − treatment × (access + (1 − access) × reach(inp)).
- Modify: `gen_demographics.py`:
  - `te_demog_cause_inputs_store` stores `te_dg_in_reach`: `modifier:state_medicine_reach_add` (0 to 1) × `var:te_dg_lit`, the walk's literacy, which the store also copies to `te_dg_in_lit`;
  - `_factor_body` gets infection's medicine with reach, reading 0 when `te_dg_in_reach` is absent;
  - `te_demog_f_infection_medicine_target` gets the same term live.
- Modify: the `#lore` line of `te_demog_st_dc_inf_tt`, which explains medicine, so that it names reach.
- Test: `test_demographics_model.py`, `test_demographics_registry.py` (`_stored` gains `te_dg_in_reach`), `test_demographics_modifiers.py`

**Interfaces:**
- Produces: `M.reach(inp) -> float`; the state variable `te_dg_in_reach`.
- `infection_adult` and `te_demog_infection_adult` read the medicine factor as before, so they take reach with no edit.

- [ ] **Step 1: Write the failing tests.**

```python
def test_reach_needs_vaccines_and_readers(self):
    inp = M.Inputs(literacy=0.5, mods={P.REACH_TYPE: 0.25, P.ACCESS_TYPE: 0.0,
                                       P.TREATMENT_TYPE["infection"]: 0.8})
    self.assertAlmostEqual(M.reach(inp), 0.125)
    # access 0.4: 1 - 0.8 x (0.4 + 0.6 x 0.125) = 0.62
    self.assertAlmostEqual(M.medicine(inp, "infection"), 0.62)
    self.assertAlmostEqual(M.medicine(inp, "chronic"), 1 - 0.4 * M.medicine_targets(inp)["chronic"])

def test_a_state_from_before_reads_no_reach(self):
    # registry: te_dg_in_reach deleted -> te_demog_f_infection_medicine == 1 - acc x trt
```

  - The registry test checks `te_demog_f_infection_medicine` and its target against `M.medicine` over a grid of literacy and reach.
  - `test_demographics_modifiers.py` pins Modern Vaccines' 0.25.
- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_model.py test_demographics_registry.py test_demographics_modifiers.py -k "reach or medicine" -q`. Expected: FAIL.
- [ ] **Step 3: Implement; regenerate; run `organize_loc.py`.**
- [ ] **Step 4: Run them and watch them pass.** Same command, then the golden and release tests, extending Task 5's #2234 paragraph and digests. Expected: PASS.
- [ ] **Step 5: Commit:** "Demographics: vaccines reach past formal care, as far as people read (#2234)".

### Task 9: Early work safety; fit stage 3; stage 3's docs

**Files:**
- Modify:
  - `INJECT:dynamite` in `modified.txt`: `state_work_safety_add = 0.07`;
  - `INJECT:electrical_generation` in `te_local_climate_tech_injections.txt:21`: 0.07;
  - a new `INJECT:steel_railway_cars` in `te_demog_tech_injections.txt`: 0.06.
  
  Each gets a comment giving its reason (spec § 4.5).
- Modify: `demographics_harness.py`: move West 1975 into `MEDICINE_SCENARIOS` if it passes. Otherwise leave it in `HISTORY_ANCHORS` and record the gap in the PR body as the young-adult follow-up (spec § 8).
- Modify:
  - `demographics.md` § Causes of Death ("Modern safety"; reach) and its calibration table;
  - `08-states.md`: the safety sentence names the three early technologies, the access figures follow Task 7, and the sentence "medicine without a health system reaches less than half the people" is checked against Task 8 and rewritten if no longer true;
  - the play-test list: the access caps, the reach and the observer run to 1980.
- Test: `test_demographics_modifiers.py`, `test_demographics_harness.py`

- [ ] **Step 1: Write the failing tests.**

```python
def test_early_safety_is_a_fifth_and_the_laws_stay_bigger(self):
    tot = DM.totals(DM.load_carriers(), {"dynamite", "electrical_generation", "steel_railway_cars"}, set(), {})
    self.assertAlmostEqual(tot[P.SAFETY_TYPES["work"]], 0.20)
    # Workplace Safety at level 5 under Regulatory Bodies takes 0.50 off: more than the three techs' 0.20
```

- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_modifiers.py -q`. Expected: FAIL.
- [ ] **Step 3: Add the three lines.**
- [ ] **Step 4: Re-run the anchors, the offline world multiple and the as-played rows; fit stage 3.** The aims of spec § 6:
  - West 1950 about 66;
  - India 1975 inside 46–56;
  - "Medicine, no health system" inside 48–60;
  - Britain 1976 as played about 65.
  
  Adjust only the stage's own values, in spec § 6's neighbourhood.
- [ ] **Step 5: Run the tests and watch them pass.** `test_demographics_harness.py`, `test_demographics_model.py`, `test_demographics_registry.py` and `test_demographics_golden.py`. Expected: PASS.
- [ ] **Step 6: Write the docs and rebuild the guide.** Then commit "Demographics: early work safety; stage 3 fitted; docs (#2234)", run preflight `--quick`, and open PR 3. The PR body asks the owner for the observer run to 1980 (spec § 5).

## Stage 4: the health-insurance event (spec § 4.6)

### Task 10: "A Report on Social Insurance"

Build it with the `add-event` skill (wiring, picture, audits) and write its text with `event-text`. View candidate pictures with `contact_sheet.py` before choosing one; the subject goes on the left.

**Files:**
- Modify: `common/scripted_triggers/te_demog_wave_triggers.txt`:
  - `te_demog_health_report_eligible`: `te_demog_wave_runs`; the global variable `te_dg_hr_open`; the law is `law_no_health_system` or `law_charitable_health_system` (or a variant); `has_technology_researched = pharmaceuticals`; no `te_dg_wv_health`.
  - `te_demog_health_report_behind`: some country that borders this one or sits in its power bloc has a positive `te_dg_imr` no more than this country's own `te_dg_imr` / 1.5, and this country's own `te_dg_imr` is positive. Find the neighbour iterator with `scripts/lessons.py neighbouring`.
  - `te_demog_health_report_affordable`: not `in_default`, no `declared_bankruptcy` modifier, and debt under half its ceiling. Confirm the debt trigger with `lessons.py`.
- Modify: `common/scripted_effects/te_demog_wave_effects.txt`:
  - `te_demog_health_report_yearly`: set `te_dg_hr_open` (global) once any country has researched `antibiotics`. Then, for an eligible country, fire if `te_demog_health_report_behind`, or else with `random = { chance = 20 }`.
  - `te_demog_health_report_fire`: set `te_dg_wv_health` (`years = 10`), `trigger_event = { id = te_demog_wave.11 }`, then `te_demog_history_note_event = yes`.
  - In `te_demog_wave_war_monthly`'s `else_if = { limit = { has_variable = te_dg_wv_war_from } }` branch, before `te_demog_wave_war_clear`: if `te_demog_wave_cond_lost` and `te_demog_health_report_eligible` hold, call `te_demog_health_report_fire`.
- Modify: `common/on_actions/te_demog_on_actions.txt:98`: `te_demog_health_report_yearly = yes`, after `te_demog_wave_yearly`.
- Modify: `events/te_demog_wave_events.txt`: `te_demog_wave.11`. Like the other wave events, it has no trigger of its own. Its options:
  - **a: Public Health Insurance.** The `te_peg.3` option b pattern:
    - `trigger` names the law's gates;
    - `show_as_unavailable = { always = yes }`;
    - `cancel_enactment` only when the law being enacted is in `lawgroup_health_system`;
    - `te_enact_law_checked = { LAW = law_type:law_public_health_insurance }`;
    - IG approval moves by the action-versus-status-quo sizes in `docs/guides/event_creation_guide.md`, to the interest groups whose ideologies back or oppose the law.
  - **b: Private Health Insurance,** the same way.
  - **c: shelve it** (`default_option = yes`).
  - **`ai_chance`:** a 1, b 1, c 1 when `te_demog_health_report_affordable` holds; otherwise c 6.
- Modify: localization (`te_demog_wave.11.t`, `.d`, `.f`, `.a`, `.b`, `.c`), then `organize_loc.py`.
- Modify:
  - `demographics.md` § Phase 3, the event wave: the event, its gate, its hold, its triggers and how often the AI takes it (owner, 2026-12-02: "I am happy with the 2/3rd suggestion");
  - `08-states.md`: one sentence beside the health laws;
  - the play-test list: the greyed option, the war trigger, and the AI's adoption by about 1960 in the observer run.
- Test: `test_demographics_wave.py`

- [ ] **Step 1: Write the failing tests,** parsing the files the way `test_demographics_wave.py` already does:

```python
def test_health_report_waits_for_antibiotics_anywhere(self):
    # te_demog_health_report_yearly sets te_dg_hr_open from any_country has_technology_researched antibiotics,
    # and te_demog_health_report_eligible requires the global variable

def test_health_report_options_name_their_laws_and_stay_visible(self):
    # options a and b: te_enact_law_checked with law_public_health_insurance / law_private_health_insurance,
    # a trigger, and show_as_unavailable = { always = yes }; option c is the default

def test_health_report_cancels_only_a_health_enactment(self):
    # every cancel_enactment in te_demog_wave.11 sits under a limit naming lawgroup_health_system

def test_health_report_ai_takes_a_law_two_times_in_three_when_affordable(self):
    # with te_demog_health_report_affordable: (a + b) / (a + b + c) == 2/3; without: (a + b) / (a + b + c) == 1/4

def test_health_report_hold_is_ten_years_and_its_own(self):
    # te_demog_health_report_fire sets te_dg_wv_health with years = 10, and te_demog_wave_yearly does not call it

def test_behind_needs_both_figures(self):
    # te_demog_health_report_behind compares only countries whose te_dg_imr > 0, and requires its own > 0
```

- [ ] **Step 2: Run them and watch them fail.** `timeout 300 .venv/bin/python -m pytest test_demographics_wave.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement it through the `add-event` skill's steps,** with the picture and the loc.
- [ ] **Step 4: Run them and watch them pass.** Same command, then `timeout 600 .venv/bin/python scripts/preflight.py --quick`, which runs the event audits: orphaned events, images and loc. Expected: PASS.
- [ ] **Step 5: Rebuild the guide, commit and open the PR.** Commit "Demographics: a report on social insurance offers a health law by event (#2234)", then open PR 4, closing #2234. Its Player guide line names 08-states.
