# What draws people to extreme movements: radicalism, immigration's friction and hard times

The design for F7.1, F7.3 and F7.4 of the owner's Byzantium play-test feedback
(`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md` § F7). It is wave 1's PR 5
(`docs/superpowers/plans/2026-12-07-byzantium-wave-1.md`). F7.2, the loyal following's term on militancy, was built in wave
1's PR 4 (#2446).

- **Status:** built, all four packages of § 9 in one PR (the owner, 2026-12-07, in review of #2447: every call of
  § 10 but decisions 4 and 6, whose answers are in the table). The map and panel line of decision 13 wait for the
  play-test. The system as built: `docs/systems/mod_systems/cultural_friction.md`.
- **Written against:** `main` at `e3159a7`.
- **Builds on:**
  - the Private Actors organizations (`docs/systems/mod_systems/private_actors.md` § Organizations;
    `docs/superpowers/specs/2026-12-01-pa-organizations-design.md`);
  - the Demographics census's yearly pop walk (`docs/systems/mod_systems/demographics.md`);
  - SoL Expectations (`docs/systems/mod_systems/sol_expectations.md`).
- **Marks:** "(owner, date)" is the owner's decision; "(call N)" is mine, listed in § 10 for the owner to check.

## Contents

| § | Section |
|---|---|
| 1 | Why |
| 2 | Engine facts |
| 3 | What exists, and what not to double |
| 4 | The measure: cultural friction |
| 5 | What it moves: support and the organizations |
| 6 | What the government can do |
| 7 | Beside vanilla and the mod's own content |
| 8 | The identity bar, the rule, display, cost |
| 9 | Build packages |
| 10 | Decisions for the owner |
| 11 | Left to the builders |

## 1. Why

The owner's note (feedback doc § F7): extreme movements, and the organizations built on them, should draw on three things.

- **Radicalism**, both among the movement's own supporters and in the country at large (F7.1).
- **Immigration**, by these measures (F7.3):
  - the arrival rate, against what the country is used to and per capita;
  - the newcomers not yet accepted;
  - how distinct the newcomers are from the primary cultures, which weighs more in the 19th century than in the 21st.
- **The primary cultures' standard of living** against a generation ago (F7.4). Good times forgive much friction but never
  all of it; hard times sharpen it.

Today immigration's only real cost is unemployment, which limits itself. A country can double its population with very
distinct newcomers and feel almost nothing. The owner wants a systemic model carried by the private actor system, not
more events.

Each draw acts on **two measures** (owner, 2026-12-07):

- **the movement's support:** how many sympathize, which is vanilla's attraction;
- **the organization:** its militancy, stage and holdings, made of those motivated enough to act.

The draws weigh differently on each. "Nationalist" in the note means the cultural-majority movement (owner, 2026-12-07).
So the movements named are two types, `movement_cultural_majority` and `movement_fascist`.

**F7.1's organization half is already built.** An organization's militancy reads radicalism twice.

- **Activism** reads its own supporters' radicalism, vanilla's `political_movement_radicalism`
  (`te_pa_ml_activism_value`).
- **The loyalty term** reads the country's mood: −35 × (loyalist share − radical share) (`te_pa_ml_loyalty_value`, PR 4).
  It adds points where radicals outnumber loyalists and takes points away where the reverse holds.

A third term would count the same radicals again. So this design adds radicalism only to support (§ 5.1).

**In brief.**

- A yearly national figure, **cultural friction**, is built from three parts:
  - the arrivals, weighted by distance;
  - the surprise they make against the country's usual level;
  - the newcomers who have not settled in yet.

  The primary cultures' standard of living against a generation ago scales it.
- Friction raises support for the cultural-majority and fascist movements through vanilla's own lever.
- It also adds a term to those two organizations' militancy.
- The country's radical or loyal mood moves the same two movements' support.

## 2. Engine facts

The design rests on these. Each is marked with where it was read. An unverified one ships behind a `TE_SELF_CHECK`
line, per `CLAUDE.md` § In-game checks, with its fallback named.

### 2.1 Read in the files or in a game

| # | Fact | Where read |
|---|---|---|
| E1 | A pop has one culture and one religion. In pop scope, `culture = { is_primary_culture_of = <country> }` tests it | vanilla, the cultural-majority movement's `pop_support_trigger` (`vanilla_parsed/common/political_movements.json`) |
| E2 | A culture scope tests five things against a country's primary cultures: a shared heritage trait, a heritage group, a language trait, a language group, or a tradition trait (`shares_heritage_trait_with_any_primary_culture` and its four siblings). There is no tradition-group trigger | `docs/engine/triggers_summary.txt`; vanilla uses (`journal_entries.json`, `interest_groups.json`, `script_values.json`) |
| E3 | A religion scope tests whether it shares a heritage trait with a country's state religion (`shares_heritage_trait_with_state_religion`). A pop tests its own with `has_state_religion`. The Christian denominations share `heritage_christian` | vanilla `script_values.json`; `religions.json` |
| E4 | The engine keeps no distance number between cultures. Vanilla's own ladder is the cultural-minority movement's four ideologies, `ideology_pluralist_movement_1` to `_4`, chosen from heritage, language and tradition | vanilla `political_movements.json`, the minority movement's `on_created` |
| E5 | No trigger, value or on_action counts arrivals or departures, by culture or in total. A pop carries no "migrated" mark. Flows can be read only as year-on-year differences | engine docs and the vanilla snapshot, searched |
| E6 | Each state's yearly pop walk (`te_demog_walks`) runs under every Demographics rule. It stores the engine's expected births and deaths over the step (`te_dg_eb`, `te_dg_ed`) and the people it counted (`te_dg_walk_pop`). The Map Room already hooks a per-pop sum into it (`te_jmap_walk_pop`) | `te_demog_effects.txt`; `te_journal_map_effects.txt` |
| E7 | `pop_acceptance` runs from 0 to 100 and includes the citizenship laws. The status lines are 20, 40, 60 and 80. The mod's citizenship laws give their own figures, and the era 7 and era 9 techs add to them | vanilla defines; `scripting_best_practices.md` § "Citizenship Acceptance: Read the Mod's Laws, Not Vanilla's" |
| E8 | `average_sol_for_primary_cultures` reads as a value in a country | vanilla, the cultural-majority movement's `additional_radicalism_factors` |
| E9 | `radical_fraction` and `loyalist_fraction` read as values in a country, 0 to 1 | vanilla `ideologies.json`, `script_values.json`; the loyalty term (PR 4) |
| E10 | Vanilla registers `state_pop_support_movement_cultural_majority_add` and `_mult`, `_fascist_add` and `_mult`, and `_reactionary_add` and `_mult`. No `country_pop_support_movement_*` exists anywhere (the lesson that said so is corrected in this PR). A static modifier can carry them: vanilla's Nativist Fervor (`modifier_nativist_agitation`, from `red_scare.6`) carries `state_pop_support_movement_cultural_majority_mult = 0.3` | `vanilla_parsed/common/modifier_types.json`; `docs/engine/modifiers_summary.txt`; `modifiers.json` |
| E11 | A state modifier carrying a `state_pop_support_movement_<type>_mult` reads on the state. The census's Inequality effect applies one from the state pulse with a multiplier, for the socialist and labor movements | read in game, the chassis's R12 (`2026-12-01-pa-actor-chassis-design.md` § engine facts); `te_demog_inequality_refresh` |
| E12 | The engine has no era trigger. The cheap reads are `has_technology_researched` and `year` as a value | `scripting_best_practices.md` § "There Is No 'Current Era' Trigger" |
| E13 | A new cultural community starts with an acceptance delta, `cultural_acceptance_delta(<culture>)`, of −40 in the mod (vanilla −30). The delta decays by about one point a year in the mod (vanilla 0.25 a month). A state can walk its cultures (`every_scope_culture`) and read each one's delta | `common/defines/extra_defines.txt`; `extra_on_actions.txt` (the mod reads it) |

### 2.2 Not yet read, each behind a self-check

| # | Assumption | Self-check | If it fails |
|---|---|---|---|
| U1 | The distance-weighted residual (§ 4.3) tracks real arrivals: in a state the census books as gaining migrants, the weighted flow is positive and no larger than the census's net migration | `TE_SELF_CHECK OK\|BROKEN friction_flow_bounded`. It runs once a game, in the first incorporated state whose census books net immigration over 1% of its people. It logs the flow, the census's figure and the state's weighted share. It is excluded where the census reseeded or the state changed hands | Read the flow from the census's own net migration, times the state's weighted share of non-primary people. That is cruder but bounded |
| U2 | The friction modifier's `state_pop_support_movement_*_mult` reaches the state's sum at the refreshed size | `TE_SELF_CHECK … friction_support_read`, a week after the first refresh with a multiplier of at least 0.2. It reads `modifier:state_pop_support_movement_cultural_majority_mult` on the state against its own value before the refresh | A ladder of static modifiers at tenths, the census's fallback pattern |
| U3 | A change of a country's primary cultures (a formation, a law, an event) shows only as a jump in every state's weighted count, with no on_action to catch it | Not a self-check: a `debug_log` line each time the guard in § 4.3 trips | Widen or narrow the guard |
| U4 | `add_modifier` accepts a negative multiplier | Not relied on: the mood is split into two modifiers, each with a positive multiplier (§ 5.1) | n/a |

## 3. What exists, and what not to double

### 3.1 To reuse

- **The census's yearly pop walk** (E6). It visits every pop of every state once a year whatever the rule, so friction
  adds a few tests to an existing loop. It does not add a walk of its own.
- **The Map Room's stock of people below Full Acceptance** (`te_dg_unacc`, `te_jmap_walk_pop`). It is a snapshot of
  discrimination, not of newcomers, so friction doesn't use it. It is the nearest existing figure, and the play-test can
  compare the two.
- **SoL Expectations' half-life arithmetic.** It converts with rate = ln 2 ÷ half-life
  (`sol_expectations_adaptation_rate_value`), since script has no exponent; friction's three baselines use the same.
- **The dynamic-modifier pattern from the state pulse,** as the census's Inequality effect uses it
  (`te_demog_inequality_refresh`).
- **The militancy term's full set:**
  - `ORG_MIL_TERMS`;
  - the term's value;
  - the write, the row copy and the top-terms walk;
  - the generated name;
  - the hover line;
  - `test_pa_org.py`'s model.

  PR 4 (e3159a7) added the loyalty term the same way and is the worked example.

### 3.2 Not to double

- **Radicalism in militancy** is in activism and the loyalty term (§ 1).
- **Vanilla's cultural-majority support** already rises with `nationalism` and `pan-nationalism` (×1.25 and ×1.5), with
  a national awakening, and with the culture's fervor.
- **Vanilla's fascist support** already reads each pop's own standard of living against its expectations, its own
  radicalism (× (1 + 2 × `pop_radical_fraction`)), literacy and acceptance.
- **Vanilla's cultural-majority radicalism** already rises when the primary cultures live below the national average
  (E8).

  Friction reads none of these. Its SoL term reads the primary cultures' **change over a generation**, not their level
  against expectations or against the country.

## 4. The measure: cultural friction

A national figure, computed once a year for every country (AI countries included) in incorporated states only. The
backlash is the home public's; arrivals in a far colony don't move it (call 1).

### 4.1 Distance

Each pop not of a primary culture gets a distance d from 0 to 1. A primary-culture pop gets 0 whatever its religion.

| Part | Weight | 0 | half | full |
|---|---|---|---|---|
| Heritage | 0.4 × the era factor (§ 4.2) | shares a heritage trait with a primary culture | shares a heritage group | neither |
| Language | 0.3 | shares a language trait | shares a language group | neither |
| Religion | 0.3 | the state religion | shares a heritage trait with the state religion | neither |
| Traditions | −0.1 | | | a shared tradition takes 0.1 off, never below 0 |

**Traditions count only as a step closer.** Many vanilla cultures carry no tradition at all in 1.15's files: English,
Irish, Germans, Italians, Yankees. So "no shared tradition" can't count as a step apart (call 2).

**Religion counts** (call 3). The owner's Irish case needs it: the Irish share the American heritage group, and their
religion is a step from the state religion.

**Worked examples:** the United States in 1836, whose primary cultures are Yankee and Dixie (North American settler
heritage, European group; Anglophone, Germanic group; Protestant). Era factor 1.

| Newcomers | Heritage | Language | Religion | d |
|---|---|---|---|---|
| British, Scottish | group 0.2 | trait 0 | 0 | **0.20** |
| North German | group 0.2 | group 0.15 | 0 | **0.35** |
| South German | group 0.2 | group 0.15 | Catholic 0.15 | **0.50** |
| Irish (Gaelic) | group 0.2 | none 0.3 | Catholic 0.15 | **0.65** |
| Italian, Polish, French, Mexican | group 0.2 | none 0.3 | Catholic 0.15 | **0.65** |
| Han, Japanese, Yoruba | none 0.4 | none 0.3 | none 0.3 | **1.00** |

This follows the owner's order: the English cause little friction, other Europeans more, and East Asians and Africans
most. The build's test prints this table from the vanilla snapshot, so a patch that moves a trait shows up.

### 4.2 The era factor

The heritage part fades with the country's own social technology, so that race weighs more in the 19th century than in
the 21st (owner, 2026-12-07). Language and religion don't fade.

| Technology | Heritage factor |
|---|---|
| before Civil Rights Movement (era 7) | 1.0 |
| Civil Rights Movement | 0.75 |
| Social Justice Movements (era 9) | 0.5 |

**Why these technologies** (call 4). They are the two the mod's citizenship laws already read to raise acceptance across
heritage lines (E7). So friction and acceptance move together, and a backward country in 2000 keeps a 19th-century
reading.

**The alternative is the date:** 1.0 to 1900, falling to 0.5 by 2000. That reads the world's era rather than the
country's.

At 0.5 the Han read 0.8 and the British 0.1.

### 4.3 The flow: arrivals, weighted by distance

**In each state's yearly walk:**

- the weighted count **W** = Σ size × d over its non-primary pops;
- the weighted acceptance **A** = Σ size × d × `pop_acceptance`.

**The state's weighted net arrivals over the year:**

> F_s = W − W_prev × (1 + (births − deaths) ÷ people_prev)

The census's expected births and deaths are `te_dg_eb` and `te_dg_ed`, and the people are `te_dg_walk_pop`'s previous
reading. This is the census's own residual (people less natural change), restricted to the weighted people.

**What the formula does and doesn't count:**

- **Assumed:** the newcomers grow by the state's natural rate.
- **Netted out:** a native emigrating doesn't read as an arrival.
- **Netted as departures:** assimilation and conversion move people from W to the primary cultures, so they count as
  departures. That is integration, which § 4.4 wants to lower the stock.

**Guards:**

- **A state with no reading a year old has no flow that year.** This covers a new, split or merged state and a state
  just conquered, so annexation isn't immigration. `on_state_owner_change` clears the reading. Demographics already
  hooks that on_action.
- **A state whose F_s exceeds a quarter of its people has no flow that year** (U3). That is a change of primary
  cultures, not migration. The census reseeded a state on a move over 25% for the same reason until it learned to book
  them.

**The country's flow** is the sum over its states, signed, so moves between its own states cancel:

> F = Σ F_s
>
> f = 1,000 × max(0, F) ÷ the incorporated people (weighted arrivals per 1,000 a year)

### 4.4 The stock: newcomers not yet settled

> S = S_prev × (1 − ln 2 ÷ h) + F, at least 0 and at most Σ W
>
> s = 1,000 × S ÷ the incorporated people

**h is the stock's half-life, set by the newcomers' acceptance:**

> h = 25 − 0.1 × Ā years, where Ā = Σ A ÷ Σ W (0 to 100)

So it is 25 years at no acceptance and 15 at full.

**The stock is signed.** Departures, assimilation and conversion shrink it at once. Time and acceptance shrink it
slowly.

**The laws are secondary, as the owner asked.** They work only through acceptance, and acceptance moves the stock's
steady size by at most about 1.7× (a half-life of 25 years against 15).

**The stock counts newcomers, not minorities** (call 5). A people long settled, or a people conquered, adds nothing to
it. Two other readings were weighed:

- **a snapshot of every non-primary person below Full Acceptance:** it counts a minority settled for centuries as
  newcomers, and doubles the Map Room's discrimination figure;
- **the engine's new-community delta (E13):** it marks only a community's first arrival and doesn't renew when more
  come.

### 4.5 Against the country's usual level

> B = B_prev + (f − B_prev) × ln 2 ÷ 10

This is a ten-year adaptive baseline, the same half-life SoL Expectations keeps.

**The friction before standard of living:**

> X = 0.4 × f ÷ 5 + 0.3 × max(0, f − B) ÷ 5 + 0.3 × s ÷ 100, at most 3

The three parts:

- **the arrival rate** per capita (the owner's "absolute rate");
- **the surprise** against the usual level (the owner's "relative to expectations/history");
- **the newcomers not yet settled** (the stock).

**What X reads in three cases** (starting values; package 1 measures before anything moves, § 9):

| Case | f | B | s | X |
|---|---|---|---|---|
| Little: British settlers into the United States at 10 per 1,000 a year (d 0.2) | 2 | 2 | 50 | 0.31 |
| The 1850s United States: Irish and Germans at about 10 per 1,000 a year (d ≈ 0.4) | 4 | 2.5 | 100 | 0.71 |
| The owner's game: the population doubled in twenty years by newcomers of d ≈ 0.8 | 28 | 8 to 21 | 130 to 450 | 3 (cap) |

### 4.6 The primary cultures' standard of living (F7.4)

The primary cultures' standard of living is P = `average_sol_for_primary_cultures` (E8). A generation baseline follows
it:

> G = G_prev + (P − G_prev) × 0.04

That is an average whose mean age is 25 years: the owner's "a generation ago". It is separate from SoL Expectations'
ten-year half-life (call 6).

**The SoL factor on friction:**

> gap = P − G
>
> m = 1 − 0.1 × gap, held between 0.5 and 1.5
>
> X_eff = X × m, at most 3

Five points of standard of living above the generation baseline halve friction; five below raise it by half. The 0.5
floor keeps friction from vanishing in good times (owner, 2026-12-07: "even in good times the cultural friction aspect
should still be relevant").

**Hard times on their own.** While the gap is negative, the two movements' support also gains a little (§ 5.1). People
who are worse off than their parents look for someone to blame, whether newcomers have arrived or not.

### 4.7 The first reading

- The flow needs a reading a year old, so a game's first year, and the first year after the build reaches a save, have
  none.
- The usual level B starts at the first flow, so 1836's arrivals don't read as a surprise.
- The stock starts at 0.
- The generation baseline G starts at the first P.

Nothing jumps when the build loads into a save.

## 5. What it moves: support and the organizations

### 5.1 Support

Four state modifiers, applied from each incorporated state's yearly pulse after its walk. Each is removed and added again
with its multiplier, the dynamic-modifier pattern, from one refresh site. They read the country's figures
(`owner.var:`).

| Modifier | Shows when | Per unit | Multiplier | At most |
|---|---|---|---|---|
| **Cultural Friction** | X_eff > 0.05 | cultural majority `_mult` 0.30, fascist `_mult` 0.15 | X_eff | +0.90, +0.45 |
| **Radical Mood** | radicals outnumber loyalists | both `_mult` 0.5 | radical share − loyalist share, at most 0.5 | +0.25 each |
| **Loyal Mood** | loyalists outnumber radicals | both `_mult` −0.5 | loyalist share − radical share, at most 0.5 | −0.25 each |
| **Hard Times** | the gap < 0 | both `_mult` 0.03 | −gap, at most 5 | +0.15 each |

**For scale:**

- **Vanilla's Nativist Fervor** gives +0.30 cultural-majority support from one event. Heavy friction (X_eff 1) matches
  it, and the owner's case triples it.
- **The country's mood is F7.1's "country generally"** (call 7). Vanilla's fascist support already reads each
  supporter's own radicalism.
- **The mood is split into two modifiers,** each with a positive multiplier, so no negative multiplier is needed (U4).
  It also reads better: a player sees "Loyal Mood" where the country is content.

### 5.2 The organizations

A new militancy term, **Cultural friction**, on the cultural-majority and fascist organizations only:

> te_pa_ml_friction = 7 × X_eff, at most 21

It reads `owner.var:te_fr_xe`, a stored number (§ 8.1). The SoL factor reaches the organization only through X_eff.
The organizations already have a hardship term of their own for bad times (`te_pa_ml_hardship_value`).

**The Byzantine organization** of the feedback doc read 70 before PR 4 and about 37 after it. Moderate friction (X_eff
0.5) would add 3.5. The owner's doubling would add up to 21, about 58: Underground again, below Armed.

### 5.3 The weights between the two measures

| Draw | Support (sympathizers) | Organization (militancy) |
|---|---|---|
| Radicalism (F7.1) | mild: ±0.25 from the country's mood | strong: ±35 from the loyalty term (built), plus activism |
| Friction (F7.3) | strong: up to +0.90 cultural majority, +0.45 fascist | moderate: up to +21 points |
| Standard of living (F7.4) | scales friction ×0.5 to ×1.5; Hard Times up to +0.15 | scales friction only |

**The principle** (call 8):

- **Support reacts to the broad, slow conditions.** Many people sympathize when newcomers keep arriving and times are
  hard.
- **The organization reacts to the mood of the committed.** Radicalism is the organization's draw; friction feeds it
  at a lower weight than support.

**The cultural-majority movement gets twice the fascists' friction.** It is the movement of the primary cultures as such
(vanilla draws its support only from them). The fascists draw on every accepted pop and on much else.

## 6. What the government can do

Friction comes with no new buttons in the first build. Every lever is one the game already has:

- **Fewer arrivals:**
  - the migration laws;
  - the Immigration Wave event's Restrict answer (`immigration_restrict_modifier`, −25% migration pull);
  - Migration Crowding.
- **Faster acceptance,** a secondary effect:
  - the citizenship laws;
  - the acceptance technologies;
  - the Assimilation Cultures' hybrids.
- **Faster integration:** assimilation shrinks the stock at once. Its sources include:
  - the Immigration Wave event's Integrate answer (+15% assimilation);
  - the nativist event's Counter and Dialogue answers (+10% and +5%);
  - public schooling;
  - Assimilation Cultures.
- **Better times for the primary cultures** lower the SoL factor.
- **Against the movements themselves:**
  - vanilla's Suppress against support;
  - against militancy, the organizations' usual answers (repression, recognition, a deal) and F2's privileges once
    they exist.

**An integration policy of its own** (a decree, a law or an institution) is left as a question (§ 10, decision 9). The
levers above may be enough, and F2 may supply the rest.

## 7. Beside vanilla and the mod's own content

| Content | What it does | With friction |
|---|---|---|
| Vanilla's cultural-majority support | primary-culture pops, by stratum; ×1.25 with `nationalism`, ×1.5 with `pan-nationalism`; fervor; a national awakening | Friction's `_mult` adds on top. Nothing in vanilla reads arrivals |
| Vanilla's fascist support | the pop's own SoL against its expectations, its radicalism, literacy, acceptance | Friction adds half the cultural majority's weight |
| Vanilla's Nativist Fervor (`red_scare.6`) | +0.30 cultural-majority support from an event | Kept; it is the size reference |
| `social_tensions_events.11`, Immigration Wave | answers that welcome, restrict or integrate arrivals | Kept; its answers become levers on friction (§ 6) |
| `social_tensions_events.12`, nativist movement grows | needs a pop below half acceptance in an incorporated state and an exclusionary law, or Rural Folk at 10% clout; reads no arrivals | Its trigger gains a second path: friction at 1 or more. Package 4, decision 10 |
| `te_demog_wave_open_borders` (the census wave's open-borders answer) | +0.10 cultural-majority support for ten years, decaying | Kept: it stands for the choice's political signal, and its arrivals count through friction too. The small double count is call 11 |
| Amendment petitions' `te_ap_nativist_pressure` | reads cultural-majority support of 5% or more | Unchanged; friction makes it pass more often, as it should |
| Power blocs' Cultural Plurality principle | −0.25 to −0.75 cultural-majority support | Unchanged; it stacks against friction |
| Cultural Hegemony's model pressure | movement attraction toward the hegemon's model | Unrelated |

## 8. The identity bar, the rule, display, cost

### 8.1 The identity bar

Organizations' script may not select by a named culture or religion (`private_actors.md` § Organizations;
`pa_identity_audit.py`). Friction stays within the bar three ways.

- **It is its own system,** prefixed `te_fr_` (variables) and `te_fric_` (effects and values). Neither prefix is one
  the audit scans, and nothing under them is called from an organization's root.
- **The organizations read a stored number.** The militancy term reads `owner.var:te_fr_xe`. The audit follows calls,
  not data (`pa_identity_audit.py`, its docstring), so the read passes. A script value the term called that walked
  cultures would be followed and fail, so the build adds a test that the friction term reads only the variable.
- **The support modifiers are added by friction's own refresh,** never by an organization's verb or state action. Those
  are where the audit's kind check would flag the token `cultural` in `state_pop_support_movement_cultural_majority_*`.

**The bar's purpose holds** (call 17). Friction models a backlash among the primary cultures against arrivals, and
measures it in aggregate. No people is chosen for anything: not for an organization's action, a firm's money, or a
law. The organizations' kits are unchanged.

### 8.2 The rule

**A game rule of its own, Cultural Friction, On by default** (call 12). It gates the four support modifiers and the
militancy term; the measure itself runs only while the rule is on.

- **Off mid-game:** each state's next yearly pulse takes the modifiers off, the country's figures are removed, and the
  militancy term reads 0.
- **On again:** the measure starts afresh (§ 4.7).

**The alternative is the existing Social Movements rule.** It gates the mod's own movements and their journal entries,
so friction would sit there awkwardly.

### 8.3 A revolution

- **Friction's country figures are variables** (B, S, G and the last X_eff), so a revolution's winner continues them.
- **The states' readings stay on the states.** A revolution changes their owner, so the owner-change hook clears them,
  and that year has no flow. That is acceptable for one year.
- **The modifiers are state modifiers,** applied again at each state's next pulse.

### 8.4 Display

- **The four modifiers** show in each state's modifier rows and the Modifiers tab, with loc that says what drives them
  and links the concept. They are not hidden as bookkeeping: the player should see why the movements grow.
- **A concept, Cultural Friction.** It explains the parts, and its hover shows the player's own figures: the arrivals
  per 1,000, the usual level, the newcomers, the SoL factor, X and X_eff.
- **The militancy term's hover line** names the figure.
- **Whether friction needs a panel line or a map** is a question (decision 13). A state map of weighted newcomers would
  sit in the Map Room beside Discrimination, and F5's brainstorm may want it.

### 8.5 Cost

- **Per state per year:**
  - the walk adds one primary-culture test per pop;
  - for a non-primary pop, about seven trait tests and two sums;
  - the state then stores four variables and refreshes four modifiers.
- **Per country per year:** about a dozen values.

The census's world-wide walk is about 0.2 s a game year (`demographics.md`). The build measures the addition with the
census's benchmark (console option d). It should be a fraction of the walk, since most pops in most states are of a
primary culture and stop at the first test.

## 9. Build packages

Four packages, in this order. Each is a PR against `main`.

| # | Package | Needs | What it holds |
|---|---|---|---|
| 1 | **The measure** | The owner's review of this spec (decisions 1–8, 12) | The rule. The walk hook (init, per pop, store) in `te_demog_walks` beside the Map Room's. The country's yearly step (flow, stock, baseline, generation baseline, X, m, X_eff). The owner-change clear. The concept and its hover. A yearly `debug_log` line, `TE_FRICTION <tag> f B s X m X_eff`, for the player and the major powers, to calibrate from observer runs. Self-checks U1 and U3's log line. A Python twin of § 4's arithmetic, and the distance table of § 4.1 printed from the vanilla snapshot. The system doc (`docs/systems/mod_systems/cultural_friction.md`, with its index row). Play-test items. **It moves nothing yet:** the owner reads the figures in a game before they push on any movement |
| 2 | **Support** | Package 1, and its figures read in one observer run | The four state modifiers (§ 5.1) and their refresh. Their loc and icons. Self-check U2. The rule's off path. The player guide (`07-social-movements.md`, a short section; the concept in `17-reference.md`). Play-test items |
| 3 | **The organizations' term** | Package 1; the owner's answers to play-test items 791 and 793 (PR 4's sentence and weight) | `friction` in `ORG_MIL_TERMS` after `loyalty`. `te_pa_ml_friction_value`, for the two kinds. The write, row copy and top-terms walk. The generated name and hover line. `test_pa_org.py`'s model. A test that the term reads only `te_fr_xe`. The guide's list of terms |
| 4 | **The nativist event and display** | Package 2; decisions 10 and 13 | `social_tensions_events.12`'s second path. A panel line or map, if wanted |

Estimates: package 1 adds about ten scripted effects, package 2 two and package 3 one. The mod is far below the line
(`scripted_effect_budget.py`).

## 10. Decisions for the owner

My calls, each with what I'd do. The owner's answers (2026-12-07, in review of #2447: "Couple comments below, otherwise
agree with suggestions") are in the last column.

| # | Question | My call | The owner's answer |
|---|---|---|---|
| 1 | Count arrivals in incorporated states only? | Yes: the backlash is the home public's | Agreed |
| 2 | Traditions only as a step closer, since most vanilla cultures carry none? | Yes, −0.1 for a shared one | Agreed |
| 3 | Distance's weights: heritage 0.4, language 0.3, religion 0.3, half for a shared group? | Yes; package 1's table shows them on real cultures | Agreed |
| 4 | The era factor: the country's Civil Rights Movement and Social Justice Movements (1.0, 0.75, 0.5), on heritage only? Or by date? Should religion fade too? | Technology, heritage only | Technology, heritage only; and Cultural Plurality lowers the heritage factor further, by 0.25 at every tier ("Might want cultural plurality to reduce further"), through a new script-only modifier type, `country_friction_heritage_weight_add`, so it can be reused |
| 5 | The stock: newcomers by recency (a decaying sum of arrivals, its half-life 15 to 25 years by acceptance), not every unaccepted minority? | Yes | Agreed |
| 6 | "A generation ago": a separate 25-year baseline of the primary cultures' standard of living, not SoL Expectations' ten-year one? | Yes | No: SoL Expectations' ten-year half-life ("I think just the 10 year one is okay") |
| 7 | F7.1: radicalism at large moves support (±0.25), with no new militancy term, since activism and PR 4's term already count it? | Yes | Agreed |
| 8 | The weights between support and the organization (§ 5.3), and twice the fascists' friction for the cultural majority? | Yes, as starting values; package 1's log calibrates them | Agreed |
| 9 | Add an integration policy of its own (a decree, a law, an institution), or rely on the levers of § 6 and F2? | Rely on § 6 and F2 for now | Agreed |
| 10 | The nativist event (`social_tensions_events.12`): a second path at friction 1, its answers unchanged? | Yes | Agreed |
| 11 | Keep the census wave's open-borders +0.10 beside friction? | Keep: it is the choice's signal | Agreed |
| 12 | A rule of its own, On by default, or under Social Movements? | Its own | Agreed |
| 13 | A map or a panel line, beyond the modifiers, the concept and the militancy hover? | Wait for package 2's play-test | Agreed |
| 14 | Other movements: reactionary (vanilla registers its support keys) at half the fascists' weight? The religious nationalists have no registered keys | Not in the first build | Agreed |
| 15 | National only, or a state's own newcomers weighting its share (for example national × (0.75 + 0.25 × the state's share against the country's))? | National first; local later if the play-test wants it | Agreed |
| 16 | Should friction also radicalize the newcomers themselves, a backlash both ways? | Not here: a later design on the minority movements | Agreed |
| 17 | The identity bar (§ 8.1): friction as a national measure of backlash in a system of its own, which the organizations read only as a number. Within the bar? | Yes: no people is chosen for any action | Agreed |

## 11. Left to the builders

- **The walk runs more than once a year** from fast mode (`te_demog_fast_effects.txt`) and two debug console options
  (`te_debug_demog_effects.txt`). The hook stores the month of its reading, and computes a flow only from a reading 11
  months old or more, scaled to a year. A debug walk must not double a year's flow.
- **The per-pop test's order:** the primary-culture test first; then heritage trait, heritage group, language trait and
  language group, stopping at the first that answers; then religion. A primary-culture pop costs one test.
- **The ln 2 ÷ h rates** follow `sol_expectations_adaptation_rate_value`: a yearly rate here, not a monthly one.
- **The variable names** suggested here are short because a state carries them in the save: `te_fr_w`, `te_fr_a`,
  `te_fr_m` (the reading's month) and `te_fr_fl` on states; `te_fr_f`, `te_fr_b`, `te_fr_s`, `te_fr_g`, `te_fr_x` and
  `te_fr_xe` on countries.
- **The four modifiers' loc** follows `tooltip_style_guide.md`, and the concept's text the `event-text` skill.
- **A country modifier carrying the state keys** would need one refresh a year in place of one a state
  (`scripting_best_practices.md` § "A `state_`-Masked Key Works Inside a Modifier a COUNTRY Holds"). Whether a
  multiplier scales a `state_*` key on a country modifier is the census's unread self-check `family_limitation_scaled`.
  The state pulse is the shipped pattern, so it is the first build; switch once that check reads OK.
