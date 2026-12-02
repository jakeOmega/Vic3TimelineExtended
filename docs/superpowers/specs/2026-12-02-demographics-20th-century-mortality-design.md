# Demographics: 20th-century mortality (issue #2234) — design

**Status:** design, approved by the owner on 2026-12-02 ("Looks good - approved!"). Nothing is built. The owner chose the approaches the same day (§ 2).
**Builds on:** the census as built (`docs/systems/mod_systems/demographics.md`, cited "demographics.md § X") and its model (`scripts/analysis/demographics_model.py`, `demographics_params.py`, `demographics_harness.py`).
**Evidence:** the owner's saves read on 2026-12-02 (the Romans game, 1882 to 1976; the USA game, 1946 and 1977; the Singapore game, 1932 and 1958), the census model run on their stored inputs, and history (England and Wales life tables, INSEE, Clio Infra, Cutler and Miller 2005). The scratch scripts that made every table here are in `/tmp/claude-1000/-home-jakef-src-Vic3TimelineExtended/9610ad8e-792d-47ec-bafe-2b3e3a7d0c01/scratchpad/` (`inputs.py`, `world.py`, `approaches.py`, `kform.py`, `calib.py`); stage 1 (§ 4.1) puts what is worth keeping into the repository.
**Marks:** **owner** = the owner said it or approved it in so many words (quoted with its date); **mine** = the designer's call, listed in § 9 for the owner to check.

## 1. Why

Issue #2234: a Workshop player found France and Britain near 30M in a game to 1980; the owner's saves confirm it (France 30.1M and Britain 32.2M in 1976, against about 53M and 56M; the world 2.16bn against 4.1bn). The issue's framing, 2026-12-01: "Before Demographics, the mod had substantially higher populations than vanilla, mostly through arable-land increases. So vanilla isn't obviously better. The goal is to match real life better."

### 1.1 What holds life expectancy down

The census model, run on France's and Britain's stored inputs, reproduces the saves (Britain 1976: 58.5 against 58.2 saved; five poor countries in the USA game within a year). Three gaps, each in its own period:

1. **1880–1940: no public-health term.** Infection deaths fall only through standard of living (×1 at SoL 8 to ×0.6 at SoL 35), literacy (×(1 − 0.3 × literacy)), crowding and medicine (1 − access × treatment). Before antibiotics, treatment is 0.18 (Medical Degrees, Pharmaceuticals, Modern Nursing) and access about 0.45, so medicine takes 8% off. History's gains of 1880–1940 came mostly from clean water, sewers and safe milk: clean water alone accounts for nearly half the mortality decline of big US cities from 1900 to 1936 and three quarters of the infant decline (Cutler and Miller 2005). Model on the 1927 inputs: Britain 47.1 (history about 61 in 1930–32), France 43.6 (about 55).
2. **After 1945: the health law decides, and the AI keeps Charitable Health System.** France and Britain hold it into the 1970s in all three games (access 0.52–0.60). Charitable gives +0.03 access a level, Public +0.10 (`common/laws/modified_health_system.txt`); at level 6 that leaves about three times Public's infection deaths, where vanilla's lines differ by 3% against 5% mortality a level. Britain's 1976 inputs under Public: 66.8 instead of 58.5. Across the 20 largest countries of five saves, Public Health Insurance countries look historical (the USA 72.2 in 1977) and Charitable ones sit in the 50s; 7–30% of the world's people live under Public. In #1877's observer run, No Health System covered 71% of the 20 largest AI economies' GDP in 1945–47.
3. **Young and middle-aged adults die far too often.** Men aged 25–29 on Britain's 1976 inputs die at 778 per 100,000 a year, against about 95 in history: work 304, accidents and violence 218, chronic illness 144, infection 113. With no infection deaths at all, Britain's 1976 inputs give only 67.9. Work deaths fall only with Workplace Safety laws or the era 7–9 safety technologies. The harness's own West 1950 note says the same ("the model's deaths at 20–50 run three to four times Britain's in 1950").

Technology pace matters less for the West: Britain holds the right medicine by 1976; France lacks Modern Vaccines in 1969 (treatment 0.58, not 0.83). It matters most in the poor world: the Romans game's China holds 1900-level medicine in 1976 (treatment 0.18), so nothing in this design reaches it (§ 3, non-goals).

### 1.2 Outside this design (filed 2026-12-02)

- **#2272.** Britain grows about 0.2% a year from 1836 to 1882 against about 1% in history (births low, deaths high, a one-year fall in children per woman from 4.23 to 3.63 in 1880). Even with this design Britain reaches about 37–40M in 1976, not 56M.
- **#2273.** Deaths the engine adds on top of the census (pollution, mines' and construction's work lines) are 13–20% of Britain's deaths, and the life expectancy shown leaves them out.
- **Fertility responds.** Desired children fall as life expectancy rises (`SURVIVAL_WEIGHT`, 0.4 × (e0 − 30) / 50): France from 2.6 toward about 2.15 at e0 70. Closer to history (about 1.8 in 1976), but the population gains less than mortality alone suggests.

## 2. Approaches considered

Each was run through the model on the anchors and the saves' inputs (§ 6 has the combined result).

- **A. The AI enacts a health law.** The largest single lever after 1945 (+8.3 years on Britain's 1976 inputs). Owner, 2026-12-02: "I wonder if we can put in some kind of event-based prompt, like we did to make fiat currency more common (peg issues allow passing it by event, basically)". **Taken as an event (§ 4.6).**
- **B. Narrow the health-law gap:** more access a level under Charitable and Private. +3.6 years on Britain 1976. Owner, 2026-12-02, on Public losing its edge: "I don't think this is too much of a concern - it is the best health law by a good margin, so making the others better probably isn't a problem". **Taken (§ 4.3).**
- **C. A public-health factor on infection** (sewers, clean water, safe milk) carried by vanilla's Modern Sewerage and Pasteurization. The only approach that moves 1927 (+6.5 years on Britain's inputs). Owner, 2026-12-02: "This is a great idea - more work than easier options, but I think worth it". **Taken, with a limit (§ 4.2).**
- **D. Medicine that reaches past formal care** (vaccination campaigns, antibiotics bought without a doctor): 1 − treatment × (access + (1 − access) × k). Owner, 2026-12-02: "This seems reasonable - maybe k can be set based on something (wealth, tech, laws?) to match reality roughly?" **Taken, small, k from technology and literacy (§ 4.4).**
- **E. A stronger standard-of-living term.** +1.5 years on Britain 1976: in-game SoL rises slowly (Britain 11.5 in 1882, 13.5 in 1927, 22 in 1976), and nutrition's share of the decline is contested. **Dropped.**
- **F. Young-adult deaths.** Owner, 2026-12-02: "I think adding some earlier safety from techs makes sense, but I do want the work safety laws to be valuable, so we don't want to overdo it". **Taken as earlier safety technologies only (§ 4.5);** the young-adult chronic base is not in this design (§ 3, § 8).

Order (owner, 2026-12-02, "Good" to each): anchors first, then C with a limit, then B and a small D, then the rest.

## 3. Goals, non-goals, anti-goals

**Goals.**

1. Anchors for 1930, 1950 and 1975 in the harness, from history's inputs and from inputs as the AI plays, with the gap of each recorded before any tuning (§ 4.1).
2. Western Europe as the AI plays moves toward the issue's target (about 60 by 1950 and about 70 by 1980) without the AI passing a health law, and further where the event of § 4.6 passes one. § 6 expects this design to reach about 55 in 1927 and 65 in 1976 on Britain's inputs, and less on France's (its standard of living and medicine lag Britain's); what remains is the young-adult gap and the AI's research pace (§ 6, § 8).
3. Poor countries holding the medicines stay within history's range (India 1975: 46–56).
4. 1836 unchanged; the 1836–1900 world calibration stays in its band (×1.40–1.65).
5. Public Health Insurance stays the best health law by a margin; the workplace safety laws stay a bigger lever than the early technologies.
6. The census-history decoder and the save-input reader in the repository (owner, 2026-12-02: "Worth including as tooling in the PR for future sessions?").

**Non-goals.** Britain's 19th-century growth (#2272). The deaths added on top (#2273). Technology pace or costs (owner, 2026-10-05: no tech-cost cuts for slow AI research), so the Romans game's China is not reached. The young-adult chronic base (§ 8). Standard of living and the economy.

**Anti-goals.** The West past history early (life expectancy above 52 by 1900, infant mortality under 10 by 1960). Poor countries past history. Several years of life expectancy gained in one census when a technology lands: sewers took decades. Any outcome that needs the AI to act for the base case (the spec's § 11.2 rule).

## 4. Parts

### 4.1 Anchors and tooling (stage 1, no gameplay change)

- **History's inputs.** `demographics_harness.py medicine` gains West 1930 (Britain-like SoL, literacy, urban share; MED_1900 with Modern Sewerage and Pasteurization; Charitable or Private, Ministry of Health 3–4) and West 1975 (Public, level 6, MED_1950 with Antibiotic Mass Production). Bands from Clio Infra through `fetch_history_anchors.py` (e0 and infant mortality, United Kingdom and France): about 58–62 and 60–75 per 1,000 for 1930, 71–74 and 12–18 for 1975.
- **As the AI plays.** A second scenario family from the saves' stored inputs: Britain 1927, France 1927, France 1969 and Britain 1976 (the rows of § 6, inputs in `calib.py`), and India, Turkey and Egypt in 1977 from the USA game. Each prints history's figure beside it. These rows are not pass/fail: they record how far the AI's inputs leave the census from history.
- **Observer report.** `demographics_observer_report.py` `ANCHORS` gains 1950 and 1980 rows: population and life expectancy for FRA, GBR, GER, ITA, JAP and USA, read by eye as the 1950 and 2000 world rows are (the issue's step 1).
- **Tooling.**
  - `observer_baselines/dg_hist.py` becomes `scripts/analysis/demographics_history.py`: a country's `te_dg_hist` samples from a binary save. It skips samples it can't read; two of the owner's saves have them.
  - The people-weighted read of a country's stored census inputs (`inputs.py`) becomes a subcommand of `demographics_save_inputs.py`.
  - Both get tests and a line in `docs/guides/python_tools.md`.
- **Record.** The PR body lists every anchor today, so later stages show what each moved.

### 4.2 Public health (C)

- **The factor.** Infection gains a factor `public` in `CAUSE_FACTORS["infection"]`: 1 − the state's public-health share. All ages; infants included (milk and water were their main killers).
- **Carriers.** A new script-only state type, `state_public_health_add`, on two vanilla technologies by INJECT (as `INJECT:pasteurization` already does): Modern Sewerage (era 2, no census role today) and Pasteurization (era 4). Starting values: 0.25 and 0.15. The harness fits them.
- **The limit: how urban the state is (mine).** The target is the types' sum × min(1, `te_dg_urban_share` / 0.6), at most a cap. The urban share is the walk's people not at a rural workplace (France 0.54 and Britain 0.72 in 1927, India 0.2–0.35). Sewers, filtered water and safe milk were urban works, and what they removed was the towns' extra mortality.
  - Why not standard of living: in-game SoL runs below history's in the West (Britain 13.5 in 1927, below the harness's own Britain 1900 at 16), so a SoL limit would hold back exactly the states the issue is about.
  - Why not an institution: the outcome would then depend on AI investment.
- **It arrives slowly (mine).** The share drifts toward its target like medicine does (`te_demog_medicine_drift`), but at its own slower rate, about 0.05 of the gap a year: London's main drainage took 1859–1875 and filtration came decades later. A seed, a new state and an old save's state start at the target, as medicine does. The rate is a calibration number.
- **Display.** A Public Health row in the infection hover and in Causes of Death's factors, from a stored input like the others (demographics.md § Causes of Death, "The factors read only what the step stored"). The generator writes `te_demog_f_infection_public`.
- **Everywhere the factors are read.** The census step, the Causes of Death estimate, the late game's sweep (`te_demog_lx_*`, which counts causes itself: check it reads the same multipliers), the model and its golden digests. A release without the census comments the new lines out (`comment_out_census_inputs.py`, `test_release_census_inputs.py`).
- **Calibration.**
  - Britain 1836 unchanged.
  - Britain 1900 (harness) inside its existing band, 44–52, judged after the drift from the year AI Britain researches Modern Sewerage (read from the saves), not at the target.
  - West 1930 inside its band. If the two pull apart, 1930 wins (mine): it is the issue's period, and history also put much of sanitation's gain in place before 1900 (England and Wales rose from about 41 in the 1870s to about 50 in 1901–10). Pasteurization (era 4) is the later piece to lean on.
  - India 1975 inside 46–56.
  - The 1836–1900 world multiple estimated offline: the harness's `predict` or `history` on the last gate run's saves, as the poverty term was fitted (`docs/testing/demographics-history-check-2026-10-10.md`).
  - The in-game gate run goes on the play-test list.

### 4.3 Health-law access (B)

- Charitable Health System +0.03 → +0.06 access a level; Private Health Insurance +0.06 → +0.08; Public stays +0.10 (`common/laws/modified_health_system.txt`). At level 6: Charitable 0.76, Private 0.88, Public 1.0.
- **Only Public reaches everyone (mine).** Access is capped at 0.80 under No Health System and Charitable and at 0.90 under Private; Public's cap stays 1. Without the caps, Private reaches 1.0 at Ministry of Health level 8 (era 10), or level 7 with the Healthcare principles' tier V. Public's own mortality line is folded into the census under Full, so the two would then be equal there, and Private is the cheaper institution; Public would keep only its standard-of-living line (+0.5 a level). That would undo "the best health law by a good margin" (owner, 2026-12-02; on the caps: "well, it still gives the SoL boost, but I still agree with your reasoning"). The history behind the caps: markets and charity leave some people out, as private insurance left about a seventh of Americans uninsured. How the cap is carried (a script-only type on the laws or a read of the law in the access target) is the builder's.
- Census-only (the type is script-only), so nothing changes outside Full.
- Docs: demographics.md § The Healthcare principles, "Access" (its Charitable and Private figures); the player guide's states chapter (`08-states.md`, "medicine without a health system reaches less than half the people").

### 4.4 Medicine past formal care (D)

- **The term.** Infection's medicine becomes 1 − treatment × (access + (1 − access) × k), k at most 1. It is infection only (mine): a nurse can carry vaccines and a pharmacy sells antibiotics, but chronic treatment needs doctors. The adults' infection factor reads the same medicine.
- **What sets k** (the owner's question; mine): technology × literacy.
  - **Technology.** A new script-only state type, `state_medicine_reach_add`, on Modern Vaccines (0.25: vaccines made campaigns possible). Optionally also on Antibiotic Mass Production (antibiotics cheap enough for a market stall) and the World Health Organization's convention (international campaigns, × the UN's enforcement, as its diffusion line is).
  - **Literacy.** The sum × literacy: people who can read seek and take up medicine.
  - **Not wealth:** standard of living already acts on infection through two factors, and the poor world's gains of 1945–75 came at low incomes.
  - **Not laws:** the health law is access itself, and k is what reaches the people the law doesn't.
- **Evidence.** With C and B in, k = 0.25 × literacy once Modern Vaccines is known gives India 1975 51.3 (history about 50). A flat k = 0.3 gave 56 to 58, past the band's top. Turkey and Egypt in the USA game run 1–4 years past history, but their game inputs are richer and more literate than history's.
- **Docs.** The guide's sentence on medicine without a health system changes with it.

### 4.5 Earlier work safety (F)

- Three era 3 technologies carry `state_work_safety_add` (the existing type; demographics.md § Causes of Death, "Modern safety"):
  - Dynamite 0.07: safer blasting than black powder and nitroglycerin.
  - Electrical Generation 0.07: electric light in place of open flames in mines and mills.
  - Steel Railway Cars 0.06: air brakes and automatic couplers.
  - Together 0.20, so about a fifth of work deaths go by era 4.
- The laws stay the bigger lever: Regulatory Bodies and Worker Protections take 10% a level of Workplace Safety, 50% at level 5. The cap (0.95) and the era 7–9 lines are unchanged.
- Each line sits in the technology's own definition (vanilla techs by INJECT), with the guide's sentence on safety technologies extended.

### 4.6 Health insurance by event (A)

- **Pattern:** `te_peg.3` option b. The option passes the law through `te_enact_law_checked` under the law's own gates; with a gate missing it is greyed out with the gates ticked or crossed (`show_as_unavailable`), so a player sees the road. The default option shelves it.
- **The event (mine), "A Report on Social Insurance":**
  - **Who:** a country under No Health System or Charitable that knows Pharmaceuticals (Public's unlocking technology).
  - **Not early.** Owner, 2026-12-02: "I might also gate it on tech or year - you don't get it free early on (so you are still rewarded with it early if you pursue it politically), but eventually (circa first half of 20th century) you can get it 'free'". The gate (owner, 2026-12-02): "let's do once anyone in the world has researched antibiotics". It is a world condition, not the country's own technology, so a laggard is offered the law once medicine exists anywhere. Antibiotics is era 5. Before the first country researches it, the law comes only through politics, as now. How the world condition is read (a global flag set when the first country researches Antibiotics, or an `any_country` test) is the builder's.
  - **When.** Once the gate opens, the event comes on its own clock, so "eventually" doesn't hang on rare triggers. A country that shelves it is asked again after a hold of about 10 years, its own and not the wave's 25-year one (mine). Either of two triggers brings it sooner:
    - (a) a war period the census tracks ends with its dead past the Lost Generation's threshold (`te_dg_wv_*`; history: Beveridge 1942, then the NHS in 1948, and France's Sécurité sociale in 1945);
    - (b) its infant mortality is at least 1.5 times that of a neighbour or a member of its power bloc (mine; formal rivals are too few, and a bloc leader has no leader to compare with). History: Britain's 1904 report on recruits' physical deterioration, followed by the 1911 National Insurance Act.
  - **How often the AI takes it** (owner, 2026-12-02: "I am happy with the 2/3rd suggestion", to be tuned in play-testing): an AI that can afford the health bill takes Public or Private about two times in three, which should put most of the 20 largest AI economies on one of them by about 1960. Stage 4 has worked when an observer run shows that.
  - **Options:**
    - Public Health Insurance by event;
    - Private Health Insurance by event;
    - shelve it (default).
  - **AI chance:** toward a law when the health bill is affordable.
  - **IG approval:** each option moves interest-group approval by the action-versus-status-quo sizes (the IG approval guide).
- **Where it lives (mine):** beside the Demographics event wave and under its rule (`te_demog_wave_runs`: Full only), since (b) reads the census, but on its own hold (above), not the wave's once-a-generation one. The add-event skill builds it, the event-text skill writes it.

### 4.7 Docs, guide and checks

- demographics.md: § Causes of Death (the public factor, k, the safety lines), § The Healthcare principles' access figures, § Phase 3: the event wave (the new event).
- Player guide: `08-states.md`'s life-expectancy passage; the PDF rebuilt.
- Play-test list (`docs/testing/demographics-playtest.md`):
  - the Public Health hover row;
  - the share drifting after Modern Sewerage;
  - the event's greyed option;
  - an observer run to 1980 against the new anchors;
  - the 1836–1900 gate run.
- No new engine fact is assumed: script-only state types in technology and law blocks, INJECT into a technology's modifier block and wave events are all in use. So no self-check is planned.

## 5. Stages (one PR each, in order)

1. Anchors and tooling (§ 4.1). No gameplay change; the gap per anchor recorded.
2. Public health (§ 4.2): the largest piece, with the offline gate estimate.
3. Access and reach (§ 4.3, § 4.4) with the early safety lines (§ 4.5).
4. The event (§ 4.6).

Each PR's body gives every anchor before and after. The owner launches the observer run to 1980 after stage 3.

## 6. Expected result (first calibration, before fitting)

Life expectancy (infant deaths per 1,000), from `calib.py`. The save rows hold each save's SoL, literacy, urban share, technologies and law; the drift is not modelled, so everything sits at its target.

| | History | Today | C | C+B | C+B+D | C+B+D+F |
|---|---|---|---|---|---|---|
| Britain 1836 (harness) | ~41 | 39.9 (169) | 39.9 | 39.9 | 39.9 | 39.9 (169) |
| Britain 1900 (harness) | 46–50 | 46.4 (124) | 51.1 | 51.5 | 51.5 | 51.7 (91) |
| Britain 1927 (save) | ~60 | 47.1 (120) | 53.6 | 54.3 | 54.9 | 55.3 (70) |
| France 1927 (save) | ~55 | 43.6 (141) | 50.3 | 50.5 | 50.5 | 50.8 (94) |
| West 1950 (harness, Public 5) | ~67 | 63.8 (28) | 65.5 | 65.5 | 65.8 | 66.1 (17) |
| US 1960 (Private 5) | ~70 | 62.7 (33) | 64.7 | 65.8 | 66.3 | 66.7 (13) |
| France 1969 (save) | ~71.5 | 51.3 (94) | 56.6 | 57.8 | 57.8 | 58.1 (54) |
| Britain 1976 (save) | ~72.5 | 58.5 (54) | 61.8 | 64.2 | 64.9 | 65.4 (18) |
| West 1990 (harness, band 72–80) | | 73.8 (6) | 74.1 | 74.1 | 74.1 | 74.4 (4) |
| India 1975 (harness, band 46–56) | ~50 | 48.2 (114) | 49.5 | 50.2 | 51.3 | 51.3 (94) |
| Medicine, no health system (band 48–60) | | 49.5 (111) | 51.1 | 51.1 | 52.4 | 52.4 (94) |

C as run: Modern Sewerage 0.25, Pasteurization 0.15, reach = urban share / 0.6. B: Charitable 0.06, Private 0.08. D: k = 0.25 × literacy with Modern Vaccines. F: § 4.5's three lines.

- **Britain 1900 runs high and 1927 low.** With every value at its target the technology acts at once. The drift (§ 4.2) is what spreads the gain from 1900 into the 1920s.
- **What is left after all four:**
  - **Britain 1976 about 7 years short.** Young-adult deaths (§ 1.1, item 3) and the combustion engine's +30% on accidents.
  - **France 1969 about 13 years short.** Mostly Modern Vaccines, not yet researched.
  - **The event (§ 4.6) adds up to the step from Charitable to Public:** +2.5 years on Britain 1976 after B.

## 7. Risks

- **The 1836–1900 world calibration.** C lifts Western growth from the 1860s. The offline estimate comes before the PR (§ 4.2).
- **Early adopters.** In the Singapore game Germany held Public Health Insurance with antibiotics in 1932: life expectancy 73.2, infant deaths 10, against history's 61 and about 80. C makes such cases higher still. The anchors hold one such row, record-only like the other as-the-AI-plays rows (mine): its cause is the research lottery, a non-goal, and no band could pass it today. The PR body reports how far C moves it.
- **Fertility feedback** (§ 1.2): smaller population gains than mortality alone suggests; the observer run judges population.
- **The late game's own sweep** must carry the public factor and k, or provably not need them.
- **Performance:** one stored value and one factor a state a census. Negligible beside the walk.

## 8. Left to the builder

- **Fitted against the anchors:** the exact sizes (the two public-health lines, the reach divisor, the drift rate, k's carriers, the three safety lines), within § 6's neighbourhood.
- **Not specified:**
  - which harness command hosts the new scenario families;
  - the test fixture for the history decoder;
  - variable and loc key names, following the census's conventions.
- **If stage 1's anchors show the young-adult gap is the larger part of what's left:** a follow-up design for the young-adult chronic base (it reopens the 1836 calibration).

## 9. The designer's calls

1. The public-health limit is the urban share, not SoL or an institution (§ 4.2).
2. Public health drifts in slowly, at its own rate (§ 4.2).
3. k = technology × literacy, infection only, from Modern Vaccines first (§ 4.4).
4. The three early safety technologies and their sizes (§ 4.5).
5. The event's triggers (a 10-year hold of its own; infant mortality against neighbours and bloc members), its options and its place beside the Demographics wave (§ 4.6). Its gate, Antibiotics researched anywhere, is the owner's.
6. Access caps under the non-Public laws: 0.80 for No Health System and Charitable, 0.90 for Private (§ 4.3).
7. The early-adopter row is record-only (§ 7), and if Britain 1900 and West 1930 pull apart, 1930 wins (§ 4.2).
8. The as-the-AI-plays anchors are not pass/fail (§ 4.1).

## 10. Settled with the owner

1. **How often the AI ends up with a health law through the event:** about two times in three when it can afford the health bill (owner, 2026-12-02: "This sounds about right - we can tweak it in playtesting if needed, but I am happy with the 2/3rd suggestion"); § 4.6.
