# Skill areas: qualifications from six skills in place of eleven professions

Owner's request, 2026-12-21, thread "Make pop qualifications matter longer". This is a design: why, what the owner decided, the
design, the build order, and the calls the designer (Claude) made, each marked as such. Nothing here is built. Every figure
is a first guess to be tuned. The skills stock it replaces is built and documented in
`docs/systems/mod_systems/demographics.md` § "Skills (steps 1 and 2, 2026-12-21)"; the player's account is
`docs/player_guide/08-states.md`.

## 1. Why

Vanilla's qualifications saturate. After about 1900 every state holds tens of qualified outsiders per job, so the gate
stops binding. Steps 1 to 3 (PRs 2851, 2852, 2854, 2855) put a per-state skills stock in the Demographics census for each
of the 11 professions with a qualifications formula, hand it to the pops every quarter, and switch vanilla's growth off
where they apply.

Eleven independent stocks leave three things out:

- **Skills carry over between jobs.** Someone trained in mathematics can become an engineer or an academic. Separate
  stocks treat them as two unrelated pools.
- **Obsolescence has no natural source.** The only loss is turnover. The owner ruled that training must not follow jobs
  (2026-12-20), so "the jobs went away" can't be what makes skills go stale.
- **Production methods and laws can't change what a job asks for.** An engineer in 1840 and in 1960 draw on the same stock.

## 2. What the owner decided

- **Skill areas.** "Condense it down into a handful (3 to 5 ish) skill areas ... Qualifications for actual jobs would be a
  function of these skills ... Then tech, PMs, laws, etc. could move the composition of profession's required skills."
  (2026-12-21.) Six areas with one-word names: "the 6 version makes sense to me". Commerce is "the weakest overall"
  but stays. Command stays because "a strong officer corps or period of warfare" can "provide military benefits in a
  natural way".
- **Difficulty as well as shape.** "The weights sum to one but we also have an overall 'level' of the skill requirements
  ... a mechanist is easier to qualify for because it has a lower level." (2026-12-21; §4.2.)
- **Production methods through a state modifier.** "Could we make a new state-scoped modifier type (e.g. 'engineering
  skills: +5'), add it to the production methods, and read it at the state scope?" (2026-12-21; §4.6.)
- **Country pool.** "I agree on the pool version": scarce skills move between a country's states, with the country's
  total unchanged (2026-12-21; §4.7).
- **Global migrant pool.** "People leaving average their skills into the global numbers and people moving into a place
  pull from those numbers, modified by laws and policies (and if you pull above the global average, you move that
  average down, and vice versa)." Running it on each state's net migration is agreed. (2026-12-21; §4.8.)
- **Kept from steps 1 to 3.** Training doesn't follow jobs. Bars and multipliers move with technology. 1836 starts at the
  base game's level (PR 2854). Saturation is vanilla's behavior too. The job-satisfaction push from full qualification is
  intended.

## 3. Engine facts the design rests on

- Monthly vanilla growth is potential × 0.0003 × workforce × (1 + `state_pop_qualifications_mult`). Script can write a
  pop's count (`set_pop_qualifications`, a share of its workforce, replacing the count) but can't read it.
- Hiring uses the count up: about 90% of the people hired came off their source pop's count (probe, 2026-12-21). A
  hand-out is therefore a budget until the next one.
- A custom state modifier type in a production method's `state_modifiers` block sums over the state's buildings and is
  read with `modifier:`. The mod already does this: `state_reserve_battalions_add` (barracks training methods,
  `workforce_scaled`) read by `te_reserve_battalions_value`. A modifier sum can lag a day after a method switch.
- Area stocks are the mod's own variables, so, unlike the engine's count, any system can read them (§4.9).

## 4. Design

### 4.1 The areas

| Area | What it stands for |
| --- | --- |
| Letters | Literacy, records, doctrine, procedure, teaching |
| Science | Numeracy, theory, research |
| Mechanics | Machines and engineering practice |
| Crafts | Hands-on and dexterous work, skilled trades |
| Commerce | Trade, accounts, running a business |
| Command | Leading people, the military, estates |

### 4.2 What each profession asks: a mix and a level

Each profession p has weights w(p, a) that add up to 1 (its shape) and a level L(p) (its difficulty). One worker of p
uses L(p) × w(p, a) units of area a, where one unit is one worker's worth of the area at level 1.

| Profession | Level | Letters | Science | Mechanics | Crafts | Commerce | Command |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Academics | 3 | 0.3 | 0.7 | | | | |
| Aristocrats | 1.5 | 0.2 | | | | 0.2 | 0.6 |
| Bureaucrats | 1.5 | 0.8 | | | | 0.2 | |
| Capitalists | 2 | 0.1 | | | | 0.7 | 0.2 |
| Clergymen | 1.5 | 0.9 | | | | | 0.1 |
| Clerks | 1 | 0.6 | 0.1 | | | 0.3 | |
| Engineers | 2 | | 0.5 | 0.5 | | | |
| Farmers | 0.3 | | | | 0.7 | 0.3 | |
| Machinists | 0.5 | | 0.1 | 0.7 | 0.2 | | |
| Officers | 2 | 0.2 | 0.1 | | | | 0.7 |
| Shopkeepers | 0.7 | 0.2 | | | 0.3 | 0.5 | |

The mix and level are country-scope script values, so technologies and laws can move them (§4.5).

### 4.3 Area stocks and training

Each state keeps a stock h(a) per area, in units per non-slave worker (it can pass 1: a state of academics holds more
than one unit of Science per worker).

- **Training target** t(a) is built like today's t: a cap C(a), the school law, `state_pop_qualifications_mult`, a
  technology multiplier, and the workforce-weighted mean of P / (P + K × bar). The yearly update, its turnover rates
  (2.5% of the gap, 4.5% when the target is above the stock) and the six-month guard are unchanged.
- **Target per area** (designer's call, changed in build step 1): t(a) = Σ_p L(p) × w(p, a) × t(p), the units the
  professions' own training shares add up to. This keeps step 1's calibration (C, bars, technology multipliers and
  vanilla's potentials) whole, and a profession that alone uses its areas gets step 1's figures back. The levels in the
  target are the base mix; from step 2, a technology or law that raises a level raises the units in use but not the
  target, so the shortage it makes is lasting until the target is moved too.
- **1836 seed** (designer's call): calibrate C(a) and the seed so the derived outsiders in §4.4 match vanilla's 60
  seeded months, profession by profession, as PR 2854 does now. The check is the same Belgium-1836 comparison.

### 4.4 From area stocks to each profession's hand-out

1. **Units in use.** Workers already in a profession hold its mix: used(a) = Σ_p L(p) × w(p, a) × E(p), with E(p) the
   profession's workforce in the state, plus the production-method requirement R(a) (§4.6).
2. **Free units.** F(a) = max(h(a) × W − used(a), 0).
3. **Splitting free units** among the professions that use the area, so none are counted twice: s(p, a) =
   L(p) × w(p, a) × D(p) / Σ_q L(q) × w(q, a) × D(q), where D(p) is the profession's demand (§4.6). Build step 1
   uses D(p) = its workforce plus a claim that runs from vanilla's seeded outsiders in 1836 to t(p) × W in 1900,
   so 1836 matches the base game and a profession with no workers yet still has a claim.
4. **Qualified outsiders.** Under the weighted average (designer's call, below), O(p) = Σ_a s(p, a) × F(a) / L(p). A
   profession short in one area still recruits, at a lower rate. Today's floors stay: at least 5% of E(p), and the early
   floor at vanilla's seed fading from 1836 to 1900.
5. **The hand-out** gives O(p) to the state's other free pops every quarter, weighted and re-summed each time exactly as
   now. The per-pop weight uses the profession's potential, as now.

Combining rule (designer's call): a weighted average rather than "needs every area" (a minimum over areas). With the
minimum, one weak area blocks a whole profession and the levels stop meaning much. The owner can reverse this.

### 4.5 Technologies and laws

A technology or law changes a profession's weights (its shape) or raises its level (requirements rise outright). Both
are one check per country in the script values. Either change raises used(a) for the workers already in the job, so
F(a) shrinks and new hires get less. That is the obsolescence rule, with no separate decay. Workers already employed keep
their jobs, since the engine never takes qualifications back. Examples to settle in the build: later engineering
technologies move engineers from Mechanics toward Science; a professional army law raises officers' level and Science
weight; computing technologies shift clerks and engineers toward Science.

### 4.6 Production methods

- **Requirement.** One modifier type per area, `state_te_sk_<area>_req_add`, in a method's `state_modifiers` under
  `workforce_scaled`, adds R(a) units of use per staffed worker. Advanced methods use the stock, so a state that switches
  to them has less free for new hires. Read with `modifier:state_te_sk_<area>_req_add`, one read per area per state each
  quarter, no loop over buildings.
- **Demand.** D(p) splits free units (§4.4). Designer's call: D(p) = E(p) + the profession's open jobs. Whether open jobs
  can be read per profession in a state is the first probe of build step 1. If they can't, a `level_scaled` modifier per
  area on the methods gives capacity, staffed or not, and D(p) falls back to E(p) with a floor.
- Only methods where the skill mix differs from the profession's base mix carry these modifiers. Which ones is a build
  call, listed in the PR.

### 4.7 Country pool

For each area, a share of each state's free units (first guess a tenth) goes into a country pool each quarter. The pool
is split back out to the states by their demand for the area, Σ_p L(p) × w(p, a) × D(p). The country's total doesn't
change, so a boom state can staff a new university or ministry from the rest of the country without the country gaining
skills from nowhere.

### 4.8 Global migrant pool

Each area has a global stock G(a) and a global size M, kept as global variables.

- **Leaving.** A state with net emigration n adds its own stock: G(a) becomes (G(a) × M + h(a) × n) / (M + n), and M
  grows by n.
- **Arriving.** A state with net immigration n draws s(a) = min(G(a) × the state's law factor, its cap). Its stock mixes
  toward s(a), weighted by n against its workforce (at most 0.2, as now). Then the pool gives up what was taken: G(a)
  becomes (G(a) × M − s(a) × n) / (M − n), and M shrinks by n. Drawing above the average lowers it, and drawing below
  raises it.
- **Freshness.** M loses about a tenth a year, so the pool reflects recent migrants. A floor on M keeps a small pool from
  swinging.
- **Net flows only.** The census sees each state's net migration, not who went where. Migration inside a country keeps
  today's rule, mixing toward the owner's mean.
- **Law factors.** Selective migration laws draw above the global average, and open borders draw at it. Which laws and
  policies count, and by how much, is an open question (§7).

### 4.9 Skills read by other systems (later)

Candidates, each a design of its own:

- **Medicine**, a possible seventh area: lowers the census's death rates beside the Public Health institution and counts
  toward the pharmaceutical methods' requirement. The game has no doctor jobs, so it only earns a place with a use like
  this.
- **Letters** speeds up how fast the other areas train (teachers).
- **Command** feeds army quality, so a strong officer corps or a long war pays off.

Digital and computing skills need no area of their own. They come in as later-era shifts in Science and Mechanics weights
(§4.5).

### 4.10 What the player sees

The Skills section shows a row per area (stock per worker, free units per worker) and, under it, a row per profession
(qualified outsiders per job, as now). The hover on a profession names its level and mix in that country. The Help topic
and `08-states.md` are rewritten with the build.

## 5. Build order

1. Replace the profession stocks with area stocks and derive the hand-out, with fixed mixes and levels and no method
   requirement. Probe whether open jobs per profession can be read. Calibrate against today's 1836 Belgium figures and
   check the hand-out in game as step 2 was checked.
2. Technology and law shifts to the mixes and levels.
3. The country pool.
4. The global migrant pool, with the law factors.
5. Production-method requirement and demand modifiers on the chosen methods, then an AI run to check job churn and
   unemployment.
6. Reads by other systems (§4.9), each with its own design.

Each step is its own PR. Save compatibility: 1.8.0 predates the skills stock, so no released save holds it. A save from a
build between steps 1 and 3 seeds the area stocks at their targets, as a save from before the stock does today.

## 6. The designer's calls

- An area's target as the sum of its professions' own training shares, in place of a per-area potential (§4.3).
- Stock in units per worker, able to pass 1 (§4.3).
- The weighted average rather than a minimum over areas (§4.4).
- Methods add a requirement that uses the stock rather than tilting each profession's mix per state (§4.6). It is
  simpler, needs one modifier type per area, and still makes advanced methods scarce on skills.
- The country pool's share of a tenth and the migrant pool's yearly loss of a tenth.
- The levels and weights in §4.2.

## 7. Open questions

- The levels and weights in §4.2.
- Which laws and policies set the migrant law factor, and by how much.
- Which production methods carry requirement modifiers, and their sizes.
- Whether open jobs per profession can be read (build step 1's probe).
- Acceptance-status and caste growth factors, which vanilla's growth applies and the census ignores (left from step 4 of
  the stock's plan).
