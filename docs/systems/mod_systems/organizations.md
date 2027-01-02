# International Organizations

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Purpose and Design

**What it is:** standing organizations beside the power blocs, of which a country can join several, whatever bloc it is
in: NATO, the Commonwealth, the Arab League, the European Community, OPEC and the Non-Aligned Movement are the models. A
power bloc is one leader's sphere with one membership a country; an organization has members with a vote each, one
purpose and rules.

**What it adds that blocs and treaties don't:** a standing group that decides together. A treaty binds two countries and a
bloc follows its leader; here the members vote on who sits with them, how tightly they are bound and whom they act
against. It is tied into the rest instead of running beside it (§ Ties to Other Systems).

**On by default** since 2026-12-30 (the owner), after the 1946, 2026 and his own test games. The game rule
`te_organizations_rule` turns it off. Everything reads it through `te_io_on`, written against the *disabled* setting, so a
save from before the rule (1.8.0) runs the system from its next month; a companion mod whose start has organizations keeps
it on whatever the rule says (`te_start_runs_organizations`, no in this mod and in the 1946 start). Off, the pulses' triggers fail on the rule and nothing else is evaluated.

**Rules of thumb.** Soft limits, not gates: an outsider may apply to any organization and is only much less welcome, and
the number of seats is limited by influence, not by a cap. Nothing goes by date: technology opens founding, and the AI
decides by relations, need and rivalry.

**Files:** `te_io_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `on_actions`, `scripted_guis`,
`customizable_localization`, `static_modifiers`, `messages`, `modifier_type_definitions`), `events/te_io_events.txt`, the
alerts `te_io_vote_open` and `te_io_invitation`, `gui/te_organizations.gui` and `test_te_organizations.py`. The variables are listed at the head of
`te_io_effects.txt`, and those of the chair, the veto, dues and the ready-made sets at the head of `te_io_chair_effects.txt`,
`te_io_dues_effects.txt` and `te_io_sets_effects.txt`.

## Purposes and What They Give

| Purpose | Founding takes | A seat's influence | Bonus for each point of strength |
|---|---|---|---|
| Defense | Multilateral Alliances | 100, and 5 for each member past the third | +10% unit experience, +10% training speed, +10 maneuvers; members are asked to stand with one that is attacked |
| Trade | International Exchange Standards | 75, and 25 for each 100% of strength past the first | +10% trade advantage, +10% trade capacity |
| Consultation | Multilateral Alliances | 50, and 1 for every 2 members past the tenth, to 75 | +3% prestige, +5% infamy decay, +10% speed of improving relations; members' relations rise 2 a year, to 50 |
| Standards | Railways | none | +2% infrastructure, +2% trade capacity, for each standard adopted (§ Standards) |
| A cause | nothing, Democracy or Rationalism, by the cause | none | +3 legitimacy, the rival cause's laws -10% to pass ([leagues.md](leagues.md)) |
| Relief | Modern Nursing | none | +3% recovery for each convention kept ([red_cross.md](red_cross.md)) |
| A joint project | the work's own | none, but a share of the bill | the work's reward, by the part paid ([joint_projects.md](joint_projects.md)) |
| Shared intelligence | Intergovernmental Organizations | 60, and the ministry | up to +12 intelligence capacity, by what the others know ([shared_intelligence.md](shared_intelligence.md)) |
| A space agency | Guided Missiles | none, but a share of the bill | a part of what one Space Program gives, by what each paid ([space_agency.md](space_agency.md)) |
| A monetary fund | International Exchange Standards | none, but dues | a rescue when deep in debt, and credit 0.25 percentage points cheaper ([monetary_fund.md](monetary_fund.md)) |

- **One purpose or several** (the owner, 2026-12-28). `te_io_k` is the first, which names it, and `te_io_k_1` to `te_io_k_4` mark
  the rest: ask `te_io_does = { K = n }`, never `te_io_k`. Each gives its own bonus at its own strength and adds its price; one
  strength serves all. About 30% of the AI's pacts and markets are a council too.
- **Strength** (`te_io_strength`, 0.5 to 3.62) comes from the rules (below); a bonus is `te_io_power_1` to `te_io_power_4`. Trade and standards multiply it by share / (share + 0.1) of world GDP,
  consultation by members / (members + 6).
- **Only the best organization of each purpose counts** (`te_io_refresh`), so a second one adds a price and
  duties, and a bonus only where it is the better one.
- **Several of one purpose** (the owner, 2026-12-28). A country may sit in as many as the rules of both sides allow (rule 10). A new
  seat costs half as much again for each other seat that shares a purpose (`te_io_doubles`). Once taken, all of them share the
  rise, a quarter each for every other one (`te_io_crowding`), which comes to the same sum for seats of one price: the engine
  keeps no order of joining, and this way nobody gains by leaving and coming back. A start's fixed price (`te_io_sp`) never rises. Every duty
  holds: each defense calls, and each refusal costs. The AI takes 40 off its wish for each other seat of a purpose
  (`te_io_why_other`), unless this one's bonus is the better (`te_io_outdone`) or a member here stands against a rival of its that no
  member there does (`te_io_leaves_bare`). It founds none for a purpose it already has a seat for (`te_io_free_for`).
- **Founding has a price of its own** (the owner, 2027-01-01: they could be spammed). `te_io_found_cost` is 500 influence with defense, trade
  or consultation among its purposes, and 250 for any other, whatever the founder's rank; the split by kind is Claude's. A power bloc takes 500 from its leader for as long as it leads.
  An organization's seats already take influence for good, so its founding fades over five years instead, as the UN's does (`un_founding_cost_modifier`): `te_io_founding` or `te_io_founding_small`,
  one for each founding, kept if the organization ends. The founder needs that much available and its seat's price too (`te_io_can_found`). `te_io_found_charge` is called
  by the page's button and by `te_io_ai_found`, not by `te_io_activate`, so what a start date has, or a companion mod opens later, costs nothing.
- **The founding page says what the seat's figure is made of** (the owner, 2027-01-02: 220 looked arbitrary). `te_io_price` is a sum of parts (`te_io_price_1`, `_2`, `_3`, `_9`, `_subjects`),
  times `te_io_price_rank` and `te_io_crowding`; `te_io_price_show` copies each to the draft and the cost line's tooltip has a line for each that counts. The 220: a great power's consultation with 20 members, (50 + 5) x 4.
- **A seat's price** (`te_io_price`) is doubled for a major power and four times for a great one (the owner, 2026-12-28: the
  top power makes about 12,000 influence in 1953, so 200 was nothing to it). It grows with what makes the seat worth more:
  members to defend, a deeper common market, a bigger council. That is the soft cap on size.
- **For whom** (`te_io_fits`): places (one in `te_io_rg`, and any added, `te_io_rg_<n>`, asked of a capital or a state by
  `te_io_home_state`). 1 to 5 are whole continents, and 19 parts have codes of their own whose first digit is the
  continent's (`te_io_lies_11` Western Europe to `te_io_lies_45` Southeast Asia, by strategic region, the owner, 2026-12-28). A player's
  starts as its whole continent; narrowed (`te_io_pf`) it is the founder's own part (`te_io_piece`). An AI founder takes its continent, the founder's heritage, its former empire, countries outside any bloc, anyone. A
  sixth, a named list, is for a start date's own (below).
- **The name** (`te_io_name_pick`, `te_io_name`) follows purpose and circle by itself: a proper name with a code of its own, or
  the founder's adjective where that one is taken. Names that belong to a date (the Council of Europe, the OAS) are left out.
  A player can build one instead (code 1000, `te_io_name_sgui`): a form (`te_io_np`: "European Union", "Council of Europe", "European
  Economic Community", "Organization of American States"), one of thirteen bodies (`te_io_nb`; Alliance, Pact and Treaty
  Organization for defense alone) and a place (`te_io_nl`: country, capital, continent, culture, world, or a joint project's work). An AI founder builds one
  where no proper name is free. The capital and culture are kept as they were at the founding (`te_io_ns`, `te_io_nu`). No text can reach a
  container by name, so `te_io_ev_copy` gives a notice's reader every part, and a text that stays open reads `te_io_told_name` (§ The Window). There is no typed name (the owner, 2026-12-28).
- **Names the world knows** (European Economic Community, Arab League and four more) take five members and, for the European ones and the
  Pan-American Union, major powers (`te_io_name_earned`, asked by `te_io_draft` once the willing are known). In a 1946 game Poland had
  founded the first.
- **The emblem** (`te_io_em`, [organizations_gui_icons.md](../organizations_gui_icons.md)) is one of 75 painted discs, colored by purpose. Its code is 100 times the
  purpose and its place among that purpose's; 501 to 510, the parts of the world, suit any. `te_io_em_first` picks one no living organization
  has, an AI's by lot. The founding page offers those of every purpose picked and the parts of the world's. A start sets its own.

**Purpose 5 is the Catholic Church's** ([catholic_church.md](catholic_church.md)): one body, which nobody founds. Name 501, emblem 17
and basis 7 are its own.

**Purpose 6 is a league for a cause** ([leagues.md](leagues.md)), founded with no other purpose beside it. Names 601 to 605 and 610 and
basis 8 are its own.

**Purpose 7 is the Red Cross** ([red_cross.md](red_cross.md)): one body, for anyone, with no other purpose beside it. Names 701 and 710
and motion 10 are its own.

**Purpose 8 is a joint project** ([joint_projects.md](joint_projects.md)): one for each work, for anyone, with no other purpose beside it.
Names 801 to 806 and 810 are its own.

**Purpose 9 is shared intelligence** ([shared_intelligence.md](shared_intelligence.md)), for whoever has an intelligence ministry, with no other
purpose beside it. Its names start at 1100 (`te_io_name_base`), since the nine hundreds are a companion mod's: 1101 to 1105, 1109 and 1110.

**Purpose 10 is a space agency** ([space_agency.md](space_agency.md)), for any circle, one to a country, with no other purpose beside it. Names
1201 to 1205, 1209 and 1210 and motion 11 are its own.

**Purpose 11 is a monetary fund** ([monetary_fund.md](monetary_fund.md)), for any circle, with no other purpose beside it. Names 1301 to 1305,
1309 and 1310 and motion 11's code 18 are its own, and its button on the founding page is op 41, since 21 was taken. The next purpose
is 12, and its names 1400; the next motion is 12, and the next code of motion 11 is 19.

### Adding a purpose

Give it the next free number. `NewPurposeTest` lists the purposes and fails for each place that leaves one out:

- **Script:** `te_io_tech_for_<k>`, `te_io_kind_open`, `te_io_btn_tech` (the Found button's line), `te_io_shares_purpose`, `te_io_outdone`, `te_io_pick_open`; `te_io_power_<k>`,
  `te_io_pk_<k>_now`, `te_io_pk_count`, `te_io_purposes`; `te_io_draft`, `te_io_pick_kind`, `te_io_ai_found`; its
  modifier's part in `te_io_refresh` and in `gen_nation_tab.py`; op 10 + k in `te_io_pick_sgui`.
- **What it asks of a member:** a line in `te_io_price` (none: the seat is free, `te_io_seat_free`), a reason to join
  (`te_io_why_*`), and `te_io_opposes` if acting against a country should mean something to it.
- **Words:** its names (100 x k + place), `te_io_kind_<k>_t`, `_gives_`, `_offers_`, `_seat_`, `_word_`, a button on the founding page.

**No producers' organization (OPEC).** The first draft had one and the review of 2026-12-25 took it out. An export duty
reaches only the member that owns its market, `state_export_advantage_mult` covers every good, and a cut in output
loses its members money, because in the game's price formula a shortage raises revenue by less than the goods it
costs. Private Actors already has cartels. It needs a lever the engine doesn't offer yet; don't bring it back as
a bonus.

## Rules

The founder picks eighteen rules on the founding page, and any change later is a motion (type 6) that counts as a big decision.
An organization holds them as `te_io_u_1` to `te_io_u_18`, a founder's picks wait on the player as `te_io_p_1` to `te_io_p_18`,
and both sets of buttons are `te_io_rule_sgui` (rule × 10 + choice). The default is in bold. An organization from an older save
gets the defaults (`te_io_rules_fill`).

| Rule | Choices |
|---|---|
| 1 Admission | Open to whom it is for, **majority**, two for each against, every member, the founder invites, closed |
| 2 Big decisions | Majority, **two for each against**, every member, two for each against and no great power's veto. A change that takes strength away (`te_io_loosens`) is always a majority, so nothing locks an organization |
| 3 Weight of a vote | **One each**, by rank (4, 3, 2, 1), by population, by GDP (both share out about 100), the member with the most prestige decides |
| 4 When members are called | **Any attack**, one that demands land or independence, one on home soil. Defense only |
| 5 Staying out | Free, 25 relations, prestige too, and a vote on expelling it, **5 relations**. Defense only |
| 6 Attacking a member | **Nothing**, the seat (**a start's organizations**), infamy (10), both |
| 7 Leaving | Free, **10 relations with each member**, 5 infamy too |
| 8 Who proposes | **Any member**, the one with the most prestige, a chair that rotates each year, a chair elected for three years |
| 9 Subjects | None, **those with their own foreign policy** (dominions, protectorates, tributaries), any, any and a member's come in with it |
| 10 Other memberships | **Allowed**, no other for defense (**the default for one that has defense among its purposes**), none for any purpose of its own |
| 11 Shared authority | **None**, 25 from each member, 50 |
| 12 Tariffs | **Each its own**, halved, none. Trade only |
| 13 Keeping the peace | **Not asked**, 15% more infamy, 30%. Consultation only |
| 14 Embargoing a member | **Nothing**, a vote on expelling it, the seat |
| 15 Dues | **None**, 0.1% of GDP a year, 0.25% |
| 16 Dues pay for | **Poorer members**, members under attack (**the default for one that has defense among its purposes**), strength. Shown while there are dues |
| 17 Canal owner gets | Nothing extra (**an older canal**), **its land as its share**, a payment on top, a rent on top. A joint project's canal only ([joint_projects.md](joint_projects.md)) |
| 18 Canal tolls | The owner decides (**an older canal**), **members pass free**, nobody pays. The same |

**Strength is the sum of the rules** (the owner, 2026-12-28; `te_io_strength_raw`). The charter and its three levels are gone. The usual
rules make 100%. The sum counts in full up to 200% and never below 50%. Past 200% each further rule adds less than the one before
(the owner, 2027-01-02, in place of a cutoff at 300%): 5 - 9 / (1 + sum), so a sum of 250% gives 243%, 300% gives 275%, 350% gives 300%
and 550%, every rule at its strictest, 362%. The founding page and the organization's hover show both figures (`te_io_show_sum`,
`te_io_show_strength`), and a motion's gain is the change in the second:

| Rule | Takes away | Adds |
|---|---|---|
| Leaving | free 25 | infamy too 25 |
| Attacking a member | | the seat 25, infamy 25, both 50 |
| Embargoing a member | | a vote 25, the seat 50 |
| Other memberships | allowed, for defense, 25 | none alike 25 |
| Shared authority | | 25 authority 50, 50 authority 100 |
| Staying out (defense) | free 25 | 25 relations 10, prestige 25, a vote 50 |
| When called (defense) | land 25, home soil 25 | |
| Tariffs (trade) | | halved 25, none 50 |
| Keeping the peace (consultation) | | 15% 25, 30% 50 |
| Dues, while they pay for strength | | 0.1% 25, 0.25% 50 |

- **Rule 14** (the owner, 2026-12-28: turning on a member is for the members to rule on, since the USA and Cuba both sit in the World Trade
  Organization) looks once a month (`te_io_turned_month`) for a member with an embargo on another, an old one included, and answers each
  member once while its embargo stands (`te_io_tq`). A vote takes rule 5's way (`te_io_q`): members lean 30 toward expelling it, the
  embargoed one 80. A start's protected founders keep their seats.
- **What rules 11 to 13 ask works by itself**, so no member can fall short of it: `te_io_mod_charter` takes the authority, `te_io_mod_tin` and
  `te_io_mod_tout` cut the highest rate the trade law allows (`te_io_tariff_in`, `te_io_tariff_out`: set to the laws' figures, a test
  holds them), and `te_io_mod_peace` raises infamy gained. Of several organizations the strictest counts for 12 and 13, and authority
  adds up. The engine has no tariff by partner that a script can set, so rule 12 lowers tariffs toward everyone.
- **Technology:** 25 authority takes Multilateral Alliances or International Exchange Standards, 50 Intergovernmental Organizations.
- **An older organization's charter** (`te_io_d`) becomes rule 11 (`te_io_charter_end`): level 1 none, 2 25, 3 50, and from level 2 staying
  out costs prestige, as it did. It keeps its rule 6.
- **The AI** counts 20 for each 100% of strength past the first toward wanting in (`te_io_why_strength`), and takes off what the
  rules ask (`te_io_why_asks`: 10 for each 25 authority, 10 a step for tariffs its law sets, 5 a step for infamy). A member now and
  then moves one of rules 11 to 13 a step (`te_io_ai_rule`), and votes on them by its need and what they cost it (`te_io_burden`). The other
  rules it votes on by who moved them.

- **What a rule does to who wants in** is one part of the stance (`te_io_st_terms`), 0 under the defaults. Weight counts most: a
  country with next to no say loses 40, one with more than an even share gains up to 10 (`te_io_say`).
- **Admission counts by whom it lets in** (the owner, 2026-12-28). For each country it dislikes (relations of -20 or worse) that the
  organization is for and hasn't got, four at most (`te_io_unwelcome`), an open door takes 5, and so does the founder's invitation from everyone but the founder, since neither
  gives them a say; two votes for each against gives 3, and "every member", closed, or the invitation to the founder itself gives 5 (`te_io_door`). A majority is 0, so the usual rules cost no look at the
  whole world. AI members vote on a new rule 1 by the difference.
- **Subjects that come in with their overlord** (rule 9, `te_io_brought`, read from the overlord's seat and never stored) have the bonus, no
  vote, no motion and no price: the overlord pays 5 influence each, times its rank's multiple. They stand in `te_io_m` and are counted
  in `te_io_sn`, not in `te_io_n`, so an empire makes a defense no dearer and a council no stronger. `te_io_bring` seats them whenever the
  members are counted, `te_io_seat_empty` takes them out with the overlord, and one that is freed keeps its seat with a vote. Being members,
  they are defended. Ask `te_io_may_sit` who may sit, not `te_io_can_act`, wherever there is an organization.
- **Other memberships** (rule 10) bind both ways: two organizations clash (`te_io_clashes`) if they share a purpose and either wants to be the
  only one for it. It is asked only of whoever comes in (`te_io_unbound`: applying, founding, an invitation, a carried motion, a
  subject with its overlord), never of a member, so a save's or a start's overlaps stand and a change of rule puts nobody out.
  `te_io_join` doesn't ask, so a start seats whom it likes.
- **Votes for each vote against** are kept as `te_io_mx` with the motion (`te_io_mul_for`): 1, 2 or 1,000 for "every member".
- **The later calls** (rule 4). A play's demands can't be read the day it opens, so `te_io_events.6` asks again a day later, and
  the month's pulse after that, while the war lasts. Each organization calls once an attack (`te_io_pc`),
  and only one the country sat in when the attack opened (`te_io_pn`), so joining during a war brings nobody into it.
- **Home soil** (`te_io_soil_struck`; the owner, 2026-12-31, after NATO's Article 5: at once, and not over the Falklands) is an incorporated
  state, in the organization's region if it is for one. Until 2026-12-31 the call waited until the attacker held half of such a state; the choice kept its number, 3, so saves and starts
  that have it get the new meaning, and it costs 25% strength where it cost 50. Script can't read which state a play's demand is for (`is_target_of_wargoal` answers in a war alone), so the call comes:
  - at once, whatever is demanded, if every state of the member's is home soil;
  - a day later, if the attacker demands the member itself (`te_io_att_ends`: annexation, subjection, a new government) and its capital is home soil;
  - a day after the war begins, if one of its demands is for a home state. The engine marks the capital for any demand on a country, a humiliation too, so the capital counts only for a conquest
    that names no other state;
  - in the month the attacker holds half of a home state, whatever the war was for.
- **A vote on expelling** (rule 5) waits in `te_io_q` until no other motion stands. A start's held members aren't queued.
- The AI founds with a ready-made set (below) and proposes changes to rules 11 to 13, 2, 8, 15 and 16. It votes on any by its relations
  with whoever moved it, on rule 3 by what the change does to its own say, and on 2, 8, 15 and 16 by what they do for it (`te_io_order_need`).

### The chair and the veto

From the new-rules design of 2026-12-30, ranked for the owner in "New rules for international organizations". Every figure in this section and the next two is a first
proposal, not yet seen in game.

- **The chair** (rule 8, choices 3 and 4) is `te_io_ch`, with `te_io_cm` months left (`te_io_chair_month`). Rotating, it passes each year to the member with the most
  prestige that hasn't had its turn (`te_io_cd`), and starts over once all have. Elected, the three members with the most prestige stand, the one in the chair among them;
  members vote with the weight rule 3 gives them, the AI for the candidate it likes best, and a player is asked by `te_io_events.11` a month before. Until the first
  election, and when a chair is gone, the leading member holds it for two months.
- **Only the chair proposes** (`te_io_proposes`), and its vote breaks a tie where a majority decides (`te_io_majority`). An AI chair also puts a motion for a member it has relations of 20
  or better with and that owes it no obligation yet; that member then owes it one (`te_io_lends_to`, `te_io_chair_debt`), so nobody is shut out. A player in the
  chair isn't asked by the AI. An AI chair whose rival is next uses its last three months to propose more (`te_io_chair_hurry`).
- **The veto** (rule 2, choice 4): a great power that votes against can stop a big decision, never an admission nor a change that weakens the
  organization or lifts an embargo (`te_io_veto_holds`), so the members can always loosen it. It is settled as the vote closes and only if the motion would have carried (`te_io_veto_settle`): whoever vetoes
  loses 10 relations with each member that voted for. The AI's chance is 1.5 for each point its opinion is below 0, less 10 for each good friend
  that voted for, 90 at most (`te_io_veto_chance`). The forecast says when a great power that leans against could.

### Dues and the common fund

- **Money is in the weekly budget** (owner, 2027-01-01; `add_treasury` once a month before, which no budget showed). `te_io_dues_month` adds up on each country what all its organizations ask and pay
  (`te_io_wd`, `te_io_wg`), and `te_io_dues_bill` has `te_io_events.16` put 84/365 of each on as a week's `te_io_mod_dud` (expense) and `te_io_mod_dug` (income) until next month: the Breakdown's
  International Organizations rows, where missions, campaigns, Red Cross gifts and joint projects are too. Nothing is rounded, so what members pay is what members get, unless one is annexed
  within the month. A member that leaves pays and gets until the month is out. Only dues that pay for strength are spent.
  A member in default pays nothing, and neither does a subject that came in with its overlord.
- **Poorer members:** shared by people times how far GDP per person falls short of the members' together (`te_io_lag`), at most 2% of a member's own GDP a year. If
  they can't take it all, everyone's dues fall (`te_io_dq`).
  An unrecognized member gets a tenth of its share (`te_io_unrec_part`), and the recognized ones divide the rest; if there are none, the dues fall to what the unrecognized get.
  Otherwise China took more than half the pot in 1836 (owner, 2026-12-31). It still pays its dues in full.
- **Members under attack:** a fund (`te_io_fu`) of at most five years of dues pays one that is attacked (`te_io_pa`) 5% of its GDP a year, on the same line. It goes back, in one payment to the treasury, by
  the size of the members' economies when the dues or their use change, or the organization ends.
- **Strength** was the owner's idea (2026-12-30).
- **The AI** weighs what it gets against what it pays (`te_io_dues_view`), both in its stance (`te_io_why_dues`) and, doubled, in its vote.

### Ready-made sets

Six buttons on the founding page set the rules at once (`te_io_set_apply`); each names only what differs from the defaults, and the rules themselves are folded below them. An AI founder draws
one that suits its place (`te_io_set_ai`), never at a start date.

| Set | Changes | AI founders |
|---|---|---|
| 1 Loose Forum | Every member for big decisions, staying out free, leaving free | On bad terms with two neighbors it is for |
| 2 Alliance of Equals | Nothing | Any |
| 3 Great Power's Alliance | Votes by rank, prestige too for staying out, the leader proposes | A great power with no equal there |
| 4 Concert | Great-power veto, votes by rank, rotating chair | A great power on fair terms with another |
| 5 Common Market | Votes by GDP, tariffs halved | Trade, where its own law sets no tariffs |
| 6 Close Union | Elected chair, 25 authority, dues of 0.1% for poorer members | Three good friends and the technology |

## Standards

Purpose 4 (2026-12-30), after the International Telegraph Union of 1865 and the railway unions: the first purpose a country can
found in the 1800s. Its members adopt one standard of each kind, and each is some member's own:

| `S` | Standard | Its owner needs |
|---|---|---|
| 1 | Railway Gauge | Railways |
| 2 | Telegraph Code | Electric Telegraph |
| 3 | Prime Meridian | Steel Railway Cars |
| 4 | Broadcasting Standard | Radio |
| 5 | Network Protocols | Computer Networks |

- **The motion** (9, `te_io_standard_move`) is always about the mover's own standard, `te_io_ms` its kind. It is a big decision under rule 2. To
  an AI member it is worth half its relations with the owner, up to 30 for the size of the owner's economy beside the
  largest member's (`te_io_tg`), 20 for an ally or bloc partner, -40 for a rival, and -25 where the voter has such a standard too and an economy at
  least three quarters as large (`te_io_standard_vies`).
- **Adopted** (`te_io_standard_adopt`), it stays: `te_io_sd_<S>` keeps the year and `te_io_so_<S>` the owner. The owner has, once for each standard however many unions adopt it (`te_io_hb_<S>`; owner, 2027-01-01), 5% prestige for ten
  years, every other member -5% bureaucracy for two. One that joins later changes over to all of them at once
  (`te_io_catch_up`), so waiting outside saves nothing.
- **The bonus** grows with each standard and with the members' share of the world's economy, so one union for the world beats several.
- **No influence.** The change-over is the price. A country short of influence can sit in one, and a seat in one doesn't
  make the player wait for the next (`te_io_can_pay`). Rule 9's subjects still cost their overlord.
- **It opposes nobody:** a body for standards alone has no motion to act against a country (`te_io_opposes`).
- **The AI** founds them mostly for the whole world, and one of its larger economies moves its own standard in an idle month (`te_io_ai_standard`).

Every figure is a first proposal, not yet seen in game.

## Ties to Other Systems

`te_io_refresh` points `te_io_o_def`, `te_io_o_trd` and `te_io_o_con` on a country to the organizations whose bonus it has.
The rest of the mod asks through triggers that read only those, so with the rule off each is one unset variable:

| Trigger | Asked by |
|---|---|
| `te_io_defends_with` | `covert_is_friend` (spying on a friend), `te_px_stands_with` (arming a client), `te_treaty_parties_have_military_ties` (Nuclear Guarantee, Joint Military Exercises), `te_spr_no_pact` (who can be non-aligned) |
| `te_io_sits_with` (defense or consultation) | the UN's lean: +15 toward a fellow member's proposal, -25 against censuring one |
| `te_io_unites_with` (trade or consultation, with 50 authority shared) | `is_aligned_with_root`, which United Earth asks of great powers outside its bloc |
| `te_io_unites_long_with` (the same, ten years old) | `te_union_long_partner`, so a European Economic Community can become the European Union without a shared bloc |
| `te_io_union_ripe` (the same, with every constituent in it) | `te_union_ai_long_partners`, beside ten years in one bloc |

Fellow members can sign cheaper versions of Trade Privileges, Investment Rights (trade), Military Access and Guarantee Independence (defense), and a country that has
promised Neutrality joins no organization for defense: [`treaties.md`](treaties.md#members-versions-of-vanillas-articles).

A call to defend a member leaves out whoever a treaty, a bloc, a truce or an overlord already speaks for.

## Votes

One motion at a time (`te_io_motion`; an AI member's through `te_io_ai_motion` or `te_io_ai_rule_move`, which since 2027-01-01 move nothing that no split of the undecided would carry): admit, expel, act against, change a rule, embargo a country, lift that embargo, adopt a standard. One vote a member unless rule 3 says otherwise. AI members vote by
`te_io_opinion`. In an organization with no player they vote as it opens and it is settled at once. With one, they vote in
the last of three months (`te_io_mo`, `te_io_ballot`), and until then the window says how each leans and why: the opinion is
the sum of five parts (`te_io_op_rel`, `_need`, `_ties`, `_cost`, `_base`), read again each month. More for than
against carries it, or two for each one against to expel, act against, embargo or change a rule, unless rules 1 and
2 say otherwise (`te_io_needed`). The next
motion waits one month after an admission, six after anything else carried, three after a defeat. A motion about a country that is gone, or has left or joined meanwhile, lapses, and so does a league's campaign against one that no longer gives it cause (`te_io_lapses`). No veto is used on a motion that lapses.

**Automatic votes** (the owner, 2027-01-01) are a player's standing choice on motions to admit, and on no other kind. `te_io_av` on the
player is the choice for every organization (absent: asked; 1 Friends In, Foes Out: for at Cordial, against a foe, asked between; 2 All but
Foes), the lists `te_io_aa_0` to `te_io_aa_2` on an organization hold those with another choice there, and `te_io_ag` is whom the player is
still asked about, everywhere (1 great powers, 2 major powers too). A foe (`te_io_auto_foe`) is Poor or worse, a rival or at war.

- **When.** `te_io_auto_cast` casts them in `te_io_ballot`, beside the AI members, by the relations of that day. A vote cast stands, and only
  a member that hasn't voted is asked for its vote, so casting it as the motion opens would cost the player both. Until then a vote by hand or a
  promise goes first, and a choice that no longer has an answer leaves the last month to vote.
- **Asked anyway** (`te_io_auto_on`): where our vote alone decides (rule 3 choice 5), and in a defense when under 10 influence is left.
- **What shows it.** The alert and its click ask `te_io_wants_us`, not `te_io_waits`. A notice comes as the vote opens (`te_io_auto_tell`,
  by the same Popups row as the result's), the motion box says how we will vote (`te_io_auto_now`), and the result says it was automatic (`te_io_va`).
- **A request for our vote** still comes, and its deal says what our choice would do (`te_io_ask_auto`), only to one asked by an AI.
  The AI and the forecast never read the choice: a player counts as undecided.
- **Where.** Newcomers at the top of the window's list, and a row on each organization's page (`te_io_auto_sgui`). A revolution's winner keeps all of it.

**The forecast** (`te_io_forecast`) counts who leans for (10 or more: at least a 70% chance of that vote), against (-10 or
less) and neither, a player among the last. Where every member must agree, whoever leans for votes for it (`te_io_yes_chance`; 2026-12-31): at 98% each, 31 members that all
wanted a motion would have passed it 53 times in 100. It is taken of the motion before the members and, while there is none, of each a
player could move: admitting, expelling or acting against a row's country in its hover.
For those it sets `te_io_mt` for a moment and puts it back to 0. Whether that would carry is `te_io_margin_worst` and
`te_io_margin_best`. The full lists of a council of 99 are a row for each of them, each asking every member.

**The record** (`te_io_record`): while a player is a member, the last five motions stay on the page with the votes and who was
against. In every organization the country a motion was about gains 5 relations with each member that voted its way and
loses 5 with the rest, whether or not it carried. A mover counts as one that voted for; one that asks for its own seat, or moves a rule,
gains and loses nothing, so motions can't buy goodwill.

**Moving to expel a member** (`te_io_expel_moved`; the owner, 2027-01-01: "If the United States proposed kicking Germany out of NATO
... that would reduce relations between the two") costs the mover 25 relations with it at once (`te_io_expel_move_relations`), whether or
not it carries, and a player's country is told who moved it. Each other member that votes for it loses 10 instead of 5
(`te_io_expel_vote_relations`). The mover (`te_io_mb`) pays no more at the close.

- **A vote the rules ask for** (rules 5 and 14, the Red Cross's) has no mover, so nobody pays the 25; its votes cost the same 10.
- **The AI weighs it** (`te_io_ai_expel`). It moves only against a member it has relations below 0 with itself (below 50 for one that leaks shared
  intelligence), and only where the members who lean neither way could still carry it.
- **No snowball.** Worse relations make the next motion likelier, so after a refusal the AI doesn't move to expel the same member from that
  organization for five years (`te_io_spared_lately`, `te_io_ask_years`). Only the last refusal is remembered.

**Put out, and the open door** (`te_io_put_out`; the owner, 2027-01-02). Where admission is open, a country put out could take its seat again
with no vote: at once after an attack, and after a vote as soon as the members were ready for a motion. Now `te_io_part`, which every seat taken away goes
through (a vote, rules 6 and 14, a spy), puts it on the list `te_io_po` for ten years, and until then `te_io_walks_in` sends it
to a motion, which needs a majority under that rule. A vote that lets it in clears it. Leaving by choice marks nobody, nor are subjects marked
that go out with their overlord. A revolution's winner starts the ten years afresh, since a timed entry can't be read.

**Acting against a country** (`te_io_act_start`) is the motion that gives a group something to do. The target is an outsider
that some member has as a rival or is at war with (`te_io_threat`). For five years a common defense's members answer
its attacks 30 points more readily and it has -5 maneuvers a point of strength; a common market takes 10% of its trade
advantage a point; a council takes 3% of its prestige a point. Every member's relations with it fall by 15, so a member
on good terms with it has a reason to vote against. One target at a time.

**A joint embargo** (`te_io_joint_start`, motion 7; owner, 2026-12-28) is for trade and defense organizations (`te_io_joint_kind`),
against the same targets. Each member that voted for it loses 30 relations with the target (`te_io_joint_relations`) and lays the
engine's own embargo pact on it, if one can stand then: relations Poor or worse, no trade privilege or investment rights between
them (`te_io_joint_stands`). Who voted against stays out and loses 10 relations with each that takes part.

- **With a cause** (a conquest, a nuclear program and more; [Sanctions with a Cause](sanctions.md)) it needs no poor relations, the vote is easier, and it ends when the cause does.
- **What it costs.** The pact's price can't read membership, so half of it is taken off the member's seat instead: `te_io_price_due` is
  `te_io_price` less `te_io_joint_cover` (50, or 100 for a great power, by the engine's rank multiples; `JointEmbargoTest` holds
  them together).
- **Whose pact it is.** `te_io_je` lists the members whose embargo is the organization's. One that a member laid for itself is
  never listed, paid for or lifted.
- **Dropping out** (`te_io_joint_month`): a listed member whose pact is gone, other than by war, loses 10 relations with each that
  keeps it up. A member that leaves or is put out has its pact lifted.
- **Lifting it** is motion 8, always by a majority. The AI's wish to lift grows by half a point a month (`te_io_op_base`), after
  about two years for most and more for a rival, and an AI member moves it (`te_io_ai_lift`).

## Votes Promised and Asked For

Two ways to gather votes outside the window (owner, 2026-12-28):

- **Support for Entry** (`te_support_for_entry`, `130_support_for_entry.txt`): a directed treaty article, 50 influence paid by the country
  that wants the seat. The member's vote is cast for it as a motion to admit it opens, a player's too (`te_io_pledges_cast`), and a promise
  signed during the vote counts within the month. Where only the founder brings countries in, the founder's promise opens the door
  (`te_io_founder_pledged`). An AI member that may propose puts up the country it promised (`te_io_ai_keep_promise`). It ends once
  the country sits everywhere the member could vote for it. `te_io_pg` marks who has ever promised, so `te_io_pledged` reads no
  treaties for anyone else. **To the AI** the promise is worth 1 for each percent of the votes the member has where the other wants in
  (`te_io_support_wanted`, 25 at most; `te_io_entry_share`): all of them for a founder that alone invites or a member that alone decides,
  none where the door is open. Giving it costs the member as much, from 5 to 25 (`te_io_support_given`). The AI considers adding it 1%
  of the time, times a twenty-fifth of that worth (owner, 2026-12-29).
- **Ask for a Vote For** and **Against** (`te_io_ask_vote_for_action`, `te_io_ask_vote_against_action`): diplomatic actions toward a fellow member that
  hasn't voted. If it agrees it votes at once and the asker owes it an obligation (`te_io_ask_struck`). Nobody is asked twice in one
  vote (`te_io_kd`), and nobody who is already owed one by the asker. The action is about the organization in `te_io_aq`, which a country
  gets when a motion opens and the player also by looking at a page. The page's rows have the same two buttons for AI members
  (`te_io_ask_sgui`); they ask `would_accept_diplomatic_action`, so both give one answer.

## A Member Is Attacked

`te_io_play_opened` (`on_diplomatic_play_started`) first puts the country that opened the play out of every organization it
shares with the target, unless rule 6 says otherwise (`te_io_attacked_fellow`), so joining a common defense is no way to disarm it. Then every
other member of the target's organizations for defense is asked, once each, unless it isn't free to answer
(`te_io_callable`): a subject, the attacker's ally, bloc partner, overlord, fellow member of another defense or party to a truce, or at war with either of them. The target's own
ally is asked too, unless its treaty has brought it into the play already: a treaty alone kept America out of a war for
Estonia (the 2026 start's first game, 2026-12-28). An AI member answers by `te_io_call_chance`: relations with both sides, up to 45 more by
what staying out costs (rule 5), up to 30 for the years the two have sat together and 20 for a danger shared ([Loyalty](#loyalty)), 30 more against a country the organization acts against, 25 less for a small country in
another part of the world. A player is asked by `te_io_events.2`. Who answers joins the play (`add_target_backers`),
where the attacker sees it and can still back down, or the war if it has begun (`join_war`). Staying out costs 5
relations at the first level, 25 and `te_io_forsaken` (-10% prestige for five years) above it, or what rule 5 says (`te_io_duty`). When the war starts, members
fighting on the attacker's side lose their seats beside the target too.

`te_io_pa` holds the latest attacker alone. When that attack ends and an earlier one goes on, `te_io_call_again` takes the earlier one up again, so relief from the fund and calls over home soil last as long as the war.

Civil wars call nobody. Nor does a play that is no attack (`te_io_play_no_attack`), which puts nobody out either: a
unification or leadership play (`te_io_play_unifies`, vanilla's and ours; Arabia's and Ethiopia's annex one country for
infamy, so they do count), the enforcement of a UN mandate, and the play a nationalization decree opens and wins at once. In the World War's opening play the
great powers aren't asked, since that system sorts them into sides itself.

## Loyalty

What holds an organization together and brings its members to each other's defense grows with time (item 10 of
[the 2026 start's list](https://claude.ai/artifact/DBBwmYw1vN4g4H3ammAyJ3), 2026-12-31). It names no country, and replaces a start's holds:
`te_io_hy` and `te_io_rd` still work, but a start with the true years should need neither. Files: `te_io_loyalty_values.txt`, `_effects`, `_triggers`. The Church has its own Standing and none of this.

- **Years.** Each seat is a container on the organization's list `te_io_se`: the member (`te_io_sx`) and the year it sat down (`te_io_sy`). Up to 30 years count
  (`te_io_years_full`), a point each:
  - on wanting to stay (`te_io_why_years`);
  - on answering a call, for the years the two have sat there *together* (`te_io_sat_together`), so a newcomer is defended less readily than an old member;
  - half a point against a motion to expel it (`te_io_op_need`).

  Years and danger also count toward a rule that asks more of the members (11 to 13), since that vote weighs the whole of what a member needs (`te_io_st_need`): old or frightened organizations bind
  themselves tighter. They also wear down the 40 points that another organization for the same purpose counts against the seat (`te_io_unsettled`), to nothing after 30 years.
- **A danger shared.** In a common defense, `te_shared_threat_measure` ([`power_blocs.md`](power_blocs.md) § "The shared threat") runs each month and leaves how much the
  members fear one outsider (`te_io_th`, 0 to 100, and `te_io_tn`). It rises at once and fades over five years. It gives up to 20 points to wanting to stay, except for a member on cordial
  terms with that country, and up to 20 on answering a call against that country alone. The page shows it.
- **What loses years.** Leaving loses all of them. Staying out of a call takes five where rule 5 costs 25 relations or more (`te_io_seat_shaken`), off the 30 that count however long it has sat there, so those who don't come are defended less readily themselves.
- **A revolution's winner** keeps the old government's years (`te_io_seat_heir`).
- **Saves from before this** count every member from the founding: nobody had kept the year it joined.
- **In the log:** the January `census` line has the members' average `years` (not capped) and the `danger`.
- **Not built:** joint exercises and a shared command, which the list names too.

## The AI

- **Founding** (`te_io_ai_found`): 3% a month for a great power, 2% for a major, 1% for a minor. It picks a purpose and
  a circle, unless it already sits in one for that purpose or would gather the unaligned from inside a bloc
  (`te_io_pick_open`), draws up a draft and sounds out every country it is for; two must be willing (`te_io_stance` of 30). It drafts
  nothing it couldn't pay the founding of (`te_io_ai_can_found`, logged as `cant_afford`), and keeps none it can't pay with its seat. Defense
  takes a rival. It founds no more of a purpose once the world has four (`te_io_max`); a player always may.
- **Relations** are read as `"relations(scope:X)"`, from the one country to the other. `scope:X.relations:this` is X with
  itself, always 0, and every figure below ran on it until 2026-12-25.
- **Stance** (`te_io_stance`): half the average relations with the members; +20 or -40 by fit; need; and what speaks
  against. Need for defense is 20 for each rival shared with a member and -60 for each rival *among* the members, whichever
  of the two declared it, so rivals form sides instead of one pact. As an organization is
  founded, a willing country whose rival has already sat down stays out (`te_io_seat_clear`), and so does one whose stance
  beside the others is below 0; for trade it is the members' share of world GDP, up to 25, for standards the same and 5, up to 20.
  Against: 40 for a like organization already joined, 60 without the influence or in the month of another seat (a player waits three days after a seat that takes influence, since the figure lags),
  60 under Isolationism, 40 for a common defense with another bloc's leader, 200 at war with a member, 200 for an embargo (a member outside a common defense: up to 100, by degree).
- **Whom it would have to defend** (`te_io_why_worst`, the owner, 2026-12-29: his game had two defense organizations of 55 and 53). Relations
  with the member it likes least, below 30 (`te_io_worst_at`), count against a common defense point for point, to 80: a stranger at 0 takes
  30. A sitting member weighs half, or every pact would come apart with its members' moods. Trade and consultation don't ask.
- **A draft fills one country at a time** (`te_io_draft`): the founder's best friends first, each weighing the founder and everyone who
  said yes before it. Until 2026-12-29 each weighed the founder alone, so a well-liked founder started with a whole continent. Those a
  player leaves out go on `te_io_wx`, and the rest don't weigh them.
- **Each reason is a value of its own** (`te_io_why_*`) that `te_io_row` keeps where it isn't 0, and the hover has a line for each, naming
  the countries behind it (`te_io_why_names`; the owner found the five totals vague, 2026-12-28). A new reason goes in one of the sums
  `te_io_st_need`, `te_io_st_against` or `te_io_st_terms`, in the row, and in `te_io_why_all` with its words; the test holds them together.
- **An embargo keeps two countries apart** (`te_io_embargoed`), for every purpose: no AI country asks in or is asked, a player's
  Apply button is shut, and a motion to admit lapses if one has begun. If it comes between two members, the one it was laid
  on wants to leave and the one that laid it doesn't, so sanctions don't empty a council. In a common defense it loses the full 200.
  Elsewhere it loses 100 times the part of the others' economy that embargoes it (`te_io_embargo_weight`), so one member's quarrel
  rarely drives another out and most of the group's does: Japan's alone cost the RCEP China in a 2026 game (2027-01-01). Nor does the
  AI embargo a fellow member for its laws alone (`te_io_fellow`, [sanctions.md](sanctions.md)). A player stays until voted out,
  and a start's founding members are held. The UN's arms embargo is no such pact and doesn't count. The Red Cross and a joint
  project that is research (the collider, the reactor) take no notice of embargoes (`te_io_heeds_embargoes`), as ITER kept Russia.
- **Members** move something about one idle month in four, mostly to let in a country that wants in. They leave below a
  stance of 0, and a member whose influence has been below 0 for three months running (`te_io_dry`, `te_io_dry_long`) counts 100
  against each seat and is looked at first. Until 2027-01-02 a single month was enough: in a 2026 game Germany left NATO in November,
  most likely over a short shortage, where the AI usually ends a few pacts and is above 0 again. `TE_ORGANIZATIONS left` and
  `left_embargoed` log the member's `influence` and `stance`. One whose authority has run out proposes to share no more, and counts 60 against it.
- **Refused once, not asked again soon.** After the members vote down a rule that asks more of them (11 to 13), no AI member proposes one there for five years (`te_io_ask_years`). In the overnight
  game of 2026-12-31 Shared Authority was moved five times in 16 months and never carried. `TE_ORGANIZATIONS rule_refused` logs the votes.
- One with a single member left ends.
- **Camps** split over defense, and are meant to meet elsewhere: another bloc's leader counts against a common defense, not
  against trade or consultation. In the 1946 game of 2026-12-25 the Soviet Union and France each led a defense of their
  own, and both sat in Britain's council.

## State and Pulses

The global `te_io_store` is a container listing every organization; an organization is a container whose list `te_io_m` is
the one record of its members. `te_io_month` drops members that died or lost their own foreign policy
(`te_io_can_act`: the UN's test, but a government the UN doesn't recognize may sit here), settles votes, lets
the AI act and has each member's modifiers put right, one set again only when its size changes (`te_io_v_*` now, `te_io_a_*`
applied). A seat's price is `te_io_price_due`. `add_modifier` reads its multiplier against ROOT, a script value too, and a pulse has none: so `te_io_refresh`
runs in `te_io_events.4`, a hidden event of the country's own.

- **A founder that is no more** is followed by the member with the most prestige; a former empire's organization is then
  open to anyone.
- **A revolution's winner** takes the old government's seats and its place as founder (`te_io_repair_after_civil_war`):
  lists aren't inherited.
- **Switched off mid-game**, the next month ends every organization and takes the modifiers off (`te_io_teardown`).

## Organizations a Start Date Has

A campaign can begin with real organizations at their real size (asked for by the 2026 start, 2026-12-28). The rules above
were made for bodies that grow from three members, so a companion mod may set six things on a draft. Nothing in this mod
sets them, and an organization founded in play has none of them. The 2026 start's first
game opened with four (2026-12-28).

| On the draft | What it does | Without it |
|---|---|---|
| `te_io_sp` | A seat takes this much influence from every member, whatever its rank or their number | A defense of 32 takes 245, 490 from a major power and 980 from a great one |
| `te_io_hr` | 1: home soil (rule 4, choice 3) lies only in the regions of `te_io_rg` and `te_io_rg_<n>`, for an organization that isn't for a part of the world. The draft gives `te_io_rg` the founder's continent, so set it too. Every state there counts, incorporated or not (Greenland, Bermuda), and the rule's hover on the page lists the regions | NATO: `te_io_rg` 1, `te_io_rg_21` 1 for Canada and the United States, `te_io_rg_41` 1 for Turkey's Asian states, which are in the Near East |
| `te_io_rd` | Adds this many points to the chance that an AI member answers a call, before the limits of 2 and 95 | Level 3 gives 70% to two countries at 0 with each other and with the attacker, and 45% to a small one far away |
| `te_io_hy` | Until January 1 of this year its founding members, all who sit in it as it is activated, are held (`te_io_held`): the AI doesn't review them, doesn't move to expel them, and counts no other seat for the purpose against this one | A country in three councils always wants to leave one |
| `te_io_b` = 6 and the list `te_io_l` | It is for the countries on the list. Others may still apply and are much less welcome | A European NATO holds America an outsider |
| `te_io_nm` = 901 to 917 | NATO, CSTO, ASEAN, African Union, BRICS, Gulf Cooperation Council, Alliance of Sahel States, Comecon, ANZUS, Five Eyes, UKUSA Agreement, GATT, Mercosur, RCEP, ITER Organization, Organization of American States, Council of Europe. 306 is the Arab League, 701 the International Red Cross, 409 the International Standards Union. `te_io_em` picks the emblem. A start may also set `te_io_k_1` to `te_io_k_3` and `te_io_rg_1` to `te_io_rg_5`, or any part's `te_io_rg_<n>` (`te_io_rg` may be a part too). Another name takes a row in both lists of `te_io_custom_loc.txt` and a key | A name by purpose and circle |

In the start's effect, with `te_start_runs_organizations` answered yes in its copy of `te_start_date_triggers.txt`:

```
te_io_store_make = yes
c:USA = {
	set_variable = { name = te_io_pk value = 1 }	# defense
	set_variable = { name = te_io_pb value = 6 }	# a named list, still empty, so the draft sounds nobody out
	te_io_draft = yes	# seats the founder and leaves scope:te_io_o
	remove_variable = te_io_pk
	remove_variable = te_io_pb
}
scope:te_io_o = {
	set_variable = { name = te_io_nm value = 901 }
	set_variable = { name = te_io_sp value = 50 }
	set_variable = { name = te_io_hy value = 2036 }
	set_variable = { name = te_io_u_11 value = 3 }	# 50 authority from each member; te_io_d = 3 still does the same
	set_variable = { name = te_io_y0 value = 1949 }	# the year the page says it was founded
	add_to_variable_list = { name = te_io_l target = c:USA }	# and so on, those who may join later too
}
c:GBR = { save_scope_as = te_io_c }
te_io_join = yes	# and so on for each member but the founder
te_io_activate = yes	# it writes the founding members down, all of them there since te_io_y0, and opens the organization
te_io_seat_since = { WHO = c:GBR YEAR = 1973 }	# then the true year of whoever came in later
```

- **Years instead of holds:** with `te_io_y0` and those calls, a 77-year-old alliance starts with its first members at the full 30 points of loyalty and readiness, and 20 more
  against the country they fear once the first month has measured it. That is what `te_io_rd` = 50 gave, so leave out `te_io_rd` and `te_io_hy`, or it counts twice.

- **A duty suspended:** `te_io_duty_suspend = { BY = c:USA WHO = c:NZL }`, after `te_io_activate`, keeps both seats. A call to defend
  the second still asks the first, but the rules move it no more (`te_io_unsworn`: no points from rule 5 in `te_io_duty_chance`) and staying out costs it nothing. It runs one way, ends while their relations are 80 or better (`te_io_duty_back`), and the
  member's hover on the page says so. A seat holds one such member. For ANZUS, where the United States has done so since 1986.
- **The Red Cross at a start:** draft it with `te_io_pk` 7 and `te_io_pb` 6, so that it sounds nobody out, then set `te_io_b` = 5 (for anyone), `te_io_rv_1` to
  `te_io_rv_3`, the years of the conventions in force, and `te_io_u_6` = 1, and seat everyone with `te_io_join`. Leave out `te_io_sp`: with it the free seat takes influence.
- **A standards union at a start:** draft it with `te_io_pk` 4, leave out `te_io_sp` (the seat is free only without it), and set `te_io_sd_<S>`, the year, for each
  standard already in use, with `te_io_so_<S>` if it was some country's own. Don't call `te_io_standard_adopt`, which pays the owner and charges the rest. `te_io_sq_<S>` = 1
  marks a standard older than the campaign: a country that joins later doesn't change over to it. `te_io_hb_<S>` on the owner keeps another union from giving it the honor again.
- **Several purposes:** set `te_io_pk_<k>` on the founder beside `te_io_pk` before the draft and remove it after. The first names it and counts toward `te_io_max`.
- **Its rules:** the draft has the defaults, and a start may set `te_io_u_1` to `te_io_u_14` on it beside the rest, for example
  `te_io_u_1` = 4 and `te_io_u_4` = 3 for NATO.
- **What still ends a held seat:** the member's own attack on another, the loss of its foreign policy (`te_io_can_act`), a
  motion that a player moves and the members carry, and a player's own wish. Who leaves and returns is held no more. A
  revolution's winner takes the old government's place in both lists.
- **When the year comes** the usual rules apply at once, so a country in three councils starts to look for the way out of
  those whose bonus isn't the best.
- **A government the UN doesn't recognize may sit** (`te_io_can_act`), so the African Union can have the Sahrawi Republic.
- **The announcement** goes to players outside it, and not on the campaign's first day. A member is never asked to join.
  One that the organization is for and whose relations with the founder aren't negative is invited (below), and the rest are only told.
- **Regional unions:** `te_io_union_ripe` reads the founding year too, and says no while `te_ai_may_count_bloc_years` does.
- The AI founds no more of a purpose once the world has four (`te_io_max`), those of the start among them.
- The 1946 start's NATO, Commonwealth and Coal and Steel Community are its own and don't use this. Its Comecon does, in January 1949, and so
  do its Arab League, Red Cross and International Standards Union (day one), UKUSA Agreement (March 1946), GATT (January 1948), Organization of
  American States (April 1948) and Council of Europe (May 1949; `companions/late_start_1946/docs/organizations_method.md`). A
  draft made in play by an AI draws a ready-made set of rules, so the start sets every rule it cares about after the draft.

## The Window

The Diplomacy tab of every country's panel lists the organizations it sits in (`te_io_country_list`; the owner, 2026-12-28), from the
country's own list `te_io_in`, which `te_io_refresh` rebuilds with its seats. A press opens the window on that page.

The motion stands right under the name, and nothing is drawn there when there is none (the owner approved the mock-up, 2027-01-01). Its bar
(`te_io_vote_bar`, `te_io_bar_*`) is every vote from the left: cast for, leaning for, undecided, leaning against, cast against. The
mark is fixed by what the motion needs, for only votes cast count: half, two thirds or all (`te_io_mx` 1, 2, 1000). Leave, Apply
and Lift Embargo are in the head. The facts and the gifts are a box each. The Church's page has our Standing beside the pope
instead. A league has a bar with a mark at 90% where it can win, and a joint project one of its bill.

**An invitation is answered on the page** (the owner, 2027-01-01: the event that asked before couldn't show the rules). `te_io_invite` posts a
toast, puts the organization on the player's list `te_io_iv` for 92 days and lights the alert Invitation to Join (`te_io_ivd`), whose click opens
that page with its rules unfolded (`te_io_open_invite_sgui`). The window lists it under Invitations, and Accept and Decline stand under its name
in Apply's place (`te_io_invited_sgui`). Accepting takes no vote, whatever rule 1 says, and asks the rest that applying does. AI countries decide in `te_io_activate`.

The rules are a row of buttons each, on the founding page and, folded under Show Rules, on an organization's. A player who can't move a change now, as one who isn't a member or while a motion stands, reads a list of the rules in force instead (`te_io_rules_read`): disabled buttons don't show which one is pressed. While a motion on a rule stands, that rule's row says what is proposed, and the motion box names the rule, the choice in force and what the change does to the strength (`te_io_prop`, `te_io_show_gain`).

`te_organizations_popup` (`te_popup` = `organizations`) opens from the Nation tab's International section, the foot of
the Diplomacy panel's Overview and the alert Vote Open (on the organization whose vote waits for us, the one settled soonest
if several do: `te_io_open_vote_sgui`): the list on the left, the chosen organization's page beside it, and
the founding page (`te_io_page` = `found`). It has the Private Actors window's size (owner, 2026-12-28), and its list and page
scroll apart. Each of the page's three lists opens on its first rows (12, 12 and 6) under a Show All with the count
(`te_io_more_sgui`). The script makes the rest only while it is on: a row weighs its country against every member, so all
of a council of 99 is about 10,000 readings of relations.
The founding page lists every willing country, each asked unless the player leaves it out (`te_io_invite_sgui`; kept in
`te_io_dx` until another purpose or circle is picked; Invite All empties that list and Invite None puts every country on it, `te_io_invite_all_sgui`), then up to eighteen that it is for but that wouldn't come, whose hover
says why (`te_io_draft_choose`). AI founders ask everyone willing.
A page is the one item of a list on the player (`te_io_view`, `te_io_dl`), because a container becomes a data context only
as a list's item. Its rows are containers drawn again by `te_io_show` each month and after each press. The members that an embargo stands between the player and are listed under the buttons (`te_io_embargoes`). Notices and events
can't reach a container by name. `te_io_ev_set` copies what a notice says to the player's `te_io_ev_*`. A text that stays open while other
notices overwrite those calls `te_io_told_name` on a country that carries the organization as `te_io_told`: a request for a vote on the asker
(`te_io_ask_named`), and a call to defend, an election and an agency's milestone on a country no player rules, saved as `te_io_carrier`
(`te_io_ev_carry`, 120 days). Every text about one organization names it (the owner, 2027-01-01); only the two alerts, which may stand for several, don't.
How a vote ended goes through `te_io_tell_vote`: in the feed, on screen or not at all, as Popups is set (`popup_settings.md`).

## On the Map

The map button beside an organization's name shows it in the Map Room (119): members, subjects brought in, whom it acts against and whom it votes on ([`journal_map_modes.md`](journal_map_modes.md) § The Systems' Maps).
