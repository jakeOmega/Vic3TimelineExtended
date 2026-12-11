# Private Actors: Subnational Governments, Criminal Networks, Systemic Corruption, and Actionable Secrecy

**Status:** conceptual design spec, 2026-12-09.
**Builds on:** the Private Actors chassis, Organizations (Slices A–D), Privileges & Liabilities (including the **Entitled** threshold and Grant Picker), Cultural Friction, Demographics, and the Judiciary.
**Design boundary:** This document specifies **what we want to achieve, player-facing logic, system interactions, and acceptance criteria**. Internal architecture (storage layout, script values, file organization, generator hooks, and tuning constants) is deliberately left to the implementer, with suggestions noted where helpful.

The owner's spec, committed as written on 2026-12-09; only its Markdown was repaired (a table row split across lines, nested lists that had come out flat). Appendix A, at the end, is Claude's: the names checked against the mod and the owner's answers to the questions asked before Phase 0.

---

## 1. Why

With Firms covering economic power and Organizations covering ideological, labor, nationalist, and reform politics, two major real-world domestic power centers remain unmodeled in Private Actors:

1. **Subnational Governments (Regional Blocs):** Territorial, fiscal, and constitutional pushback from states, provinces, and regions—capturing classic federal-vs.-center conflicts over taxation, regulation, civil rights, and local autonomy.
2. **Criminal Networks:** Profit-driven illicit power—smuggling rings, mafias, and narcotics cartels—that thrives on prohibition, tariffs, urbanization, and weak enforcement without an ideological law Demand.

Adding these two actor kinds also unlocks two system-wide upgrades that strengthen Private Actors as a whole:

3. **Systemic Corruption:** A national state-building measure (0–100) linking Criminal Networks, Firm regulatory capture, **Entitled** privileges, and bureaucracy/judiciary laws into a cohesive modernization arc.
4. **Actionable Secrecy ("Known Problem, Unknown Operations"):** A system-wide shift making truly invisible holdings rare, reframing most hidden machinery around lacking the *actionable intelligence* (leaders, locations, legal proof) required to act against a known problem.

---

## 2. Cross-Cutting Rules & System-Wide Updates

### 2.1 Universal Secrecy: "Known Problem, Unknown Operations"

Today, hidden holdings can feel opaque when a player takes state penalties without knowing why. Generalizing the `pa7` Firm Cartel rule ("always known; only proof can be missing"), Private Actors should adopt a single two-tier secrecy model across all actor types:

| Holding Category | Examples | Player Visibility | What Exposure / Intelligence Does |
| --- | --- | --- | --- |
| **Operations in Society** | Firm Cartels; Org Underground Cells & Armed Wings; Criminal Rackets, Smuggling Pipelines & Enforcers | **Visible** on the actor page and State Card as **Unproven** or **Unlocated** (the player sees the problem and its state effects, e.g., "drug smuggling in this state" or "fascist paramilitary active here") | Turns awareness into **actionable intelligence** (identifies bases, leaders, or legal proof) for a set window, unlocking **Prosecute**, **Asset Forfeiture**, and **Targeted Raids / Sweeps** |
| **Covert State Infiltration** | Firm Captured Regulators; Criminal Bought Officials; Covert Deals; Quiet Concessions | **Truly hidden** until exposed (the state genuinely does not know its own officials are compromised) | Reveals the holding, triggers scandal and legitimacy fallout, and unlocks **Audit / Purge / Prosecution** |

* **Goal:** Inquiries, Policing, Internal Security, Privacy laws, and Surveillance technologies remain just as decisive—they are how the state converts a known social problem into a prosecutable, raidable target—without hitting players with mystery debuffs.

### 2.2 Non-Engine-Hosted Actors (Implementer's Choice)

Unlike Firms (`company`) and Organizations (`political_movement`), neither Subnational Governments nor Criminal Networks map 1:1 to a vanilla engine object. The implementer should introduce a clean host pattern on the existing Private Actors chassis (e.g., `ScriptContainer`-backed actors on country lists, following the Covert Warfare / Private Actors row precedent) so that both new kinds reuse the standard turn, currencies, holdings-under-ceilings, Favor, Grant Picker, ledger, and window machinery.

### 2.3 Identity Bar & Rule Parity

* **Identity bar:** No mechanic in either system may hardcode, target, or stereotype a specific culture or religion. Cultural/demographic affinity is used *only* as a generic similarity signal when grouping states into Regional Blocs (§ 3.1); Criminal Networks never read culture or religion at all.
* **Rule-gating & continuity:** Both actor types sit under `te_private_actors_rule` (clean teardown/resume), survive revolutions under the "winner continues the nation" rule, and have AI governments that interact with them competently without bankrupting Authority or Bureaucracy.

### 2.4 Display: National Politics Tab

Because the mod now tracks multiple national-level political systems—Judicial Independence, Cultural Friction, Regional Diversity / Unitary Cost, and Systemic Corruption (alongside Legislative Override Capacity)—these should be surfaced together in a new tab inside the vanilla Politics window, mirrored in the Timeline Extended window (and public in National Info, following the existing shared-composer pattern). Each system gets a dedicated card showing its current score, ceiling/target, term breakdown, and active national effects, while the Nation tab retains only its high-level overview summary.

**Acceptance criterion:** A player can open the Politics window (or Timeline Extended window) and see the live score, drivers, and active penalties/bonuses for Judiciary, Cultural Friction, Regional Diversity, and Corruption in one place without digging through raw modifier lists.

### 2.5 Map Room Views

The new systems are strongly geographic—regional coalitions, local criminal presence, and cross-country state-building—making them natural additions to the **Map Room** (primarily under the **Politics** group, alongside Turmoil, Radicals vs. Loyalists, Discrimination, Political Models, United Nations, and Colonies).

#### Core Maps to Add

| Map | Group & Type | What It Shows | Hover Details |
| --- | --- | --- | --- |
| **Regional Blocs** | Politics · Categorical | Paints each incorporated state in its Regional Bloc's color, with **anchor states striped** (following the Power Grids hub-stripe pattern). Unassigned or unitary states without blocs draw pale/neutral. Works worldwide (and pairs cleanly with the Map Room's **Area: Country** option). | Bloc name, anchor state, posture & Leverage, and any active *Massive Resistance / Non-Compliance* or *Development Board* effects in that state. |
| **Illicit Activity** | Politics (or Military & Security) · Categorical / Scaled | Shows states with active Criminal Network operations (Rackets, Smuggling Pipelines, Enforcers), shaded by local strength/Heat. Distinguishes **Unlocated** operations from **Located / Actionable** ones (e.g., via stripes on Located states). Strictly respects § 2.1 secrecy: **never** paints or hints at unexposed *Bought Officials* or covert deals. | Active criminal holdings in the state, intelligence status (*Unlocated* vs. *Located*), and local tax/throughput drag. |
| **Systemic Corruption** | Politics · Fitted (0–100) | Continuous world map of each country's Systemic Corruption score, letting players compare clean modern states against patronage/captured states at a glance. Automatically supports the Map Room's Area, Outliers, Scale, and Colorblind/Grayscale options. | Country's Corruption score, resting target, and top contributing driver (Criminal Network, Firm capture/Entitled grants, or institutional laws). |

#### Optional Companion View (National Politics Tab)

* **Cultural Friction (Weighted Newcomers):** A fitted state-level map sitting beside *Discrimination* in the **Politics** group (picking up the deferred display item from the Cultural Friction spec), showing where non-primary newcomers are concentrated—complementing the national Friction card on the new Politics tab.

#### Entry Points (Map Buttons)

Following the existing map-button pattern used by Power Grids and Firm Holdings (`te_jmap_fp_map_button`):

* **Regional Bloc page (Private Actors window):** A "Show on Map" button in the page header that opens the Map Room directly to **Regional Blocs** (ideally scoped to or centered on the country).
* **Criminal Network page (Private Actors window):** A "Show on Map" button that opens **Illicit Activity**.
* **National Politics tab:** A map button in the tab header (or on the Corruption / Friction cards) that opens **Systemic Corruption** (with hover noting the sibling political maps, as Power Grids notes Grid Flows).

#### Acceptance Criteria

1. **Instant geographic readability:** Opening **Regional Blocs** in 1836 America immediately shows coherent North, South, and Frontier blocs with their anchor states clearly marked, and updates cleanly after conquests, state splits, or anchor migrations.
2. **Secrecy discipline holds on the map:** **Illicit Activity** shows *Unlocated* vs. *Located* societal holdings cleanly and never leaks unexposed *Bought Officials* or covert deals (including in multiplayer, where another country's map is visible).
3. **Rule parity:** All Private Actors maps hide their Map Room picks cleanly when `te_private_actors_rule` is off, and **Systemic Corruption** integrates with all four Map Room Options (Area, Outliers, Scale, Color).

#### Implementer Notes (Suggestions)

* **Color assignment for Regional Blocs:** Reuse the Power Grids greedy-coloring pattern (a fixed palette of ~10–12 distinct colors assigned when blocs refresh so neighboring blocs inside the same country—and ideally across borders—don't share a color, with `map_color_second` striping the anchor state white).
* **Stored reads only:** Because `map_color` runs in state scope and cannot walk pops or heavy actor lists directly, each map should read lightweight state or country variables already written by the periodic bloc refresh, criminal pulse, or corruption step.
* **Existing Private Actors maps:** Keep **Concessions (92)** and **Firm Holdings (93)** under **Economy** as they are; the new maps live under **Politics** so economic and political geography stay cleanly separated.

---

## 3. Subnational Governments (Regional Blocs)

### 3.1 Dynamic Formation & State Assignment

Vanilla strategic regions cut across real political geography (e.g., splitting the US into east–west bands rather than North, South, and West). Instead, Regional Blocs should form dynamically and adapt to any tag, formable, or border change:

* **Seeding bloc centers:** Countries with enough incorporated states seed up to **3–5 bloc centers** at game start (or dynamically spawn a new bloc when a sufficiently large, populous/wealthy incorporated state sits far enough from existing bloc centers). Each bloc is anchored to its seed state for UI/map identity.
* **Multi-factor state assignment:** Periodically (and on state owner change), each incorporated state joins the bloc with the highest affinity score across four generic axes:
  * **Geography (heavy soft weight, not a hard wall):** Large bonus for contiguity with the bloc's center or member states (and a smaller bonus for shared market area). Geography should keep blocs regionally coherent *most* of the time, while allowing a sharp political/economic outlier (like modern Colorado relative to its neighbors) to align with a distant bloc if the non-geographic pull overcomes the barrier. *Implementer suggestion:* Consider easing the geographic weight slightly with late-game national media/communications technologies so blocs naturally shift from purely regional to more ideological/urban coalitions over time.
  * **Economic & political profile:** Similarity in agrarian/rural vs. urban/industrial makeup, slavery/labor regime, and dominant local Interest Group clout.
  * **Cultural/demographic similarity (generic only):** Bonus when a state's plurality culture—or a sizable minority—matches the bloc center's dominant culture or shares traits. For example, in 1836 America, Yankee states naturally cluster together and Dixie states cluster together; states sharing a sizable minority are likelier to group together, all else equal. Crucially, **once states are grouped, the bloc's goals and law stances are derived strictly from its member states' economic and political conditions**, not from culture.
  * **Stickiness (hysteresis):** A modest bonus for staying in its current bloc so border states do not ping-pong every cycle.

**Anchor migration & bloc turnover:** A bloc's anchor state is not permanent. If another member state decisively overtakes the current anchor in economic/population weight over consecutive checks, the anchor shifts to that state while the bloc keeps its continuity (currencies, holdings, grants). Blocs that shrink below a minimum national relevance floor dissolve and fold into neighboring blocs. If a country is at its bloc cap and a larger, distant region emerges, it can displace the weakest existing bloc after a sustained margin (following the existing identity-slot displacement pattern).

### 3.2 The Federal vs. Unitary Diversity Tradeoff

A federal or devolved system should make intuitive sense in a **geographically, economically, or demographically diverse country**, while a unitary system should shine in a **uniform country**. If diverse blocs merely create more conflict, federalism becomes a pure penalty. To model the real-world tradeoff:

* **The Unitary Cost of Diversity:** Measure a country's internal regional diversity (how widely its incorporated states diverge from the capital and from each other in economic structure, IG clout, and demographics). Under a **Unitary** system, high diversity imposes a "one-size-fits-all" drag: higher central bureaucracy cost, lower tax capacity in divergent/outlying states, and **raw pop radicalism / higher National Organization militancy** because regions lack a constitutional outlet.
* **Federal / Devolved as a Constitutional Safety Valve:** Under federal or devolved laws, Regional Blocs absorb that mismatch:
  * **The upside:** Cooperative Regional Blocs **give back central Bureaucracy** (similar to `Delegated Administration`), restore local tax capacity, dampen raw radicalism/separatist militancy, and generate **"Laboratories of Democracy"** benefits (local tech spread, qualifications, or targeted regional development) when Standing is high.
  * **The cost:** Friction is channeled into **institutional constitutional politics**—fiscal bargaining, petitions, court challenges, and local foot-dragging—that the player must actively manage.
* **Net balance:** Uniform countries (e.g., Japan, France) face low diversity drag and get clean, uniform law enforcement from Unitary rule. Diverse countries (e.g., the US, Brazil, Austria-Hungary, India, continental federations) suffer under Unitary rule and gain a higher ceiling of scale and stability under Federal/Devolved rule—*if* they manage their blocs well.
* **Unitary states:** In large multi-region unitary countries, blocs either do not form or exist at sharply reduced ceilings as informal provincial lobbies (implementer's choice on exact gating, provided the unitary-vs.-federal tradeoff above holds clearly).

### 3.3 Currencies, Goals, Holdings, and Verbs

Blocs should feel unmistakably grounded in famous federal-vs.-state conflicts (US desegregation, Nullification, Little Rock, Prohibition, Delaware corporate competition, German *Länderfinanzausgleich*):

* **Readings:**
  * **Funds (Regional Treasury):** Scaled to member states' GDP / local tax base and fiscal decentralization (never touching the investment pool).
  * **Connections (Federal Clout):** Member states' share of national political strength and whether the bloc's dominant IG sits in central government.
  * **Standing (Constitutional Legitimacy):** High when prosperous and cooperative; drops during defiance or high local turmoil.
  * **Leverage / Assertiveness:** Replaces Militancy/Boldness; rises with Grievance, fiscal extraction, ideological distance from the central government, and Entrenchment.
* **Goals (Aims):**
  * **Fiscal Share:** Lower central extraction, secure block grants, or defend regional tax bases.
  * **Regional Development:** Pull infrastructure, construction, and Firm headquarters into member states.
  * **Jurisdictional Autonomy:** Resist central preemption and defend local policing, schools, and regulations.
  * **Policy Alignment:** Push or stall national laws (tariffs, slavery/civil rights, labor, taxation) that cut against the bloc's regional economy.
* **Holdings (open by default):**
  * **Regional Administration:** Gives back central Bureaucracy and boosts local tax capacity when cooperative; powers foot-dragging when hostile.
  * **Development Board:** Attracts migration, investment, and Firm HQs to its states.
  * **Regional Caucus:** Fuels law stalling/speeding and petition weight at the center.
  * **State Guard / Militia** *(gated by decentralization / policing laws)*: Dampens local turmoil when cooperative; raises the Authority/Grievance cost of central coercion when defiant.
* **Verbs & Petitions (alluding to real constitutional flashpoints):**
  * **Massive Resistance / Non-Compliance** *(Desegregation, Prohibition, Labor)*: Softens local enforcement of an unpopular national law (civil rights, slavery abolition, goods bans, labor protections) in member states, reducing central tax collection or law effect locally until enforced.
  * **Nullification & Fiscal Demand** *(Nullification Crisis, Fiscal Equalization)*: Petitions or pushes back against tariffs or progressive tax extraction, or demands block grants.
  * **Race-to-the-Bottom Firm Competition** *(Delaware Incorporation, Right-to-Work)*: Offers local regulatory relief or tax breaks to pull Firm HQs and investment from rival blocs, raising Firm Boldness in its states.
  * **Laboratory of Democracy / Sanctuary Policy:** Cooperative blocs run beneficial local policy experiments; defiant blocs refuse to assist central policing or migration enforcement.
  * **Interstate Compact:** Coordinates with another aligned Regional Bloc to amplify a petition or law stall.
  * **Constitutional Challenge:** Challenges central preemption in court—directly interacting with `Judicial Independence` and `Constitutional Review`.

### 3.4 State Actions, Privileges, and Liabilities

* **State Actions:** *Audit Regional Accounts*, *Negotiate Fiscal Compact* (multi-round talks), *Federalize the Guard / Federal Enforcement* *(Little Rock / Reconstruction — overrides Massive Resistance at Authority + Grievance cost)*, *Invoke Supremacy* (court challenge).
* **Privileges (Grant Picker):** *Fiscal Autonomy*, *Block Grants*, *Regulatory Carve-Out*, *Upper-House / Regional Veto*, *Local Police Control*. Pushing a bloc past the **Entitled** threshold makes it aggressively block national reforms and demand permanent fiscal concessions.
* **Liabilities (Grant Picker — Negotiated & Imposed):** *Interstate Commerce Preemption*, *Revenue Clawback*, *Conditional Grants* (ties funding to law compliance), *Federal Receivership / Direct Rule* (heavy Burden/Grievance, temporarily overrides local holdings).

### 3.5 Acceptance Criteria (Subnational Governments)

1. **Realistic emergent geography:** In an 1836 US start, dynamic seeding and assignment naturally produce recognizable North, South, and Frontier/West blocs without hardcoded state lists.
2. **Contiguity is soft, not rigid:** Blocs look geographically coherent in normal play, but a stark political/economic outlier state can align with a non-contiguous bloc.
3. **Diversity tradeoff works:** A diverse empire under Unitary rule measurably suffers diversity drag (bureaucracy/tax/unrest) compared to a well-managed Federal/Devolved equivalent, while a uniform country gains little from federalizing.
4. **Genuine upside exists:** Cooperative Regional Blocs provide tangible administrative relief (Bureaucracy give-back, tax capacity, or local development) comparable in scale to the loss of unilateral central control.
5. **Distinct from National Organizations:** A culturally homogeneous federation still experiences rich fiscal, tariff, and regulatory bloc conflict without any minority/secessionist movement.
6. **Map-change safe:** Conquest, state splitting, and civil wars update bloc membership and anchor states cleanly with no orphaned actors.

---

## 4. Criminal Networks (Max 1 per Country)

### 4.1 Core Concept & Cap

* **Max 1 active actor per country:** Rather than cluttering the roster with multiple competing gangs, each country has at most **one** adaptive Criminal Network ("The Underworld" / "The Syndicate" / "The Cartel").
* **Adaptive flavor:** Its name, dominant racket, and active holdings shift organically with the country's laws, economy, and era—a **Smuggling Ring** under 1850s high tariffs/embargoes, an **Urban Syndicate** in 1920s industrial cities with weak policing, or a **Narcotics / Contraband Cartel** under late-game goods bans (such as banned Drugs/Opium or UN Narcotics Control).
* **Root-cause spawning:** Forms and grows strictly from **opportunity + weak enforcement** (goods bans/prohibition, high tariffs/embargoes, urbanization, inequality/unemployment, ports/borders, low Policing investment, Local/Private Policing gaps, weak Judiciary)—never from culture, religion, or ideology.
* **No turf-war actor bloat:** Internal gang violence and turf wars are modeled as state turmoil/events triggered by low Standing, high Heat, or a disruptive Sweep that creates a power vacuum, not by spawning a second criminal actor.
* **Strictly non-ideological:** Criminal Networks never petition for an ideological law Demand and never launch vanilla revolutions. They want illicit profit, territory, and impunity.

### 4.2 Currencies, Goals, Holdings, and Verbs

* **Readings:**
  * **Funds (Illicit Revenue):** Scaled to black-market demand (banned goods, tariff wedges, urban rackets), completely outside the investment pool.
  * **Connections (Fixers & Bribed Officials):** Directly degrades state Prosecution chances and Exposure rates.
  * **Standing (Street Reputation / Fear):** High Standing deters internal turf wars and intimidates witnesses; low Standing triggers violent instability and makes informants easier to recruit.
  * **Heat:** Replaces Militancy/Boldness. Low Heat = quiet smuggling and graft (hard to detect, low public outrage); High Heat = open extortion, assassinations, and turf violence (damages state throughput/legitimacy, spikes Exposure, and unlocks harsher crackdowns).
* **Goals (Aims):**
  * **Expand the Market:** Grow smuggling/contraband holdings off bans and tariffs.
  * **Capture Enforcement:** Build Bought Officials to shield operations and lower Exposure.
  * **Extort & Infiltrate:** Skim from local Firms, ports, and urban centers.
  * **Consolidate / Lay Low:** Bleed off Heat after a crackdown, or intimidate the state into an informal truce.
* **Holdings (following § 2.1 Secrecy):**
  * **Racket / Distribution Network** *(Visible — Unlocated until exposed)*: Core floored holding; generates Funds and causes local tax/throughput drag.
  * **Smuggling / Laundering Pipeline** *(Visible — Unlocated until exposed)*: Erodes tariff/ban effectiveness and shields Funds from Asset Forfeiture.
  * **Enforcers / Gunmen** *(Visible — Unlocated until exposed; gated by Heat/Cartel era)*: Cushions Sweeps, enables intimidation/assassination, and adds local turmoil.
  * **Bought Officials (Corruption Ring)** *(Truly hidden until exposed)*: The criminal mirror of a Firm's Captured Regulator—lowers Exposure and Prosecution chance, degrades Bureaucracy/Judiciary, and feeds **Systemic Corruption** (§ 5).
* **Verbs:**
  * *Bribe Officials / Capture Police* (grows Bought Officials; scandal risk if exposed).
  * *Protection Racket / Skim Firms* (drags on Firms seated in its states, or pressures Firm holdings).
  * *Contraband Surge* (undercuts tariffs/bans, boosting Funds and Heat).
  * *Intimidate / Assassinate* (targets prosecutors, judges, or investigators; stalls a Prosecution case or hits Judicial Independence, at high Heat).
  * *Money Laundering* (converts illicit Funds into Connections or shelters them from forfeiture).

### 4.3 State Actions, Covert Privileges, and Enforcement Liabilities

Because states rarely pass public charters for mafias, the Grant Picker's **Privilege** side models *informal/covert toleration* (carrying scandal risk under rule-of-law/privacy laws), while the **Liability** side models *enforcement regimes*:

* **State Actions:** *Open Task Force / Inquiry* (turns Unlocated holdings into Located/Actionable), *Prosecute / RICO Case* (Judiciary-backed court case, countered by Bought Officials & Connections), *Police Raid / Sweep* (hits Located holdings hard, far less effective against Unlocated ones), *Anti-Corruption Purge* (targets Bought Officials, costs Approval from corrupt/patronage IGs).
* **Privileges (Informal / Covert — Grant Picker):** *Informal Truce / Look the Other Way* (cuts Heat and turmoil for tax drag + scandal risk), *Protected Smuggling Corridor* (useful during embargoes/wars), *Informant Network* (trades leniency for Exposure against Armed Organizations), *Political Machine Deal* (trades Connections/clout for a governing IG at heavy Corruption cost).
* **Liabilities (Enforcement — Grant Picker):** *Special Task Force / Wiretapping* (priced by Policing, Privacy, and Surveillance laws/techs), *Asset Forfeiture* (cuts Funds and laundering), *Witness Protection* (counters Intimidation, boosts Prosecution), *Militarized Crackdown* (heavy Authority + radicalism cost, slams Enforcers), *Anti-Money-Laundering Mandate* (Bureaucracy upkeep, counters late-game cartels).

### 4.4 Interactions with Subnational Governments

* **"Wet" States / Non-Enforcement Boom:** When a Regional Bloc uses *Massive Resistance / Non-Compliance* against a national ban (e.g., Prohibition, Drug Bans) or high tariffs, the Criminal Network's ceiling and Funds spike in those states until the center intervenes with *Federal Enforcement*.
* **Local Machine Capture:** Under `Local Police Force` or a bloc holding *Local Police Control*, the Criminal Network builds *Bought Officials* more cheaply locally; a hostile or low-Standing bloc can inadvertently shield local rackets, lowering Exposure unless bypassed by a federal Task Force.
* **Allied Crackdowns:** A high-Standing, cooperative Regional Bloc boosts Exposure and Sweep effectiveness in its states.

### 4.5 Acceptance Criteria (Criminal Networks)

1. **Bounded roster:** Never more than 1 Criminal Network per country; countries with strong policing, low tariffs, no major bans, and low turmoil have 0.
2. **Structural levers work:** Lifting a goods ban, lowering extreme tariffs, or investing in Dedicated Police + Judicial Independence visibly starves the network's ceiling and Funds—players are not forced into an endless whack-a-mole Raid loop.
3. **No ideological drift:** The network never petitions for an ideological law Demand or starts a vanilla revolution.
4. **Actionable secrecy works:** Players always see active Rackets/Smuggling/Enforcers on the State Card as Unlocated, and understand that Inquiries/Task Forces/Police unlock Prosecution and effective Raids; only Bought Officials and covert deals stay truly hidden until exposed.
5. **Identity bar holds 100%:** Zero reads of culture or religion anywhere in Criminal Network logic.

---

## 5. Systemic Corruption

### 5.1 Core Concept

Corruption is currently unmodeled in the game despite being central to 19th–21st century state-building. Adding a single national **Corruption (0–100)** score—transparently broken down by terms like Cultural Friction or Judicial Independence—ties Criminal Networks, Firms, and governance laws into one legible system.

### 5.2 What Feeds Corruption

* **Criminal Networks (primary driver):** Strength of *Bought Officials*, network Connections, and any active covert Privilege (*Informal Truce*, *Political Machine Deal*).
* **Firms & Entitled Privileges:** Firm *Captured Regulators*, exposed secret spending/campaign money, and **Entitled** actors holding deeply entrenched privileges.
* **Institutional Baseline:** Governance, Bureaucracy, Policing, and Judiciary laws shift the resting target and decay rate—e.g., `Spoils System`, `Hereditary Bureaucrats`, `Contracted Administration`, weak `Judicial Independence`, and low transparency laws raise baseline Corruption; `Elected`/`Appointed` meritocratic bureaucracy, `Automated Bureaucracy`, high `Judicial Independence`, and `Right to Information` / `Civilian Oversight` pull it down.

### 5.3 What Corruption Does

* **State-building drag:** Smoothly scales tax collection inefficiency (skimming), bureaucracy/construction waste, and slight drag on institution effectiveness.
* **Self-reinforcing entrenchment:** High Corruption raises the Criminal Network's ceilings and lowers Exposure/Prosecution chances—creating a real "captured state" trap if ignored.
* **Political backlash:** High Corruption feeds **Reform League** anti-corruption demands and amplifies legitimacy hits when a covert deal or Bought Officials ring leaks.

### 5.4 Acceptance Criteria (Systemic Corruption)

1. **Legible breakdown:** Players can inspect their Corruption score (0–100) and see the exact contribution of Criminal Networks, Firm regulators/**Entitled** privileges, and institutional laws.
2. **State-building arc:** An 1836 state with Hereditary Bureaucrats or Spoils System starts with meaningful baseline Corruption that visibly declines over a campaign as the player modernizes their bureaucracy, strengthens the Judiciary, and curbs illicit networks.
3. **No double-counting:** Corruption supplements existing tax/bureaucracy laws cleanly without breaking early-game AI budgets or duplicating existing `Spoils System` penalties excessively.

---

## 6. Recommended Phasing

The implementer can split each phase into PRs as needed, following the existing chassis discipline (text equivalence for unchanged actors, reach tests, and observer soaks):

1. **Phase 0 — Actionable Secrecy Update:** Generalize the "Known, Unproven / Unlocated" rule to existing Organization holdings (underground cells and armed wings), leaving only Captured Regulators and covert deals truly hidden.
2. **Phase 1 — Non-Engine-Hosted Actor Chassis:** Add the shared host layer for script-managed actors, civil-war inheritance, teardown/resume, and generic tab/window mounting. Zero player-facing change.
3. **Phase 2 — Subnational Governments (Regional Blocs):** Dynamic seeding/assignment, the Unitary Diversity Cost vs. Federal Safety Valve tradeoff, bloc holdings/verbs, and Grant Picker privileges/liabilities.
4. **Phase 3 — Criminal Networks & Systemic Corruption:** The single adaptive Criminal Network, covert privileges / enforcement liabilities, Subnational–Criminal interactions, and the 0–100 Systemic Corruption score.

---

## 7. Left to the Implementer

To keep internals clean and idiomatic to the codebase, the following are explicitly left to the implementer:

* **Host storage & naming:** Choice of container structure, variable prefixes, ledger verb code ranges, and GUI widget reuse.
* **Exact affinity weights & thresholds:** The specific weights for contiguity, economic/IG similarity, cultural similarity, hysteresis, and the late-game tech easing for Regional Blocs—calibrated against 1836–2000 observer saves (checking US, Germany, Austria-Hungary, Brazil, and Russia).
* **Diversity & Corruption formulas:** Exact mathematical curves, drift half-lives, and modifier magnitudes, calibrated so AI federations and unitary empires remain solvent and competitive in soaks.
* **Unitary gating:** Whether unitary multi-region countries have zero Regional Blocs or low-ceiling provincial lobbies—whichever produces the cleanest UI and sharpest Unitary-vs.-Federal contrast.
* **Cross-system modifiers:** Whether new law interactions (e.g., Corruption baselines or diversity mitigation) are carried via declarative `script_only` modifier types on laws so law tooltips surface them automatically.

---

## Appendix A. Notes from Claude, 2026-12-09

Not part of the owner's spec: what checking it against `main` at `63958e5de` found, and the owner's answers to the questions asked before Phase 0 was built.

### A.1 The spec's names as they stand in the mod

- **State power** (`lawgroup_state_power`, `common/laws/extra_laws.txt`) has four laws: Feudal Contracts, Unitary State, Federal System and Devolution. § 3.2's "federal or devolved laws" reads as Federal System and Devolution. The spec does not place **Feudal Contracts**: open for Phase 2. Multilingual Federalism is a language-policy law, not a state-power one.
- **Bureaucracy** (`lawgroup_bureaucracy`) holds vanilla's Hereditary Bureaucrats, Crownland Diets, Military Bureaucrats, Appointed Bureaucrats and Elected Bureaucrats, and the mod's Contracted Administration and Automated Bureaucracy. § 5.2 places five of the seven; **Crownland Diets** and **Military Bureaucrats** are open for Phase 3.
- **Spoils System** (`amendment_spoils_system`) and **Civilian Oversight** (`amendment_civilian_police_oversight`) are amendments, not laws. **Right to Information** is a law group (`lawgroup_right_to_information`: State Secrets, Informal Government Secrecy, Freedom of Information, Open Government).
- **Delegated Administration**, § 3.2's comparison for the bureaucracy a cooperative bloc gives back, is an Organization privilege (`pv_adm`, the privileges spec).
- **Policing** (`lawgroup_policing`): No Police, Local Police, Dedicated Police, Militarized Police. § 4.4's `Local Police Force` is Local Police.
- **Judicial Independence** and **Constitutional Review** are the Judiciary's (`common/laws/te_judiciary_laws.txt`); **Legislative Override Capacity** is `common/laws/legislative_override_capacity.txt`.
- **UN Narcotics Control** (§ 4.1): the United Nations' narcotics topic founds the International Narcotics Control Board (INCB, an agency of the UN system).
- **Map Room**: Concessions is pick 92 and Firm Holdings pick 93, as § 2.5 says (`te_jmap_pick_concessions`, `te_jmap_pick_firm_holdings`).

### A.2 Phase 0: the owner's answers (2026-12-09)

Asked before the build. The owner's own words are quoted; the rest are the options the owner chose.

1. **Acts while a holding is Unlocated.** An organization's clandestine acts (Expropriate, Sabotage, Assassinate, the Vanguard's and paramilitary's attacks) stay unattributed while the holding behind them is Unlocated, and locating it names them, as exposure does today. The owner: "Unattributed, but if there is only one possibility, indicate that 'it is believed by our intelligence officers that [x] is behind the attack' or similar." One possibility means one organization of the country holds the kind of holding the act needs.
2. **The Sweep's gate** stays as it is: a Sweep needs a holding Located (exposed in the last three years) or Emergency Measures in force. The weaker raid against Unlocated holdings (§ 4.3) comes with Criminal Networks.
3. **Where cells and wings show.** An organization's cells and armed wing belong to the country, not a state (an organization is seated in the capital), so Phase 0 shows them on the organization's page and roster row, not on a State Card. State Card lines for Operations in Society come with Phase 3's rackets, which do belong to states.
4. **This file**: the owner's text with its Markdown repaired, and this appendix.

## Appendix B. Criminal Networks: the agreed design (2026-12-11)

The proposal mapping § 4 onto `main` was settled in review with the owner on 2026-12-11 (all five open questions). The plan is `docs/superpowers/plans/2026-12-11-pa-criminal-networks.md`; what is built is in `docs/systems/mod_systems/private_actors.md` § Criminal Networks.

1. **Form and cap.** One network a country at most, a container actor of type 3. It forms when **Opportunity** has led **Enforcement** by a margin for two yearly readings running and dissolves after three readings with Enforcement ahead.
2. **Banned goods** are read from the engine's own list (`is_banning_goods`, any good), with the UN narcotics convention as its own term. No new prohibition law group now; the owner notes laws are easy to add later, and vanilla's prohibition and opium chains may become a generic one.
3. **Six law groups feed it**, beside trade policy: Policing and Internal Security (Enforcement, from step 1), Criminal Justice, Privacy Rights, the Intelligence Ministry and Right to Information (with the holdings, actions and grants that read them, steps 2 to 4; the proposal's table gives each law's effect).
4. **Capacity rides the organizations' stage ladder**: Loose Ring, Organized, Armed. **Heat** (0 to 100) is a reading beside it, not a fourth stage. The four combinations are distinct: a quiet loose ring (petty smuggling), a loud loose ring (street gangs at war), a quiet organized network (the machine: graft, bought officials), a loud organized or armed one (open cartel violence).
5. **Holdings**: Rackets (floored, on states, as an organization's locals), the Pipeline, Enforcers (from the Armed stage), Bought Officials (truly hidden until exposed).
6. **Eight privileges and eight liabilities**, as other actor types. Privileges: Informal Truce, Protected Corridor, Informant Network (a scandal if exposed, but lighter than a Machine Deal's; the organizations it informs on gain Grievance), Machine Deal, Tolerated Vice Districts, Leniency, Hired Muscle, Deniable Asset. Liabilities: Special Task Force, Asset Forfeiture, Witness Protection, Militarized Crackdown, an Anti-Money-Laundering Mandate, Customs Inspection, a Conspiracy Statute, an Anti-Corruption Commission.
7. **Petitions** only for its own privileges, never an ideological law; only from the Organized stage; about once in ten years. Against reforms that hurt it, it uses the chassis's stall.
8. **Events** are rare and impactful (three in all); frequent reactions are standing policy, Posture and the laws.
9. **Systemic Corruption** (§ 5) is its own later thread, informed by this one. The owner's rule for it: escaping high corruption must be hard, since it weakens the very tools used against it, but never impossible (at most about half their effect at 100).
10. **Build order**: (1) forms and shows, no effects; (2) holdings and Heat; (3) actions and verbs; (4) grants and petitions; (5) the regional bloc links of § 4.4. Each a pull request.
