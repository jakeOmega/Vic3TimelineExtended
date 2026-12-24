# Skills: qualifications from six skills per state

Owner's request, 2026-12-21, thread "Make pop qualifications matter longer". This is the design as agreed that afternoon
("I think this is a great draft"); it replaces the version merged in PR 2856. § 5 says what is built and what is not. The
built system is documented in `docs/systems/mod_systems/demographics.md` § "Skills"; the player's account is
`docs/player_guide/08-states.md`.

## 1. Why

Vanilla's qualifications saturate. After about 1900 every state holds tens of qualified outsiders per job, so the gate
stops binding. Steps 1 to 3 (PRs 2851, 2852, 2854, 2855) gave each state a skills stock per profession in the Demographics
census, handed it to the pops every quarter, and switched vanilla's growth off where it applies. Eleven separate stocks
could not carry a skill from one job to another, and needed a constant, a bar and a technology multiplier each, plus a
blend from vanilla's start to the model's own numbers by 1900.

## 2. What the owner decided

- **Six skills, one word each:** Letters, Science, Mechanics, Crafts, Commerce, Command. A profession's qualifications are a
  function of them: weights that add up to 1, and a level.
- **"I'd prefer a system where we set initial conditions and let the system run from there."** No calendar blends or fades. The
  1836 levels are fitted to vanilla's start; everything later follows from the state's people, laws, technologies and
  production methods.
- **Training must not follow jobs.** Saturation is vanilla's behavior too, and not every profession has to bind, "just where
  it makes sense". Most likely short: engineers, academics, bureaucrats, officers. Middle: machinists, clerks, clergymen,
  shopkeepers. Farmers, capitalists and aristocrats stay loose. A country with the best schools (his own games) should not be
  bound hard; one with poor schools may be, and that is "realistic".
- **Schools raise Science, and engineers lean on it** (his idea, replacing a special factor for engineers). Any law,
  technology or institution can carry a skill's training modifier: the Ministry of War for Command, of Commerce for Commerce.
- **Turnover from the census's ages**, "plus a bit for adult learning".
- **Levels rise** for professions other than engineers, so a trained workforce "takes effort and isn't something you're just
  done with". Most of the rise belongs in production methods ("there are urban center, university, financial center, etc. PMs
  representing those clerks using computers"), little in technologies.
- **Country pool** and **global migrant pool**, agreed earlier the same day (§ 5).

## 3. The model

Per state, once a year in the census, with i a skill, j a profession, p a free pop, n[p] its workforce and N their sum.

**Target.** `T[i] = (1 + Q + μ[i]) × Σp (n[p] / N) × m[p] × Σk c[i,k] × f[k](p)`

- Q is the state's `state_pop_qualifications_mult`; μ[i] is `state_skill_<i>_training_mult`.
- f are seven features of a pop: literacy above 20% (all pops; pops the state accepts; accepted pops in clerical and learned
  jobs), literacy itself, wealth / 20 of accepted pops, and wealth above 10 and above 5. Peasants under serfdom count only a
  tenth of their literacy. c are coefficients fitted to vanilla's own formulas and 1836 numbers, scaled so every skill is 1
  where everyone is an accepted, literate worker of wealth 20 in an ordinary job.
- m is what the caste, Edo and citizenship laws leave the pop, read from those laws' own qualification modifiers.

**Yearly step.** `S(1836) = T(1836)`, then `S ← S + e × (T − S) + a × max(0, T − S)`

- e is the share of workers who are new this year: a fifth of the people aged 15 to 19 over everyone of working age. A young
  population learns, and forgets, faster than an old one.
- a = 0.02 is adults' own training, only when there is more to learn.
- Net migration then mixes in: the country's mean for people from its other states, the world migrant pool for foreigners (§ 5).

**Trained share.** `q[j] = min(1, Σi w[j,i] × S[i] / L[j])`, and `spare[j] = max(0, q[j] × N − workers in j)`

The trained are a ceiling that includes the workers in the job, so hiring uses the spare up. One person may be trained for
several professions; nothing is split between them. Nobody is ever fired for want of training.

**Level.** `L[j] = L0[j] × (1 + Σh λ[j,h]) × (1 + min(3, Σm (employed by method m) × Δ[j,m] / employed[j]))`

L0 is fitted to 1836, h runs over technologies, m over production methods; λ and Δ are shares of L0.

**Hand-out**, each quarter under Full: the spare, counted afresh, goes to the state's other free pops in proportion to
workforce × P / (P + 5), P vanilla's potential for the job. At least 0.5% of the employed is handed out each quarter, so a
state with nobody to spare still replaces about 2% of its workers a year.

## 4. Numbers

| Profession | 1836 level | Letters | Science | Mechanics | Crafts | Commerce | Command | Planned rise by the late game |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Academics | 2.85 | 0.3 | 0.7 | | | | | ×4 |
| Aristocrats | 1.5 | 0.2 | | | | 0.2 | 0.6 | none |
| Bureaucrats | 1.58 | 0.8 | | | | 0.2 | | ×5 |
| Capitalists | 17.89 | 0.1 | | | | 0.7 | 0.2 | none |
| Clergymen | 1.3 | 0.9 | | | | | 0.1 | none |
| Clerks | 1.14 | 0.6 | 0.1 | | | 0.3 | | ×2 |
| Engineers | 5.46 | | 0.7 | 0.3 | | | | none |
| Farmers | 1.26 | | | | 0.7 | 0.3 | | none |
| Machinists | 2.16 | | 0.1 | 0.7 | 0.2 | | | ×1.5 |
| Officers | 6.68 | 0.2 | 0.1 | | | | 0.7 | ×3 |
| Shopkeepers | 1.89 | 0.2 | | | 0.3 | 0.5 | | ×2 |

The levels are not comparable across professions with different scarcity in vanilla: capitalists' high one says vanilla
qualifies few. Clergymen's fitted level was 2.33, loosened because half the clergy's jobs sat in low-literacy states with
nobody to spare in 1836. The in-game check of 2026-12-21 still found too few of both in the serfdom and Edo countries
(Tambov: 0.27 trained aristocrats and 0.92 clergymen per job at levels 8 and 1.6), so both came down to clear those.

Training: schools +33% Science a level (×4 at level 9), Ministry of Science +5% Science, Ministry of Commerce +5% Commerce,
Ministry of War +5% Command. The ministries' figures are first guesses.

**What the fit says** (saves of 1836 and of the owner's games, 1909 to 2062; parameters in the thread's `fit-round-4.md`).
Fitted on some countries and tested on others, the 1836 model is within a factor of 1.1 to 1.5 a country. With the planned
rises for academics, bureaucrats and officers in, the owner's countries hold these trained engineers per job in
1969/1994/2009/2020/2044: 2.0, 1.8, 1.9, 1.7, 2.5; countries under 50% literacy: 2.2, 1.1, 0.9, 0.5, 0.5. With the
list of § 5 item 2 run method by method, no big country he played runs short of anyone, and the rises come out below the planned ceilings (countries under
50% literacy have 1.0 to 1.9 machinists per job from 1994, as they would without the rises, and Bharat's academics
fall to 0.8 in 2062): his country's workers of 1994 are at ×3.1 for academics, ×4.4 bureaucrats, ×1.7 officers, ×1.7 clerks,
×1.1 machinists and ×1.5 shopkeepers, with 3.9, 5.3, 63, 3.1, 3.7 and 8.3 trained per job.

## 5. Build order

1. **The core (PR 2857):** the model above, the 1836 levels, schools and ministries, the Skills section, and the hook for
   production methods (`state_skill_need_<profession>_add`). Merged 2026-12-21.
2. **The rises (built):** the list the owner approved on 2026-12-21, on production methods (`RISES` in
   `scripts/generators/gen_skill_levels.py`) and eight technologies (`state_skill_level_<profession>_mult`). Left off it when
   built, because the method leaves the profession no jobs: AI management in most factories and power plants, Robotic Service
   Providers, Autonomous Logistics; and Conscription Centers, which employ nobody of their own.
3. **Country pool (built):** once a year each state gives 1% of each skill's stock (S × N) to its country, and gets back a
   share in proportion to the skill its jobs call for, `D = Σj employed[j] × L[j] × w[j,i]`. The country's total is unchanged.
4. **Global migrant pool (built, no laws yet):** leavers average their skills into global figures, arrivals draw from them as
   laws and policies allow (`country_migrant_skill_mult`, `country_emigrant_skill_mult`), and drawing above the average
   lowers it for the rest. Net flows only.
5. **An AI run,** to see whether AI countries value schools and the ministries enough, and that jobs fill.
6. **A broadly skilled public (built 2026-12-24):** six national bonuses, and the skills on one scale; `docs/systems/mod_systems/demographics.md` § "Skills". The skills in § 3 and § 4 are on the coefficients' scale.
7. **Skills read by other systems,** each its own design: medicine for the census's mortality, Letters speeding the other
   skills' training, Command feeding army quality.

## 6. The designer's calls

Claude's, for the owner to overrule:

- The hand-out's floor of 0.5% of the employed a quarter (steps 1 to 3 had 5%, which would have hidden most shortages).
- Counting the spare afresh each quarter, not handing the yearly figure out four times.
- The citizenship laws' qualification modifiers count in m, with the caste and Edo laws', so those laws' tooltips stay true.
- The caste and Edo multiplier is one number a pop (the mean over the eight professions that can run short), not one a
  profession.
- Aristocrats' level is set so they never run short, and clergymen's to 1.3.
- e kept between 0.5% and 6%.
- The country pool's 1% a year, and its shares by the skill jobs call for, not by headcount.

## 7. Open questions

- Every figure in § 4 marked a first guess.
- Which laws set the migrants' draw (§ 5, item 4): the migration laws' own PR. Leavers are 20% more skilled than those who
  stay by default (his first pass, to tune in play).
