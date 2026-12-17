# Privileges and liabilities for private actors

The design for F2 of the owner's Byzantium play-test feedback
(`docs/superpowers/specs/2026-12-07-byzantium-playtest-feedback.md` § F2), with the two parts of F3 that waited for it:
a resting level set by the actor's standing with the government, and a passive bonus from Favor (§ F3, "Decided").

- **Status:** packages 0 to 5 built (2026-12-07 and 08), § 15's calls taken as the owner's answers. Built: the rename (§ 13); the frame, the folded four and National Champion (§ 14's package 1;
  `docs/systems/mod_systems/private_actors.md` § Privileges and Liabilities, play-test items 810 to 829); Council Seat,
  Patronage Appointments and Guaranteed Procurement (package 2, items 830 to 845); the negotiated mode, its charge and
  the conversion event, Special Oversight and Golden Share (package 3, items 846 to 861); Compulsory IP Licensing and
  the media pair (package 4, items 862 to 875, the self-check `pv_movement_sum`); the overmighty line (package 5,
  items 876 to 885, the run beside F7 item 885). The grant picker (§ 11) is built as its own design,
  `docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md` (play-test items 913 to 926): a grid of tiles on the
  card, each opening a popup with what the grant does under our laws and its buttons. Package 2's choices where this spec left them open: the shared grant is two
  rows of the table (`seat`, `pat`); the contract's payments reach the firm's Funds as relief income and the relief
  line's cap room; the law prices the contract's authority, not its sum; a contract is half a relief line's size, since
  it has no end; revoking patronage costs the organization's own group; patronage lapses at a ban; the AI's
  procurement goes to the war industry (a new sector feature, `military`) while at war or under the Ministry of War.
  Package 3's: Special Oversight is two rows (`ovs` a firm's, `ovo` an organization's), the mode a flag on the actor
  (`te_pa_pv_<id>_neg`); oversight's authority upkeep is charged only while imposed; the yearly charge is 8 Favor; the
  government is asked through one event a month, te_pa.480, whose default and the AI's answer is to let the agreement
  lapse; the exposure term ramps over a year and counts as the larger of it and an inquiry's; Golden Share takes a
  fifth of the quarter's earnings outside the cartel's rents by the Levy's route, and ends under the laws that end a
  contract; a covert oversight's roll is the organization's exposure chance; the AI imposes oversight last in its
  chain and agrees none. Package 4's: the media pair is two rows (`media`, `thr`), exclusive through their gates, the
  modifiers laid by one ladder from the organization's quarter and at once by each button; the technology steps scale
  the attraction alone; licensing's authority is charged only while coerced, priced by the laws, and the Industrialists
  resent it only then; licensing's research factor gives way to an open IP law's; a covert throttling rolls as covert
  oversight does, into the same scandal, renamed Covert Measures Exposed; the AI grants none of the three. Package
  5's: a firm's extra Grievance is half its Entrenchment rounded, on a refused petition and on any revocation; the
  clout is a term of the open body's ceiling, which the locals inherit, and of the yearly Connections; the far end of
  a Demand's ladder is the farthest rung its ideology does not oppose and its country can move to, re-read each turn;
  counter-polarization's multiplier sums E less 2 over every overmighty organization a movement opposes, capped at 3
  in quarter steps; its ledger line goes on the rival's own line when the rival is an organization and else on the
  overmighty organization's; the notice fires once a game for each movement. Every
  figure is a first guess, marked "illustrative" where it is only there to show a shape.
- **Written against:** `main` at `8819155`.
- **Input:** a proposal drafted in another session on 2026-12-07 (standing grants on the MEIOU and EU4 estates'
  model, a shared chassis, examples and a later roster), and the owner's review of it the same day. That review set
  three of the changes from the proposal: law pricing and era names stay on every grant, since each is a few lines
  (§ 6); the four existing grants come under the frame's storage and revocation cost (§ 4.4); and the concession
  payment's name changes so the frame can have the word "privilege" (§ 13). A later answer the same day defined the
  posture, and the effects of Favored that give a legal standing move to a grant, National Champion (§ 4.5). A review
  of this spec the same day, with the owner's answers, capped tenure's part in Entrenchment (§ 5.2), put the
  conversion of a negotiated liability to the player (§ 5.6), based Golden Share and the Levy on the firm's rate
  (§ 4.4, § 7.2), and gave an AI government a finite line for acting against a firm it Favors (§ 4.5).
- **Builds on:**
  - Private Actors (`docs/systems/mod_systems/private_actors.md`): § The State's Actions, § Favor, § Organizations;
  - the chassis (`docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md`), whose kind dispatch
    (`te_pa_is_ma`) lets one grant serve firms and organizations;
  - F3 as built in wave 1: Favor's resting level of 20 and its ten-year grace.
- **Marks:** "(owner, date)" is the owner's decision; "(call N)" is mine, listed in § 15 for the owner to check.

## Contents

| § | Section |
|---|---|
| 1 | Why |
| 2 | Engine facts |
| 3 | What exists, and what not to double |
| 4 | The frame |
| 5 | What a grant costs, and the price of stacking them |
| 6 | Laws and eras |
| 7 | The grants |
| 8 | The overmighty actor |
| 9 | F3's passive bonus |
| 10 | AI governments |
| 11 | Display |
| 12 | The rule, a revolution, cost |
| 13 | Renaming the concession payment |
| 14 | Build packages |
| 15 | Decisions for the owner |
| 16 | Left to the builders |

## 1. Why

The owner's note (feedback doc § F2) asks for privileges on the MEIOU and EU4 model: **standing grants** to firms and
organizations, not one-off requests, and **liabilities** the government imposes on them. What a privilege may cost
the government, by the owner's clarification:

- upkeep in money, authority or Favor;
- an actor that grows stronger and harder to restrain (EU4's estate influence);
- opposition from interest groups or movements hostile to the actor;
- a limited number of slots, as a soft cap.

Not every grant carries every cost, and the trade can run either way: "one could imagine having an ongoing favor cost
in exchange for weakening an actor. Or vice versa." For organizations the owner wants levers beyond vanilla's
bolster and suppress and the mod's present buttons: "political patronage, amplifying their message, or other such
actions the government could take."

The feedback doc left four questions open. This spec's answers:

| Question | Answer |
|---|---|
| Does the frame take in the existing standing grants? | Yes: their storage, their place on the page and their revocation cost. Their mechanics stay as they are (§ 4.4) |
| Does a privilege change only numbers, or what the actor wants and does? | Both. Each grant names its behavioral hooks (§ 7), and stacking grants changes how the actor behaves (§ 8) |
| How do AI governments grant and revoke? | By score rules with hysteresis, more cautiously than a player (§ 10) |
| Which grants can other countries see? | All but covert ones (§ 6.2, § 11) |

F3 deferred two things to this design: a resting level set by the relationship, and a passive bonus from the balance
so unspent Favor isn't wasted. Grants set the first (§ 5.4). The second is a Boldness term (§ 9).

**Two boundaries** keep the frame from doubling what exists.

- **Standing arrangements, not postures or one-off actions.** The posture (Favored, Tolerated, Restrained) is the
  government's attitude in the many small decisions it makes about the actor (owner, 2026-12-07). It is free and
  general, and drives petition defaults, Standing Orders and the actor's access. One-off actions (Inquiry, Bring Suit,
  Audit, Send Troops, Arbitrate) stay discrete, and a relief line stays a timed rescue. A grant is a specific, paid,
  revocable arrangement that sits between them (§ 4.5).
- **One actor, not the whole country.** Laws set country-wide rules: Human Labor Quotas, Prudential Banking, Donation
  Limits, Open Government. A grant treats one actor differently: it gives it a finite role in the state, bends a
  general law for it, or restrains it alone. An organization is a specific body with leaders, holdings and the
  standing to bargain, where its movement is a broad current of opinion. A grant targets the organization, and
  spills onto its movement only through the organization's own reach (§ 7.2, grant 6).

## 2. Engine facts

The design rests on these. An unverified one ships behind a `TE_SELF_CHECK` line or a play-test item, per `CLAUDE.md`
§ In-game checks.

### 2.1 Read in the files or in a game

| # | Fact | Where read |
|---|---|---|
| E1 | No effect grants or revokes a vanilla charter, and no trigger reads one. Monopolies are the exception (`add_company_monopoly`, `company_has_monopoly`) | feedback doc § F2; `docs/vanilla/vanilla_economy_reference.md`, the charters paragraph |
| E2 | `add_modifier` takes a political movement scope. The mod already applies two untimed movement modifiers from script, each refreshed at the quarter from a month stamp: Rally's `te_pa_org_rally` (`political_movement_pop_attraction_mult` +0.10) and the ban's `te_pa_org_backlash` (`political_movement_radicalism_add` +0.05) | `docs/engine/effects_summary.txt`; `common/static_modifiers/te_pa_modifiers.txt`; `te_pa_osa_effects.txt` |
| E3 | `country_authority_cost_add` (a positive figure takes authority), `country_bureaucracy_cost_add`, `country_legitimacy_base_add` and `country_expenses_add` are registered. `te_pa_suit_pressure` is the pattern for an aggregated cost: one country modifier at unit value, its multiplier the sum, removed and re-added by one refresh effect | `vanilla_parsed/common/modifier_types.json`; `te_pa_actions_effects.txt`, the refresh of `te_pa_suit_pressure` |
| E4 | A script-only modifier type that a law carries shows in the law's tooltip, and script reads the country's sum. A type is a few lines and a loc pair, and each law that carries it adds one line | `common/modifier_type_definitions/te_pa_favor_modifier_types.txt` (`country_firm_favor_price_mult`); the court's `country_firm_connections_in_court_mult` |
| E5 | `building_<type>_throughput_add` acts on a building type, not on one company's buildings. The laboratory's edge is a country modifier, and its line says it counts across the whole country | `private_actors.md` § The State Card |
| E6 | Vanilla applies `building_company_government_dividends_add` only from laws and production methods. Whether it does anything on one company's headquarters at runtime is unread | `vanilla_parsed/common/laws.json`, `pms.json` |
| E7 | The engine has no era trigger. The cheap reading is `has_technology_researched` | `scripting_best_practices.md` § "There Is No 'Current Era' Trigger" |
| E8 | A timed variable on a container never counts down. Every Private Actors record stores a month (`te_history_month_index`) and compares, and the rule's resume shifts the stamps by the months off (`te_pa_month_shift`) | `scripting_best_practices.md`, the container lesson; `te_pa_resume` |
| E9 | A revolution's winner inherits the loser's variables, but no modifiers and no lists. A firm's variables move with its company. An organization's record is mirrored on the country (`MA_MIRROR_FIELDS`) and restored onto the winner's movement | `CLAUDE.md`; `private_actors.md` § The Movement Host |
| E10 | The Levy on Rents moves money from firm to treasury in script: `te_pa_spend_funds` (`USE = other`) and then `add_treasury` with the sum the spend took | `te_pa_actions_effects.txt`, `te_pa_levy_quarter` |

### 2.2 Not yet read

| # | Assumption | Check | If it fails |
|---|---|---|---|
| U1 | A movement modifier carrying a negative `political_movement_pop_attraction_mult` slows the movement's growth, as Rally's positive one is meant to speed it | A play-test item beside Rally's: a throttled movement's support against its trend before the grant | Throttling works through the organization alone: its ceiling and dues (§ 7.2, grant 6) |
| U2 | Several standing grants' modifiers on one movement (Media Access, Rally, the backlash, a rival's counter-polarization) add up as a sum, as country modifiers do | `TE_SELF_CHECK OK\|BROKEN pv_movement_sum`, once a game, the first time a movement holds two of them: reads `modifier:political_movement_pop_attraction_mult` or `_radicalism_add` on it against the sum of what was applied | Hold each movement to one of the frame's modifiers at a time, with the larger counting |

The frame avoids E6: Golden Share takes its money by E10's route (§ 7.2, grant 5). It also avoids the unread
question of a negative `add_modifier` multiplier (the friction spec's U4). A grant that lowers something gets its own
static modifier with a negative unit value, applied at a positive multiplier.

## 3. What exists, and what not to double

### 3.1 To reuse

- **The kind dispatch** (`te_pa_is_ma`): a shared grant branches once, firm or organization, so no company-only token
  reaches a movement's path.
- **The aggregated cost** (E3): `te_pa_suit_pressure`'s single country modifier and refresh effect, and Favor's scandal
  (`te_pa_fv_scandal_refresh`) for a timed legitimacy cost kept as an end month.
- **The interest-group cost ladder:** `te_pa_sa_backers_apply`, whose literal multipliers survive the saved scope that
  sized them.
- **The strikebreaking law tiers:** `te_pa_sb_open_law`, `te_pa_sb_secret_law` and `te_pa_sb_barred_law`
  (`te_pa_workforce_triggers.txt`), the model for a grant's overt, covert and barred tiers (§ 6.2).
- **The exposure pipeline:** a firm's `te_pa_expose_hook_value` and an organization's exposure, which a covert grant
  and Special Oversight both feed.
- **The term lists the tests pin:** Boldness's terms (`te_pa_bd_<term>`, written by `te_pa_bd_write`), militancy's
  (`ORG_MIL_TERMS`), and the holdings' ceiling terms (`te_pa_ct_terms_<h>`, `ORG_CEILING_TERMS`). A grant's effect on
  any of these is a term in the existing list, so it shows in the existing breakdown.
- **The generated tables:** `scripts/generators/private_actors_config.py` and `gen_private_actors.py`, which already
  generate dispatch from `ORG_MIL_TERMS` and `MA_MIRROR_FIELDS`. The grants' table (§ 4.2) is one more.

### 3.2 Not to double

- **The Favored posture already does part of what a Council Seat does.** It gives Connections ×1.5 and Favor +1 a
  year below the resting level. AI governments never act against a Favored firm, and its research comes first. The
  seat's effects (§ 7.2, grant 1) are the ones a posture doesn't give.
- **Recognition already lowers militancy:** the `recog` term, −15. Patronage Appointments add a separate term
  (`grant`, § 5.2), so the two stack visibly rather than one replacing the other.
- **Organizations' Favor already lowers militancy:** `te_pa_ml_favor_value`, −Favor ÷ 10, at most −10. That is F3's
  passive bonus for organizations, already built. § 9 gives firms the same.
- **An Inquiry already raises exposure** by 30 for a year. Special Oversight doesn't stack on it: the larger of the two
  counts (call 14).

### 3.3 The word "privilege"

The mod already uses the word for the money a host pays a foreign firm's concession: `concept_te_pa_privilege`, the
"Concession Privileges" budget line (`te_pa_cn_host_privileges`), and "Pays for Itself". In ordinary English, a
privilege is a right or an exemption, not a payment. The budget line's own description says the host pays "for the
exemptions and exclusive rights we grant them". Vanilla's trade privileges use the word in the rights sense too. § 13
renames the payment so the frame can use the word as the owner did.

## 4. The frame

### 4.1 Privileges and liabilities

A **grant** is one standing arrangement between the government and one actor: a **privilege** that favors the actor, or
a **liability** that restrains it. The player reads and manages all of an actor's grants on one card of its page
(§ 11).

A grant is **shared**, one mechanic with an effect and a name for each kind of actor, or **kind-specific**. A shared
grant is written once and dispatched by kind, so a later kind of actor (an NGO, a religious order, a federal state)
gets it by adding a branch.

### 4.2 A grant's parts

Each grant is one row of a table in `private_actors_config.py` (`PV_GRANTS`), and the generator writes the dispatch
from it (call 2):

| Field | What it holds |
|---|---|
| `id` | A short token: `seat`, `watch`, `proc`, `iplic`, `gold`, `media`, `throttle`, `champ`, and the four folded ones |
| `kinds` | Firm, organization, or both |
| `side` | Privilege or liability |
| `var` | The variable on the actor that holds it: `te_pa_pv_<id>` for a new grant, its own for a folded one (§ 4.4) |
| `weight` | Its size, read by Entrenchment or Burden (§ 5.2, § 5.3): 1 for most, 2 for the largest |
| `upkeep` | Its axes and base amounts: authority, bureaucracy, treasury or legitimacy |
| `modes` | For a liability: negotiated, coerced or both (§ 5.6) |
| `grant`, `end` | The effects that start and end it. A folded grant names its existing effects |
| `revoke` | Its revocation cost at tenure 0: Grievance, Favor, an interest group's approval (§ 5.5) |
| `gates` | Its hard gates: triggers on the actor and the country |
| `tiers` | Its overt, covert and barred law triggers, where it has them (§ 6.2) |
| `names` | Its names for each kind, by era (§ 6.3) |

A test holds the table to the script: every `var` is set only by its `grant` effect and removed only by its `end`, and
every organization grant's `var` is in `MA_MIRROR_FIELDS`.

### 4.3 Storage

A grant held is a variable on the actor whose value is the month it began: `te_pa_pv_<id> = te_history_month_index`
(E8). Its age is the month now less that stamp. The rule's resume shifts the stamp by the months off, so tenure pauses
while the rule is off. A firm's stamps move with its company to a revolution's winner. An organization's go in its
mirror, so they survive a disbandment that the record outlives, and a civil war (E9).

A negotiated liability also holds `te_pa_pv_<id>_neg` = 1 (§ 5.6). A covert one holds nothing extra: whether it is
covert is read from the law in force each time (§ 6.2).

### 4.4 The four existing grants

| Existing | In the frame | Its variable now | Change |
|---|---|---|---|
| Grant a Charter | Monopoly Charter, a firm privilege, weight 2 | `te_pa_charter` = 1 | Store the month |
| Levy on Rents | Cartel Rent Levy, a firm liability, coerced, weight 1 | `te_pa_levy` = 1 | Store the month |
| Recognize / Revoke | Legal Recognition, an organization privilege, weight 1 | `te_pa_org_recog` = the month | None |
| Ban It / Lift the Ban | Proscription, an organization liability, coerced, weight 2 | `te_pa_org_banned` = the month | None |

**The frame reads each one's own variable.** It keeps no second record of its own. With a second record, every path
that ends a grant would also have to clear the frame's copy:

- a charter ended by a law that forbids monopolies, or at the end of its grandfathered ten years;
- the levy, when the cartel stops being lawful or proven;
- recognition, when a ban lapses it;
- either kind, when the firm is disbanded, at a revolution, or at a mirror restore.

Missing one would leave a grant on the card, still charging upkeep, after it had gone. Recognize and Ban already store
the month, which is this frame's convention. Charter and Levy store 1, and all 24 readers test them with
`has_variable` and none compares the value, so they can store the month with nothing else changing. Both stamps join
the ones the resume shifts, and `test_rule_off_teardown.py`'s `KEPT_ACROSS_RULE_OFF` names them.

**What the frame takes over:**

- Their place on the page: the grants card (§ 11). Their buttons move there.
- Their weight in Entrenchment or Burden (§ 5.2, § 5.3).
- Their revocation cost (§ 5.5). Each row's base is today's cost at tenure 0, so a fresh revocation costs what it does
  now (call 3):
  - Revoke Recognition: Grievance +2, Favor −30;
  - Lift the Ban: Favor +10 once in ten years, as now;
  - Lift the Levy: nothing, as now;
  - revoking a Charter: new. Today only a law that forbids monopolies ends one (`te_pa_charter_end`, lines 255 and
    257), so the frame adds a Revoke button calling the same effect with a ledger line of its own, at a privilege's
    revocation cost with weight 2 (§ 5.5). That effect already clears the grandfathering's stamp (`te_pa_ch_until`)
    and removes the engine's monopoly (`te_pa_gen_charter_remove`), so a grandfathered charter is revoked the same
    way.

**What stays as it is:** the charter's grandfathering event and its ten years (issue #2202); the ban's floor at
Underground, its backlash and its legitimacy by speech law; the levy's quarter, but for its base (below); recognition's
militancy term and its Favor earned on granting. None of these is re-plumbed.

**One change to a folded grant: the Levy's base** (call 28). The Levy takes half the rents in what the firm kept back
that quarter (`te_pa_levy_quarter_value` reads `te_pa_v_rent_q`). A firm at its Funds capacity keeps nothing back, so a
cartel there pays no Levy, though imposing it cost Grievance, Favor and approval. The Levy takes instead half of a
quarter's rents at the firm's rate: `te_pa_funds_year_firm` ÷ 4 × (factor − 1) ÷ factor × 0.5, the factor being
`te_pa_cartel_funds_factor`, held to its Funds. Below the cap that is the sum it takes now. At the cap the firm keeps
back the next quarter to refill, so the money still leaves the investment pool, as it does below the cap. Golden
Share takes the rest of the rate the same way (§ 7.2, grant 5).

### 4.5 Posture and grants

**What a posture is** (owner, 2026-12-07): the government's attitude toward the actor across the many small decisions
it makes about it. Which permits move and which stall, whose calls are returned, how thorough an inspection is, how a
petition is answered when no one decides it by hand. Favored, Tolerated and Restrained are three such attitudes. A
posture is free, instant and reversible, and most of what it does builds up at a rate, as small decisions do. A grant is
paid, stamped and dear to undo.

**The rule between them.** Anything that changes an actor's legal standing, or gives it a defined role in the state, is
a grant. Anything that is discretion within the rules is the posture.

**What already fits.** Checked against all of the posture's readers, in about 30 files:

- **Access and goodwill:** Connections ×1.5 while Favored and ×0.5 while Restrained; Favor +1 a year below the resting
  level for a Favored actor; a point of Grievance every five years for a Restrained one.
- **Officials' discretion:**
  - the holdings' ceilings, ± the posture's term;
  - a Restrained organization's exposure, and a Restrained firm's dearer routine moves abroad;
  - under Censorship, a Restrained firm's press closed at no cost;
  - Arbitrate free for a Favored firm.
- **What the routine machinery points at:**
  - the default answer to every petition;
  - whom Oversight watches and the Bring Suits order skips;
  - how far a firm's prices must rise before an AI government acts against it (below: no longer never, for a Favored
    firm);
  - a Favored firm may ask for relief while small, and petition for a charter with a weaker cartel.
- **Being seen with the actor:** a Favored firm's bloodshed, or a Favored organization's attack, is blamed on the
  government.
- **The actor's side of the relationship:** a Favored firm aims its laboratory at the country's research and its
  foundation at the least literate state. Compulsory IP Licensing (§ 7.2, grant 4) gets the research result by
  compulsion instead.
- **The firm's stance:** a Favored firm supports Dirigiste Policy (the stance row in `private_actors_config.py`). That
  is the firm's expectation of how it would fare, not a status, so it stays on the posture (call 25). A champion
  counts as Favored in that row, so a player's Restrained champion doesn't oppose the law that makes its cartel
  lawful. The row's reason, "A cartel legal for a Favored firm only", is rewritten to name the champion.

**What moves to a grant.** Two effects of Favored give a firm a legal standing. They are also where the free toggle
already needs workarounds: proof by grant and Ease the Cartel's price both leave the posture out, since toggling
Favored across a quarter would prove any cartel without the roll (`private_actors.md` § The Trust, review of
2026-12-02).

| Effect of Favored now | Read in | After |
|---|---|---|
| Under Dirigiste Policy its cartel is lawful, and so Dominance weighs more at its turn (`private_actors.md` § Goals, "Dominance and the antitrust law") | `te_pa_cartel_lawful` (`te_pa_trust_triggers.txt`); `CARTEL_OUTLAWING`'s `"unfavored"` | The National Champion grant |
| Under National Champion Exemption its cartel can't be sued | `te_pa_cartel_immune` | The National Champion grant |

Both become **National Champion** (§ 7.2, grant 7), and the workarounds go. Under Dirigiste Policy a champion's cartel is
proven by its grant, as a charter's is (`te_pa_cartel_proven_by_grant`), and Ease the Cartel prices a cartel as lawful
only where it is (`te_pa_fv_ease_priced_lawful`).

**A suit is not a small decision** (the owner's question, 2026-12-07: should a Favored firm escape suits?). Bringing
one is a single public act of the government, with its own cost and a court case. So the posture may change how
readily the machinery brings one, never whether the government can. The script reads the posture in three places:

| Where | Favored now | After |
|---|---|---|
| Bring Suit by hand (`te_pa_sa_suable`) | Not read: a player can sue a Favored firm | As now |
| The Bring Suits order (`te_pa_ord_sues`) | Skips Favored firms | As now: an order is routine left to officials, and the player can still sue by hand |
| An AI government's quarterly action (`te_pa_sa_ai_target`, `te_pa_sa_ai_price_line`) | Never: a price line of 1000, against 0.15 for a Restrained firm and 0.3 for a Tolerated one | A finite line, 0.6 (illustrative), for the political cost of turning on a friend; an inquiry, an audit or a suit, never the Levy (call 27) |

A Favored firm's case is not made weaker in court, though officials gathering evidence less carefully would fit the
definition. The posture switches at no cost, so a player would switch to Tolerated before suing. The legal bar on a
suit, National Champion Exemption's immunity, moves to the grant (above).

**A smaller change: a Favored rival.** Today an actor's Standing falls 2 a quarter while the government Favors a firm
in the same sector (`te_pa_favored_rival_quarter`) or an organization of the other side
(`te_pa_orgv_favored_rival_quarter`). Standing is the public's regard, which how the government treats a competitor
doesn't move. As an attitude, the loss is in access: officials' attention goes to the favored rival. So the same 2 a
quarter (illustrative) comes off Connections instead (call 24), through `te_pa_conn_set` with a cause of its own.

**Switching stays instant** (call 26). In reality an attitude would take time to filter down. But nearly everything the
posture does builds at a rate, and once National Champion takes the legal effects, only one reading of consequence
happens at a single moment: an organization's exposure at its yearly roll. If the play-test shows players Restraining
an organization just before its roll, that term ramps as Special Oversight's does (§ 5.5).

**Posture and grants are independent.** A player may hold a liability on a Favored firm or grant a privilege to a
Restrained one. AI governments are held to the coherent pairs (§ 10).

## 5. What a grant costs, and the price of stacking them

### 5.1 Upkeep

Each grant carries **flat upkeep** on its own axes, adjusted by the laws in force (§ 6.1). There are **no slots** and
no multiplier for a second or third grant on the same actor (call 4). The cap across the country is the upkeep
itself: authority and bureaucracy are limited capacities, and the treasury is the treasury.

The costs of all grants in a country are summed into one untimed country modifier for each axis. Each has a unit value,
its multiplier is the sum, and one refresh effect removes and re-adds them all. That effect is called at each grant
and revocation and at the country's monthly pulse, as with `te_pa_suit_pressure` (E3):

| Modifier | Carries | Unit |
|---|---|---|
| `te_pa_pv_auth` | `country_authority_cost_add` = 1 | one authority |
| `te_pa_pv_bur` | `country_bureaucracy_cost_add` = 1 | one bureaucracy |
| `te_pa_pv_exp` | `country_expenses_add` = 1 | £1 a week; a budget line of its own, "Privileges", in `gen_budget_breakdown.py`'s `SOURCES` (`test_budget_breakdown.py` fails on an expense modifier left out) |
| `te_pa_pv_legit` | `country_legitimacy_base_add` = −1 | one legitimacy |

A revolution's winner gets them back at its next pulse, from the stamps it inherited (E9). Hostile interest groups'
approval is handled the same way: one untimed modifier per resentful group, `te_pa_pv_resented`, its multiplier the
summed weight of the grants it resents (§ 7).

### 5.2 Entrenchment: what privileges build

Each actor has one figure, **Entrenchment** (E), the sum over its privileges of weight × tenure factor (call 5):

- the tenure factor rises from 1 at grant to 1.25 at 15 years, in a straight line (illustrative);
- liabilities add nothing to E.

**No one grant crosses the line alone, however old** (call 5). The largest weighs 2, so it tops out at E = 2.5, and two
grants of weight 1 do the same. Two large grants reach the line (`te_pa_pv_line`, the one place its figure lives; 4 since
2026-12-08, 3 before) on the day they are held, which is what § 8 means by many. A large grant with a small one, or any
three small ones, no longer do, and an organization, whose three privileges all weigh 1, tops out at 3.75 and never does. At 1.5, the first draft's figure, a single charter crossed the line at 15 years,
and so did an organization's Recognition with Patronage. A test holds the figures to the rule: the largest weight ×
the factor's top, and twice the smallest × the top, both below the line. Revocation's tenure factor is separate, up to
2 (§ 5.5): time makes an arrangement dear to undo more than it makes the actor bold.

E is what the owner's "harder to restrain" reads. It works for any kind of actor, organizations get no new currency,
and the grants card prints it with its breakdown. What reads it:

| Reader | Firm | Organization |
|---|---|---|
| A convex term | Boldness, `te_pa_bd_entr` (§ 8.1) | Clout: the `org` and locals ceilings, Connections inflow (§ 8.2) |
| Favor's resting level, concave | § 5.4 | § 5.4 |
| Favor's request prices | + E × 0.1 to `against` (illustrative) | the same, on its requests |
| Revocation fallout | × (1 + E ÷ 4) (illustrative) | the same |
| Past the line (`te_pa_pv_line`, illustrative) | § 8.1 | § 8.2, counter-polarization |

The convex Boldness term, by E (illustrative, the proposal's figures, linear between):

| E | 0 | 1 | 2 | 3 | 4 or more |
|---|---|---|---|---|---|
| Boldness | 0 | +5 | +15 | +35 | +65 |

Boldness is a base of 40 plus its signed terms, held to 0–100 (`te_pa_protect_values.txt`). An actor with one
privilege is a useful partner. At three or four, the existing readers of Boldness take over: at 55 the firm refuses a
Rescue's terms, and by 100 the deterrent on an unlawful cartel (`te_pa_w_dom_timid_value`) is gone.

### 5.3 Burden: what coerced liabilities build

**Burden** (B) is the same sum over the actor's **coerced** liabilities, weight alone with no tenure factor. A
negotiated liability adds nothing to B: its cost is Favor (§ 5.6). B is convex the other way:

- **Firms:** Grievance each year at the turn, by B: 0.2, 0.6, 1.4, 2.5 for B = 1 to 4 (illustrative). One liability
  adds about what a Restrained posture does. Four push the firm toward secret money, captured regulators and harsh
  strikebreaking, through Boldness's Grievance term (8 a point).
- **Organizations:** a militancy term, `burden` in `ORG_MIL_TERMS`, by B: +3, +8, +18, +30 (illustrative).
  Proscription's weight of 2 counts here, so a banned organization under more liabilities climbs toward Armed.

### 5.4 Favor: the resting level, the drift and request prices

F3 set a fixed resting level of 20, above which Favor fades (owner, 2026-12-07). Privileges raise it, by a concave
function of E (illustrative):

| E | 0 | 1 | 2 | 3 | 4 or more |
|---|---|---|---|---|---|
| Resting level | 20 | 35 | 42 | 44 | 44 |

A fourth grant raises it by nothing (call 7). The owner might want it to lower the resting level instead, on the
grounds that the actor now takes favors as its due.

**Raising the resting level alone gives nothing.** Today Favor at or below the resting level never fades, but only a
Favored actor's point a year pulls it up. A privilege that lifts the level from 20 to 35 would only protect Favor the
player had already earned. So an actor with any privilege drifts toward its resting level, and the Favored posture's
point reads the same level (call 8). The two add: a Favored actor with a privilege gains its point and the drift,
since posture and grants are independent (§ 4.5). The drift runs inside `te_pa_fv_quiet`, so it never restarts the
grace.

**The drift is a share of the gap** (issue #2455, the owner, 2026-12-08: "about 5%"), `te_pa_pv_fv_drift` of the gap to
the resting level each year, not a flat point. A second privilege at first drifted no faster, it only raised the level,
and covering 40 points took about 40 years. As a share, a higher level, which more Entrenchment gives, is also a bigger
gap and a faster climb, with no rule of its own: a gap of 40 gains 2 a year, a gap of 10 half a point, and the share of a
gap never carries it past the level. It is still slow on purpose: a fast drift would make a privilege a tap that refills
Favor after every request. Favored's point stays a point (the owner's choice), and the drift still needs a privilege.

**The page shows the level** (issue #2455): the Favor section of a firm's and of an organization's page prints *Rests
At* beside the figures, with a hover that says what Entrenchment has done to it. The Favor hover and the concepts name
the drift.

**Request prices** rise with E (§ 5.2): an overmighty actor no longer needs the government's goodwill and won't bend
cheaply. The term joins the request's `against` count beside Grievance's.

### 5.5 Granting, imposing and revoking

- **Granting a privilege** earns the actor's Favor at once (issue #2455, the owner, 2026-12-08: "a short-term benefit, a
  long-term cost": revoking is dear, so a grant is semi-permanent and its immediate benefit should be significant): its
  weight × `te_pa_pv_grant_favor` (10), so 20 for a weight-2 grant and 10 for a weight-1 grant
  (`te_pa_gen_pv_gfv_<id>`). Once in ten years a grant an actor (`te_pa_pv_<id>_fv_month`, as the charter's
  `te_pa_fv_charter_month`), so granting, revoking and granting again pays nothing more; a revocation costs more than
  a grant pays (Favor −30 or −20 at its least), so making and revoking one never gains. It is earned Favor, so it
  restarts the fade's grace. The Charter and Recognize keep their own rules (15 once in ten years each). Its hostile
  groups' resentment and its first month of upkeep come at once.
- **Imposing a coerced liability** costs, at once, Grievance +1 for a firm or militancy +5 for an organization
  (illustrative), Favor −5 (Favor's hostile action), and the executive's group's approval at `te_pa_sa_cost`'s scale.
  The Levy and the Ban keep their own costs, which are already of this kind.
- **Revoking a privilege** costs its row's base (§ 4.2) × its tenure factor for revocation, which rises from 1 at
  grant to 2 at 15 years (illustrative, the proposal's), × (1 + E ÷ 4) (§ 5.2). Grievance, the Favor loss and the
  group's approval all scale this way, the approval through `te_pa_sa_backers_apply`'s ladder of literal multipliers.
  A quick correction is cheap, and undoing an old, central arrangement is dear.
- **Lifting a liability** costs nothing, except as its row says (Lift the Ban's Favor is a gain).
- **A law that bars a grant** (§ 6.2) ends it when the law comes into force, with no revocation cost, a notice and a
  ledger line: the law did it, as "the law applies to all" does for charters (call 15). The Monopoly Charter keeps
  #2202's event and its choice to grandfather.

There is **no lock-in** on any liability (call 11). The Levy needs none: imposing it already costs Grievance, Favor
and approval, and there is no roll to time it against. Special Oversight's effect is read at the yearly exposure roll,
so it **ramps** instead. Its exposure term rises from 0 to full over its first twelve months, read from the stamp.
Switching it on just before a roll buys nothing, and nothing is ever locked.

### 5.6 Negotiated and coerced liabilities

A liability that can be either (`modes` both) is chosen at imposition:

- **Negotiated:** the actor accepts it. Imposing it costs no Grievance or militancy. Each year at the actor's turn
  the government pays a Favor charge (illustrative: 8, Special Oversight), through `te_pa_favor_set` as spent, inside
  `te_pa_fv_quiet`, so it doesn't restart the grace (call 29). The owner ruled that Favored's automatic yearly point
  runs quiet (2026-12-07), and this charge is the same kind of yearly flow. It adds nothing to Burden.
- **Coerced:** imposed against the actor. It costs § 5.5's imposition, adds its weight to Burden, and its upkeep is
  authority.

When the actor's Favor won't cover next year's charge, a notice says so a year ahead. At the charge, **an event asks**
(call 10):

- **Enforce It** converts the liability to coerced, with § 5.5's costs, shown on the option;
- **Let It Lapse** ends it at no cost. It is the `default_option`, so an event left unanswered costs nothing the
  player didn't choose.

Either answer gets a ledger line. Neither makes the player impose the liability again by hand, so the owner's default
on micromanagement holds. Converting without asking, the first draft's rule, would charge authority, approval and
Grievance the player hadn't chosen. Only players hold negotiated liabilities (§ 10), and the event fires once per
imposition, so it is far below F1's line for an event's frequency.

## 6. Laws and eras

### 6.1 Law pricing

Each grant has a script-only modifier type for its upkeep, `country_pv_<id>_cost_mult`, carried by the laws and
institutions that make it cheaper or dearer, one line each (E4). Where a grant's cost under some laws is legitimacy,
as with Patronage under elected bureaucrats, it has a second type, `country_pv_<id>_legit_add`. The law's tooltip then
says what it does to the grant, where the player decides.

The law lists in § 7 are the proposal's, to be checked against the law data when built. Some name institutions (the
Ministry of War, Commerce, Science), which carry modifiers the same way.

### 6.2 Overt, covert, barred

Grants that are politically sensitive use the strikebreaking ladder (§ 3.1). Each has three triggers, built like
`te_pa_sb_open_law`, `_secret_law` and `_barred_law`:

- **Overt** under permissive or authoritarian laws: a public grant, cheaper there.
- **Covert** under liberal laws: the grant still works, but it rolls for exposure each year at the actor's turn
  through the existing pipeline. Exposed, it costs a five-year legitimacy scandal built as Favor's is (an untimed
  modifier with an end month), and a jump in the actor's Grievance or militancy. The roll's chance is shown before
  granting.
- **Barred** only under a law that removes the thing the grant works through. A barred grant is greyed with the law
  named, and one in force ends (§ 5.5).

A grant moves between tiers when the law changes. Moving into covert starts the rolls; moving out of it stops them.

Hard gates stay only where a grant would make no sense. Examples: no Guaranteed Procurement under Command Economy or
Cooperative Ownership; no Compulsory IP Licensing without private IP protection; no Patronage under Anarchy; no
privilege on a Proscribed organization.

### 6.3 Era names

Each grant has three names for each kind, chosen by technology (E7) through custom localization. The card, the ledger
and the tooltips all read the name. The proposal's names are kept below. Technology is a name change and a scale of
effect strength, not a gate, except for grants that belong to an era (Media Access needs Mass Communication).

**Amended 2026-12-17** (the owner): most grants have one name, six have two; three was more confusing than it was worth. The names in force are `private_actors.md` § Privileges and Liabilities, Names.

**Amended 2026-12-08** (the owner: "make era names generic and regime-neutral", Purveyance Charter → Standing State
Contract → Standing Procurement the example; no crown in a republic, no megaprojects). § 7.2's names below are the
proposal's; the names in force are `te_pa_pv_name_<id>_<1-3>` and `private_actors.md`'s table: Protected Enterprise →
National Champion → Strategic Enterprise; Board of Trade Seat → Sectoral Advisory Board → Policy Council Seat;
Purveyance Charter → Standing State Contract → Standing Procurement; Resident Auditor → Court-Appointed Monitor →
Compliance Telemetry; State Shareholding → Golden Share → Sovereign Equity Stake; Patent Override → Compulsory
License → Open Licensing Mandate; Sinecures and Prefectures → Civil-Service Quotas → Directorate Appointments; Official
Gazette Access → Public Broadcast Access → Platform Priority; Police Surveillance → Watch-List Designation →
Algorithmic Risk Flagging; Stamp-Duty Harassment → Broadcast Exclusion → Shadow-Banning. The same day: Guaranteed
Procurement weighs 1, its revocation a weight-1 grant's; a grant's bureaucracy is a share of one institution level in
its country times the actor's size (`private_actors.md` § Privileges and Liabilities, Upkeep; on 2026-12-09 the owner had every share
multiplied by five: 50% or 100% of a level, a give-back 50% or 75%); and the popup names the group and points
an imposition costs.

## 7. The grants

### 7.1 The four folded grants

As § 4.4. Their effects are today's.

### 7.2 The seven new grants

Figures are illustrative.

**1. Council Seat (firms) / Patronage Appointments (organizations).** A shared privilege, weight 1. The proposal's
Council Seat and Patronage Appointments did nearly the same to an organization (a militancy term, Connections, a higher
resting Favor), so for organizations they are one grant (call 6), named as patronage. The owner asked for patronage by
name. It is distinct from the era-6 Political Patronage decree.

- **Names:** firms, Royal Trade Council → Sectoral Advisory Board → Strategic Resource Directorate; organizations,
  Royal Sinecures and Prefects → Coalition Ministry and Civil-Service Quotas → Technocratic Directorate Appointments.
- **Gates:** not under Anarchy; not on a Proscribed organization.
- **Upkeep:** authority 75 (firms); bureaucracy 20 and authority 50 (organizations). Five times the first draft's 15
  and 10 (issue #2455, the owner: about 5×).
- **Law pricing:**
  - firms are cheaper under Corporate State, Dirigiste Policy, Technocracy, Single-Party State and Neocameralism, and
    dearer under Laissez-Faire and Liquid Democracy;
  - organizations are cheaper under Hereditary or Appointed Bureaucrats, Oligarchy, Autocracy, Single-Party State and
    Corporate State, and cost legitimacy (−3) under Elected Bureaucrats, Open Government, Judicial Supremacy, Liquid
    Democracy and Automated Bureaucracy.
- **Firms:** A Friendly Law's pressure ×0.75, since the firm has a voice where laws are made. Press and foundation
  ceilings +10. Connections inflow +5 a year.
- **Organizations:** militancy `grant` −15. Connections inflow +5 a year. The open body's ceiling +10, and the cells'
  and the wing's −10. On its movement, `te_pa_pv_seat_calm` (radicalism −0.1, untimed, refreshed at the quarter as
  E2's two are). Its group's approval +1 while it holds.
- **Resented by:** firms, the groups hostile to business (`te_pa_gen_ig_business_hostile`); organizations, the
  governing groups whose stance on its Demand is below neutral (Recognize's rule).
- **Revoke:** Grievance 2, Favor −20, its group −2 for five years.

**2. Special Oversight.** A shared liability, weight 1, negotiated or coerced.

- **Names:** firms, Crown Auditor → Antitrust Consent Decree and Monitor → Algorithmic Compliance Telemetry;
  organizations, Police Surveillance Warrant → Foreign-Agent Designation → Civic-Mesh Risk Flagging.
- **Gates:** not on a Proscribed organization.
- **Tiers:**
  - overt under Secret Police, Extraordinary Commission, the Ministry of Intelligence and Security, Antitrust
    Enforcement or the Ministry of Consumer Protection (firms), and Intrusive Surveillance;
  - covert for organizations under Guaranteed Liberties or Strong Privacy Rights;
  - Central Archives, Mass Surveillance and Automated Surveillance make its bureaucracy cheaper.
- **Upkeep:** bureaucracy 20. Negotiated: Favor 8 a year. Coerced: authority 50 and Burden.
- **Firms:** exposure +20 at full, ramped over twelve months (§ 5.5), on the exposure hook; with an Inquiry open, the
  larger counts. The captured regulator's ceiling −15. The open campaign-money cap (`te_pa_cm_cap`) halved.
- **Organizations:** exposure +20 at full, ramped. The cells' ceiling −10.
- **Distinct from** Open Government and Donation Limits, which apply to everyone. This one singles out one actor.

**3. Guaranteed State Procurement.** A firm privilege, weight 2 (1 since 2026-12-08, § 6.3).

- **Names:** Royal Purveyor / Admiralty Coal Contract → Defense and Infrastructure Prime Contractor → Megaproject
  Anchor Tenant.
- **Gates:** not under Command Economy or Cooperative Ownership.
- **Law pricing:** cheaper under Interventionism, Dirigiste Policy, Guilds and Chartered Monopolies, the Ministries of
  War and Commerce, and Supply Chain Management; dearer under Laissez-Faire, Freedom of Contract and Open Government.
- **Upkeep:** a weekly sum scaled by the firm's share of the country's building levels (`te_pa_funds_level_share`) and
  held to a share of GDP, as a relief line's is (`te_pa_relief_values.txt`), in `te_pa_pv_exp`; and authority 25 (5 at
  first, a rounding error beside the sum paid: issue #2455). The share reads the firm's levels as they stand when the
  contract is awarded, since a firm reads them only at its yearly turn and a new firm's contract read 0 a week.
- **Effects:** the same sum, quarterly, credited to the firm's Funds as new money from the state, as a relief line's
  payments are, and raising the Funds cap's room the same way. Survival's and A Protected Market's pressure ×0.5:
  the firm has an assured buyer. It adds no Boldness of its own: its weight of 2 does that through E.
- **No throughput** in the first build (call 12). `building_<type>_throughput_add` would help every firm of the type,
  rivals included (E5).
- **Revoke:** Grievance 3, Favor −30, the executive's group −3 for five years. Cancelling an old prime contract is
  meant to hurt.

**4. Compulsory IP Licensing.** A firm liability, weight 1, negotiated or coerced. It ties into F6's laboratory
research.

- **Names:** Crown Patent Override → Compulsory Pharmaceutical / Semiconductor Licensing → Open-Weights Mandate.
- **Gates:** the firm holds a laboratory (`te_pa_lab` > 0). The country is under Traditional or Strict IP
  Protection (`law_traditional_ip_protection`, `law_strict_ip_protection`). Under No IP Protection, Creative Commons,
  Open Source Innovation or State Intellectual Property it would change nothing.
- **Law pricing:** cheaper at war and under Antitrust Enforcement, the Ministry of Science and National Licensing;
  dearer under Strict IP Protection with Laissez-Faire. Coerced, the Industrialists' approval −1.
- **Upkeep:** coerced, authority 75 and Burden; negotiated, Favor 8 a year.
- **Effects:**
  - the firm's research goes to the country's current technology first (`te_pa_rs_state_first`), and its grant counts
    ×1.25 (`te_pa_rs_steps_value`), the laboratory's quarter grant included;
  - the laboratory's exclusive edge is halved (`te_pa_lab_ip_factor`), and the laboratory and cartel ceilings are −10;
  - A Technical Lead's goal weight ×0.75.

**5. Golden Share.** A firm liability, weight 1, negotiated or coerced. A direct counterpart to the Levy on Rents that
works on any firm, not only a cartel.

- **Names:** Crown Shareholding → State Golden Share → Sovereign Equity Stake.
- **Gates:** not under Command Economy or Cooperative Ownership.
- **Law pricing:** cheaper under Interventionism, Dirigiste Policy and Directed Credit; dearer, with a steep cost,
  under Laissez-Faire and Freedom of Contract.
- **The money, by the Levy's route (E10), not the HQ dividends modifier (E6, call 13):** each quarter a fifth of a
  quarter's earnings at the firm's rate, outside its cartel's rents, moves to the treasury: `te_pa_funds_year_firm` ÷
  `te_pa_cartel_funds_factor` ÷ 4 × 0.2, held to its Funds. `te_pa_spend_funds` takes it from the firm and
  `add_treasury` pays it in.
  - It reads the rate, not what the firm kept back (`te_pa_ret_q`). A firm at its Funds capacity keeps nothing back,
    so it would pay nothing, and those are the richest firms, the ones a player would most want a share of.
  - Below the cap the two sums are the same. At the cap the firm keeps back the next quarter to refill, so the money
    still leaves the investment pool.
  - The Levy takes the rents at the same rate (§ 4.4) and Golden Share the rest, so the two never tax the same money.
- **Upkeep:** bureaucracy 10. Coerced: Burden. Negotiated: Favor 8 a year.
- **Effects:** Boldness −5 of its own (the state can veto at the board). Its defiance abroad is damped the same way.

**6. State Media Access / Targeted Throttling.** A pair of organization grants, each weight 1, mutually exclusive.

- **Names:** Official Gazette License / Stamp-Duty Harassment → Public Broadcast Access / Fairness Exclusion →
  Civic-Mesh Priority / Algorithmic Shadow-Banning.
- **Gates:** Mass Communication researched. Not on a Proscribed organization.
- **Tiers:**
  - overt and cheaper under Censorship, Outlawed Dissent, the Ministries of Propaganda and Thought Control, and
    State-Controlled Internet;
  - under Protected Speech, Right of Assembly, Open Government or Net Neutrality, Throttling is covert, and Media
    Access costs more authority and 2 legitimacy;
  - Mass Media and Social Media scale both effects.
- **Media Access** (a privilege, upkeep authority 50):
  - on its movement, `te_pa_pv_media`: pop attraction +0.10, Rally's figure, untimed and refreshed at the quarter;
  - Standing's anchor +10.
  - Its dues rise through its movement's support. If the organization turns against the government later, the state
    will have subsidized its own opposition.
- **Targeted Throttling** (a liability, coerced, upkeep authority 50 and Burden):
  - on its movement, `te_pa_pv_throttle`: pop attraction −0.10, a static modifier with a negative unit value (U1);
  - the open body's ceiling −10;
  - Burden's militancy, far milder than a ban: it starves the organization of recruits without making martyrs.
- **How this differs from vanilla's Bolster and Suppress:** those act on the movement's ideas across the country.
  These act through one organization, its spokesmen and its outlets, and reach the movement only through it.

**7. National Champion.** A firm privilege, weight 2. It takes over the two effects of Favored that give a legal standing
(§ 4.5). Both laws' own texts already speak of champions: Dirigiste Policy "cultivates national champions", and the
amendment exempts "the nation's largest company" from breakup.

- **Names:** Crown Favorite → National Champion → Sovereign Strategic Enterprise.
- **Gates:** Dirigiste Policy in force, or an antitrust law carrying National Champion Exemption. This is a hard gate,
  since anywhere else the grant does nothing. A law change that leaves neither ends it, at no cost (§ 5.5). Not where
  private ownership has ended.
- **Law pricing:** cheaper under Dirigiste Policy.
- **Upkeep:** authority 75.
- **Effects:**
  - under Dirigiste Policy its cartel is lawful, and proven by the grant as a charter's is. Dominance's weight follows
    lawfulness, as now;
  - under National Champion Exemption its cartel is immune from suit.
- **With a Monopoly Charter:** both may stand. A charter already makes the cartel lawful under every law but those that
  forbid monopolies, so a chartered champion gains only the immunity. No special rule.
- **Resented by:** the Petty Bourgeoisie, as a charter is (`te_pa_charter_resented`), through `te_pa_pv_resented`.
- **How many:** no cap. Each costs its upkeep and its resentment. AI governments name at most two (§ 10).
- **Revoke:** Grievance 3, Favor −30, the executive's group −3 for five years.
- **A save from before the change** (call 22): at the first pulse, a player's firm whose cartel is lawful under
  Dirigiste Policy, or immune under National Champion Exemption, because it is Favored gets the grant. It is stamped
  that month, at no cost, with a ledger line. An AI country chooses by its rule instead (§ 10). Without this, an update
  would end cartels a player had set up on purpose.

### 7.3 The later roster

The proposal's section 4 stays the roster for later waves, unchanged here. Each entry gets a table row and a review
before it is built.

- **Shared:** Fiscal Safe Harbor, Standing Public Funding, Legal Indemnity (overt or covert), Delegated Civic
  Administration, Access to State Intelligence, Foreign-Ties Restriction, Financial Bonding.
- **Firms:** Private Security Charter, Corridor or Spectrum Preemption, Regulatory Self-Governance, Sovereign Credit
  Backstop, Extraterritorial Charter, Public Service Obligation, Media Ownership Bar, Strategic Requisition Readiness.
- **Organizations:** Exclusive Representation, Auxiliary Deputization, Educational and Cultural Mandate, Electoral
  Privileges, Amnesty and Safe-Conduct Charter, Public-Office Bar, Leadership Vetting, Assembly and Uniform
  Restrictions, Geographic Containment.

**Amended 2026-12-08** (the owner: eight privileges and eight liabilities for each kind of actor, built in four waves
after the fixes of #2473). The first wave added four firm privileges, each a table row of `PV_GRANTS` and a pick of
`PV_PICKER`; `private_actors.md` § Privileges and Liabilities holds their figures and hooks.

- **Regulatory Self-Governance** (`rsg`, weight 1; Trade Self-Regulation → Self-Regulatory Body → Industry Code
  Authority). Open where the antitrust law has a regulator, never beside Special Oversight. The captured regulator's
  ceiling +20, and Audit the Regulator can't be used on it. Its upkeep gives bureaucracy back, 50% of a level × size
  (a tenth until 2026-12-09; the owner: "great!"), the one negative upkeep: the country nets the sum and lays the remainder below 0 as its own
  modifier. The groups hostile to business resent it.
- **Extraterritorial Administrative Charter** (`ext`, weight 2; Overseas Company Charter → Extraterritorial
  Concession → Special Economic Zone Charter). Open to a firm with a concession abroad or a country it owns. Its
  concessions' ceilings +20, their Trouble halved, one concession more than its size allows, Boldness +10; 75
  authority. A firm that owns a country holds it from the start (the owner: "We may want to grant this to East India
  and Hudson Bay at the start?"), with no Favor paid, and a save's such firms once by a migration. Vanilla's history
  gives three companies a country: those two and the Russian-American Company (Alaska).
- **Tax Exemption** (`tax`, weight 1; Exemption from Duties → Tax Abatement Agreement → Preferential Tax Ruling). Not
  under Command Economy or Cooperative Ownership. Its Funds grow half as fast again, the treasury paying the extra a
  week on the expenses axis and the firm credited at the quarter, as a contract is; Cheaper Inputs reads no tariff on
  its inputs. The Petty Bourgeoisie resent it (the owner: "money is the central motivator of firms").
- **Limited Liability Charter** (`llc`, weight 1; Limited Liability Charter → Statutory Indemnity → Liability Safe
  Harbor). Not under Command Economy or Cooperative Ownership. Boldness +20, half the wait between concession looks,
  retrenchment half as often; 25 authority. The proposal's court shield for its cartel is dropped (the owner: "Maybe
  remove that and increase boldness even more, or maybe reduce the cooldown for some actions?"), and nobody resents it.

With them came the AI's rule of § 10 (an actor's privileges weigh at most 3 with the new one's). An AI government
grants none of the four yet.

The second wave added four firm liabilities, each restraining what no earlier grant did: the firm's reach abroad, its
prices as a utility, its workforce and its politics. The first three have both modes (8 Favor a year by agreement, 50%
of a level's bureaucracy × size, and 50 authority only while coerced); the bar is imposed only. Their names are the
owner's choices of 2026-12-08, American in spelling ("License").

- **Investment Screening** (`scr`, weight 1; Foreign Trading License → Capital Export Controls → Investment Screening,
  the owner: "I might just do Investment Screening for this last one"). No new concession and no petition for
  protection abroad, its concessions' ceilings −15, Security of Its Assets Abroad's pressure × 0.5. Never beside the
  Extraterritorial Charter.
- **Public Utility Designation** (`util`, weight 1; Common Carrier Obligation → Public Utility Rate Order → Universal
  Service Mandate). Only a firm in infrastructure or power, and not under Laissez-Faire; cheaper under Regulated
  Utilities and Interventionism. Its cartel's ceiling held to 20, Dominance's pressure × 0.5, and by agreement a
  regulated return: Survival's pressure × 0.5 as well.
- **Labor Consent Decree** (`lcd`, weight 1; Factory Inspection Order → Workplace Compliance Monitor, the owner
  dropping the middle name). Not under Command Economy or Cooperative Ownership. No harsh company town (a harsh one
  turns mild at its quarter) and no strikebreaking. The Industrialists resent it imposed.
- **Political Activity Bar** (`pol`, weight 1; Bar on Political Subscriptions → Lobbying Prohibition → Political
  Spending Ban). Imposed only, 50 authority. No campaign money, no petition and no campaign for a law, A Friendly
  Law's pressure × 0.5 (the owner: "Great ideas!"). Never beside a Council Seat. The proposal's "its press pushes no
  law" is dropped: a firm's press works on its rivals' exposure, not on a law.

An AI government imposes none of the four yet.

The third wave (2026-12-09) added five organization privileges, so an organization holds eight: Legal Recognition,
Patronage Appointments, State Media Access and these. Four weigh 2, which puts the line back in an organization's
reach (§ 8.2): two of them reach it the day the second is held. All five pay Favor at weight × 10 and the groups
hostile to the organization's Demand resent each. The owner's answers of 2026-12-09 are quoted.

- **Exclusive Representation** (`excl`, weight 2; Sole Recognized Body → Exclusive Representation → Designated Social
  Partner; the roster's entry). Only for a recognized organization whose group no other recognized organization
  backs. Its open body's ceiling +20, its dues × 1.5, militancy −5. Its rivals are the other organizations backing its
  group ("seems right"): their open bodies' ceilings −15, and none of them can be recognized while it stands. 75
  authority, −25% under Corporatized Unions.
- **Public Funding** (`fund`, weight 1; Grant-in-Aid → State Subsidy → Core Public Funding; the shared roster's
  Standing Public Funding). At Moderate or Militant. The treasury pays half its dues again, a week's share on the
  expenses axis, credited at its quarter as a firm's contract is; militancy −5.
- **Auxiliary Deputization** (`dep`, weight 2; Special Constabulary → Auxiliary Police → Volunteer Security
  Auxiliary; the roster's entry). At Moderate or Militant, not under Anarchy. Its armed wing is open at any stage and
  never secret, its ceiling +20, and its leaders can't be prosecuted. Every other organization's cells and armed wing
  have their ceilings −10 ("I think all others"). 75 authority.
- **Delegated Administration** (`adm`, weight 2; Communal Self-Administration → Delegated Administration → Devolved
  Service Delivery; the shared roster's Delegated Civic Administration). Only for a recognized organization. It gives
  back 75% of a level's bureaucracy ("I think we may want to phrase it as giving bureaucracy rather than negative
  maintenance"), its open body's ceiling +15, Connections +5 a year, Standing +10, militancy −10.
- **Guaranteed Representation** (`rsv`, weight 2; Reserved Seats → Functional Representation → Guaranteed
  Representation; the roster's Electoral Privileges). Not under Anarchy. It counts as in government for its militancy
  and Standing ("I think so"), its group's clout +10%, and half the wait to petition again after a refusal. 75 authority.

An AI government grants none of the five yet.

The fourth wave (2026-12-09) added five organization liabilities, so an organization faces eight: Special Oversight,
Targeted Throttling, the ban and these. Each restrains what no earlier grant did: its people's office, the street, its
money, direct action and its politics. All weigh 1. The first three are imposed only; the injunction and the covenant
have both modes, as the firm liabilities' first three do (8 Favor a year by agreement, 50% of a level's bureaucracy ×
size, and 50 authority only while coerced). None but the freeze can be imposed on a banned organization, and a ban
ends the other four.

- **Public-Office Ban** (`pob`; Disqualification from Office → Public-Office Ban → Security Clearance Denial).
  Imposed only, 50 authority. Its people may hold no office: it counts as shut out of government even while its group
  governs, and its Connections grow a quarter as fast (the owner: "make Connections much lower, not just a little").
  Never beside Patronage Appointments or Guaranteed Representation.
- **Assembly and Uniform Restrictions** (`asm`; Prohibition of Drilling → Political Uniforms Ban → Public Order
  Restrictions, the owner's second set: "let's do this"). Imposed only, 50 authority, 50% more under Right of
  Assembly. No Rally, March or Street Fight; a paramilitary's armed wing stands only once it is Armed, and is as secret
  as another's; its open body's ceiling −10. Never beside Auxiliary Deputization.
- **Asset Freeze** (`frz`; Sequestration of Funds → Asset Freeze → Payment Debanking Order). Imposed only, 50% of a
  level's bureaucracy. Half its dues are withheld and its holdings cost 50% more to build. Never beside Public
  Funding. The one a ban leaves in force.
- **Direct-Action Injunction** (`inj`; Combination Injunction → No-Strike Order → Emergency Action Injunction). No
  Strike, Boycott, Disobedience, Parallel Administration or a concession's Boycott; a parallel administration already
  running serves out its term. By agreement it is a no-strike pledge.
- **Political Neutrality Covenant** (`neu`; Non-Political Charter → Charitable-Status Covenant → Electoral Activity
  Bar). No petition for its Demand or for recognition, and no campaign money: its own Campaign and the government's
  two requests for it. Imposed, its Standing rests 10 lower; an agreement spares it that. Never beside Guaranteed
  Representation.

An AI government imposes none of the five yet.

## 8. The overmighty actor

The owner's cost "the actor growing stronger and harder to restrain" is the frame's real cap. One grant makes a
useful partner, however old (§ 5.2). Many make an actor that uses the state as its instrument. All of it reads E
(§ 5.2).

### 8.1 Firms

Below the line, E acts through what already exists: Boldness (§ 5.2), request prices, revocation fallout. Past the
line (E ≥ `te_pa_pv_line`):

- **Its petitions stop deferring.** A firm's petition for a law is ripe only where no movement against the law would
  rise against it (`te_pa_want_ripe` reads `te_pa_mv_backfires`). An overmighty firm drops that guard, and its pressure
  for a law counts ×1.5.
- **Refusal costs more.** Refusing its petition, or revoking one of its grants, adds E ÷ 2 Grievance on top.
- **The cartel and the investment pool** follow from Boldness and its raised ceilings, through the cut and the
  kept-back money as they work today. Nothing new is built for them.

### 8.2 Organizations

Below the line, E raises the organization's **clout**: the open body's and the locals' ceilings by 3 a point of E, and
its Connections inflow by 2 a point. Its own grants hold its militancy down while the government keeps them in place.
Past the line:

- **Its Demand stops moderating.** Where its Demand's group has a ladder (`ORG_DEMAND_LADDERS`: citizenship and
  minority rights), it asks for the ladder's far end in its type's direction rather than the step the breadth gate
  allows. In the talks, it refuses any counter that drops its Demand.
- **Counter-polarization.** Each movement that stands against its Demand's law gets `te_pa_pv_counter`
  (radicalism +0.05, at a multiplier of E less 2), untimed and refreshed at the quarter (E2). Visible state backing
  for one faction pushes its rivals toward revolt.
- **Backing out late is the worst case.** Revoking with E high costs fallout × (1 + E ÷ 4) (§ 5.5), and its militancy
  term from grants goes at once while its clout's ceilings stay until the next quarter's wear.

Counter-polarization is the hardest effect here for a player to trace: radicalism rises in another movement, months
later, because of a grant to this one. So it gets a ledger line on the rival's side naming the organization, a feed
notice the first time each rival is touched, and a line in the rival movement's modifier hover. It stacks with F7's
Cultural Friction, built today, so it is its own build package and is measured with F7 in an observer run (§ 14,
package 5).

## 9. F3's passive bonus

**Firms get a Boldness term from Favor:** `te_pa_bd_favor`, −Favor ÷ 10, at most −10 (call 9). It mirrors the
organizations' militancy term from Favor (`te_pa_ml_favor_value`), already built. Unspent Favor keeps the firm calmer
(less defiance, fewer secret moves), and the page shows it in Boldness's breakdown.

So one breakdown holds the trade the design is about: goodwill (Favor, pulling Boldness down) against entrenchment
(grants, pushing it up). A player who feeds one firm privilege after privilege sees the second term overtake the first.

## 10. AI governments

An AI government decides grants by score rules with hysteresis, and more cautiously than a player (call 17), since it
can't weigh the trap of stacking grants:

- **At most one privilege per actor,** so its actors never pass the line (§ 5.2). **Amended 2026-12-08** (the owner):
  an actor's privileges may weigh at most 3 with the new one's, which at tenure's most is 3.75, still under the line
  of 4; a chartered firm still gets no champion (2 + 2). Every way an AI government grants
  a privilege counts, its answer to a firm's charter petition included: it refuses a charter to a firm holding another
  privilege, and names no champion among its chartered firms (a charter already makes the cartel lawful; a champion
  would add only the immunity).
- **Privileges only to Favored actors, liabilities only to Restrained ones** (call 16): the AI's posture rules already
  sort them.
- **A grant once made or refused is not reconsidered for ten years.**
- **It revokes nothing** except by the existing ban rules or when a law bars the grant (§ 5.5).
- **Its rules** (checked in `te_pa_sa_ai_quarter`'s slot, at most one grant a quarter):
  - Council Seat to its largest Favored firm while that firm's executive's group governs;
  - Guaranteed Procurement to a Favored firm in a war-industry type while at war or under the Ministry of War;
  - coerced Special Oversight on a Restrained firm at the Market Power notice's line (40);
  - Patronage Appointments to a Militant organization whose group governs;
  - National Champion, under Dirigiste Policy or National Champion Exemption, to its largest Favored firms with a
    cartel and no charter, at most two a country (call 23);
  - Compulsory IP Licensing, Golden Share and the media pair: none in the first build.
- **No negotiated liabilities.** The AI's Favor goes to its requests, as now.

An AI government still Favors every firm under Dirigiste Policy (`te_pa_ai_posture`): that is its attitude, and it
stays, so those firms keep supporting the law. Only its champions now hold a cartel lawfully there, and its quarterly
action no longer passes over a Favored firm for good (§ 4.5, call 27). A non-champion whose unlawful cartel prices its
good far above base draws an inquiry, an audit or a suit. So an AI country under Dirigiste Policy will have fewer
lawful cartels than it does today, and will sometimes act against a firm it Favors. Package 1's observer run counts
both before and after: lawful cartels under Dirigiste Policy, and the AI's actions against Favored firms, by law.

## 11. Display

- **The grants card** on the actor's page, titled "Privileges and Liabilities":
  - each grant held, with its era name, privilege or liability, negotiated, coerced or covert, years held, its upkeep
    and its revocation cost now;
  - Entrenchment and Burden, each with its breakdown;
  - an expandable section listing the grants that kind of actor can take, each greyed with its reason in a
    `custom_tooltip` (the actions' pattern), a covert one's exposure chance stated.
- **Another country's read-only page** shows overt grants and hides covert ones.
- **The tab** gets one line per country: privileges and liabilities in force, and their upkeep on each axis.
- **The budget** gets a line of its own, "Privileges", beside the concession line (§ 5.1, § 13).
- **Ledger lines:** granted, imposed, revoked, lifted, converted, lapsed, ended by law, exposed, and counter-polarization's
  line on the rival. They take codes from the next free block.
- **Concepts:** Privilege, Liability, Entrenchment and Burden, linked from the card.
- **The player guide:** a subsection in `03-economy.md` § Private actors (a system worked through with buttons, so it
  earns one), a paragraph in `07-social-movements.md` § Organizations and militancy, and the concepts in
  `17-reference.md`.

## 12. The rule, a revolution, cost

- **The rule off:** the teardown removes the four country modifiers, `te_pa_pv_resented` and the frame's movement
  modifiers. The stamps stay. The resume shifts them by the months off (§ 4.3), and the first pulse back refreshes
  everything. No upkeep is charged and no Favor drifts while the rule is off.
- **A revolution:** stamps travel (E9); the modifiers are rebuilt at the winner's next pulse, as Cultural Friction's
  and the suits' are.
- **A firm disbanded:** its grants end with its record, at no cost and with no ledger line (the clear,
  `te_pa_actions_clear`'s place).
- **A save from before the change:** the four folded grants carry over as they are, with Charter and Levy stamped at
  the first pulse. A Favored firm whose cartel the posture made lawful or immune becomes a National Champion (§ 7.2,
  grant 7).
- **Cost:** a grant adds a few stamp reads to the actor's quarter and turn. The monthly refresh walks only actors that
  hold a grant, in practice a handful a country. The generated dispatch adds a scripted effect or two per grant. The
  mod is far below the line (`scripted_effect_budget.py`).

## 13. Renaming the concession payment

The money a host pays a foreign firm's concession becomes a **subsidy**: the "Concession Privileges" budget line
becomes "Concession Subsidies", the concept `concept_te_pa_privilege` reads "Subsidy", and "Pays for Itself" stays
(call 1).

- **Localization:** about 47 English lines use the word in that sense. UN Membership Privileges uses it in the rights
  sense and stays. The German, Spanish and Russian memories (`i18n/<language>/tm/`) follow the English source by their
  own pipeline (`i18n/README.md`).
- **Player guide:** about seven lines in `03-economy.md` § Concessions abroad.
- **Keys:** unchanged. `te_pa_cn_host_privileges` is a static modifier a save holds by name, and the 17
  `te_pa_cn_priv*` keys sit under their `cn_` prefix, apart from the frame's `te_pa_pv_` family. A line in
  `te_pa_abroad_values.txt`'s header says that "priv" there means the subsidy.

## 14. Build packages

Each package is a PR against `main`, in this order.

| # | Package | Needs | What it holds |
|---|---|---|---|
| 0 | **The rename** | Decision 1 | § 13. Independent of the rest, and can land first |
| 1 | **The chassis, the folded four and National Champion** | Decisions 2–11, 15–17, 21–29 | `PV_GRANTS` and its generated dispatch. Storage, with Charter and Levy storing the month. The four cost modifiers and their refresh. `te_pa_pv_resented`. Entrenchment and Burden, with the test holding the tenure cap to its rule (§ 5.2). The Boldness entrenchment term and Burden's Grievance and militancy. Favor's resting level, drift and price term. F3's Boldness term from Favor (§ 9). The revocation ladder. Negotiated mode, its quiet charge and the conversion event (§ 5.6). The Levy's base (§ 4.4). The law and era hooks. The card and picker, the folded four's buttons moved onto it. The rule's teardown and resume, the revolution's rebuild. `te_pa_pv_exp` in the budget breakdown. The AI frame, with its charter answer counted and its finite line for Favored firms (§ 4.5). National Champion (grant 7): `te_pa_cartel_lawful`, `te_pa_cartel_immune`, `te_pa_cartel_proven_by_grant`, `CARTEL_OUTLAWING` and Ease the Cartel's price read the grant, the save's migration, and the AI's rule. A Favored rival's loss moved from Standing to Connections, for firms and organizations. The Dirigiste stance row counting a champion as Favored, and its reason. The posture's texts (`te_pa_posture_favored_does_tt`, `te_pa_how_posture`) and the guide's posture and antitrust tables (`03-economy.md`) say what the posture now is. Concepts, guide, play-test items. The four existing grants behave as now at tenure 0. An observer run counting lawful cartels under Dirigiste Policy, and the AI's actions against Favored firms, before and after |
| 2 | **Council Seat / Patronage Appointments and Guaranteed Procurement** | Package 1 | Grants 1 and 3: the shared dispatch, the expense axis, the organizations' `grant` militancy term and `te_pa_pv_seat_calm`, their laws' lines, AI rules |
| 3 | **Special Oversight and Golden Share** | Package 1 | Grants 2 and 5: the ramp, the larger-of rule with an Inquiry, the covert tier and its scandal, the share's quarter read from the firm's rate, their laws' lines, the AI's Oversight rule |
| 4 | **Compulsory IP Licensing and the media pair** | Package 1 | Grants 4 and 6: F6's research hooks, the movement modifiers, U1's play-test item, U2's self-check |
| 5 | **The overmighty line** | Packages 1–2; an observer run with F7 | § 8's effects past the line: firms' petitions, organizations' Demand, counter-polarization with its ledger line and notice. Measured beside Cultural Friction before its figures are tuned |

## 15. Decisions for the owner

My calls, each with what I'd do.

| # | Question | My call |
|---|---|---|
| 1 | Call the frame "Privileges and Liabilities" and rename the concession payment to a subsidy (§ 13), keys unchanged? | Yes |
| 2 | One table of grants in `private_actors_config.py`, generating the dispatch, with a test holding it to the script? | Yes |
| 3 | The folded four: the frame reads their own variables (Charter and Levy store the month), takes over their card, weight and revocation cost, and leaves their mechanics alone; each row's revocation base equals today's cost? | Yes |
| 4 | No slots and no country-wide cap: flat upkeep, adjusted by law, with stacking priced by § 5.2–§ 5.4? | Yes |
| 5 | Entrenchment: weight × a tenure factor up to 1.25 at 15 years, so no one grant and no pair of weight-1 grants reaches the line however old (§ 5.2), or weight alone? | With tenure, so an old arrangement weighs more; capped, so age alone never makes an actor overmighty |
| 6 | Council Seat and Patronage Appointments one grant for organizations, under the patronage name? | Yes |
| 7 | The resting level's curve (+15, +22, +24, flat): should a fourth privilege lower it, the actor taking favors as its due? | Flat |
| 8 | Favor drifts up to the resting level for any actor with a privilege, quietly (no grace restart), and the Favored point reads the same level, the two adding? | Yes. The drift was 1 a year; since issue #2455 it is 5% of the gap a year |
| 9 | F3's passive bonus: firms' Boldness −Favor ÷ 10, at most −10, mirroring organizations' militancy term? | Yes |
| 10 | A negotiated liability whose Favor runs out: after a year's warning, an event with Enforce It (convert to coerced) and Let It Lapse (the default), or convert without asking? | The event |
| 11 | No lock-in on any liability; Special Oversight's exposure ramps over its first year instead? | Yes |
| 12 | Guaranteed Procurement's throughput: drop it (it would help the whole building type), or keep it and say so? | Drop for now |
| 13 | Golden Share by the Levy's route, a fifth of a quarter's earnings at the firm's rate outside rents, not by the HQ dividends modifier, nor by what the firm kept back (nothing at its Funds cap)? | Yes |
| 14 | Special Oversight with an Inquiry open: the larger counts, or both? | The larger |
| 15 | A law that bars a grant ends it at once with no revocation cost, the Charter keeping #2202's event? | Yes |
| 16 | Posture and grants independent for players; AI governments grant privileges only to Favored actors and liabilities only to Restrained ones? | Yes |
| 17 | AI governments: at most one privilege per actor, its answer to a charter petition included, nothing revoked by choice, ten years before reconsidering, no negotiated liabilities? | Yes |
| 18 | The overmighty line at `te_pa_pv_line` (3, then 4 from 2026-12-08), with counter-polarization in its own package, measured with F7? | Yes |
| 19 | Three era names per grant per kind, chosen by technology? | Yes |
| 20 | Covert grants hidden from other countries' pages, and exposure costing a five-year scandal on Favor's pattern? | Yes |
| 21 | National Champion takes over Favored's lawful cartel under Dirigiste Policy and its immunity under National Champion Exemption, with a hard gate on those two laws (§ 4.5, grant 7)? | Yes |
| 22 | A save from before: a player's Favored firm whose cartel the posture made lawful or immune becomes a champion at no cost, an AI country choosing by its rule? | Yes |
| 23 | AI governments keep Favoring every firm under Dirigiste Policy, and name at most two champions, the largest Favored firms with a cartel and no charter? | Yes |
| 24 | A Favored rival's 2 a quarter taken from Connections, not Standing, for firms and organizations? | Yes |
| 25 | A Favored firm's support for Dirigiste Policy stays on the posture, as the firm's expectation rather than a status, with a champion counted as Favored? | Yes |
| 26 | The posture stays instant, with an organization's exposure ramped only if the play-test shows toggling before the roll? | Yes |
| 27 | An AI government's quarterly action against a Favored firm at a finite price line, 0.6 (illustrative), an inquiry, an audit or a suit but never the Levy, rather than never (§ 4.5)? | Yes |
| 28 | The Levy on Rents takes half of a quarter's rents at the firm's rate, so a cartel at its Funds cap still pays (§ 4.4)? | Yes |
| 29 | A negotiated liability's yearly Favor charge runs quiet, not restarting the grace, as Favored's point does (§ 5.6)? | Yes |

## 16. Left to the builders

- **Names:** the frame's variables and modifiers are `te_pa_pv_*`, apart from the concessions' `te_pa_cn_priv*`. A
  folded grant keeps its own variable.
- **The law lists in § 7** are the proposal's. Check every key against the law and institution data, and give each a
  one-line reason in the config, as the court's carriers have.
- **A grant's numbers** live in one values file, `te_pa_pv_values.txt`, with its header listing the record. Each figure
  here is a first guess.
- **The Boldness and militancy terms** join their lists and the tests that pin them (`te_pa_bd_write`;
  `ORG_MIL_TERMS` and `test_pa_org.py`'s model). The ceilings' terms join `te_pa_ct_terms_<h>` and
  `ORG_CEILING_TERMS`, which `test_private_actors_ceiling_terms.py` holds together.
- **The movement modifiers** (`te_pa_pv_seat_calm`, `_media`, `_throttle`, `_counter`) follow Rally's and the
  backlash's refresh at the quarter, from the organization's stamps. A movement that dissolves loses them, and the
  record's restore re-applies them at its next quarter.
- **Tooltips** follow `tooltip_style_guide.md`, and the concepts' text the `event-text` skill.
- **Each new stamp** joins the resume's shift and `KEPT_ACROSS_RULE_OFF`; `te_pa_actions_clear` and the organizations'
  clear drop them.
