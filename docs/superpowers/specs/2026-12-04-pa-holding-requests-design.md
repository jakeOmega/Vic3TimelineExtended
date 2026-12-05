# Private Actors: holdings on request, and several holdings an actor

Packages P3 and P4's third step of `docs/superpowers/plans/2026-12-03-playtest-notes.md` (the owner's play-test notes of 2026-12-03 and 2026-12-04). A design for the owner to approve; nothing is built. Written against `main` at `a18414154`. Section numbers in the form "§ Favor" are `docs/systems/mod_systems/private_actors.md`'s.

## 1. Why

The owner, on spending Favor:

> "Favors from firms still feel kinda useless. Idea: use favors to have them establish holdings where you want (e.g. a company town here, concession there, etc.), with favor cost based on how far it deviates from the company's own criteria for establishing the holding there. Could also apply to other actors (e.g. ask unions to establish local union branch in New York, etc.)"

On giant firms:

> "I feel like giant companies, like mine, should have more holdings. My largest company is SAP, with a yearly profit of ~4.3 billion (world GDP is ~73.1 billion, so that is nearly 6% of world GDP in *profit*, and if the Wages section of the company details is to be believed, 90% of its revenue goes to wages, so its earnings before wages is roughly half world GDP). They hold two concessions abroad and a press, and that's it. It spent 67k on Points Bought and 128k on Upkeep, vs earnings of 114M. I have investment rights and subjects in huge swathes of the world (all of south america, essentially all of Europe except the UK, India, China, etc.) so it is not for lack of a place to hold them. This probably also applies to movements."

The owner also wrote "Favor feels hard to get from firms ...": earning Favor is P2's, another track's. This design is about spending it, and about how many holdings an actor may hold.

Two linked designs: **(1) requests**, Favor spent to have a firm found a holding in a state the government names, priced by how far the state is from the firm's own choice (§ 3); and **(2) several holdings an actor**, home holdings kept as records on states so a large firm holds several of each, and an organization holds local branches in states (§ 4). § 5 answers whether (1) waits for (2): it should not.

## 2. What is true on `main` (checked against the files)

- **Favor's requests** (§ Favor) are seven, each price = base × (1 + against), never below half the base, times the laws' factor (Neocameralism −50%, Contracted Administration −25%), rounded and held to 1–100 (`te_pa_fv_price_<req>_full`, `te_pa_fv_price_<req>`, `te_pa_favor_values.txt`). Against always includes a tenth a point of Grievance (`te_pa_fv_griev_against`). A firm with the Favor does what is asked; nothing is rolled.
- **Invest Here** (pa4) is the one request tied to a place: from the state card's foot (`te_state_pa_inv`, `gui/te_state_panel_widgets.gui:1248`), a list of firms built at a click (`te_pa_fv_inv_list_open`: script containers tagged `te_pa_fv_inv` on the state's `te_pa_st_ih_rows`), each line the firm, its Favor and the button. For ten years the state pulse adds the concession family's pull for the firm's type there. An AI government asks it at its capital from the firm with the most Favor at 45 or more, a year after its last request (`te_pa_fv_ai_inv_favor`, `te_pa_ai_fv_last`).
- **Each home holding and the firm's own rule for where it stands:**

| Holding | On the firm | On the state | The firm's own rule (where it founds one) | Founding |
|---|---|---|---|---|
| Company town | `te_pa_town`, `te_pa_town_harsh`, `te_pa_town_state` | `te_pa_st_town_str`, `_type`, `_harsh`, `_q`; index `te_pa_wf_states`; one town a state | its seat only (`te_pa_can_found_town`: the seat kept, no town there), by welfare (mild) or strikebreaking (harsh), so only while its goal's list pays welfare or breaks strikes (Labor Peace), or Keep the Peace's welfare is paid | strength 10; the welfare or strikebreaking spend is its cost |
| Foundation | `te_pa_found`, `te_pa_found_state` | `te_pa_st_found_str`, `_type`, `_q`; index `te_pa_found_states`; one a state | Standing under its line (`te_pa_found_stand_line`, 60 ± 20 × Paternalism); a Favored firm's lowest-literacy free incorporated state (`te_pa_found_low_literacy_order`), another's seat, else the incorporated state with most levels of its types (`te_pa_gen_found_pick`) | strength 5; a year's accrual, at least £1,000 |
| Laboratory | `te_pa_lab`, `te_pa_lab_state` | a 100-day map mark only (`te_pa_st_lab`) | goal A Technical Lead, at its seat (`te_pa_can_found_lab_but_money`), five years after one ended (`te_pa_lab_again`) | strength 5; a year's accrual, at least £1,000 |
| Concession | a count and tallies (`te_pa_cn_n`, `_based_n`) | two slots a state (`te_pa_c1_*`, `te_pa_c2_*`) | goal Cheaper Inputs or Dominance; a search every 24 months of the states in regions where its home holds an interest and the states bordering it, each with a free slot, a legal basis and a building its goal wants (`te_pa_cn_site_has`); the best by `te_pa_cn_site_order` = tier × 1000 + 100 ÷ the soft caps' factor | strength 10; a year's accrual × the soft caps (`te_pa_cn_open_cost_value`) |

- **Where the yields land.** A foundation's and a town's yields are state modifiers from the state pulse (education access and mortality; a mild town's radicals from changes in standard of living −25% and migration pull +10%, a harsh one's throughput). A laboratory's yield is a country modifier, one a firm type (`te_pa_lab_<type>`, +5% throughput on its building types at strength 100, times the Intellectual Property factor), so its state decides only when it ends (the state leaving the country) and which state card lists it. A concession draws investment to its building groups in its host's state and is paid privilege by the host (§ Legal Bases and Privilege).
- **The count.** One of each home holding a firm, by storage. At most two concessions on a basis (`te_pa_cn_max_firm = 2`, `te_pa_abroad_values.txt:60`). (Note of 2026-12-04, after decision 8: the cap is now by size, ceil(500 × a year's profit ÷ the world's GDP), at least 1; § 9.) The cartel, the captured regulator and the press are national and stay one a firm in this design.
- **What holdings cost in the owner's world.** Every price is in 1836 pounds times the world factor, world GDP over 404.1 million (`gm_world_gdp_1836`). At the owner's world GDP of 73.1 billion the factor is about 181, so a point costs £14,500 at strength 0, £72,000 at 50 and £246,000 at 100, and a holding's upkeep is £14,500 a year at 0, £43,000 at 50 and £72,000 at 100 (§ Strength: base £80 and £20 a quarter, the curves ×17 and ×5 at 100). SAP's £128,000 of upkeep is about three holdings near 50. If its "earnings" of £114 million a year are its Funds income, that is about 630,000 1836 pounds, fifteen times the top twentieth of the 1882 calibration (42,056; `te_pa_strength_values.txt`'s header). The strength sums were set for the median firm; for a giant the ceilings bind long before money does, and its Funds sit at their cap (five years' income), where it keeps back nothing more and the investment pool keeps the rest.
- **Organizations' holdings** (§ Organizations) are national: `org` (the open body, "the Union's locals, a league's branches, a national council's committees" in the organizations design § 6.3), `cell` and `arm`. That design left "the Union's locals as a holding on each state" for later (its § 19: "a map of locals would double the works' bookkeeping and cost tick"). Their requests are priced base × (1 + militancy ÷ 50 + Grievance ÷ 10).
- **Scripted effects** are not scarce: 6,095 in the mod (`scripts/analysis/scripted_effect_budget.py`, 2026-12-04) of a budget of 68,117 on 1.15.3. With vanilla's 1,383 that is 7,478, about 700 below the line at which the mod stops loading on 1.15.2 (the metadata names 1.15.3).
- **Pending in this wave, not on `main`:** P4's first two steps (the concession cap by the firm's size, and rich firms taking opportunistic holdings outside their goal: track `pa-giants`), P1's fix of Hold (`pa-hold`), U3's ceiling terms kept per holding (`pa-ceiling`) and P2's "What Our Firms Want" block and new Favor routes (`pa-favor`). This design reads the concession cap as whatever `te_pa_cn_max_firm` becomes, and § 4.2's size band is offered to `pa-giants` so one firm has one size.

**Where the plan's hypotheses differ from the files.** The foundation and the company town already keep their record on the state; only the laboratory does not, so (2)'s storage work is smaller than the plan implies. The press is national and takes no request. A foundation's own rule depends on the posture (lowest literacy only for a Favored firm), so its deviation is not a literacy distance alone (§ 3.3). A company town's own rule is the seat by the count of the firm's levels, not by its share of the state's levels; the share stays in the town's ceiling. The concession's ranking is the value `te_pa_cn_site_order` (the effect `te_pa_cn_site_weigh` calls it).

**What moved since this section was written** (the builder, 2026-12-04, checked against the tree at #2373's head). #2352 fixed Hold. #2347 gave each holding's ceiling a hover listing its terms. #2369 made the concession cap a firm's size, `te_pa_cn_max_firm` = ceil(500 × its profit's share of world GDP), at least 1, and lets a large firm whose holdings at home are full diversify (`te_pa_dv_ready`), which the will term reads as wanting any holding. #2370 added per-firm Follow and Exempt and Political Ties. #2372 gave an organization's Demand within its cause. #2373 added Favor's three routes (ledger 460–462) and What Our Firms Want, whose `fw_actions` slot now holds the Ask button. The ledger codes of § 3.7 (258–262) became 463–469 (the free part of P2's block): 463–466 a new holding, 467–469 a move. Invest Here's section is at `gui/te_state_panel_widgets.gui` `te_state_pa_inv`, line numbers moved. The scripted-effect count is in the PR body.

## 3. Design (1): holdings on request

### 3.1 The requests

| Request | Asked from | What the firm does | Hard gates (physical or legal) |
|---|---|---|---|
| Found a Company Town Here | our own state's card | pays welfare in this state now (the welfare verb's cost and yield, with the state in place of the seat), founding a **mild** town there at 10 | the state holds at least one level of the firm's building types (the town houses its workers); no other firm's town there (one town a state) |
| Endow a Foundation Here | our own state's card | founds a foundation there at 5, paying the founding cost | no foundation there (one a state) |
| Found a Laboratory Here | our own state's card | founds a laboratory there at 5, paying the founding cost | none beyond the state being ours |
| Open a Concession Here | a foreign state's card, shown where our home holds a legal basis there for some firm | opens a concession there at 10 in the first free slot, paying its own opening cost with the site's soft caps; on a decentralized nation's state with the frontier basis it is a trading post | a legal basis its home holds there for this firm (`te_pa_cn_basis_any`, Corporate Concessions read per firm); the host not closed to it nor at war with the home; a free slot; not its own concession there already; one of its building types or their resources there, or one it could build there now (Invest Here's two tests, `te_pa_gen_fv_inv_holds` and `te_pa_gen_fv_inv_could`, read in the host's state) |

Every request needs the firm to hold the founding cost in Funds (not the extra year a firm's own founding keeps in reserve: the government asked), private ownership standing (F9), and the firm not retrenching (a retrenching firm founds nothing it would stop paying for, § Relief). Each is grayed with its reason otherwise. The legal basis is a hard gate on the owner's rule for presence abroad (2026-11-28: "Investment rights are a treaty article and are not by default in existence - the company cannot invest just anywhere"); the player can go and obtain one. Everything else that the firm's own rule weighs is a price, not a ban (§ 3.5).

**A firm that already holds that holding** (one of each, on `main`'s storage) moves it: § 3.4.

### 3.2 The price

Each request is priced as every request is, with its own against:

> price = round(base × max(½, 1 + will + site + extra + Grievance ÷ 10) × the laws' factor), held to 1–100

- **Base** (first guesses, named `te_pa_hr_<kind>_base`): company town 15, foundation 15, laboratory 20, concession 25. The concession is the dearest: the firm puts a year's income into another country.
- **Will** (`te_pa_hr_will`, 0.5): 0 when the firm would found this holding now by its own rule (§ 3.3 gives each test), else 0.5. It answers "establishing the holding" in the owner's words: a firm that would not found one at all deviates as much as one asked to found it in the wrong place.
- **Site**: 0 to 1, how far this state is from the firm's own choice (§ 3.3).
- **Extra**: the terms that are soft caps (§ 3.5).
- **Grievance** and **the laws' factor** as every request has them.

The hover lists the price term by term (a line a term that is not 0), the founding cost from the firm's Funds, and what the holding does, in the tooltip style of 2026-12-04 (one idea a sentence, the firm named, plain figures). For example:

> **Found a Company Town Here**
> Krupp founds a mild company town in Westphalia. Krupp pays £1.2M in welfare from its own Funds.
> The price is 37 Favor:
> Base: 15
> Krupp does not seek Labor Peace: +50%
> Krupp has 10 levels of its buildings here and 40 at its works: +75%
> Grievance 2.0: +20%
> A mild company town lowers the radicals from changes in standard of living in its state. It also draws migrants to its state.

### 3.3 Deviation, holding by holding

Write L(s) for the firm's levels of its own building types in state s: the per-type state sums the seat already uses (`te_pa_gen_seat_levels_<type>`, state scope), read through a new generated dispatcher beside `te_pa_gen_seat_own_levels` that reads the asked state in place of the seat. The seat is the incorporated home state with the most of them, so L(seat) is the firm's own best.

**Company town.** Its own rule: welfare at its seat while it seeks Labor Peace.
- Will: 0 while its goal is Labor Peace, else 0.5.
- Site = 1 − min(1, L(here) ÷ L(seat)); 0 at the seat. (L(seat) of 0, a seat that fell back to the capital, reads site 1.)
- Extra: +0.5 in a state not incorporated (`te_pa_hr_unincorporated`).
- *Example 1.* Krupp seeks Dominance and is seated in the Rhineland with 40 levels of its types. The player asks for a town in Westphalia, where Krupp has 10. Grievance 2. Price = 15 × (1 + 0.5 + 0.75 + 0.2) = 36.75, so **37**.
- *Example 2.* Krupp seeks Labor Peace and is asked at its seat, with no Grievance, under Contracted Administration. Price = 15 × 1 × 0.75 = 11.25, so **11**.

**Foundation.** Its own rule depends on the posture: a Favored firm endows the lowest-literacy free state, another its seat or else the state with most of its levels. The posture buttons are free and instant, so a price that read the posture would reward Favoring a firm for one click and Restraining it after (the owner's default against rewarding a setting switched on and off, `CLAUDE.md`). The site is therefore the smaller of the two measures, whatever the posture:
- Will: 0 while its Standing is under its foundation line (`te_pa_found_stand_line`), else 0.5.
- Literacy measure = min(1, (literacy here − the lowest literacy of the country's incorporated states with no foundation) ÷ 0.5) (`te_pa_hr_lit_span`, 0.5).
- Works measure = 1 − min(1, L(here) ÷ L(seat)).
- Site = the smaller of the two. Extra: +0.5 in a state not incorporated.
- *Example 1.* Krupp, Tolerated, Standing 70 against its line of 60: will 0.5. Hanover's literacy is 62% and the lowest free state's 30%: the literacy measure is 0.32 ÷ 0.5 = 0.64. Krupp has 5 levels in Hanover and 50 at its seat: the works measure is 0.9. Site 0.64. Price = 15 × 2.14 = 32.1, so **32**.
- *Example 2.* Krupp, Standing 45 against its line of 60: will 0. Asked for the lowest-literacy free state: site 0. Grievance 2. Price = 15 × 1.2 = **18**.

**Laboratory.** Its own rule: goal A Technical Lead, at its seat. Its yield is the country's, so the place matters little to the firm: the site term is half the works measure.
- Will: 0 while its goal is A Technical Lead, else 0.5.
- Site = 0.5 × (1 − min(1, L(here) ÷ L(seat))).
- Extra: +0.5 while its own five years' wait after a laboratory ended runs (`te_pa_lab_again`): a soft cost in place of the wait.
- *Example 1.* BASF seeks Dominance and has none of its buildings in Mecklenburg. Price = 20 × (1 + 0.5 + 0.5) = **40**.
- *Example 2.* BASF seeks A Technical Lead and is asked at its seat. Grievance 1. Price = 20 × 1.1 = **22**.

**Concession.** Its own rule: the search's best site by `te_pa_cn_site_order` (O): tier × 1000 + 100 ÷ the soft caps' factor, where the tier is 3 for a state with its own regional headquarters, 2 where its home's investors own levels of its types, 1 otherwise, and the factor doubles for no interest tier in the region, a host of equal or higher rank and a host on poor terms, and halves for an unrecognized host and a subject or bloc partner.
- The search keeps its best order on the firm (new: `te_pa_cn_best_ord`, written at each search; one `set_variable` where the running best is already known). R is that order, or 2,100 (a tier-2 site with no soft cap, `te_pa_hr_cn_ref`) for a firm that has never searched.
- Will: 0 while its goal is Cheaper Inputs or Dominance, else 0.5.
- Site = max(0, (R − O(here)) ÷ R), at most 1.
- Extra: +0.5 where the state holds no building its search would look for (for Cheaper Inputs its first input's maker, otherwise its own main building type: `te_pa_gen_cn_site_has`); +0.5 for each concession on a basis it holds at or above its cap (§ 3.5).
- *Example 1.* SAP seeks Dominance. Its last search's best site was a bloc partner's state where its home's investors own its levels (tier 2, factor 0.5): R = 2,000 + 200 = 2,200. The player asks for a state of a host of equal rank, with investment rights and no owned levels: tier 1, factor 2, O = 1,000 + 50 = 1,050. Site = 1,150 ÷ 2,200 = 0.52. The state holds its main building type, and SAP holds one concession of two. Price = 25 × 1.52 = 38.1, so **38**.
- *Example 2.* SAP seeks A Friendly Law (will 0.5) and has never searched (R 2,100). The asked state is a subject's (basis 1), tier 2, factor 0.5: O = 2,200, so site 0. It holds none of SAP's main building type (+0.5), and SAP already holds two concessions of two (+0.5). Grievance 1. Price = 25 × (1 + 0.5 + 0 + 0.5 + 0.5 + 0.1) = **65**.

### 3.4 A move, on `main`'s storage

While a firm holds one of each kind (until § 4), a request for a kind it holds moves it:

- The old one ends at once: its record and its state's record go (a foundation's and a town's modifiers leave at the next state pulse), with no ledger line of an ending and no five years' wait for a laboratory. It is not left to decay as an orphan, so moves cannot seed decaying holdings across a country.
- The new one starts at **half the old strength** (`te_pa_hr_move_keep`, 0.5), and never below the kind's starting strength. The firm pays half the founding cost (the town: half a welfare spend). A move resets the trend; its Standing floor reads the new foundation.
- The price gains +0.25 (`te_pa_hr_move`): it gives up what it built. A harsh town moved becomes mild (requests found mild towns only) and adds +0.5 more (it gives up the grip a harsh town gives it, which Break the Town would have cost a Grievance to take).

§ 4 retires the move: a firm then founds another record instead.

### 3.5 Soft costs, and what stays a gate

The owner's default (`CLAUDE.md`, "Soft caps, not eligibility gates"): where the firm's own rule says no, the request prices it rather than bans it.

| The firm's own rule | On request |
|---|---|
| Only while its goal wants it (Labor Peace, A Technical Lead, Cheaper Inputs or Dominance; Standing under the line) | will +0.5 |
| Only at its seat, or in the state with most of its levels | site, 0 to 1 |
| A foundation and a town only in incorporated states | +0.5 elsewhere |
| A laboratory not within five years of one ending | +0.5 while the wait runs |
| At most two concessions (or `pa-giants`' cap by size) | +0.5 for each held at or over the cap; the request walks no states, so the cap's other job, bounding the search, does not arise |
| A concession only where its goal's building stands | +0.5 elsewhere |
| A concession only in states its search walks (interest regions, neighbors) | already priced: a region where its home has no interest tier doubles the soft caps' factor and so lowers O |

Gates that stay: the founding cost in Funds, a legal basis abroad (the owner's rule above), the firm's levels in the state for a company town (the building that does the work), one town and one foundation a state (one record a state, and the guard against stacking, § 3.8), a free concession slot, and the firm not retrenching. Each grays the button with its reason.

### 3.6 The AI government

An AI government asks rarely, under the year's wait Invest Here already keeps (`te_pa_ai_fv_last`, `te_pa_fv_ai_calm_months`), in a quarter where Invest Here did not fire, from a firm whose Favor covers the price:

1. **Endow a Foundation Here** in its incorporated state with the lowest literacy and no foundation, while that literacy is under 40% (`te_pa_hr_ai_lit_line`), from the firm with the most Favor at `te_pa_fv_ai_inv_favor` (45) or more. Why code 259, as its ledger line.
2. **Found a Company Town Here** in its incorporated state with the most turmoil, where turmoil and radicals average 0.3 or more (the labor action's line) and no town stands, from the firm with the most levels there, the largest employer. Why code 258, as its ledger line. Not in a quarter in which it asked Keep the Peace, and not of a firm whose harsh town a Trade Unions government means to break.

It asks only a firm that holds none of the kind (§ 9, decision 7). It asks no laboratory and no concession: neither answers a need an AI government reads today. Nothing in the rules reads `is_ai`; the AI's choice is who decides.

### 3.7 Where it shows

**The state card's foot.** Invest Here's section becomes **Ask a Firm…**: a row of kind buttons, one line saying what the chosen kind does, and the list. A kind button rebuilds the list for that kind at the click (Invest Here's click-only list, `te_pa_fv_inv_list_open`, given a KIND and stored with the list as `te_pa_st_ih_kind`), so the list holds only firms past that kind's gates and stays short; its lines and widths are Invest Here's (28 + 6 + 236 + 4 + 236 = 510).

```
Our own state (Westphalia)                                         510 wide
+----------------------------------------------------------------------------+
| Ask a Firm...                                           [ List the Firms ] |
| [ Invest ] [ Company Town ] [ Foundation ] [ Laboratory ] [ Organization ] |
| A mild company town lowers radicals from changes in standard of living     |
| here. It also draws migrants here.                                         |
|----------------------------------------------------------------------------|
| [ico] Krupp                        | [ Found a Company Town: 37 Favor   ]  |
|       Favor 42. Levels here: 10. At its works: 40.                         |
| [ico] Thyssen                      | [ Move Its Company Town: 28 Favor  ]  |
|       Favor 12. Levels here: 22. At its works: 25.       (grayed: Favor)   |
|----------------------------------------------------------------------------|
|                                                         [ Close the List ] |
+----------------------------------------------------------------------------+

A foreign state where our home holds a legal basis (Minas Gerais)
+----------------------------------------------------------------------------+
| Ask a Firm...                                           [ List the Firms ] |
| [ Concession ]                                                             |
| Basis here: Investment Rights. A concession draws investment to the        |
| firm's building types here. Brazil pays the firm privilege.                |
|----------------------------------------------------------------------------|
| [ico] SAP                          | [ Open a Concession: 38 Favor      ]  |
|       Favor 55. Concessions: 1 of 2. Its best site 2,200; this one 1,050.  |
+----------------------------------------------------------------------------+
```

The Organization button is § 4.6's and comes with it. The second line of each firm states the figure its site term reads (levels here and at its works; literacy here and the lowest; the basis and its concessions against its cap). A foreign state shows the section only where our home holds a basis for some firm; a state with none shows nothing (the Abroad section and the petition for rights cover it).

**Elsewhere.** The new holding appears as any holding does (the firm's card, the state card's line, the Map Room). Ledger lines 258 (founds a company town in <state> at the government's request), 259 (a foundation), 260 (a laboratory), 261 (a concession, in both ledgers as 120 is) and 262 (moves its <holding> to <state>), each sized by the Favor paid, each in `gen_ai_probe.py`'s `PA_LEDGER`. The Favors card's spent tally counts them (`te_pa_favor_set`, WHY `spent`).

### 3.8 Exploit check: where is this benefit strongest?

- **Towns stacked in one state.** One town a state stays, whoever's. A firm cannot hold two in one state, and two firms cannot both hold one there. A mild town's yield is strongest in a state whose standard of living swings, or where the government wants migrants; the request is a fair tool there. A town away from the firm's works sits lower: its ceiling's employment term reads the firm's share of that state's levels, so a town where it employs little stands near the base of 40.
- **Moves as a churn.** A move ends the old holding at once and keeps half its strength, and costs Favor and half the founding cost. Moving a holding back and forth only loses strength. As built after the review of 2026-12-04, a moved town also brings no welfare yield, and a firm is asked for one kind at most once a year, so no yield can be taken again by moving.
- **Concessions placed to grab a rival's resource.** A concession takes nothing from its host. Its draw speeds every builder of its groups in the state, the host's own included; the host pays it privilege through its budget and can Expel it. Where another home's concession holds the state's other slot, the existing rivalry applies: the stronger takes 5 a quarter, and the requested one opens at 10, usually the weaker. The benefit is strongest in a host where our home has investment rights and resources, since the draw's `ai_value` term leads our investors there; vanilla lets a player with investment rights build there directly anyway. The legal basis gates it.
- **Concessions as a drain on a subject.** Subjects are basis 1 and halve the soft caps, so they are the cheapest sites, and a subject pays privilege. Privilege is sized against upkeep (§ Legal Bases and Privilege) and an AI host's lean to expel counts its cost (`te_pa_ex_cost_part`). The +0.5 a concession over the cap limits how many a request places.
- **Posture toggling.** No term reads the posture: the foundation's site is the smaller of its two measures for every firm.
- **Laws.** Neocameralism with Contracted Administration quarter every price. The owner accepted the pair's strength (2026-12-01).
- **Favor back.** No request earns Favor back, and no earn route pays for a holding founded on request.

## 4. Design (2): several holdings an actor

### 4.1 Records on states

A firm's company towns, foundations and laboratories become **records**, each a script container (tag `te_pa_rec`, parent its state, so it goes with the state) holding the kind, the company, the strength and the strength module's figures for it (`_ceil`, `_price`, `_upk`, `_st`, `_q0`, `_dy`), a town's `_harsh` and harsh quarters, and the month it was written. The firm keeps a list of its records (`te_pa_rec_list`) and, after each quarter, its tallies by kind: the count (`te_pa_<h>_n`), and in `te_pa_<h>` the **strongest** record's strength, so every reader that today reads "its town", "its foundation" or "its laboratory" reads the strongest without change unless the table in § 4.4 says otherwise. The state keeps what its pulse already reads (`te_pa_st_found_*`, `te_pa_st_town_*`), written by the record's quarter, so the state pulse and its modifiers do not change. One town and one foundation a state stay. Laboratories may share a state (one a firm there), since their yield is the country's.

**The quarter.** The firm walks its records in founding order. Each is loaded into the firm's `te_pa_<h>` work variables, takes the strength step unchanged (`te_pa_strength_step = { H }`), and is saved back: the concessions' pattern (a slot loaded into `te_pa_cn_w_*` and saved, "so one set of values serves both slots, as a script value takes no argument"). The buying pass does the same in the goal's order, each kind's weakest record first. A record whose state left the country ends.

### 4.2 How many: the firm's size

**Size** is a year of the firm's Funds income in 1836 pounds: `te_pa_size_value` = `te_pa_funds_year` ÷ the world factor. It is money, as the owner's note measures the firm, and it is the measure the strength calibration uses (1882: median 707, upper quartile 7,767, top twentieth 42,056). It includes a cartel's rents, which raise the income.

**The count of each home kind** a firm founds by its own rule (`te_pa_rec_max_value`): 1 below 8,000; 2 from 8,000; 3 from 40,000; 4 from 200,000 (`te_pa_size_band` 0 to 3; first guesses). SAP, at about 630,000, holds up to four towns, four foundations and four laboratories. Its own verbs found the next one in the next state by its own rule (§ 3.3's rules applied to the states it has none in), one founding a kind a turn. A request may pass the count at +0.5 for each record over it (the § 3.5 rule), so the move of § 3.4 retires.

`pa-giants` scales the concession cap by a size of its own choosing; the recommendation (§ 9) is that both read this one band, so one firm has one size: concessions 2 + the band, up to 5.

**Superseded by the owner's rulings of 2026-12-04 (§ 9, decisions 8 and 9).** The size is the firm's profit as a share of the world's GDP, not its Funds income: `te_pa_size` (`te_pa_core_values.txt` § Size, built by `pa-giants`) holds the engine's company profit in 1836 pounds, and the concession cap is 500 times its share, rounded up, at least 1. Step 3's count of home holdings should read the same `te_pa_v_size` over `gm_world_gdp_1836`, with its own multiplier, so one firm has one size.

**The bands above are superseded (the owner's rulings of 2026-12-04, built in step 3).** The count of each home kind is ceil(factor × the firm's share of the world's GDP), at least 1, on the size `te_pa_cn_max_firm` reads: laboratories 100 (`te_pa_rec_max_lab_factor`), towns and foundations 300 (`te_pa_rec_max_<h>`, `te_pa_rec_values.txt`). SAP in the owner's 2020 save holds up to 7 laboratories, 19 towns and 19 foundations. The concession cap keeps its own factor, 500 (1000, at least 2, since the owner's answers of 2026-12-05: `private_actors.md` § Abroad, "Size and the cap").

### 4.3 What money buys

Count alone leaves a giant's money idle: four of each kind at 50 cost SAP about £0.5M of upkeep a year against £114M of income. So each record of a kind costs more the more the firm holds of that kind, a **span** factor on its point price and upkeep: × (1 + 0.5 × (n − 1)) for a firm holding n of that kind (`te_pa_rec_span`, 0.5), so the fourth makes every one of the four cost 2.5 times as much.

SAP, worked at the owner's world factor of 181, with four towns, four foundations and four laboratories, its cartel, its press and five concessions, all bought to 50:

| | Without span | With span |
|---|---|---|
| Points, 5 to 50, each home record | £1.6M | £4.0M |
| All points, once (12 home records, 7 others) | £30M | £59M |
| Upkeep a year at 50 | £0.8M | £1.6M |
| Years to buy them all, at 3 points a quarter a record | about 4 | about 4 |

So the build-up takes about £15M a year for four years, an eighth of its income, and the steady state about 1.5%. The money now does something while the portfolio grows; once it stands, a giant's ceilings bind again and its Funds return to their cap. What it does not keep back stays in the investment pool, which the owner values (2026-12-02: "The investment pool is a critical aspect of economic growth"), so a full purse at the cap costs the country nothing.

**Not recommended: prices scaled to the firm's income.** A floor on the point price of a share of the firm's own income (say 0.1% of a year's) would make SAP's cheapest points about eight times dearer and its build-up cost close to a year's income, for holdings that yield what anyone else's yield. That is a sink, not presence, and it takes the money out of the pool. If the owner wants a giant's holdings to do more as well as cost more, that is a yield scaled by the band, a larger change to every holding's balance; it is § 9's decision 11.

### 4.4 What changes, part by part

| Part | Change |
|---|---|
| Row sync (`te_pa_row_sync`) | The row copies each kind's tallies (count, strongest, its state), and the country keeps a list of record rows (`te_pa_rec_rows`, a container a record with its state, strength, ceiling, price, upkeep, status and trend), rebuilt beside `te_pa_ab_refresh` each quarter and after a request. Every page field is still written by the sync or by that refresh (`RowsTest`) |
| The firm's cards | A town's, foundation's and laboratory's card takes the concessions' shape: the head gives the strongest, the count and the worst status; a row a record (its state with the go-to arrow, strength bar with its ceiling, upkeep, price, trend; Break the Town on a harsh town's row). The seven card slots and their order do not change: one card a kind |
| The state card | `te_pa_k_firm_lines` walks the firm's records instead of its three variables; kinds 2 to 5 are unchanged |
| Strength step and ceilings | Unchanged, run once a record (§ 4.1). Ceiling terms that read a place read the record's state: a town's employment term reads its own state's share (built in Stage A after its review of 2026-12-04: `te_pa_town_employ_value` reads the state the town stands in, for every town), a foundation's literacy term its own state. U3's per-holding terms (`pa-ceiling`, pending) are kept per record |
| Readers of the strongest | The cartel's patent pool reads the strongest laboratory (`te_pa_gen_patent_pool_lab`); Standing's foundation floor the strongest foundation; Standing's town term reads a harsh town if any, else a mild one (−10 or +5, not summed); a town's Connection is the strongest town's; Labor Peace's harsh-town years the longest-standing harsh town's |
| Readers of each | A foundation's exposure taint hits each foundation; retrenchment cuts each stage's weakest record first; the clear (`te_pa_clear_firm`) ends every record |
| Laboratories | One country modifier a firm type stays. Its multiplier is the strongest record plus half of each other, over 100 (`te_pa_rec_lab_more`), times the Intellectual Property factor. Step 3 first held it to 1.5; the owner took that off (§ 9, decision 12). The research lift reads the strongest |
| Rivals | Pressure stays one number a kind on the firm (`te_pa_rv_town`, `te_pa_rv_lab`) and lowers every record of that kind. Hire Away Its Researchers needs any laboratory on each side; Stir Up Its Town any harsh town. A Union's Drive presses the town key as today |
| Secrecy | No home record is secret; requested holdings are open by nature. The secret strikebreaking's owed town stays owed at the seat |
| Rule off and resume | Records stay. The teardown's indexes (`te_pa_found_states`, `te_pa_wf_states`) and the laboratories' `te_pa_gen_lab_remove_all` are unchanged; the record rows go with the rows |
| Revolution | Company variables and lists go with the companies, containers with their states; a winner's firm whose list is gone rebuilds it from its states' records at its first quarter (`te_pa_rec` names the company) |
| Version check | A record's type number is rewritten from its firm as a foundation's is today (§ The Turn, "Numbers after a mod update") |

A save from before keeps one holding of each kind on the firm. At the firm's first quarter on the new build each is made a record and the firm's variables become tallies, so nothing is lost (1.15 loads no older saves, but saves from this mod version's earlier builds must load).

### 4.5 Tick cost

A record costs a strength step a quarter, as a holding does today. A town's employment term reads its own state's building levels once a quarter (a walk of that state's buildings, as the seat's term does). Records are few: most firms sit in band 0 and hold one of a kind; a band-3 firm with four of three kinds runs twelve steps a quarter where it ran three. The record rows are rebuilt once a quarter a country. No GUI path walks the records; the cards read the rows.

### 4.6 Organizations' local branches

**What a local is.** An organization's open body in one state: "a local union branch in New York". It is a record on the state, keyed as the organization's mirror is (its type's key, or the identity slot `i1` to `i4`): `te_pa_st_lc_<key>_str` and the module's figures, generated a key. Keyed this way it outlasts its movement as the record does, waits while the movement is gone and comes back with it, and passes to a revolution's winner with the state. One local an organization a state; several organizations may each hold one in a state. The local is open: it stands while the open body does (Moderate and Militant, not banned) and is closed, worn down by a ceiling of 0, at Underground and Armed, as `org` is (as built after the review: it ends at once at the fall, as `org` is zeroed; § 8, step 4). Secret locals (a network in a state) are later work.

**How many.** 1 + its support ÷ 5%, up to 6 (`te_pa_lc_max`): a Union at 20% support holds up to five. Paid from its dues at half the open body's price and upkeep (`te_pa_lc_price_share`, 0.5), with the span factor of § 4.3.

**What it does.**
- *For the organization:* a verb that lands in a state (the Union's Drive, Strike and Boycott; the National organization's Disobedience) uses the larger of the local's reach and the open body's there, plus 0.25 (`te_pa_lc_reach_add`). Where there is no local, the verb is as today, so locals only add.
- *For the state:* while Moderate or Militant, at strength 100, its state's radicals from political movements −10% (`state_radicals_from_political_movements_mult`: grievances go to the local, not the street) and its movement's support there +20% (`state_pop_support_<type>_mult`: it organizes; +10% until the owner's answer to § 9 decision 14, "maybe double the movement strength bonus since it is local only"). One generated state modifier a key, applied from the state pulse, the dynamic-modifier pattern. The two pull against each other: a government that asks for a local trades calmer streets now for a larger movement.
- *Against firms:* a firm's strikebreaking presses the local in its seat's state if one stands, else the open body as today (the rivals' key `org`, the organizations design § 11).

**Its own verb.** At its turn, while open and with half a year's dues in Funds, a Union opens a local in the incorporated state that holds a harsh company town and has the most turmoil, else in the most populous incorporated state with none (`state_population`, read as a value elsewhere in the mod). Other archetypes: a Reform league by population; the Vanguard, Paramilitary and National organizations by their own verbs' target state (the most turmoil, or its people's homeland).

**On request: Open a Local Here** (the state card's Organization button). Paid in the organization's own Favor at its requests' price, with a site term: base 15 × (1 + militancy ÷ 50 + Grievance ÷ 10 + will + site), half the base to 1–100. Will 0 while it is Moderate and could pay for one, else 0.5. Site 0 where a harsh company town stands, else 0.5 × (1 − this state's population ÷ the most populous incorporated state's). *Example:* the Union of Trades, Moderate at militancy 20, Grievance 0, is asked for a local in New York, the most populous state: 15 × (1 + 0.4) = **21**. Asked in Vermont, at a twentieth of New York's people: 15 × (1 + 0.4 + 0.475) = 28.1, so **28**.

The first build offers the request for the Union and the Reform league. The Vanguard, Paramilitary and National organizations open locals only by their own verb (§ 9, decision 13). No request picks a culture or religion: the government names a state and the organization is the one it already is (the identity bar, the organizations design § 13).

**Surfaces.** The organization's page gains a Locals card (a row a local: its state, strength, ceiling, upkeep); the state card gains kind 9, "Local of <organization>", named by the organization's own name (§ Organizations, "Its name in a notice"); the Map Room's Private Actors map marks a state with a local. Ledger 470 (opens a local in <state>), 471 (closes one), 472 (opens one at the government's request); 460 to 462 were Favor's by the time step 4 was built.

**Costs.** Row sync: the organization's row copies its count and its strongest local, and the record rows (§ 4.4) carry locals too. Strength step: once a local a quarter on the movement actor's quarter (`te_pa_ma_quarter_one`), loaded and saved as § 4.1's. Teardown: every local's modifier off the states of a new index (`te_pa_lc_states`), records kept; resume re-applies them from the state pulse. The reach test (`test_pa_actor_reach.py`) roots the new definitions on the movement's side, and the text check holds their loc to "organization" wording.

### 4.7 The scripted-effect budget

Estimates, each parameterized by kind where the body is shared: (1) about 12 (the request's effect taking a KIND, the list's build by kind, the move, the AI's two asks, the search's best order); (2) about 15 (the record's make, load, save, end and tally taking H, the quarter's walk, the record rows, the size band's reader, the migration of old saves); the locals about 15. About 42 in all, against 62,022 to spare, and the total stays about 650 below the 1.15.2 line.

## 5. Does (1) wait for (2)?

No. Ship (1) first, on `main`'s storage. The owner's complaint that Favor is useless is answered at once; the request's surface, prices and AI do not change when (2) lands; the move of § 3.4 is a few lines and retires with § 4.2's count. (2) is large (it touches the row sync, the cards, the strength step, the rivals, the readers, the teardown and the save migration) and gains from being judged after `pa-giants` lands: the plan's own recommendation for P-d is the first two steps now and "the third as its own spec if the first two aren't enough". The locals ride on (2)'s record pattern and come last.

## 6. Tests

- **(1)** `test_private_actors_holding_requests.py`, new: each request's gates, each hard gate graying its button with its reason; the price formula worked from the parsed values for each kind, including both examples of § 3.3 and the laws' factor; the foundation's site the smaller of its two measures whatever the posture (`NoPostureTermTest`); the move's kept strength and half cost; the old holding ending at once; the AI's two asks and the year's wait shared with Invest Here; no `is_ai` in a rule; F9's ownership gate; every new ledger code in `PA_LEDGER` (`test_ai_probe.py`). `test_private_actors_state_card.py`: the section's kinds, its click-only list and its widths. `test_private_actors_favor_price.py`: the four prices take the laws' factor.
- **(2)** `test_private_actors_strength.py`: a record's step equals a holding's (one record behaves as today: an equivalence over the quarter's writes); the span factor; the laboratory's combined multiplier and its cap. `test_private_actors.py`'s `RowsTest` for the new row fields; the teardown tests (`TeardownTest` in `test_private_actors_trust.py`, `LedgerAndTeardownTest` in `test_private_actors_relief.py`) for records kept and modifiers cleared; a migration test from a firm with three holding variables to three records; the size band against the calibration table.
- **Locals** `test_pa_org.py` (the local's ceiling closed at Underground, the floor rule unaffected), `test_pa_orgv.py` (the reach in a state with a local), `test_pa_actor_reach.py` (the movement path), the identity-bar audit.
- **Self-checks.** (1) rests on no new engine fact (`can_construct_building` is `favor_invest_could`'s, read in another owner's state). (2) none. The locals: `local_support`, the state's support modifier reading back through `modifier:` a month after the first local reaches 50.

## 7. The player guide

At the depth already there (`docs/player_guide/STYLE.md`):
- (1): `03-economy.md` § Favor, four rows in the request table (or one row, "Ask a Firm…", naming the four), with the will and site terms in a sentence; § The Private Actors tab's state-card paragraph, if it names Invest Here.
- (2): `03-economy.md` § Holdings and their strength (several of a kind by the firm's size, the span), § Concessions abroad (the cap by size, if it reads this band).
- Locals: `07-social-movements.md` § What a Union does, a paragraph on locals and the request.

## 8. Build plan

Each step is one PR.

1. **Ask a Firm…** (1) on `main`'s storage: the four requests, the price terms, the move, the search's best order, the state card's section and kinds, the AI's two asks, ledger 258 to 262, the tests, § Favor and § The State Card in the system doc, the guide's Favor table, play-test items (the list, a request in each kind, a move, an AI government's ask).
2. **Records, one of a kind.** Built (branch `pn-pa-holdings`). The three home kinds as records with the count still 1: the storage, the quarter's walk, the row's tallies and record rows, the cards in the concessions' shape, the save migration. Nothing a player sees changes but the cards' layout; an equivalence test holds it.
   Where the build differs: the firm's own variables stay the loaded record and are written through to it at every sync, so no reader changed but the three callers, the row sync, the clear, the teardown and the sweeps; the record rows are the records themselves (`te_pa_rec_rows`, kept at each sync), not a list rebuilt beside `te_pa_ab_refresh`, and only the list goes at the teardown; the state card's lines, buying and the trend still read the loaded record (at count 1 the same; step 3 walks them); a record keeps no type number, since it names its company, so the version check has nothing to rewrite on it; a lost list is rebuilt from the firm's per-kind pointers, and a yearly sweep ends a record no firm points to; Break the Town stays on the town's row whether harsh or not, its hover giving the reason, since a call to action reads live (step 3 needs a record-taking break); the cards do walk the records, against § 4.5: each card's row list reads the country's whole `te_pa_rec_rows` every frame while the window is open, filtered by tag and firm (three cards × the country's records); every list is rebuilt from its tagged entries where a record the engine removed may leave a dead entry (the firm's and its country's at the sync that finds the loaded record gone, the country's at each quarter, the global index at the year's sweep). `private_actors.md` § Strength, "Holding records".
3. **Several of a kind.** Built (branch `pn-pa-holdings3`, stages 3a to 3d; `private_actors.md` § Strength, "Several of a kind"). The size band, the count, the span, the firms' own verbs founding the next record, the laboratories' combined multiplier, requests over the count (the move retired). Guide § Holdings. If `pa-giants` has landed, its concession cap reads the band here.
   Where the build differs: the count is the owner's cap by share (§ 4.2's note), not the bands, and the concession cap keeps its own factor; the span is in the point price and upkeep only, not the founding cost nor a request's Favor price; a strikebreaking town stays at the seat, a laboratory goes to the seat and then by levels to a state with none of the firm's own, a welfare town (diversifying's too) to the seat and then by levels to a state with no town, a foundation to the existing pick; after the review of step 3 (the coordinator's decisions on the owner's behalf, 2026-12-04), welfare's year goes to a town the firm holds first (its harsh town nearest mild, else its weakest with room) and founds a further town only once every town is mild and full, arbitration's year founds no further town, a firm's own verbs found the next laboratory or foundation only once every one it holds is full, an AI government asks only a firm that holds none of the kind, and the sync lets a loaded record whose state the firm left go rather than ending it; a request past the cap is priced +0.5 for each of the kind held at or above it (the owner's default of soft caps; decision 5's form); retrenchment cuts the weakest uncut record a quarter and reaches its stage only once every record of the kind is cut; the cards still walk the country's `te_pa_rec_rows` each frame (step 2's), and the head's cap and span are read live, its worst status from a tally (`te_pa_rec_<h>_worst`); decision 11 is not built. Each item below is addressed: the sweep reads the firm's list; founding goes through `te_pa_rec_detach` and `te_pa_rec_settle`; every outside writer walks the records (`te_pa_rec_walk`) or takes the one named (Break the Town); the firm-level lines run once after the walk (`te_pa_rec_walking`, `te_pa_rec_after_<h>`); buying and the trend run per record; a lost list is rebuilt from the global index (`te_pa_rec_relist`); the walk prunes the firm's list; a laboratory record's throughput edge stays the firm's combined figure, as the firm's hover means it. After the build, the owner asked for the fill in about half the time (§ 9 decision 16): the own verbs, welfare's further town and diversifying found the next of a kind while one is still building, the first still full before the second (`te_pa_rec_build_at_once` 2, `te_pa_rec_built_up`); a first of a kind and a concession by diversifying still wait for every holding full, a harsh town still takes welfare's year first, and one founding of a kind a turn stands (a record with no ceiling yet holds its kind for the turn).
   What step 2 leaves that holds only at a count of 1 (the review of PR #2378):
   - The yearly sweep `te_pa_rec_sweep` ends every record its firm doesn't name in `te_pa_<h>_rec`: at a count of 2 or more it would end every record but the loaded one. It must read the firm's list.
   - `te_pa_rec_sync` ends the loaded record when the firm's `te_pa_<h>_state` changes (Stage A's move): founding a second record through the firm's variables would end the strongest. Step 3 needs a founding path that makes the record directly.
   - Every outside writer acts only on the loaded (strongest) record: the taint, rivals, the Drive, retrenchment, relief scaling, Stage A, buying, the trend, Break the Town (whose trigger reads the firm's harshness). Each needs a path that takes a record.
   - Firm-level effects inside the kinds' quarters would repeat per record: `te_pa_lab_mult` and `te_pa_lab_tp`, `te_pa_gen_lab_apply`'s country modifier, the town's `te_pa_conn_set`, the ledger lines.
   - Trend and buying see only the loaded record: other records keep a saved `_q0` nothing reads, and their `_dy` is never updated.
   - A lost multi-record list must be rebuilt from the global list, not the per-kind pointers.
   - A record the engine removes is noticed only when it is the loaded one (the sync's pointer test, then `te_pa_rec_prune`); another record's dead entry stays on its firm's list until a rebuild, so the walk should prune the firm's list.
   - The quarter's first sync is needed only when the loaded record is not the first the walk visits; at a count of 1 the walk's load of it is skipped and that sync changes nothing the quarter keeps.
   - A laboratory record's card copy of the throughput edge (`te_pa_r_lab_tp`) is the firm's figure, so every laboratory row would show the firm's combined edge.
4. **Locals, the Union.** The keyed record, its own verb, its reach and state modifier, the rivals' key, the page's card, state card kind 9, the teardown, the self-check.
   What step 3 leaves for the locals (the review of PR #2385, 2026-12-04):
   - Any locals' end path that calls `te_pa_strength_drop`, or drops an organization-level kind variable, needs the `te_pa_rec_many` check of `te_pa_rec_strength_drop` (B1): a rival's pressure on the kind goes only with the last record.
   - Every reader of "full" or "none open" inherits B2: a record with no ceiling yet is open (`te_pa_rec_open`).
   - The record count per country multiplies with locals: the sync's list scans run only where a record may be missing (C1, `te_pa_rec_rows_of`); keep it so.
   - Pressure and targets are one number a kind, aimed at the strongest: locals need pressure per record, or a recorded decision that it stays kind-wide.
   - Every founding verb must detach before it founds (D4), with a test each (`FoundingKeepsTest`); the sync now keeps an undetached record and logs `TE_PA_REC_UNDETACHED`.
   - An under-cap gate without "every one full" fills the cap at once (D1).
   - The equivalence test covers only the three existing kinds' quarters: locals need their own.
   Built with step 5 (branch `pn-pa-locals`, stages a to d, f and g; `private_actors.md` § Organizations, "Locals"). Where the build differs:
   - The record is keyed by type alone: no identity slot type holds locals (`LC_ARCHETYPES` is the Union's), so the slot keys `i1` to `i4` are not built.
   - One index a country for every type (`te_pa_lc_states`), not one a key: a list name built from a parameter trips `pa_identity_audit`'s `c_people`.
   - The state modifier is `te_pa_local_<type>`, not `te_pa_lc_<type>`: the reach test's pattern match turns `te_pa_lc_$MV$` into every `te_pa_lc_` definition. Its refresh and removal are generated a type, so the teardown tests read named modifiers.
   - Its multiplier is stored on the local (`_mult`), written at each save, at a stage change and 0 at the movement's suspend; the state pulse applies it.
   - Support +20% (§ 9 decision 14), radicals −10%.
   - The locals step in `te_pa_org_quarter`, after the open body's holdings, which `te_pa_ma_quarter_one` calls.
   - Pressure is per local (`_rv`): strikebreaking at a firm's seat presses its local there instead of the open body (the fourth item above).
   - The traps above: a local's end drops its own state variables and no organization-level kind variable, so B1 does not arise; "building" reads a local with no ceiling yet as building (B2); there is no sync list scan (C1); the own verb writes the state record directly and the movement holds no `te_pa_lc*` outside a walk, so nothing needs a detach (D4); the first local must be full before the second, then fewer than the firms' `te_pa_rec_build_at_once` (2) may be building (D1); `test_pa_locals.py` models the quarter.
   - The page's Locals card, state card kind 9, the Map Room mark and the state card's Open a Local Here line were built at stage e.
   After the independent review (2026-12-04; the coordinator's decisions, each with its alternative in the PR):
   - **The fall ends the locals.** At the fall to Underground or Armed, or a ban (a ban while frozen included), every local ends at once with line 471, wherever it stands (a state its uprising holds included), not worn down by the ceiling of 0, which took 7 to 14 years with upkeep paid throughout. A requested local ends with the rest. A suspended movement keeps its locals. Not built: freezing them through a closed spell.
   - A local in a state its uprising holds has its multiplier set to 0 while it waits, so no stale multiplier puts the modifier back.
   - Strikebreaking presses the local while its pressure is under 30 and spills the rest to the open body (no lost effect); at 30 it presses the open body whole; both paths write the author and the tallies.
   - An end recounts its organization at once (a recount, not a decrement).
   - Reach can reach 1.75 (the larger of two reaches, each at most 1.5, plus 0.25): kept, since a local is what lets the Union reach past the ceiling at that seat. Not built: holding the sum to the rally ceiling.
   - The self-check `org_local_modifier` logs RETRY on a first miss and BROKEN only on two in a row; an end outside the pulse lets its arm go.
5. **Open a Local Here** for the Union and the Reform league; guide § What a Union does.
   Built (branch `pn-pa-locals`, stage g, script side). Where the build differs: the price adds an over term, 0.5 a local past the cap (a soft cap; § 4.6 had none), and the request is open in any state the country owns, the site term pricing a small one. Keyed by archetype (`LC_REQUEST_ARCHETYPES`); the league gets it by adding "reform" to `LC_ARCHETYPES`. A Militant Union's price in New York rounds half up, 15 × 1.9 = 28.5 to 29.
   After the reviews (2026-12-04): the price's floor of half the base never binds (every term is 0 or more) and is no longer named; the will term reads the Funds the own verb needs (half a year's dues); requested locals count against the cap and past it each costs half the base more, up to 100 Favor (kept: a price, not a refusal; not built, refusing at twice the cap or leaving requested locals out of the span). The button's four reasons each find the organization themselves (a scope saved inside a hidden trigger is gone when the hover is built), its click sits behind a click-only marker and runs only while the gates hold, the page's rows are read through the page's own country, and the Locals card's head is counted from its rows at the card refresh, which also runs at the next monthly pulse after a local opens or ends outside the quarter.

## 9. Decisions for the owner

| # | Question | The owner's answer, what was built, and the recommendation |
|---|---|---|
| 1 | Ship the requests first on today's one-of-each storage, or wait for several holdings a firm? | **The owner, 2026-12-04:** "either - I would like both to be built soon, so whichever order minimizes total work" Built (1) first, on today's storage (Stage A), since (2)'s steps change the storage (1) reads and (1) is the smaller; (2) follows in § 8's order. (Recommended: First (§ 5)) |
| 2 | The bases: town 15, foundation 15, laboratory 20, concession 25; the will term 0.5 | **The owner, 2026-12-04:** "I'd recommend lower for now - the price formula means you'll pay more than base if they didn't want to do it, and if they would consider doing it even if you didn't ask, it doesn't seem like a big favor" Built: town 10, foundation 10, laboratory 12, concession 15 (`te_pa_fv_h*_base`); the will term stays 0.5 (`te_pa_hr_will`). (Recommended: As listed) |
| 3 | Who pays the founding cost: the firm's own Funds, or the treasury tops up a shortfall? | **The owner, 2026-12-04:** "as recommended" Built: the firm's Funds (`te_pa_hr_cost_<req>_value`, half for a move), the button grayed without them. (Recommended: The firm's Funds; grayed without them) |
| 4 | A moved holding keeps how much strength (until step 3 retires moves)? | **The owner, 2026-12-04:** "doesn't matter much, we'll build the multiple version soon anyway" Built: half, at least the kind's starting strength (`te_pa_hr_move_keep` 0.5). After the review of 2026-12-04 (the coordinator's decision on the owner's behalf, against the default that nothing rewards a toggle): a moved town brings no welfare yield, and a firm is asked for one kind at most once a year (`te_pa_hr_wait_months` 12, `te_pa_hr_<req>_until`), so a move cannot be repeated for what it pays. The move's +0.25 stays flat whatever the old holding's strength (the owner on this question: "doesn't matter much"). Step 3 retired the move with all of this: a request founds one more beside those held. (Recommended: Half, at least its starting strength) |
| 5 | A concession past the firm's cap on request: a price (+0.5 each) or a ban? | **The owner, 2026-12-04:** "price" Built: +0.5 for each concession on a basis at or above the cap (`te_pa_hr_cn_over`). (Recommended: A price) |
| 6 | The legal basis abroad: a hard gate or a price? | **The owner, 2026-12-04:** "hard gate" Built: the list holds only firms our home has a basis for (`te_pa_cn_basis_any` in `te_pa_hr_fits_hcn`), and the section shows on a foreign state only where our home holds one for some firm. (Recommended: A hard gate (the owner's rule of 2026-11-28)) |
| 7 | An AI government asks which holdings? | **The owner, 2026-12-04:** "sounds good as recommended" Built: foundations (literacy under `te_pa_hr_ai_lit_line` 0.4) and mild towns (turmoil and radicals at `te_pa_wf_ai_unrest_line` 0.3), after Invest Here, with no request for a year (`te_pa_hr_ai`). After the review of 2026-12-04: only of a firm with none of that kind, so the AI founds and never moves (a move bounced a poor country's one foundation between its two least literate states), and a town only of a firm whose executive would not break strikes (as the large firm diversifying reads it), since an open strikebreaking turns the town harsh. Step 3 first asked a firm under its cap of the kind by size (`te_pa_rec_under_cap`); the review of step 3 (D3, the coordinator's decision on the owner's behalf, 2026-12-04) put back "only of a firm with none of that kind", since each ask costs the firm a full founding cost and the same most-Favored firm would be asked year after year. (Recommended: Foundations (literacy under 40%) and mild towns (turmoil 0.3 or more), at most once a year with Invest Here) |
| 8 | Size: a year's Funds income in 1836 pounds, or the share of the home's building levels (the plan's first idea for the concession cap)? One measure for both caps? | **Decided by the owner, 2026-12-04:** "this is hard - companies incomes span orders of magnitude over the course of a game. I'd lean towards income normalized by global GDP, as some other systems do (grand monument grandeur, for example)". Built in `pa-giants`: the size is the engine's company profit (the headquarters' `weekly_profit` and each regional headquarters', × 52) as a share of the world's GDP, read through the cached world factor, smoothed a third a reading (`te_pa_size`, § 4.2). Not Funds income: SAP's is £114 million a year against a profit of £4.33 billion, so Funds income would give it a share of 0.16% and a cap of 1, where the owner's examples need the profit |
| 9 | Home holdings of each kind by band: 1, 2, 3, 4 at 8,000, 40,000 and 200,000 a year | **The concession cap decided by the owner, 2026-12-04:** "If there isn't a technical challenge, I would like the cap substantially higher for extremely wealthy firms. My ideal would be something like ~500 times profit as a fraction of global GDP, rounded up. At start, global GDP is ~400M. The largest company (by a decent margin) is the East India Company, with an annual profit of ~900k. So, they would get 2, every other starting company would get 1. But SAP in my game would get ~30." Built in `pa-giants`: `te_pa_cn_max_firm` = ceil(500 × the share), at least 1 (the East India Company 2 in July 1836, every other firm 1, SAP 31 in the owner's 2020 save). The home holdings' count by size: **the owner, 2026-12-04**, laboratories 100, towns and foundations 300 times the share, rounded up, at least 1 (SAP: 7, 19, 19). Built in step 3 (`te_pa_rec_max_<h>`) |
| 10 | The span: each of n holdings of a kind costs × (1 + 0.5 (n − 1)) in points and upkeep | **The owner, 2026-12-04:** "perhaps, I may want to see in practice how that looks" For (2); the recommended span, a named value, to be shown in play before it is tuned. Built in step 3: `te_pa_rec_span` 0.5, shown in the card's count hover and each record's price and upkeep hovers. (Recommended: Yes) |
| 11 | Should a giant's holdings yield more, at a price scaled to its income? | **The owner, 2026-12-04:** "hmm, maybe but probably not" For (2); the answer leans no: count and span only. Not built. (Recommended: No; count and span only (§ 4.3)) |
| 12 | Several laboratories: the strongest plus half of each other, up to 1.5 of one at full strength | **The owner, 2026-12-04:** "sure" For (2), as recommended. Built in step 3 (`te_pa_rec_lab_more`, `te_pa_rec_lab_max`). Then, told in the review of the step 3 PR that two full laboratories already reach 1.5, so a cap of 7 means little, **the owner, 2026-12-04:** "maybe we just leave this off". Built: the strongest plus half of each other, over 100, with no ceiling (`te_pa_rec_lab_max` removed); the span prices each further one (the figures are in PR #2385's body). (Recommended: Yes) |
| 13 | Locals on request for which organizations? | **The owner, 2026-12-04:** "as recommended seems fine" For (2), as recommended. (Recommended: The Union and the Reform league; the others by their own verb only) |
| 14 | A local's yield: radicals from political movements −10% and its movement's support +10% in its state at full strength | **The owner, 2026-12-04:** "maybe, or maybe double the movement strength bonus since it is local only" For (2): the simpler of the two forms is taken when it is built, the other named for the owner. (Recommended: Yes) Built at +20% support and −10% radicals, each a named number (`NUMBERS` `lc_support`, `lc_radicals`); +10% named as the alternative in the PR. |
| 15 | A harsh town moved or asked elsewhere becomes mild? | **The owner, 2026-12-04:** "yes" Built: requests found mild towns only; a harsh town moved paid +0.5 more (`te_pa_hr_move_harsh`) until step 3 retired the move, and with it that term. (Recommended: Yes; requests found mild towns only) |
| 16 | A giant fills its caps slowly (PR #2385's model, a firm of SAP's size: seven laboratories in 18 to 24 years, nineteen foundations in 54 to 72, nineteen towns by welfare in 36 to 54): faster? | **The owner, 2026-12-04:** "I think this is a bit long - could we bring it to about half those numbers?" and "I think I meant more that they reach all their holdings all filled in half the time, which would mean doubling the investment rate or halve the cost". Then, told the rule below, "perfect, thanks!" Built: a firm may have two holdings of a kind building at once (`te_pa_rec_build_at_once` 2; the first still full before the second; 1 is PR #2385's rule). Years until every holding of the kind is at its ceiling (ceilings 60 and 80): laboratories 13 and 17 (21 and 28), foundations 31 and 41 (57 and 76), towns 30 and 39 (39 and 57), seven laboratories and nineteen foundations by diversifying 40 and 53 (75 and 100). Not built: doubling the per-holding limits (`te_pa_buy_points_quarter` 3 to 6, `te_pa_rollover_points` 10 to 20), which would also halve every rich firm's climb of one holding, cartels, connections and concessions included, and change the strength module's calibration table. (Recommended: Two at once) |

## 10. Left to the builder

The kind buttons' look and the list's second line per kind; where the search's best order is written; how the record rows share `te_pa_ab_refresh`'s walk; the generated dispatcher's name for the asked state's levels; the ledger codes' exact text (and a check that P2's new routes took none of 258 to 262 or 460 to 462); the loc, in the tooltip style of 2026-12-04.
