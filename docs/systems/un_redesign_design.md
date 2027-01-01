# United Nations Redesign — Design

> **STATUS: PHASES 1 (THE AUTHORITY MODEL), 2 (THE LADDER, THE CEILING AND THE FLOOR),
> 3 (GROUNDS, THE ITEMISED LEAN, AI VOTING IN SCRIPT, THE RECESS), 4 (THE DOCKET AND THE
> EVENT REWRITE), 5 (DUES, TEETH, REGIMES, SOVEREIGNTY, INTELLIGENCE), 6 (MISSIONS) AND 7
> (THE CHARTER'S NEW BUSINESS) IMPLEMENTED,** with joining missions at will added after
> phase 6. Phase 1 has been play-tested; phases 2–7, §0.7, §0.8 (subjects, diplomatic
> autonomy and suspended representation) and §0.9 (what a revolution's winner keeps) are
> pending in-game verification.
> Read
> [§0.14](#014-development-programs-sizes-what-a-contributor-gets-and-lobbying-effectiveness),
> [§0.13](#013-the-ai-weighs-what-the-un-costs-and-brings),
> [§0.12a](#012a-lifting-sanctions-the-targets-petition-and-the-regimes-upkeep),
> [§0.12](#012-phase-7-the-charters-new-business),
> [§0.11](#011-the-first-policy-grants),
> [§0.10](#010-the-policy-pillar-and-a-slower-credibility-ledger),
> [§0.9](#09-civil-wars-the-state-mirrors),
> [§0.8](#08-subjects-diplomatic-autonomy-and-suspended-representation),
> [§0.7](#07-joining-missions-at-will--rulings-and-open-checks),
> [§0.6](#06-phase-6-as-shipped--rulings-deviations-and-open-checks),
> [§0.5](#05-phase-5-as-shipped--rulings-deviations-and-open-checks),
> [§0.4](#04-phase-4-as-shipped--rulings-deviations-and-open-checks),
> [§0.3](#03-phase-3-as-shipped--rulings-deviations-and-open-checks),
> [§0.2](#02-phase-2-as-shipped--rulings-deviations-and-open-checks) and
> [§0.1](#01-phase-1-as-shipped--rulings-deviations-and-open-checks) before anything
> else if you are working on the code: they record where each phase deviates from the
> sections below. Written 2026-09-24 from a design
> discussion with the mod owner. It follows a survey of the UN as it stands (§1) and a
> bug-fix pass that shipped first (§1.4). Decisions the owner made are marked **(decided)**.
> Everything else is **(proposed)**: a starting shape to implement and tune, not a ruling.
> Items marked **VERIFY IN-GAME** cannot be proven from files. Every number is a starting
> point, and the numbers are collected in [§13](#13-tuning-constants).
>
> The current system is documented in [`journal_entry_systems.md` § United Nations](journal_entry_systems.md).
> This document describes where it goes next. Mandates, standing and lobbying all survive
> the redesign; §10 says how each one plugs in.

---

## 0.14 Development Programs: sizes, what a contributor gets, and lobbying effectiveness

Built 2026-10-05 at the owner's request, after a design review with them. Not yet seen in a
running game. It supersedes the Development Programs parts of §0.13 and §0.12 item 7: the
programme was one size, open to major powers, and its benefits were an arbitrary +5% commerce
ministry impact and **+25 bureaucracy cost**, chosen when the money "vanished into the void".
Now the money pays the World Development Fund's grants, so the contributor's benefits were
reconsidered.

**Sizes (decided).** A contribution starts at Token and moves a size at a time (Raise / Reduce
Development Contribution). Each size doubles the money and adds a quarter of Substantial's
benefits, so a nominal gift is the best value and the extra money goes to the recipients:

| Size | Share of GDP a year | Benefit factor | Infamy decay | Prestige | Standing a month (after 24 months) |
|---|---|---|---|---|---|
| Token | 0.0625% | 0.25 | +2% | +1% | 0.075 |
| Small | 0.125% | 0.5 | +4% | +2% | 0.15 |
| Modest | 0.25% | 0.75 | +6% | +3% | 0.225 |
| Substantial | 0.5% (the old programme's cost) | 1 | +8% | +4% | 0.3 |
| Generous | 1% | 1.25 | +10% | +5% | 0.375 |

`un_development_contributor_modifier` carries Substantial's values and is added with
`multiplier = root.var:un_dev_fund_benefit` at every site (the button, `un_dev_fund_resize`, the
§0.9 restore), so it moved from the plain to the multiplied mirror list in
`test_un_state_mirror.py`. A contribution from before the sizes holds it with no multiplier,
which is Substantial, the size it paid for; the entry's monthly pulse writes
`var:un_dev_fund_size` = 4 for it (`un_dev_fund_contribution_monthly`). The ministry bonus and the
bureaucracy cost are gone **(decided)**: the cost is the money. Changing size does not restart
the standing clock. The Development Programs buttons left `gen_un_button_descs.py`'s scope: their
modifier's unit values are not what a Token or Generous contribution gets.

**Token and Small (decided, 2026-10-06).** The owner asked for "a level or two below the
current Modest, maybe Small and Token". The sizes first built were Token, Modest, Substantial and
Generous, so the old Token (0.125%) became Small and a new Token went below it at half the
money. A size below that would get a benefit factor of 0 on the quarter-per-doubling ladder, so
there is one new size, not two. A save from the four sizes stored 1 for what is now Small: every
write of `var:un_dev_fund_size` since also sets `var:un_dev_fund_five_sizes`, so
`un_dev_fund_size_stored` reads an unmarked size one up (the same money and factor) and the
monthly pulse rewrites it. The marker keeps the variable's name, since a renamed one would leave
the old name read but never set, which the engine logs on every load. The AI's base size is
**(proposed)**: see the AI below.

**Who may give (decided).** Any represented member, whatever its rank ("it would not be strange
for Luxembourg to donate to the third world"), unless it withholds its dues (its money would not
reach the Fund) or draws a grant itself.

**The funding pillar counts the money (decided).** "It is not a benefit to the donator, and 8
countries giving 1M/wk and one giving 8M/week is the same as far as how much the UN can do."
Development left `un_programmes_running`; the pillar's ratio is now the programmes' part (the
other three, power-weighted as before) plus `un_funding_dev_money_ratio_value`: the
contributions a year over the represented members' GDP, against 0.7% (the UN's own aid target),
at most 1 together. It reads last month's `un_dev_fund_donations` snapshot, since the Fund's
update runs after the authority update.

**Lobbying effectiveness (decided).** The owner's first idea was a vote lean toward a donor's
proposals; they preferred recipients being more receptive to a donor's lobbying, since a member
cares about votes it neither proposed nor is the target of. They then asked for it as a reusable
modifier type, so other sources (the foreign ministry, rank, infamy) can carry it later. Two
script-only percent types (`un_membership_modifier_types.txt`, chosen by the owner over one
general type):
- `country_un_lobbying_mult`: with every member. Granted by nothing yet.
- `country_un_lobbying_fund_recipients_mult`: added to it with a member the Fund pays
  (`un_dev_fund_receiving`).

Their sum scales a campaign's monthly step and cap (`un_lobby_campaign_effectiveness`; the
stack cap of 20 is unchanged) and adds 80 points per 100% to a member's answer to a vote
commitment request (two itemised lines in both pledge actions' `accept_score`). Donors get the
recipients' type through `un_development_patron_modifier` (+20% at factor 1), applied at
`var:un_dev_fund_patron`: what the recipients remember, which moves a twelfth of the way each
month toward the contributor's benefit factor while its money reaches the Fund and toward 0
otherwise (`un_dev_fund_patron_pulse`, from the entry's pulse for members and non-members). A
month of Generous before a vote therefore buys little. The modifier is derived monthly, not
mirrored.

**The AI (decided: "rich AI countries much more likely to contribute, but typically only at a
nominal level").** Two scores:
- `un_ai_development_will` (start and stop, the usual pair): +15 at or above the members'
  average GDP per head, +25 at twice it (each step inside the band), +10 at notorious infamy,
  laissez-faire −10 (was −25). The other terms are as in §0.13.
- `un_ai_development_generosity` (size): only humanitarian regulations +20, championing +20 and
  recipients among its subjects, bloc partners and allies +10, less `un_ai_development_poverty`.
  A contributor moves up from Token to Small at generosity 0, then raises at 20 per size held
  above Small, and cuts back the band (25) below the line it raised at, so wealth alone stays
  at Small. **(proposed, 2026-10-06)** Small (`un_ai_development_base_size`) is the old Token's
  money.
- **Poverty and debt hold it back (decided, 2026-10-06).** In a test game the great powers the
  owner looked at all gave Modest: a great power almost always has a recipient among its
  subjects, bloc partners and allies, and that term was a full size. The owner asked for it to
  be smaller, and for being poor, "in treasury terms or GDP per head relative to other great
  powers", to be "a pretty strong reason to downgrade or not upgrade". The figures are
  **(proposed)**: the recipients term is half a size (+10), and `un_ai_development_poverty`
  takes −15 below the great powers' average GDP per head and −30 below half of it, and −15 from
  debt at a quarter of the ceiling on top of the shared treasury penalty (−10 at half, −25 at
  three quarters). The bar is `global_var:un_dev_fund_gp_avg`, the represented great powers'
  figures averaged country by country, snapshotted by the Fund's monthly update, for every
  member whatever its rank, so a rank change doesn't move it; the members' average stands in
  while no great power is represented. Every step is 15, inside the band. The reasons now sum
  to 50, so the AI no longer reaches Generous (60).

Generosity below assumes GDP per head at or above the great powers' average and no debt unless
the row says otherwise.

| Member | Will | Generosity | Gives |
|---|---|---|---|
| Rich great power, Established, no other reason | 25 + 5 + 5 = 35 | 0 | Small |
| Same, laissez-faire | 25 | 0 | Small |
| Same, debt at a quarter of its ceiling | 35 | −15 | Token |
| Great power with recipients among its allies | 35 + 15 = 50 | 10 | Small |
| Same, below the great powers' average | 50 | 10 − 15 = −5 | Token |
| Above-average great power, laissez-faire | 15 + 5 + 5 − 10 = 15 | 0 | nothing |
| Humanitarian champion with recipients among its allies | 20 + 20 + 15 + … | 50 | Substantial |
| Humanitarian member, nothing else | 20 + … | 20 | Modest |
| Same, below the great powers' average | 20 + … | 5 | Small |

### Files

- `common/script_values/un_economy_values.txt` (sizes, rates, factors, the recipients' memory,
  displays), `common/scripted_effects/un_economy_effects.txt` (`un_dev_fund_raise` / `_reduce` /
  `_resize`, `un_dev_fund_contribution_monthly`, `un_dev_fund_patron_pulse`, the Our Obligations
  lines), `common/scripted_buttons/un_buttons.txt`, `common/journal_entries/je_united_nations.txt`.
- `common/static_modifiers/extra_modifiers.txt` (`un_development_contributor_modifier`,
  `un_development_patron_modifier`), `common/modifier_type_definitions/un_membership_modifier_types.txt`.
- `common/script_values/un_authority_values.txt` and `un_authority_effects.txt` (funding pillar),
  `un_standing_values.txt` (accrual), `un_lobbying_values.txt` and
  `common/diplomatic_actions/un_lobbying.txt` (lobbying), `un_ai_values.txt` and
  `un_economy_triggers.txt` (`un_ai_development_recipients_among_ours`), `un_state_effects.txt`.
- `test_un_dev_fund_sizes.py`.

### IN-GAME VERIFICATION CHECKLIST (§0.14)

1. Fund Development Programs shows for a minor power and starts a Token contribution; the
   modifier list shows +2% infamy decay and +1% prestige, and the expense is 0.0625% of GDP a
   year.
2. Raise and Reduce move one size each; the modifier and the expense change at once, and the
   tooltips name the size and its weekly cost.
3. An old save's contributor shows Substantial in Our Obligations after a month, at the cost it
   paid before.
4. The funding pillar's tooltip shows programmes and development aid separately; development
   aid moves with the money, not with how many contributors there are.
5. After a year of contributing, Grateful Aid Recipients appears on the UN entry; a vote
   commitment request to a recipient shows the "contributions to the Fund" line, and a
   campaign on a recipient climbs faster than 3 a month.
6. Rich AI members start Token contributions and move up to Small; few go above Small. A great
   power below the others' average GDP per head, or borrowing, stays at Token
   (`te_debug_un.1` option x logs `dev_poverty`).
7. A revolution's winner keeps the contribution at its size (the §0.9 restore).
8. A save from the four sizes (2026-10-05) keeps each contribution's money: a Token becomes
   Small, a Modest stays Modest, and Our Obligations names the size it now has.

---

## 0.13 The AI weighs what the UN costs and brings

Reviewed and rebuilt 2026-10-03, at the owner's request: "if the development fund exists, poor
countries should want to join more in proportion to the amount they could get from it, and so
forth." Not yet seen in a running game. Every AI decision point the UN has was read; the table at
the end gives each one's verdict. The owner ruled on the five questions the review raised the same
day ([Owner rulings](#owner-rulings-2026-10-03)), and the build follows the rulings.

**Why.** The buttons a country uses to join, pay and contribute weighed a few laws and the UN's
authority, and nothing a member gains or pays:
- Join scored 50 for nearly every eligible country, whatever the dues or the World Development
  Fund meant to it. An isolationist great power scored 15 to join and 20 to leave, so it joined,
  walked out, sat out the five-year lockout (`un_withdrawal_penalty_modifier`) and joined again.
  Every member scored 10 to leave below authority 20.
- At Strong and Supranational every member scored 5 or 15 to withhold its dues from the tier
  alone, against 20 to pay again when out of default with debt under 0.25 of its ceiling, so
  healthy members toggled (the phase 5 roughness "may withhold, pay and withhold again"). A member
  in default scored 25 to withhold and below 0 to pay, so it never paid again. Withholding
  ignored the Fund: a recipient gave up a grant larger than its dues to save them
  (`un_dev_fund_good_standing` requires paying).
- Development Programs scored 25 for any great power at authority 40, and stopped only under
  laissez-faire or below authority 25. Peacekeeping stopped only at war or below authority 20.
  Both were ratchets (`scripting_best_practices.md`, "An Adopt Weight With No Repeal
  Counterweight Is a Ratchet"), and neither read a treasury in default.
- The Fund's vote lean was a flat +35 for any member under the line, whether its grant would be
  pennies or a tenth of its GDP.

Two of the owner's saves (Byzantium in 2042, and a later autosave; read with
`scripts/analysis/save_country_probe.py`) had **55 of 95** and **67 of 88** members withholding.
Their tiers, Established and Supranational, are inferred from the dues each member pays against
its GDP (0.2% and about 1%), not read. The probe shows no debt, so how many withholders were in
default rather than toggling is not known; and the count is a stock, so some may have begun
withholding at a higher tier and never paid again. The later save also shows how far the Fund's figures can range: one member holds
879B of the members' 895B GDP, its GDP per head is about six times the members' average, and every
other member but one sits under even the founding charter's line (a tenth of that average). At
Reform II the Fund there would pay several members more than their GDP.

### The shape

Each of six button pairs reads **one score per country** (`common/script_values/un_ai_values.txt`)
and a line on it: the "on" button scores only at or above the line, the "off" button only a band
below it. Between the two neither scores, so a country sits where its conditions put it, and how
often the engine lets the AI click only sets how fast it gets there (the global-warming policies'
shape, `global_warming_ai_values.txt`). Each band is wider than any yes/no term that flips on its
own (debt crossing 0.5 or 0.75, devastation, famine, rank slipping a step, a climate emitter's
share); `test_un_ai_values.py` checks the pairing, the bands and the header table.

| Pair | Score | On at | Off below | On weight | Off weight |
|------|-------|-------|-----------|-----------|------------|
| Join / Leave | `un_ai_membership_will` | 0 | −25 | will + 5, at most 100 | −25 − will, at most 50 |
| Pay / Withhold dues | `un_ai_dues_will` | 0 | −25 | will + 5, at most 60 | −25 − will, at most 50 |
| Fund / Stop funding Development Programs | `un_ai_development_will` | 20 | −5 | will − 10, at most 50 | −5 − will, at most 50 |
| Raise / Reduce its size (§0.14) | `un_ai_development_generosity` | 20 × size held | that − 20 − 25 | generosity − line + 10, at most 50 | line − generosity, at most 50 |
| Contribute to / End peacekeeping | `un_ai_peacekeeping_will` | 20 | −5 | will − 10, at most 50 | −5 − will, at most 50 |
| Champion / Stop championing the order | `un_ai_order_will` | 20 | −5 | will − 10, at most 50 | −5 − will, at most 50 |
| Undermine / Stop undermining the order | `un_ai_dissent_will` (minus the order stance) | 20 | −5 | will − 10, at most 50 | −5 − will, at most 50 |

**Money in one unit.** Every money term is a share of GDP a year at 20 points per 1%
(`un_ai_points_per_gdp_share`). The levy is −2 / −4 / −8 / −20 at Contested / Established /
Strong / Supranational. The Fund counts the same way through **`un_dev_fund_prospect_value`**
(`un_economy_values.txt`, beside the Fund's other figures): the weekly grant a country would
draw this month as a represented member paying its dues. That is its own grant while it draws
one, and otherwise, if its GDP per head is at or under the line, its people's share of the pot
counted beside the people the Fund pays now. A joiner would also shift the members' average a
little; that is ignored. So a grant the size of the dues cancels them. The term
(`un_ai_money_points`) stops at +40, a grant of 2% of GDP a year, because past that the score
would drown every other reason. It reads a non-member's GDP per head live: the Fund's snapshot
covers members only.

**The membership score**, member or not, so one figure decides both doors:
- 30 base; great power +20 and major power +15 (a great power gets both);
- isolationism −80, humanitarian regulations +20, limited war +20, total war −40;
- money (the Fund against the levy);
- staying out costs: +5 from Established and +5 more from Strong (the pariah modifiers), +30 at
  Supranational for a major power or a nuclear programme or arsenal (the standing case);
- a failing UN: from authority 30 down, −3 a point (−30 at 20, −60 at 10, −90 at 0), so members
  leave as the crisis deepens, those with the weakest reasons first (ruling 2): a typical small
  member (about 40) near authority 8, one with weak reasons (about 25) near 13, a great power or a
  humanitarian member (60 and more) only as the UN dies;
- help only a member can ask for: +10 with a state below 8 SoL or above 5% devastation, +10 for a
  famine while the World Food Reserve stands;
- the conventions in force, by the regimes' own tests (`un_ai_convention_terms`, −40 to +15): a
  climate emitter −15, an NPT threshold state −15, a rights violator −15, a colonial power under
  the decolonisation declaration −15, a refugee host −5, a naval power under the law of the sea
  −5, the space leader −10 and an orbital battlestation −15, a heritage site +5, the cultural
  hegemon −25, a nuclear power under the prohibition treaty −30 (a programme −10); a low emitter,
  a guaranteed NPT state, a refugee source and a space laggard +5;
- a champion +20, an underminer −30, the founding charter's rejectionist −20.
No term reads war, which flips on its own. The great-power term was +30; it is +20 so that rank
slipping a step stays inside the band.

**The dues score:** 30 base; the treasury penalty (default −60, debt at 0.75 −25, at 0.5 −10)
times **`un_ai_dues_net_cost_factor`**, which is 1 with no grant and 0 when the grant the member
keeps by paying covers its dues (a member in default whose grant exceeds its dues makes money by
paying); money; champion +40, underminer −60, isolationism −25, humanitarian regulations +10,
permanent member +10; and +20 once Article 19 has taken the vote.

Worked examples (no conventions in force, no stance unless named):

| Country | Membership score | Verdict |
|---------|------------------|---------|
| Small poor non-member, Established, a state below 8 SoL, no Fund | 30 − 4 + 5 + 10 = 41 | joins (46) |
| The same at Supranational, no Fund | 30 − 20 + 10 + 10 = 30 | joins (35) |
| The same at Supranational, a grant of 3% of GDP | 30 + 40 + 10 + 10 = 90 | joins (95) |
| Major-power non-member, Supranational | 30 + 15 − 20 + 10 + 30 = 65 | joins (70) |
| Isolationist great-power member, Established | 30 + 35 − 80 − 4 + 5 = −14 | in the band: stays, and stays out once out |
| Isolationist minor member, Established | 30 − 80 − 4 + 5 = −49 | leaves (24) |
| Small member, authority 15 | 30 − 45 = −15 | in the band: stays |
| Small member, authority 5 | 30 − 75 = −45 | leaves (20) |

| Member | Dues score | Verdict |
|--------|------------|---------|
| Healthy, Supranational, no grant | 30 − 20 = 10 | pays; a withholder pays again (15) |
| Debt at 0.8 of its ceiling, Supranational, no grant | 30 − 25 − 20 = −15 | in the band: no change |
| Isolationist, healthy, Supranational | 30 − 25 − 20 = −15 | in the band: no change |
| In default, Established, no grant | 30 − 60 − 4 = −34 | withholds (9) |
| In default, Supranational, a grant of 3% of GDP | 30 + 0 + 40 = 70 | pays (60): the grant covers the dues, so the default counts 0 |
| Underminer, healthy, Strong | 30 − 60 − 8 = −38 | withholds (13) |

**Development Programs** (superseded in part by §0.14: wealth and infamy now start a Token
contribution, and a separate score sets its size) gives for a reason (ruling 4: most of the time the AI gives no money
without hope of larger gains, humanitarian leaders excepted): humanitarian regulations +20,
championing +20, recipients among its subjects, bloc partners and allies +15; great power +5,
interventionism or command economy +5 and Established or above +5 add to one of those but fall
short of the line alone (15); laissez-faire −25, isolationism −30, undermining −40, drawing a grant
itself −15, and the treasury penalty. **Peacekeeping:** humanitarian
regulations +20, limited war +15, great power +15, championing +15, Established or above +5, a
peacekeeping or stabilisation mission in the field +10; war −30, total war −20, isolationism −30,
undermining −40, and the treasury penalty. War is the one deliberate exception to the band rule
(−30 against 25), as it ended peacekeeping before, and the programme's ten-year cooldown, which
both buttons respect, holds it to one round a decade.

**Champion and undermine** read one signed stance (ruling 1): humanitarian regulations +25,
limited war +15, isolationism −30, total war −25, a permanent seat +10, the Multilateral
Institutions principle +10 to +20 (40 × its alignment), half the convention terms, UN sanctions on
us −20, a record that would support a condemnation −10, and authority as a mild pull of 0.15 a point
from 50 (+7.5 at 0, −7.5 at 100). A great power champions at +20, undermines at −20, and does
neither between; each stops 25 past its own line. Authority's whole swing (15) is inside the band,
so a power with good reasons either way never switches on authority alone; a neutral power never
takes a stance on it at all.

**The Fund's vote and proposal.** `un_lean_interests_development_fund` keeps a base of +30 for a
member under the line, and adds the grant preview (`un_dev_fund_grant_preview_share`) at the same
20 points per 1% of GDP, at most +30. Under the founding charter the Fund would pay only
contributions, and none can run before it stands (#672), so the preview is 0 and a poor member
votes on the base: the hope of contributions. `un_development_fund_ai_chance` is +15 under the
line plus the preview, at most +20. What the richer members give up depends on the charter
(ruling 5): under the founding charter the Fund takes nothing from the budget, so the richest lean
−5 and laissez-faire governments −5, and the voluntary Fund passes on the consensus; from Charter
Reform I it takes a share of the dues they pay, and the richest lean −25, the members above the
average −10 and laissez-faire governments −15, as before.

**Lobbying by stakeholders** (ruling 5, "not a lot"). On a resolution that accuses no one, the AI
members whose interests term reaches +35 lobby for it and those at −35 or less against it: at
most two a side, the strongest first, one campaign each, and only with 300 influence to spare
(twice the usual floor). They run no pledges. A poor member's +30 for the Fund under the founding
charter falls short of the line; a large grant at Reform I or II carries it over, and a
laissez-faire rich member under a reformed charter (−40) lobbies against. Other stakeholders: a
nuclear power against the prohibition treaty (−60), the cultural hegemon against cultural
diversity (−50).

**Events.** A read-only triage of every event option's `ai_chance` (109 blocks) found these, each
checked against the script before it was changed:
- `un_events.7` (a famine): A, a programme's cost, ×0.2 in default or at 0.75 debt; B ×0.5 in
  default; C, the only free answer, +6 in either.
- `un_events.4` (a collapse): A now costs a member not running the peacekeeping programme the
  programme's weekly cost, fading over five years (`un_peacekeeping_deployment_cost`, ruling 3; the
  mission bills only contingents sent at will), ×0.2 in treasury trouble for such a member, and +5
  for one running the programme, which already pays; B ×0.3 in treasury trouble; C +4 in it. Its
  modifier, Peacekeeping Force Deployed, no longer raises military goods costs, and gives +10%
  army experience gain.
- `un_vote.3` B (complying with a request voted against): ×0.2 for a major power in treasury
  trouble, which compliance bills a programme's cost.
- `un_events.34` A (the nationalists' demand to leave): ×0.2 for a Fund recipient.
- NPT: `un_events.14` A's +3 went to every state without a stockpile, threshold states included,
  which pay the treaty's inspections; it now reads `un_regime_npt_guaranteed`. C gives a threshold
  state +5, and `un_vote.3` C +50. C's stockpile test gained its `has_variable` guard.
- `un_events.6` B's +3 tested great-power rank, which every recipient has; it now reads the
  permanent seat (+3, +3 more when Reform II is next) and undermining (+4).
- `un_referendum.1`: holding +30 at odds of 40% or less, refusing +40 at 70% or more.
- `un_events.36` A (ratifying every convention missed while suspended): ×0.3 for a rights
  violator, a threshold state or the cultural hegemon.
- The vote lean on aid and peacekeeping requests (`un_lean_burden`): −30 for a major power in
  default or at 0.75 debt, which a carried request bills. Not for a full deployment's member
  already running the peacekeeping programme.

**The debug console.** `te_debug_un.1` option x logs every eligible country's scores to
`debug.log` (`UN_AI_SCORES` lines: member, the four scores, the order stance, the convention
terms, the money term and the Fund prospect as a percentage of GDP).

### Every AI decision point

| Decision | Where | Verdict |
|----------|-------|---------|
| Join, leave | `un_join_button`, `un_leave_button` | **Fixed**: the membership score |
| Withhold, pay dues | `un_withhold_dues_button`, `un_pay_dues_button` | **Fixed**: the dues score |
| Development Programs | `un_fund_development_button`, `un_defund_development_button` | **Fixed**: the development score |
| Peacekeeping programme | `un_peacekeeping_mission_button`, `un_end_peacekeeping_button` | **Fixed**: the peacekeeping score |
| The Fund's lean and proposal | `un_lean_interests_development_fund`, `un_development_fund_ai_chance` | **Fixed**: scale with the grant |
| Aid and peacekeeping request lean | `un_lean_burden` | **Fixed**: a major power's treasury |
| Event options | `un_events.4`, `.6`, `.7`, `.14`, `.34`, `.36`, `un_vote.3`, `un_referendum.1` | **Fixed** (above) |
| Founding the UN; the charter invitation | `un_found_button`, `un_events.1` | Fine: no Fund or dues exist yet |
| Human rights, arms control | their buttons | Fine: law-gated both ways, so the gap between the laws is the band |
| Champion, undermine | their buttons | **Fixed**: one signed stance, authority a mild pull (ruling 1) |
| The vote: lean, noise, veto | `un_vote_lean`, `un_vote_ai_cast` | Fine: one itemised lean the chamber prints (§0.3) |
| Lobbying | `un_lobby_ai_monthly` | **Fixed**: stakeholders lobby a little on a resolution that accuses no one (ruling 5) |
| Missions joined at will | `un_mission_ai_monthly` | Fine: scored, and debt and default bring contingents home |
| Proposals (the thin buttons and the phase 7 topics) | `un_buttons.txt`, `un_<key>_ai_chance` | Fine: each needs its case before it can be tabled |
| Food Reserve pledges | `un_food_reserve_pledge_ai_chance` / `_withdraw_` | Fine: grain held against famine at home |
| Lift sanctions | `un_lift_sanctions_button` | Fine |
| Convention proposals: an emitter tabling the climate accord, the space leader the space treaty | `un_events.17` A, `un_events.19` | Deferred: the regimes' costs there are small (−2% heavy industry, −5% space progress × E) |
| A refugee source answering resettlement | `un_events.103` B | Deferred: −SoL and −10 relations against A, but a reaction to emigration, with a Closed Borders bump, is in-fiction |
| The crisis-response influence cost | `un_events.10` A | Deferred: −10% influence, which nothing reads |

### Owner rulings (2026-10-03)

1. **Champion and undermine.** Any great power used to score +20 to champion below authority 30
   and +15 to undermine at 60 or more, stopping only at 80 and below 20. The owner: "a mild effect
   like that is fine, but it should not be strong; countries that otherwise should/shouldn't
   support the UN for good reasons shouldn't switch just because the authority is high/low." Built
   as the signed stance above.
2. **The crisis exodus.** Below authority 20 every member used to score 10 to leave. The owner:
   gradual rather than a sharp cliff, but it makes sense. Built as the membership score's crisis
   term.
3. **`un_events.4` A** charged nothing: the mission bills only contingents sent at will, and its
   modifier's only cost in money was +5% military goods. The owner: it should charge the
   programme's cost. Built as `un_peacekeeping_deployment_cost`, like the famine appeal's aid cost.
   The deployed modifier's +5% military goods went at the same time (owner): a contingent sent at
   will from the chamber pays money alone, so the force pays one cost too. The peacekeeping
   programme's modifier keeps its +5% (owner: troops sent abroad cost more), and both it and the
   deployed force give +10% army experience gain (owner: they come home more experienced than a
   garrison that never left). The programme's is a unit modifier on the journal entry, as arms
   control's are, so whether it reaches the army is an in-game check (item 14).
4. **Fewer AI contributors.** The owner: most of the time the AI should not give money without
   hope of larger gains; humanitarian leaders and the like may be the exception. Development
   Programs' rank and economic-law terms dropped to +5 each.
5. **Lobbying stakeholders.** The owner: yes, but probably not a lot, and the Fund should not be
   hard to pass before a charter reform, since it is voluntary. Built as the stakeholder lobbying
   and the founding-charter lean above.

### Known roughnesses

- **Every figure is a first estimate**, set against the saves' range and the old weights, not
  measured in play.
- The prospect ignores how a joiner shifts the members' average.
- `un_events.34` A still lets an isolationist or an underminer leave to save its dues. That is a
  fair motive, so only a Fund recipient is held back.

### IN-GAME VERIFICATION CHECKLIST (§0.13)

1. `event te_debug_un.1`, option x: `UN_AI_SCORES` lines appear in `debug.log` for every eligible
   country, with numbers, not blanks.
2. Once the Assembly has founded the Fund (option o raises the tier until it pays more than the
   contributions), a poor non-member's `fund_prospect_pct_gdp` is above 0, and its money term is
   20 per point of it less the levy, at most +40.
3. A member in default that draws a grant larger than its dues keeps paying, or starts paying
   again.
4. A healthy member at Supranational without a grant does not withhold, and one withholding pays
   again.
5. Over a few years, the share of members withholding falls well below the saves' 58% and 76%.
6. An isolationist great power member neither leaves nor rejoins on a five-year cycle.
7. A great power in default ends its Development Programs contribution and, once the
   programme's cooldown is over, its peacekeeping.
8. A Development Programs contribution starts only for a power with a reason (humanitarian
   regulations, championing, recipients among its partners).
9. In a vote on founding the Fund at Reform I or II, a poor member's interests line is above 30
   and grows with its grant preview. Under the founding charter the richest member's line is −5,
   and the Fund carries easily.
10. A great power with Humanitarian Regulations and nothing else starts championing the order
    below authority 83 (25 + the pull), and once championing never stops on authority alone; a
    great power with no stance laws neither champions nor undermines at authority 20 or at 80
    (`order_stance` in the dump stays between −20 and +20).
11. As authority falls below about 15, members leave a few at a time, those with the weakest
    reasons first; great powers stay to the end.
12. A major power answering a collapse with a full force shows Peacekeeping Deployment Expenses
    for five years, fading, unless it runs Contribute to Peacekeeping.
13. On a convention vote, at most two AI members a side run one stakeholder campaign each (the
    Delegations rows show them), for example nuclear powers against the prohibition treaty.
14. A country running Contribute to Peacekeeping, and one that sent a full force to a collapse,
    shows +10% in its armies' Weekly Experience Gain tooltip. The programme's comes from a modifier
    on the journal entry; if it does not show there, arms control's unit modifiers (kill rate,
    devastation) do not reach the army either, and both belong on the country.

---

## 0.12a Lifting sanctions: the target's petition and the regime's upkeep

Asked for by the mod owner on 2026-10-16 **(decided: the petition and the fix)**: before it, a
sanctions regime ended only when its enforcer pressed Lift Sanctions or the UN dissolved, so the
sanctioned country had no way out of its own, and a regime whose enforcer left the UN stood until
some other enforcer happened to press Lift Sanctions, which might never happen. Everything below
the two decisions is **(proposed)**: a first shape to tune. Not yet seen in a running game.

### The petition (`lift_sanctions`, no reform)

| Op | Key | Needs | Binding | Passes by | Kind | Grounds | Target |
|---|---|---|---|---|---|---|---|
| 30 | `lift_sanctions` | — | yes: blocked if vetoed | majority | decision | — | the petitioner |

- **Tabling.** A member under a full sanctions regime (`un_sanctions_target_modifier`). The
  voluntary sanctions a veto leaves cannot be petitioned against: they lapse in five years.
  Tabled on our own motion, so it takes the ordinary sponsor's cost (not the punitive one: it
  punishes no one), `un_ga_resolution_modifier` and the ten-year `un_request_cooldown`, plus the
  topic's five-year cooldown once it closes.
- **The framework.** It is shaped like a phase 7 decision and uses the same hooks
  (`un_charter_on_carried`, `un_lean_charter_interests`, the chamber's op switches, the AI button);
  justice owns it (`un_justice_*.txt`). Like an observer request its proposer is its target and
  its beneficiary (`un_resolution_target_is_beneficiary`), so a rival of the petitioner is not
  counted as eager to help it; it asks the members for nothing (`un_resolution_asks_pledges`
  leaves it out).
- **Carried.** The regime on the petitioner ends (`un_sanctions_lift_regime`): the modifier, its
  record, its months, the embargoes the Assembly imposed with it, and the enforcer's role, so the
  enforcer may table sanctions again. Credibility +1, as for any carried resolution. Moot, still
  +1, if the regime had already ended by the vote.
- **Vetoed.** Blocked outright: there is no lesser form of ending a regime. An AI permanent
  member vetoes it only while it still dislikes the petitioner (`un_lift_sanctions_ill_disposed`
  in `un_vote_ai_should_veto`): a veto is a hostile act, so a member that has made its peace
  votes against at most **(owner, 2026-10-16)**. An enforcer that is still the petitioner's rival
  takes the rivalry, the relations and its own term together, which puts it well past the veto
  line, so one with a seat vetoes, at the veto's usual cost.
- **Members who voted against.** The lift asks nothing of them, so since 2026-11-10 `un_vote.3`
  gives them only the acknowledgement (`un_vote_3_can_refuse`): no compliance standing, and no
  refusal to pay relations and infamy for.

### The lean (`un_lean_interests_lift_sanctions`)

The petitioner's ties reach every member through `un_lean_proposer`, so allies and blocmates
lean for it and rivals against. On top of that:

| Term | Lean |
|---|---|
| The regime's enforcer, while it still dislikes the petitioner (a rival, or relations Cold or worse: `un_lift_sanctions_ill_disposed`) | −30 |
| A member whose embargo the Assembly imposed (`un_embargo_by`) | −10 |
| The grounds: (50 − the petitioner's case) × 0.5 | −20 to +20 |
| A regime that has stood fewer than five years: −0.4 a month short | −24 to 0 |
| Free Trade / Isolationism | +10 each |

With the consensus term (+10) a member with no ties votes against a regime a year old whose
target's case is still near 50, and for one five years old whose case has fallen to 25. The
AI tables a petition (`un_lift_sanctions_ai_chance`) only once its case is below 50 and the regime
has stood two years: +20, +15 more below a case of 30, +10 more from the fifth year.

### The regime's upkeep (`un_sanctions_regime_monthly_update`)

Each month, from `un_justice_monthly_update`, every regime is kept to its record,
`un_sanctions_enforced_by` on the target:

1. **A regime whose enforcer no longer enforces it lapses** (`un_sanctions_regime_orphaned`): the
   enforcer left the UN (`un_membership_end_effect` drops its modifier), ceased to exist, or won
   or lost a revolution. A human target gets `un_sanctions_lapsed_notice`. This is the fix.
2. **A recorded regime whose modifier is missing gets it back**, × E: a revolution's winner
   inherits the record and not the modifier (§0.9). Before, a revolution that won in the
   sanctioned country shed its sanctions as a side effect.
3. **Each regime counts its months** (`un_sanctions_months`), which the lean's fresh-regime term
   reads. A regime is counted from the first month it is seen.
4. **An enforcer that no regime names any more is released** (`un_sanctions_enforcer_idle`): its
   target was annexed. It no longer has to pay credibility to lift nothing before it may table
   sanctions again.

A regime from a save made before the target recorded its enforcer names no one. Steps 1 and 2
leave it alone, and step 4 waits while one stands, since it may be any enforcer's. The enforcer's
button still lifts it, and so does the target's petition.

### Files

- `common/scripted_effects/un_justice_effects.txt`: `un_sanctions_lift_regime`,
  `un_lift_sanctions_on_carried`, `un_lift_sanctions_chamber_preview`,
  `un_sanctions_regime_monthly_update`.
- `common/scripted_triggers/un_justice_triggers.txt`: the regime's tests and the petition's gates.
- `common/script_values/un_justice_values.txt`: the lean, the AI's weight, the months display.
- The shared sites a charter topic touches: `un_propose_triggers.txt`, `un_propose_effects.txt`,
  `un_resolution_triggers.txt`, `un_charter_effects.txt`, `un_charter_values.txt`,
  `un_buttons.txt`, `je_united_nations.txt`, `un_chamber_sguis.txt`,
  `un_chamber_display_effects.txt`, `un_authority_display_effects.txt`,
  `un_overview_display_values.txt`, `un_chamber_widget.gui`, `un_layout_widget.gui`,
  `events/un_vote_events.txt`, `un_justice_messages.txt`.
- Tests: `test_un_lift_sanctions.py`, and the topic's rows in `test_un_charter_business.py`,
  `test_un_convention_registry.py`, `test_un_layout.py`, `test_un_overview_data.py` and
  `test_un_terms_tooltips.py`.

### Known roughnesses

- The topic cooldown is the Assembly's, not the petitioner's: one country's petition bars every
  other sanctioned country's for five years, as with every other topic.
- The embargoes a revolution's winner lost are not rebuilt with its modifier: `un_embargo_by` is
  a list, which the winner does not inherit.
- Whether an embargo pact itself survives a revolution is untested.
- `topic_lift_sanctions.dds` is a copy of `topic_sanctions.dds` until it has its own art.

### IN-GAME VERIFICATION CHECKLIST (§0.12a)

- [ ] Under sanctions, the Lift the Sanctions Against Us row in Propose a Resolution shows the enforcer and the months,
      and tables; not under sanctions, it says No Case.
- [ ] A carried petition removes the modifier and the Assembly's embargoes, and the enforcer's
      Propose Sanctions row opens again.
- [ ] A vetoed petition leaves the sanctions in place. An AI permanent-member enforcer that is
      no longer the petitioner's rival, with relations above Cold, does not veto.
- [ ] An enforcer that leaves the UN: the regime it enforced lapses the next month, with the
      notice to a human target.
- [ ] A revolution that wins in a sanctioned country: the sanctions are back on the winner within
      a month.

---

## 0.12 Phase 7: the charter's new business

Designed 2026-10-02 with the mod owner, from a list of proposals the owner reviewed point by
point. Owner decisions are marked **(decided)**; everything else is **(proposed)**. Shipped
the same day: [As shipped](#as-shipped-2026-10-02) records where the build departs from the
proposals. Not yet seen in a running game.

**Why.** Charter Reform I is named "Standing Mandate Force / Compulsory Jurisdiction" and
Reform II "Veto Restraint / UN Levy", but before phase 7 Reform I only raised the ceiling, and
the levy's budget (`un_budget_weekly`) was spent only by the lending facility. No topic read
`un_charter_level`. Phase 7 adds eleven topics. Nine are unlocked by a reform, so each reform
now buys business the Assembly could not take up before; the World Food Reserve needs no
reform **(decided)**. After the first build the owner moved the World Development Fund to no
reform too, growing with each reform (item 7) **(decided)**.

### The topics

| Op | Key (`un_topic_<key>`, `un_propose_<key>_*`) | Needs | Binding | Passes by | Kind | Grounds | Target |
|---|---|---|---|---|---|---|---|
| 18 | `cultural_diversity` | Reform I, UNESCO in force | no | majority | convention | — | — |
| 19 | `nuclear_ban` | Reform II, NPT in force, Nuclear Weapons rule | no | majority | convention | — | — |
| 20 | `court_referral` | Reform I | yes: an advisory opinion if vetoed | majority | decision | none (accuses) | the holder of a claimed state |
| 21 | `arms_embargo` | Reform I | yes: a voluntary embargo if vetoed | majority | decision | case 40 | a country |
| 22 | `credentials` | Reform I | no | two-thirds | decision | case 50 | a represented member |
| 23 | `standing_force` | Reform I | yes: blocked if vetoed | majority | decision | — | — |
| 24 | `observer_request` | Reform I | no | majority | pledge | — | the requester |
| 25 | `food_reserve` | — | no | majority | decision | — | — |
| 26 | `ceasefire` | Reform II | yes: a call for a ceasefire if vetoed | majority | decision | case 40 | the aggressor |
| 27 | `development_fund` | none (grows with each reform) | no | majority | decision | — | — |
| 28 | `referendum` | Reform II, the decolonisation regime | yes: blocked if vetoed | majority | decision | none (accuses) | the overlord |

The tag and the propose key are the same word for every new topic (the old topics differ in
three places). Veto restraint (§0.5 ruling 11) applies to the five new binding topics as to
the old ones: after Reform II a two-thirds supermajority of the members with a vote carries
each in full over a veto.

A reform is the **charter level** (`un_charter_level_value`): the gate is
`un_charter_has_reform = { LEVEL = 1 }` (or 2), shared by the propose triggers, the docket and
the chamber's rows. A row whose reform has not been adopted stays in the list and says
"Requires Charter Reform I" (or II), so the reform is something a player can see coming
**(proposed)**. Only the next reform's rows show, though: Reform II's business (rows and
journal-entry buttons; the Development Fund is no longer among it) is hidden until Reform I carries, so the list previews what the next
reform buys and nothing further off **(decided)**. The charter only resets with a dissolution, so nothing rolls back while the UN
stands; a UN that has slipped back to Contested keeps the business and enforces it weakly,
because every effect below is multiplied by `E` like the rest of the Assembly's.

### 1. Refer a Dispute to the World Court (`court_referral`, Reform I)

The peaceful counterpart to the military mandate: the same claimed land, with no case needed
against the holder.

- **Tabling.** A represented member with a claim on a state held by another represented member
  that is not its overlord or subject and not at war with it. The case picked is previewed;
  a human proposer gets the case with the best odds, the AI a random one.
- **The odds (decided: fixed tests plus chance, moved by standing and record).** The court
  finds for the claimant with a probability `un_court_claimant_odds`, 10–90%, never certain:
  base 50; the claimant's primary cultures are half the state's people +20 (a quarter +10), the
  holder's −20 (−10); the region is a homeland of a claimant culture +10, of a holder culture
  −10; incorporated by the holder −10; (claimant standing − holder standing) × 0.3, ±15; the
  holder's case strength × 0.15 up to +15, the claimant's × 0.15 up to −15. "They are less
  likely to rule that a paragon gives land to a pariah." The odds are stored on the resolution
  when it is tabled (`un_res_court_odds`) and shown on the card, and re-read when the court
  rules.
- **Carried.** A month after the vote the court rules (a roll against the odds then).
  - *For the claimant:* the holder cedes the state (`set_state_owner`; moot if it no longer
    holds it), +standing (complied with a binding decision), or defies the court: a defiance
    record, International Court Defied, −standing, a credibility debit, and for ten years the
    claimant may move for a mandate against it over that region without the case of 60.
  - *For the holder:* the claimant's claim on the region is removed, and for twenty years a war
    goal it adds against a state in that region costs extra infamy.
- **Vetoed.** An advisory opinion: the court still gives its view, nothing changes hands; a
  holder that the opinion went against loses a little standing.

### 2. Establish the Standing UN Force (`standing_force`, Reform I)

The "Standing Mandate Force" half of Reform I. A one-time founding resolution
(`un_inst_standing_force`), tabled by a major-power member.

- Peacekeeping and stabilisation missions no longer lapse for want of volunteers: the Force
  counts as one contributor, so it also adds to a mission's strength.
- It draws a share of the budget (`un_force_budget_share`), which the budget line shows and the
  lending facility loses.
- War goals against a country hosting an active peacekeeping or stabilisation mission: the
  Strong-tier surcharge (×2) now covers stabilisation hosts too, and at Supranational a
  **member** may not add such a war goal at all (struck on adding, with a notice);
  non-members only pay the surcharge **(decided: prohibited for members only)**.
- Vetoed: blocked outright (there is no weaker version of a standing force).

### 3. Arms Embargo (`arms_embargo`, Reform I)

- **Tabling.** A target with a case of 40 that is a rival of the proposer or at war with a
  member, and not already under an arms embargo.
- **Carried.** For ten years, × E: trade advantage −30% in small arms, ammunition, artillery,
  tanks and aeroplanes (imports and exports alike: Victoria 3 has one trade advantage per
  good), and military goods +5% dearer. −Standing. **(decided: the trade penalty replaces the
  strategic-reserve block, which was dropped.)**
- **Vetoed.** A voluntary embargo: half the penalty, for five years.

### 4. Suspension of Credentials (`credentials`, Reform I)

- **Tabling.** Against a represented member with a case of 50 that violates the human-rights
  convention's terms or has defied a binding decision (a defiance record of 10 or more). A
  permanent member only after Reform II.
- **Two-thirds, cannot be vetoed** (credentials are Assembly business, as in 1974).
- **Carried.** The member's representation is suspended for five years, or until its case
  falls below 30: no ballot, no tabling, no benefits, no permanent seat. It keeps paying dues,
  unlike a subject. −Standing **(decided)**.

### 5. Convention on Cultural Diversity (`cultural_diversity`, Reform I)

- A convention (`un_agency_ccd`), raised once UNESCO is in force.
- **Parties:** the Foreign Cultural Benchmark pressure on trailing countries is halved × E;
  minority cultures assimilate more slowly; homelands of their cultures decay more slowly
  **(decided: tie it to assimilation and homeland decay)**.
- **Loser:** the cultural hegemon, if a party, loses cultural pull. The hegemon leans hard
  against it.

### 6. Binding Ceasefire (`ceasefire`, Reform II)

- **Tabling.** Against a country that started a war it is fighting against a member, with a
  case of 40.
- **Carried.** A ceasefire order for 24 months: the aggressor's war support in every war
  against a member falls by 2.5 × E a month, until the war ends through the engine's own
  capitulation (there is no forced white peace). While the war goes on, the aggressor's
  dossier gains aggression every month and **UN authority suffers** (an order debit a month);
  when the war ends inside the order, authority gains (a delivery credit) **(decided)**. A
  peacekeeping mission opens in the victim's most devastated state when the war ends.
- **Vetoed.** A call for a ceasefire: a one-time hit to war support and nothing more.

### 7. World Development Fund (`development_fund`, no reform; tiered)

Revised with the owner after the first build **(decided)**: one topic and one institution,
tabled at any charter level; its form follows the charter level each month, so a reform
strengthens a standing Fund without a new vote.

| Charter | Weekly pot | Line (share of the members' average GDP per head) |
|---|---|---|
| founding | the voluntary donations alone | a tenth |
| Reform I | 5% of the budget + donations | a quarter |
| Reform II | a quarter of the budget + donations | half |

The line never falls below the GDP per head of the poorest member in good standing (represented,
not suspended, paying its dues: `un_dev_fund_good_standing`), and a member at or below it
qualifies, so the Fund always has at least one recipient **(owner, 2026-10-03)**. The floor is
snapshotted as `un_dev_fund_line_floor` before the line each month. The UN panel's World
Development Fund section lists who it pays, how much and the line, while it stands.

Fund Development Programs opens only once the Fund stands **(owner, 2026-10-03)**: before the
Assembly founds it, the programme's money would reach nobody. A contribution running with no Fund
(a save from before the gate) lapses at the next monthly update (`un_dev_fund_lapse_contributions`,
through `un_state_off`, as leaving the UN does) with a notice to the contributor.

The donations are the existing Fund Development Programs programme
(`un_fund_development_button`; since §0.14 it has five sizes, any rank may give, and its benefits
were redone): unchanged in rank, cost (0.5% of GDP a year) and benefits, but
while the Fund stands each represented, dues-paying contributor's programme expense pays the
Fund's grants instead of nothing. As first built (below), it needed Reform II and took a quarter
of the budget:

- A one-time founding resolution (`un_inst_development_fund`). A share of the budget
  (`un_dev_fund_budget_share`, a quarter) is paid out every week to represented members below
  half the members' average GDP per head, split by population, **into each recipient's
  investment pool** (`country_weekly_investment_pool_add`) **(decided)**; a recipient whose
  laws disable the pool receives it in its treasury instead.
- Poor members gain; rich members pay the levy and get nothing back; the lending facility has
  less to lend.

### 8. Treaty on the Prohibition of Nuclear Weapons (`nuclear_ban`, Reform II)

- A convention (`un_agency_tpnw`), needing the NPT in force and the Nuclear Weapons rule.
- **Armed parties** carry a treaty ceiling (`nd_treaty_ceiling`, the Nuclear Arms Limitation
  treaty's hook) that steps down by a fifth of their arsenal at ratification every five years.
  Dismantling already raises the taboo.
- **The taboo:** while in force it raises the nuclear taboo's target by up to 6 points with UN
  authority, beside the NPT's 8 and the CPPNM's 4 **(decided)**.
- Nuclear powers lean hard against; at Supranational an outsider with an arsenal already
  carries a standing case of 50.

### 9. Supervised Self-Determination Referendum (`referendum`, Reform II)

- **Tabling.** Needs the decolonisation declaration in force. Names an overlord member and one
  of its direct subjects with liberty desire 50 or more.
- **Carried.** The overlord holds the vote or refuses. Held: independence (`make_independent`)
  with a chance from the subject's liberty desire (20–90%), or liberty desire falls; +standing.
  Refused: a defiance record, −standing, and the subject's liberty desire rises.
- **Vetoed.** Blocked outright.

### 10. The World Food Reserve (`food_reserve`, no reform)

- A one-time founding resolution (`un_inst_food_reserve`) **(decided: no reform needed)**.
- Members with a Strategic Reserve that stores grain may **pledge** a share of it, and stop
  pledging, from the journal entry; the AI pledges when it holds grain to spare.
- When an aid mission opens, the reserve draws grain from the pledgers' stockpiles, and the
  mission's state gets extra food security for a year; each pledger drawn on gains standing.
- **Hunger and authority (decided).** While the reserve is in force the UN answers for hunger:
  the delivery pillar takes a hunger term from the share of the members' people living in
  famine states, down to −10, and gives +3 when that share falls below half a percent.

### 11. Request Electoral Observers (`observer_request`, Reform I)

- A request, like aid: a member with elections asks for observers; the requester is the
  target.
- **Carried.** A fourth mission kind, `electoral` (type 4), in the requester's capital. The
  observers are paid from the budget, so the mission needs no contributors and never lapses
  unstaffed. While it runs, Election Interference against the host is easier to detect and its
  cut to electoral confidence is halved, and the host's legitimacy rises × strength.
- **Succeeds** when an election campaign ends while it runs; **fails** if the host stops holding
  elections or is attacked; lapses after five years without an election.

### Identifiers

- **Institutions** are not conventions and are not agencies: nobody ratifies them, so their
  in-force flags are `un_inst_<key>`, not `un_agency_*`, which the convention registry reads
  as conventions.
- **Ledger reason codes** 27–39 and **standing reason codes** 36–47, in blocks per owner
  (below). Convention refusals use the `1NNk` codes of their proposer events.
- **Events:** the conventions' proposer events are `un_events.37` (cultural diversity) and
  `un_events.38` (nuclear ban); everything else is in its own namespace and file
  (`un_court`, `un_ceasefire`, `un_referendum`, `un_charter`).
- **Hooks the framework provides** (`common/scripted_effects/un_charter_effects.txt`):
  `un_charter_monthly_update` from `un_global_authority_on_action`, `un_charter_on_dissolve`
  from `un_dissolve`, `un_charter_on_carried` from `un_vote.2`'s carried branch (each topic's
  `un_<key>_on_carried`), and `un_lean_charter_interests` (each topic's
  `un_lean_interests_<key>`) from `un_lean_interests`.

| Owner | Topics | Ledger codes | Standing codes |
|---|---|---|---|
| conventions | `cultural_diversity`, `nuclear_ban` | 1371, 1381 | — |
| justice | `court_referral`, `arms_embargo`, `credentials` | 27–29 | 36–38 |
| order | `ceasefire`, `referendum` | 30–33 | 39–41 |
| economy | `development_fund`, `food_reserve` | 34–36 | 42–44 |
| missions | `standing_force`, `observer_request` | 37–39 | 45–47 |

### As shipped (2026-10-02)

Built the same day by five owners over a shared framework. Every figure below is a named
script value in the owner's values file; the loc states several of them in words, so change
both. Where the build departs from the proposals above, the ruling says so.

**Framework.** `un_charter_has_reform = { LEVEL }` (`un_ladder_triggers.txt`) is the one charter
gate. Ops 18–28 are in the chamber's three switches and the widget, grouped under Censure and
Enforcement (21, 22, 26), Requests for Help (24), Courts and Self-Determination (20, 28),
Institutions of the United Nations (23, 25, 27) and the conventions (18, 19). Each topic has an
AI button on the journal entry. Reform II's rows (19, 26, 28) and its two buttons are
hidden until Reform I carries (`un_charter_reform_ii_in_view`, through
`un_chamber_reform_ii_in_view_sgui` in the widget and the buttons' `visible`); the propose gates
still ask `un_charter_has_reform`. The resolution triggers sort the topics as the table above
says; `un_resolution_veto_blocks` names the four with no graduated form, and
`un_resolution_asks_pledges` keeps an observer request out of `un_vote.3`'s pledge wording
(the UN's budget pays the observers, so there is nothing to refuse and a no-voter only acknowledges it). `un_vote.3` books no
standing or defiance for accepting or denouncing a court referral or a supervised referendum:
only the country each names answers for it, in its own event (`un_court.2`, `un_referendum.1`). The Standing Force and
the Fund each take a share of the budget (`un_force_budget_share` 0.1,
`un_dev_fund_budget_share` 0.25, `un_charter_values.txt`), and the lending facility lends from
what is left (`un_budget_free_weekly_value`). Each topic and each new agency has its own icon
file, for now a copy of its nearest older topic's. `test_un_charter_business.py` pins the hooks,
the classification and the loc.

**Rulings.**

1. **The World Court** (`un_justice_*`, `events/un_court_events.txt`).
   - Tabled by a member with standing 20 or more against a represented member that holds a
     state it claims and is not its overlord, its subject or at war with it, the state not
     being its capital.
   - The odds are computed on the state with the claimant as ROOT, clamped 10–90, from the
     terms above (a missing standing counts as 50). The odds at tabling are kept on the
     resolution and shown on the card and in the vote events; the chamber preview rounds them
     to ten. The court rules 30 days after the vote and **recomputes** the odds then.
   - The state's region is stored at tabling (`un_res_court_region`), and a tabled state that
     merges away during the vote is re-pointed monthly (`un_court_referral_restate`). The court
     sits whenever a case was tabled; the case is moot, with nothing booked and the claimant
     told, if the holder no longer holds the state, has made it its capital, or either party is
     gone.
   - Obeying cedes the state (`set_state_owner`): +1.5
     credibility × the holder's weight (ledger 27, the state), standing +2 (code 5), and the
     ICJ is founded if it was not. Defying costs −2.5 credibility × weight (ledger 28), standing
     −5 (code 26), the court's defiance record (6) and `un_court_defiance_modifier`, and opens
     a mandate case for the claimant over that region for ten years
     (`un_court_defiance_opens_mandate`, in `un_mandate_state_open`). A mandate tabled on that
     case carries `un_res_court_grounds`: its case threshold is 0, and the chamber's grounds
     line says why.
   - A ruling for the holder removes the claim and, for twenty years, charges the claimant 10 ×
     E infamy when it holds a `conquer_state` or `return_state` goal against an owner of part of
     the region, once per diplomatic play (`un_court_bar_charged` holds the play; only plays
     holding such a goal, and only `play_participant_*` goals: `on_wargoal_added` does not say
     which goal it was).
   - Vetoed: the court rolls the same odds as an advisory opinion; nothing changes hands; a
     holder it goes against loses 2 standing (code 38).
2. **The arms embargo.** Ten years, × E, in seven military goods (small arms, ammunition,
   artillery, tanks, aeroplanes, man-o'-wars, ironclads): trade advantage −30%, military goods
   +5% dearer; standing −6 (code 36). A target that voted for it, a vetoed embargo, or both, gets
   the voluntary form: half strength for five years, −3. A country under an embargo cannot propose
   one, and none names the proposer's ally, overlord or subject. The embargo lives in variables and the modifier is re-added monthly, for civil wars.
3. **Credentials.** Proposer standing 20 or more; not against its ally, overlord or subject. At
   carry the grounds are asked again: a target that has left the UN or whose case is below 30
   is not suspended (moot). Sixty months or until the case falls below
   30. `un_credentials_suspended` makes the member unrepresented (`un_member_represented`,
   `un_representation_suspended`, `un_member_represented_by_record`), so every bar a suspended
   subject meets applies, it loses any permanent seat for good and cannot host the
   headquarters; but its own dues stay assessed (`un_dues_self_assessed` = diplomatic autonomy,
   which also gates the dues buttons and the budget). Standing −8, or −4 if it voted for its own
   suspension (code 37).
4. **The Standing UN Force** (`un_force_*`, the mission files). One more head in every
   peacekeeping and stabilisation mission's strength (`un_mission_strength_heads`), which then
   neither lapses unstaffed nor fails empty. The Strong-tier surcharge already covered
   stabilisation hosts. At Supranational `un_teeth_war_goal_surcharge` strikes, instead of
   charging, each goal of a listed type that a represented member initiating the play holds
   against a host of an active peacekeeping or stabilisation mission (`remove_war_goal`; a
   notice to a human), except a goal of the type the play opened with. Each call takes the
   holder's first goal of the type, whatever it targets, so `un_force_strike_goal` repeats it,
   at most 30 times, while one against the host is left, and a goal of that type against another
   country that comes first goes too (#1892; until then one call per type left the rest). Such a
   goal gets back the doubled surcharge it paid, counted as the loop's calls less one
   (`un_force_collateral_refund_value`, #1896); without that, an AI re-adding it paid each time. A
   play opens with its type's `war_goal`, so `is_diplomatic_play_type` tells which
   (`un_force_has_strikeable_goal`;
   `test_un_force_play_types.py` pins the lists to vanilla's and the mod's plays). A
   `liberate_subject` or `transfer_subject` goal targets one of the host's subjects, not the
   host (`targets_enemy_subject`), so those two are also read and struck against each of the
   host's direct subjects (`un_force_goal_strikeable_on_subject`,
   `un_force_strike_subject_goal_type`, #2138, as the mandate's #1899). The opening goal, a
   later goal of the same type, and unification goals (never struck: every formable adds such a
   play) pay the surcharge, doubled, as before the Force; so does a suspended member. Subjects
   and holders of a bound mandate are exempt, as from the surcharge. Only the initiator is
   looked at, as by the surcharge.
5. **Electoral observers** (mission type 4, `un_msn_electoral`). Opened in the requester's
   capital, or its most populous free state. Strength = E × the budget factor × one fixed head;
   no contributors or volunteers. At strength 1: host legitimacy +5 and ideological covert
   defence +3 (`un_electoral_observers_modifier`, refreshed from the country pulse), state
   turmoil effects and radicals from movements −10%; Election Interference's confidence cut is
   halved. Progress reads 50 during a campaign. `on_election_campaign_end` marks the mission and
   the next monthly update closes it: delivery +1 (ledger 37, the state), host standing +3
   (code 45). It fails if the host is attacked or stops holding elections (ledger 38; abolishing
   elections also costs the host 2 standing, code 46), and lapses after 60 months without one.
   Not opened if the requester is at war, or no longer holds elections, when the vote carries;
   a campaign end counts only while the host holds the mission's state and its seat, else the
   mission lapses.
6. **The ceasefire** (`un_order_*`, `events/un_ceasefire_events.txt`). Only wars the aggressor
   fights on the attacking side against a represented member count, and the named victim must be
   a member defending in one of them. Each such month: war
   support −2.5 × E in each war, aggression record +1, and an order debit of 0.25 that accrues
   on the aggressor and is booked every six months and when the order ends (ledger 30), so a
   long order does not fill the twelve-entry log. The count (`un_cf_debit_months`) starts at 0
   when the order is imposed, with the order's other counters; until 2026-11-15 nothing set it,
   so the month's `change_variable` failed and no debit was ever booked (#1818;
   `test_un_ceasefire_order.py`). After three months of fighting on, standing
   −5 once (−2 if it accepted the censure; code 39). At imposition the aggressor records the
   victim's state count and capital region. The order then ends one of five ways (the
   `un_order_effects.txt` header): **kept** when the war with the victim is over, the aggressor
   fights no other member and gained nothing — delivery +0.75 (ledger 31; 1.5 until every delivery reward was
   halved on 2026-10-06, `un_cf_delivery_credit`), standing +2 (code 5) if
   within the three months, and peacekeepers in the victim's most devastated state; **defied**
   when it gained (the victim lost a state, became its subject, or lost its capital region to it)
   or the order ran out with the war on — credibility −1 (ledger 32) and nothing earned;
   **lapsed quietly** when the victim is no longer represented but the war goes on; and **ended
   without penalty** when someone other than the aggressor destroys the victim. The order is moot
   if the aggressor fights no member when the vote closes. An annexed aggressor's unbooked debit
   is lost. Vetoed: one war-support hit of 10 × E. Our Obligations shows an order
   against us, or against our enemy.
7. **The referendum** (`events/un_referendum_events.txt`). A subject may table its own. Odds =
   liberty desire rounded down to 5, clamped 20–90. Holding the vote: independence (a colonial
   subject is first marked a former colony) or liberty desire −20; either way, if the overlord
   still holds the subject when it answers, standing +4 (code 40) and delivery +1 (ledger 33). Refusing: liberty desire +15, `un_referendum_refused_modifier`
   × E for five years (prestige −5%, its subjects' liberty desire +0.05 a week), defiance 10,
   standing −5 (code 41), credibility −1 (ledger 32), and no referendum of its own for five
   years. An overlord that voted for it must hold the vote.
8. **The Development Fund** (`un_economy_*`). Any member while dues are assessed, at any
   charter level (tiered as item 7 above says: `un_dev_fund_budget_share_at_level` 0 / 0.05 /
   0.25 and `un_dev_fund_line_share` 0.1 / 0.25 / 0.5 by charter level, plus
   `global_var:un_dev_fund_donations`, the monthly sum of `var:un_development_expense_cached`
   over the programme's contributors that are represented and paying dues,
   `un_dev_fund_contributor`). Contributions flow even at Moribund, when the budget is 0. The
   members' average GDP per head is weighted by population. A grant is the
   recipient's share of the eligible members' people × the weekly pot, stored in
   `var:un_dev_fund_grant` and applied by a hidden event with the recipient as ROOT. It goes
   into the investment pool (`country_weekly_investment_pool_add`, which only the banking
   journal entry's weekly pulse moves into the pool) when the recipient's banking entry is
   active and nothing disables the pool; otherwise into the treasury
   (`country_tax_income_add`). Leaving the UN ends it at once (`un_membership_end_effect`).
9. **The World Food Reserve.** Pledging needs a seat, a Strategic Reserve Hub and grain
   unlocked; two journal-entry buttons pledge and withdraw. A new aid mission draws from
   pledgers other than its host holding 500 grain or more: each offers the smaller of 25% and 2,500 units, the
   mission takes up to 5,000 in proportion, through `st_res_grain_stored` and the reserve's own
   clamp and hub refresh, so no goods are made. Relief = drawn ÷ 5,000 (capped at 1) × (+0.15
   food security, −5% mortality) for twelve months from the state's next pulse; one delivery
   entry per draw (ledger 34, the state, × the relief); standing +2 per pledger (code 42). Not
   at Moribund. **Hunger:** the share of all members' people in famine states is snapshotted
   in authority step 3; while the Reserve stands the delivery pillar takes +3 below 0.5% and
   −10 × min(1, share ÷ 5%) above it, so delivery now runs −10 to +10.
10. **Cultural diversity.** Proposer with Mass Media, not the hegemon; UNESCO in force; authority
    40. Parties, × E: prestige +2%, `country_ideology_resistance_mult` +0.5 (the Foreign
    Cultural Benchmark already scales by 1 − that, so a trailing party bears half at
    Established and none at Supranational), assimilation −20% (shown as the cost), and homeland
    removal 30% slower (`state_homeland_removal_speed_mult`, a new script-only rate on the
    removal track, `homeland_values.txt`). A hegemon that is a party: cultural pull −10% × E.
11. **The nuclear ban.** Proposer with Nuclear Weapons and no warheads; the NPT in force;
    authority 40. Ceiling (`nd_tpnw_ceiling`, its own variable; the lowest of three ceilings
    binds) = floor(base × (5 − floor(months ÷ 60)) ÷ 5), the base being the arsenal in the
    party's first month; the clock does not run while the UN is Moribund. An unarmed party's
    ceiling is 0, so its programme is held: the proposal above named only armed parties, but a
    party that may not hold the weapon may not build it either, which is the treaty's point. An
    armed member is bound only by its own ballot: a yes vote, or a no vote it then accepts (the
    AI never accepts while armed). One that cast no ballot (Article 19, joined mid-vote), joins
    later, or has its representation restored (`un_events.36`) stays outside. Leaving while it
    stands books a walk-out on the taboo ledger. Taboo: + authority ÷ 100 × 6, cap of the UN
    part 20.

### Files

- Framework: `common/scripted_effects/un_charter_effects.txt`, `common/script_values/un_charter_values.txt`,
  `test_un_charter_business.py`; edits across the shared UN files listed in the framework
  commit.
- Justice: `un_justice_{effects,triggers,values,modifiers}.txt`, `un_justice_on_actions.txt`,
  `un_justice_messages.txt`, `un_justice_concepts.txt`, `events/un_court_events.txt`.
- Order: `un_order_{effects,triggers,values,modifiers}.txt`, `events/un_ceasefire_events.txt`,
  `events/un_referendum_events.txt`.
- Economy: `un_economy_{effects,triggers,values,modifiers}.txt`, `un_economy_buttons.txt`,
  `un_economy_on_actions.txt`, `un_economy_messages.txt`, `un_economy_concepts.txt`,
  `events/un_economy_events.txt`.
- Missions: `un_force_{effects,triggers,values}.txt`, `un_missions_modifiers.txt`,
  `un_missions_messages.txt`, `un_missions_concepts.txt`; the mission files; the state panel's
  UN tile.
- Conventions: the convention sites, `un_conventions_{effects,modifiers}.txt`, the homeland and
  nuclear taboo files.

### Known roughnesses

- The new topics' icons are copies of older ones.
- The chamber preview shows the court's odds rounded to ten (a tooltip cannot compute them from
  a temporary scope).
- The court's war-goal surcharge cannot tell which goal was added, so any `conquer_state` or
  `return_state` goal against an owner of part of the region counts, once per play.
- One court record per country: a second defiance replaces the first.
- The ceasefire's grace and standing loss are once per order, not monthly.
- A ceasefire victim's state count that falls for any reason (another war, a release) counts as
  the aggressor's gain; and when the aggressor already held part of the victim's capital region,
  the capital test needs the victim to have lost all of it.
- The vote events name a ceasefire's victim and a referendum's subject through their capital
  state's current owner (`Var('…').GetCountry` was thought to print blank here; it works, `gui_modding_guide.md` gotcha #11), so a capital lost before a
  later vote event renders shows the new owner.

### IN-GAME VERIFICATION CHECKLIST (§0.12)

- [ ] Each Reform I/II row reads "Requires Charter Reform I/II" until the reform, then tables;
      the Reform II rows and buttons appear only once Reform I carries.
- [ ] World Court: odds on the card and in the vote; ruling a month later; obey cedes the state
      (`set_state_owner`), defy opens the mandate case; `remove_claim` sticks. A play stored in a
      country variable compares with `?= root` (the surcharge's once-per-play key); a merged-away
      state and an annexed holder read as gone, and the case comes out moot.
- [ ] Embargo and credentials pickers never name the proposer's ally (`has_treaty_alliance_with`).
- [ ] Arms embargo: the trade-advantage penalty shows on the target's military goods.
- [ ] Credentials: no ballot, seat stripped next month, dues still billed, notices.
- [ ] Standing Force: an unstaffed peacekeeping mission does not lapse; at Supranational a
      member's `dp_return_state` play against a host keeps its opening goal and pays double
      infamy, and a `conquer_state` goal it then adds is struck while the play goes on
      (the mod's first `is_diplomatic_play_type`).
- [ ] Electoral mission: closes after a campaign ends; Election Interference's cut halved.
- [ ] Ceasefire: war support falls monthly and the war ends by capitulation; at most five log
      entries per order, the first after six months of fighting on
      (`docs/testing/un-tooltips-playtest.md`, "The ceasefire order's debit"). A peace that takes a state gives `.5` and no mission; a white peace
      gives `.3` and a mission; a victim suspended mid-war lapses quietly; the vote events name
      the victim and the subject (`SCOPE.sCountry(…).MakeScope.Var(…).GetState`).
- [ ] Referendum: `make_independent` on a dominion; the roll matches the shown odds.
- [ ] Fund: the grant shows its weekly amount; pool vs treasury routing.
- [ ] Food Reserve: a pledger's grain falls by the drawn amount, a host's is never drawn; relief appears within a month;
      the Delivery bar can go negative.
- [ ] Cultural diversity: the benchmark halves at Established; homeland removal slows.
- [ ] Nuclear ban: "Held to N by the UN ban" on an armed party; the taboo's UN part rises.

---

## 0.11 The first Policy grants

Built 2026-10-02 at the mod owner's request, from a review of where
`country_un_authority_target_add` (§0.10) belongs. Not yet seen in a running game.

**The grants.** Each is a standing choice a country keeps: a law, an institution, a doctrine,
a building. One-off acts stay in the ledgers. A positive figure counts only for a member in
good standing; a negative one counts for anyone (§0.10 ruling 2). All are pinned in
`test_un_policy_pillar.py` (`GRANTS`).

| Source | Value | Where |
|---|---|---|
| Total War | −2 | `extra_laws.txt` |
| Traditional Rules of War | 0 | — |
| War Crimes Forbidden | +0.5 | `extra_laws.txt` |
| Humanitarian Regulations | +1 | `extra_laws.txt` |
| Limited War | +1.5 | `extra_laws.txt` |
| Isolationism (vanilla) | −1.5 | `INJECT:law_isolationism`, `extra_laws.txt` |
| Canton System, Sakoku (Isolationism's vanilla variants, #1406) | −1.5 | `INJECT:law_canton_system`, `INJECT:law_sakoku`, `extra_laws.txt`; the same law group as Isolationism, so never on top of it |
| Ministry of International Aid | +0.15 a level (+1.35 at the cap of 9) | the institution, `extra_institutions.txt` |
| Doctrine: No First Use / Existential Deterrence / Flexible First Use / Compellence / Warfighting | +0.5 / 0 / −0.5 / −1 / −1.5 | `nd_doctrine_mod_*`, on `je_nuclear_program` |
| The Burden of the Bomb | −1 × burden (0..1) | `nd_taboo_possession_cost`, on `je_nuclear_program` |
| United Nations Headquarters (the host) | +1 | `pm_un_headquarters` |
| Peace Palace | +0.5 | `pm_wonder_peace_palace` |
| Palais des Nations | +0.5 | `pm_wonder_palais_des_nations` |
| A party to the Antarctic Treaty (the Global Commons, 2026-10-16) | +0.25 | `un_antarctic_policy_modifier`, applied at ×1 from party status (`te_antarctic_policy_refresh`), never with the convention's enforcement multiplier |
| International Oversight (Frontier AI Control, era 13 phase 3, 2026-10-31) | +0.5 | `law_international_ai_oversight`, `te_frontier_ai_laws.txt`; only a member can enact or keep it |

**Rulings.**

1. **Sizing.** The weights sum to about 10, so a value every country held would move Policy by
   about 10× that value. One country's whole positive stack is +5.85 at weight 1 (Limited War,
   International Oversight, the aid ministry at 9, No First Use, the HQ and both palaces); a
   committed member great power without the buildings holds about +2.5 to +3.9. The whole
   negative stack is −6 (Total War, Isolationism, Warfighting, a full burden). The test holds
   the two stacks to +6 and −6.5 (+5.5 until International Oversight). A rogue superpower at
   ×5 can therefore take the pillar to its floor alone; that is intended.
2. **Nothing rides on the UN's own enforcement.** No grant sits on a modifier applied with
   `multiplier = un_enforcement` or `un_convention_multiplier`, whose tier-driven multiplier
   would feed authority back into its own target (tested).
3. **The taboo loop is accepted.** The nuclear taboo reads UN authority (its "un" part, up to
   +12 × authority / 100), and Burden of the Bomb scales with the taboo. Authority up, taboo up,
   burden up, Policy down: a damping loop, with a gain of about 0.01 per point of authority for
   one armed great power, slowed further by the taboo's 36-month approach.
4. **Journal-entry modifiers count.** The doctrines and Burden of the Bomb sit on
   `je_nuclear_program`. A journal entry's modifiers apply to its country and are read back
   with `modifier:`: the banking tools on `je_banking_cycle` carry
   `country_banking_intervention_max_add`, which the country reads that way in 44 places.
   **VERIFY IN-GAME** for this modifier (checklist).
5. **The palaces are one in the world.** Both are `unique = yes`: one level of the building in
   the whole world (the engine's definition; `docs/vanilla/wonder_buildings_reference.md`
   FAQ 1). The HQ is the host's alone. So each building grant is held by one country at most.
6. **Left out on purpose.**
   - Technologies: nearly everyone gets them, so they would act as a retuned base.
   - Human-rights laws: the rights regime already penalises them.
   - The programme and stance modifiers: funding and commitment already count them.
   - Modifiers scaled by enforcement: feedback (ruling 2).
   - Decrees: their modifiers sit on the state.
   - Bloc principles, colonial laws, treaty articles and the civil-rights buttons: a second
     tier, for a later change.
7. **The AI does not weigh it.** It is script-only, so it does not move the AI's law or doctrine
   choices.

### Files

- `common/laws/extra_laws.txt`: the Rules of War laws and the Isolationism INJECT.
- `common/institutions/extra_institutions.txt`: the Ministry of International Aid.
- `common/static_modifiers/nuclear_deterrence_modifiers.txt` (doctrines) and
  `nuclear_taboo_modifiers.txt` (Burden of the Bomb).
- `common/production_methods/unique_pms.txt`: the HQ and the two palaces.
- `common/modifier_type_definitions/un_membership_modifier_types.txt`: two decimals (0.15 a
  level), and the list of grants.
- `test_un_policy_pillar.py`: `GRANTS`, the ladders, the stacks, the enforcement guard.

### IN-GAME VERIFICATION CHECKLIST (§0.11)

- [ ] A member under Limited War: the law's tooltip lists "UN Authority Target +1.50", and the
      Policy tooltip's "Ours" line counts it times our weight.
- [ ] A member on No First Use: the Nuclear Weapons entry lists the doctrine's +0.50, and the
      "Ours" line includes it. This confirms journal-entry modifiers reach `modifier:`.
- [ ] A non-member under Limited War counts +0.00, with the red note; under Total War it counts
      −2 × its weight.
- [ ] The Ministry of International Aid at level 3 shows +0.45.

---

## 0.10 The Policy pillar and a slower credibility ledger

Built 2026-10-02 at the mod owner's request; the good-standing rule (ruling 2) was added the
same day, also at the owner's request. Not yet seen in a running game.

**What changed.**

- **An eighth pillar in the target, Policy.** The target is now the sum of eight pillars, the
  constant base (counted as one, as the panel and the player guide do) and seven computed
  ones: participation, commitment, credibility, funding, order, delivery and policy. Policy is
  `Σ un_policy_contribution` over every country, held to **−25 … +25** from all sources
  together (`un_pillar_policy_value`, `un_policy_cap` / `un_policy_floor`). A country's
  contribution is its `country_un_authority_target_add × un_actor_weight`, in full for a member
  in good standing and held at 0 or below for anyone else (ruling 2). A negative total takes
  authority down.
- **Credibility** keeps its design but moves to **−25 … +25** (`un_credibility_cap`, new
  `un_credibility_floor`) and fades with a **ten-year half-life** (`un_credibility_decay_factor`
  0.99424 a month = 0.5^(1/120)). Delivery and order keep the four-year half-life
  (`un_ledger_decay_factor`). The credibility bar divides by `un_credibility_cap`, so it
  rescales with the range and zero stays the centre line.
- **The delivery ledger is held to 0 … `un_delivery_cap`** after every entry and after the
  monthly decay (`un_delivery_ledger_clamp`, 2026-10-06). Uncapped, it banked a surplus: the
  2015 observer save held 24.9 against the cap of 10, so the pillar sat at +10 for years,
  far from the "+7 in a quiet world" estimated below. A shorter half-life was the second
  lever considered; the owner chose to try the cap alone first.
- **Every delivery reward was then halved** (2026-10-06), the half-life kept. Under the cap
  the 1983 observer save still read 9.6 to 10: at four years' memory about 0.14 points a month
  holds the ledger at the cap, and single entries of 1 to 2 refilled it every few months.
  Owner: "keep the memory long, but you need more successes to keep the pillar strong." The
  figures elsewhere in this document are the pre-halving ones. Now: a mission accomplished 1
  (electoral 0.5), a mandate discharged 1, a ceasefire kept 0.75, a referendum held 0.5, a full
  World Food Reserve draw 0.5, an emergency loan accepted (`un_events.35`) 0.5; a full
  peacekeeping force or major relief effort (`un_events.4.a`, `.7.a`) 0.75, observers or
  what can be spared (`.4.b`, `.7.b`) 0.25, both × weight.
- **Votes go to credibility, outcomes to delivery** (same day, owner). A carried aid,
  peacekeeping or observer request had booked delivery (1, or 0.5 vetoed or below
  Established), and the mission it opened booked delivery again on success; it is now a
  credibility entry like every other carried resolution (+1, or +0.5). A failed mission had
  cost credibility −1; it is now a delivery debit of −1 (`un_mission_failure_delivery`),
  since it is the UN failing to deliver rather than anyone defying it. The delivery floor of 0
  means failures cancel recent successes rather than banking a deficit. Abused mandates,
  defied ceasefire orders, refused referendums, defied court rulings and members refusing to
  send aid or troops stay in credibility.

**Rulings.**

1. **The modifier is a points figure, scaled by weight.** `country_un_authority_target_add`
   (`common/modifier_type_definitions/un_membership_modifier_types.txt`, `script_only`) reads
   as "target points for a typical great power": a country's total is multiplied by its
   `un_actor_weight` (its share of world prestige against 10%, capped at ×5), so a superpower
   counts up to five times over and a micro-state rounds to nothing. Raw power share was the
   other candidate; it would have made every grant a number near 25, because the shares sum to
   1 where the weights sum to at most 10.
2. **Only a member in good standing adds; anyone can take away.** A member that is not
   undermining the organisation (`un_policy_counts_in_full`, `un_membership_triggers.txt`: it
   carries `un_member_modifier`, represented or suspended, and not `un_undermine_order_cost`)
   counts in full, for or against. Anyone else, a non-member or an underminer, has its total
   held at 0 or below (`un_policy_contribution`: `max = 0` before the weight). The reasoning,
   the owner's: a country that stays out of the UN or works against it, but behaves well
   (international aid, limited war), runs that conduct through its own channels and
   strengthens norms, not the institution, so it should not raise the UN's authority; bad
   conduct from anyone is the challenge the UN exists to meet and makes it look weak when it
   cannot answer, so it counts. That also gives an anti-UN strategy a lever: its harmful
   policies wear the UN down, its good ones do not prop it up.
   - **The clamp is on the total.** The engine exposes only the modifier's sum, so an
     outsider's good policies offset its own bad ones and add nothing beyond that. Splitting the
     modifier into a "support" and a "harm" half was the alternative; it would make every grant
     a classification and show players two similar lines.
   - **Championing earns nothing extra here.** Commitment already rewards it; counting it again
     would double one fact.
   - **Non-members still count**, which differs from participation and commitment (members
     only); that is how an outsider's harm reaches the target.
   - The panel's Policy tooltip shows the viewer's own line (`je_un_auth_policy_own`: modifier,
     weight, what it counts) and, while a positive total is being held at 0, says why
     (`je_un_auth_policy_own_held`, from `un_disp_policy_own_held`).
3. **Policy is read from the world, not booked.** It is not a ledger: it does not decay, has no
   log entries and no `un_ledger_policy`. A modifier that is gone stops counting at the next
   monthly update. `un_ledger_record` is never called with `PILLAR = policy`
   (`test_un_policy_pillar.py` fails if anything does).
4. **The grants were a change of their own** (§0.11). `test_un_policy_pillar.py` pins every grant
   (the modifier given a value anywhere under `common/` or `events/`) and fails on one that is
   not in its table. Sizing: the weights sum to about 10, so a value every country holds moves
   the pillar by about 10× that value. Never put the modifier on a modifier applied with
   `multiplier = un_enforcement` (or `un_convention_multiplier`), whose tier-driven multiplier
   would feed authority back into its own target.
5. **Why credibility slows and widens together.** A quiet world feeds the ledger about 0.1 a
   month. On the old four-year half-life that settled near +7, inside the old ±15. On ten years
   it settles near +17 (0.1 / (1 − 0.99424)), which would have pinned the old cap. The ±25 cap
   leaves room for a good decade without saturating.
6. **The snapshot, the trend and the dissolve follow the other pillars.** The monthly update
   copies `un_pillar_policy_prev`, snapshots `un_pillar_policy` before computing the target,
   and `un_dissolve` removes it.

**Existing saves.** The credibility ledger itself was never clamped, only the pillar read from
it. A save whose stock had run past ±15 shows the excess at once, up to ±25, so its target can
jump by up to 10 points in the month after loading. Authority itself still moves at most a
point a month. The policy snapshot appears at the first monthly update after loading, before
the target is computed from it.

### Files

- `common/script_values/un_authority_values.txt`: the tuning values, `un_policy_contribution`,
  `un_pillar_policy_value`, the target, `un_disp_pillar_policy`.
- `common/scripted_triggers/un_membership_triggers.txt`: `un_policy_counts_in_full`.
- `common/script_values/un_overview_display_values.txt`: the bar and trend values, and the
  viewer's own line (`un_disp_policy_own_*`).
- `common/scripted_effects/un_authority_effects.txt`: per-ledger decay, the snapshot and its
  previous-month copy. `un_ladder_effects.txt`: the dissolve.
- `gui/journal_entry_widgets/un_authority_widget.gui`: the Policy row, after Delivery.
- `localization/english/te_journal_entries_l_english.yml` (`je_un_auth_*policy*`, the
  credibility and help text) and `te_modifiers_l_english.yml` (the modifier).
- `test_un_policy_pillar.py`.

### IN-GAME VERIFICATION CHECKLIST (§0.10)

- [ ] The Why UN Authority Is Moving panel shows a Policy row after Delivery, at +0.0 with an
      empty bar, and the target is the sum of the rows shown.
- [ ] Give a country a static modifier carrying `country_un_authority_target_add = 2` (a
      scratch law or a debug modifier): its tooltip lists "UN Authority Target +2.0", and at
      the next monthly update the Policy row moves by 2 × that country's weight.
- [ ] A negative value moves the row left of the centre line, and the trend icon follows.
- [ ] The Policy tooltip's "Ours" line shows the viewer's modifier, weight and what it counts.
      As a non-member with +2, it counts +0.0 and the red line explains why; with −2 it counts
      −2 × weight. Pressing Undermine International Order as a member with +2 drops it to +0.0 at once in
      the tooltip, and in the row at the next monthly update.
- [ ] The modifier's own tooltip (on the law or static modifier carrying it) states the
      good-standing rule.
- [ ] Credibility's bar and tooltip read −25 to +25, and a reading of +12.5 fills half of the
      right side.

---

## 0.9 Civil wars: the state mirrors

Built 2026-09-26 on `fix/cw-un` for #461 (civil-war audit F2,
`docs/audits/civil_war_inheritance_audit.md`). Not yet seen in a running game.

**The problem.** A revolution's winner inherits `je_united_nations` with the loser's variables
and **none of its modifiers** (the saves: 12 modifiers to 0). The UN kept its per-country state
only as modifiers, so the day the rebels won, the nation was out of the UN. Its permanent seat
went to the next great power, and its programmes ended. The next non-member pulse deleted its
programme credit (337 months in the saves).

**The ruling (owner, 2026-09-26, decided).** The winner continues the nation. It keeps its
membership, founding status, the headquarters, its permanent seat, its programmes and their
credit, its conventions, and its terms under the regimes.

### The contract

- **Every UN state modifier has a mirror variable, `<modifier>_on`. The variable is the truth.**
  Since 1.15 (#1404) there are two kinds:
  - **Rebuilt:** the modifier is added beside its mirror and rebuilt from it. Membership,
    founding member, headquarters, the Security Council seat and the permanent seat, all on the
    journal entry.
  - **Declared:** `je_united_nations` declares the modifier (`scaling_modifiers_while_active`)
    while the mirror is set, so the variable is all there is. Nothing adds, removes, restores or
    reconciles it, its readers test the mirror, and a revolution's winner keeps it by
    construction. A loyalist winner would keep the rebels' as well, so an uprising may not
    join or found the UN (the Join and Found buttons, the charter's invitation, a treaty's
    enrolment, `un_events.10` and a founding conference's top power test
    `is_revolutionary = no`). The six programmes and stances, the two programme costs, and the sixteen
    convention modifiers, at the UN's enforcement. Nine of them sat on the country before
    1.15 (the law of the sea, the ICC and the physical protection of nuclear material from
    #474, then six more); all sit on the entry now.
- Not mirrored, because the monthly pulse derives them: the privileges, NPT enforcement, both
  pariah modifiers and the standing tier. Declared from variables of their own: the benefits, the
  dues, the Development Fund's patron and grants, the missions' cost and observers, the mandate's
  war support, the seabed royalty, every `un_regime_*` term (a presence variable that
  `un_regime_refresh_country` sets once an epoch), both arms embargoes and the sanctions regime
  (`un_sanctions_target_on`).
- **Every write of a rebuilt modifier goes through a helper** in
  `common/scripted_effects/un_state_effects.txt` (`un_state_on`/`_off`). `un_state_on` records
  the mirror only where the entry exists, so the modifier was really added. A country that signs
  the charter before its entry is active therefore stays outside, as before (see Known
  roughnesses). The removals are guarded: `remove_modifier` on a modifier the scope does not
  hold logs an error (#469), and the suspension strip runs every month.
- **A declared mirror is written by its variable's name**, since no effect may be handed a
  declared modifier's name (`test_journal_entry_shape.py`): `un_mirror_set`/`un_mirror_clear`
  (`MIRROR = <modifier>_on`), `un_convention_on` (`CONVENTION = <stem>`, which previews the
  modifier), and `un_programmes_end` / `un_conventions_end`, which end them all. A start
  previews its modifier with `show_as_tooltip`, and a programme or stance commits its influence
  for a week (`un_influence_pending`), which the influence gates count until the declared cost
  reaches the country.
- `test_un_state_mirror.py` fails on any add or remove of a mirrored or declared modifier whose
  statement list lacks its mirror write, and on any declared modifier the rebuild machinery
  names. A new rebuilt modifier needs a helper call, a line in each list in
  `un_state_effects.txt` and `un_state_triggers.txt`, and a line in the test's table; a new
  declared one needs a declaration, the `_on` helpers and a line in `test_un_scaling_modifiers.py`.

### When the entry is rebuilt

- `var:un_state_rebuild_pending` marks an entry whose modifiers may have been wiped. Three things
  set it:
  - the entry's `immediate`, which runs on every activation, and again on the record a winner
    inherits;
  - `un_repair_after_civil_war`, when the revolutionaries won (`var:te_cw_rebels_won = 1`).
    It is the UN's part of #467's shared civil-war layer: `te_civil_war_on_won`
    (`te_civil_war_on_actions.txt`) calls it after `te_civil_war_resolve_sides` has worked out
    the side. The value is 0 for a loyalist winner and for any secession outcome;
  - the debug wipe (`te_debug_un.1` option w).
- **`immediate` restores at once, and only restores** (`un_state_restore_all`). That works if it
  runs after the variables merge, which is the audit's reading of E3, and if
  `je:je_united_nations` resolves while the entry is being activated. No other `immediate` in the
  mod relies on that; the nuclear entry deliberately waits for its first pulse for the same
  reason (`nd_rebuild_posture_modifiers`). If it does not resolve, the restore adds nothing to
  the entry and the first monthly pulse heals it.
  - **It never forgets a mirror.** When the inherited entry's `immediate` runs, the revolution
    is still being wound up. The loser may still own a state, and `un_hq_country` may still
    name it. So a "not the host" or "the seats are full" read is not evidence then, and
    forgetting the headquarters or seat mirror on it could not be undone. What the restore
    declines stays missing, the pending mark stays, and the pulse decides.
- **The monthly pulse heals.** While the entry is pending and a mirrored modifier is still
  missing, the month only rebuilds and does nothing else (`un_state_heal_needed`). The rebuild
  (`un_state_rebuild`) restores, then forgets what still cannot be honoured. A modifier
  added in an effect block is invisible to the rest of that block, so the rest of the pulse
  would read the winner as a non-member. It would delete the programme counters, re-enrol it
  by treaty, brand it a pariah and re-read its regime terms as an outsider's. The heal costs the
  winner one month of dues, benefits and standing accrual. The programme counters are kept.
- **Otherwise, the modifier is the truth.** Every other month the mirrors follow the modifiers
  (`un_state_reconcile`). That is how a save from before this change gains its mirrors: the
  first pulse after loading records whatever the entry holds. A country that has left holds
  nothing, so nothing is resurrected. It is also how a loyalist winner drops any mirror it
  inherited from the rebels. The heal and the reconcile never run in the same month. A save
  loaded during a civil war whose loser has not yet had that first pulse loses its UN state
  once, as before this change.
- **The loyalist winner keeps its own entry,** so neither `immediate` nor the hook marks it,
  and the reconcile treats its modifiers as the truth. A rebel practically has no UN state of
  its own. In the saves, the rebel held no `je_united_nations` record during the war, so it
  could not join or run a programme.

### What the restore brings back, and what the heal forgets

- Membership and founding status come back for any member. A suspended member keeps them
  (§0.8), as it keeps its conventions, which are declared from their mirrors.
- The headquarters comes back only while we are the host.
- The permanent seat and the Council seat come back only while we conduct our own foreign
  policy, as `un_representation_monthly_update` would strip them otherwise. The seat also needs
  `un_permanent_seat_count` ≤ 5, counting our own mirror. The programmes are declared from their
  mirrors, and the heal ends them (`un_programmes_end`) where we no longer conduct it.
- Championing and undermining exclude each other. If a merge delivers both mirrors, the
  nation's championing is kept (`un_undermines_the_order`, and the heal drops the other mirror).
- `un_regime_stamp` is removed, so the next ordinary pulse re-reads our regime terms. The winner
  inherits the loser's presence variables, which describe the loser; without this they would
  wait for the next epoch.
- The restore never forgets. At the pulse heal, a mirror the rebuild still cannot honour is
  forgotten, never forced.
- **No rejoining in the gap.** The Join button, `un_events.10` option E and the charter
  invitation (`un_events.1`) are closed to a country holding the membership mirror. A winner
  awaiting its heal would otherwise rejoin, and take every convention in force, the refused
  ones included.

### The global pulse in the gap

`un_global_authority_on_action` may run before the winner's own pulse has healed the entry.

- `un_permanent_seat_count` counts the mirror as well as the modifier, so
  `un_seat_monthly_update` does not give the winner's seat away. It also leaves out dead
  countries: the loser keeps its modifiers until it is deleted, two weeks later.
- `un_hq_monthly_update` reads the host's membership through `un_member_represented_by_record`.

### The headquarters

- `global_var:un_hq_country` names a country object, and the loser is a different object from
  the winner.
- **Before `on_civil_war_won`:** annexing the loser moves the headquarters state to the winner,
  and `un_hq_on_state_owner_change` then enforced a single building. It would have demolished the
  headquarters on the winner's soil if the dead loser still resolved, and every headquarters in
  the world if it did not. Two guards now close this:
  - **The deferral.** When a headquarters state passes to a country that shares the named
    host's country definition without being the host (`un_hq_shares_host_definition`),
    `un_hq_on_state_owner_change` leaves the enforcement to the monthly update. The only
    countries sharing a living host's definition are its revolutionaries. This needs no engine
    ordering: by the monthly update the variable names the winner, or the host is alive and the
    new owner is a rebel, whose building then goes, a month later than before.
  - **The successor counts as host.** `un_hq_is_host` also counts a country that holds the
    headquarters mirror while the named host is not a living country. The single-building
    enforcement asks it in both of its branches.
- **At `on_civil_war_won`:** `un_repair_after_civil_war` calls `un_hq_adopt_as_successor`,
  which re-points the variable to the winner.
  It does so when the winner, alive, inherited the headquarters mirror, and the named host is
  either dead with the winner's country definition, or no longer resolves at all (then the winner
  must also be a represented member by the record).
- **Every month, as a net:** `un_hq_monthly_update` first asks every holder of the headquarters
  mirror to adopt, before anything can reassign the host. The hook works only if the loser
  already reads as dead at the win, which is untested. Without the net, the loser's deletion
  about two weeks later would hand the headquarters to a random member. It asks every holder,
  not a random one, because the lingering loser holds the mirror too. The adopt does nothing for
  the living named host or for the dead loser. The cost is one filtered pass a month.
- **A loyalist winner** is still the named, living host, and nothing changes.

### Files

- `common/scripted_effects/un_state_effects.txt` (new): the helpers, the rebuild, the heal, the
  reconcile, and `un_hq_adopt_as_successor`.
- `common/scripted_triggers/un_state_triggers.txt` (new): `un_state_missing`,
  `un_state_heal_needed` and `un_member_represented_by_record`.
- `je_united_nations.txt`: `immediate` marks and restores, and the monthly pulse heals first.
- `un_state_effects.txt`'s `un_repair_after_civil_war`, called from `te_civil_war_on_won`
  (#467's shared layer, `te_civil_war_on_actions.txt`). The UN has no civil-war hook of its
  own. Round 4 retired the UN's own `on_revolution_start` / `on_civil_war_won` hooks and their
  `un_cw_rebel` pointer. Only a save made on the development branch in between can carry the
  pointer, and nothing reads it.
- Write sites now go through the helpers: `un_ladder_effects.txt`, `un_hq_effects.txt`,
  `un_seat_effects.txt`, `un_membership_effects.txt`, `un_vote_effects.txt`, `un_events.txt`,
  `un_vote_events.txt`, `je_united_nations.txt`, `un_buttons.txt` and `te_debug_un_effects.txt`.
- `un_hq_triggers.txt` (`un_hq_is_host`, `un_hq_shares_host_definition`), `un_hq_effects.txt`
  (both enforcement branches, and the monthly reassignment by the record), `un_on_actions.txt`
  (`un_hq_on_state_owner_change`'s deferral), and `un_script_values.txt`
  (`un_permanent_seat_count`).
- The ways in: `un_buttons.txt` (Join), and `un_events.txt` (`un_events.1`, `un_events.10`
  option E).
- Debug: `te_debug_un.1` option w.
- `test_un_state_mirror.py`.

### Known roughnesses

- **The heal month.** If `immediate` does not restore everything, the winner draws no benefits
  for one month. It pays no dues and accrues no standing that month. Its regime terms come back
  the month after.
- **Untested engine behaviour:**
  - whether `immediate` runs after the merge, and whether `je:je_united_nations` resolves
    inside it;
  - whether the engine clears the modifier list after `immediate`;
  - whether `on_state_owner_change` fires on annexation;
  - how `exists` and `is_country_alive` read the lingering loser.

  Each is covered by a second path, not settled.
- **Not restored:** timed country modifiers the merge drops, such as
  `un_withdrawal_penalty_modifier` and `un_peacekeeping_cooldown`. A great power whose seat was
  voted away can therefore be seated again after a revolution, and a programme's cooldown
  resets.
- **Records naming the loser** (missions, mandates and resolutions; audit F14) still name the
  dead object.
- **During the war,** a rebel that takes the headquarters state at `on_revolution_start` is not
  the host. The building is demolished at the next monthly update, whichever side wins.
- **Owner question: should signing the charter without the entry count as membership?** A
  country without `intergovernmental_organizations` has no active entry when the charter
  arrives. It "signs" (`un_charter_signed`), gets no modifier and must join later, and then not
  as a founding member. The mirror keeps that behaviour. Recording the mirror anyway would make
  it a founding member when its entry activates.
- **The dead loser reads as a permanent member** until it is deleted, about two weeks after the
  win. It keeps its modifiers, so anything that iterates `is_un_permanent_member` sees one more.
  The seat count leaves it out.
- **The debug wipe** drops the journal-entry modifiers and the two country conventions only. A
  real revolution also drops the dues, the `un_regime_*` modifiers, the mission service cost and
  the cooldowns, so their return is not tested by the debug path. Nor are the shared layer's
  side resolution and `un_repair_after_civil_war`: no civil war ends, the headquarters
  variable still names us, and the wipe sets the pending mark itself.
- **A rebel with a UN record of its own.** Nothing stops the rebel's entry from activating in a
  long war. The saves showed none. If it does, the merge keeps the rebel's standing score and
  programme counters over the nation's.

### IN-GAME VERIFICATION CHECKLIST (§0.9)

1. **The debug wipe.** Run `event te_debug_un.1` and choose option w. It needs a member entry,
   ideally with a programme, a permanent seat and a convention.
   - Straight away, our entry says we are not a member, and the modifiers are gone.
   - At the next month, membership, founding status, the seat, the programmes and the
     conventions are back. The chamber still names us as a permanent member, and
     `un_standing_months_*` has not been reset.
   - The month after, privileges, benefits, dues, the standing tier and the regime terms return.
2. **A real revolution won by the rebels** (a member, ideally a permanent member hosting the
   headquarters).
   - At the win, check whether `immediate` rebuilt the entry (the winner is a member on the day
     of the win), or whether the first monthly pulse did (a member only after the month turns).
   - Check that the seat was not refilled, that the headquarters building still stands and
     that `un_hq_country` names the winner.
   - Right after the win, `un_headquarters_modifier_on` and `un_permanent_member_modifier_on`
     are still on the winner (the save probe shows them). The restore never forgets them.
   - Whether the rebel held a `je_united_nations` record of its own before the win.
3. **A revolution the loyalists win:** nothing about the UN changes.
4. **A save from before this change:** after the first month, each member holds the mirrors of
   its modifiers, and no former member has regained membership.
5. **`error.log` / `debug.log`:** nothing from `un_state_*`, and nothing from
   `un_repair_after_civil_war` / `un_hq_adopt_as_successor` at a civil-war win. The adopt's
   second test reads `global_var:un_hq_country.country_definition`, which assumes the engine
   does not evaluate it once the first test (the host no longer resolves) has passed.

---

## 0.8 Subjects, diplomatic autonomy and suspended representation

Designed with the owner and built 2026-09-25 on `feat/un-subject-membership`. This closes
the open question in §0.7 ruling 9 ("should a member lose its seat when it becomes a
subject?"). Not yet seen in a running game. The owner's decisions are marked **(decided)**.

### The rule in one paragraph

A country may join the UN if it conducts its own foreign policy. That means it is independent,
or it is a dominion, protectorate or tributary. A member that stops conducting its own foreign
policy keeps its membership, but its **representation is suspended**. It casts no vote, tables
nothing, and draws no membership benefits in its own right. It is treated as part of its
overlord in foreign affairs. If the overlord is a represented member that pays its dues, the
overlord **carries the seat**: the subject's GDP is added to the overlord's assessment, and the
subject keeps the membership benefits. When the member conducts its own foreign policy again,
its representation is restored automatically. Nothing about the member's government, laws or
economy changes. The rule is about who speaks for it abroad.

### Files

- `common/scripted_triggers/un_membership_triggers.txt` (new): `un_membership_eligible`,
  `un_member_represented`, `un_representation_suspended`, `un_dues_billed_to_overlord`,
  `un_seat_carried`, `un_member_draws_benefits`.
- `common/scripted_effects/un_membership_effects.txt` (new): `un_representation_monthly_update`,
  and the convention snapshot (`un_rep_convention_snapshot`, `un_rep_convention_forget`).
- `events/un_events.txt`: `un_events.36`, the one chance at conventions passed in our absence.
- `common/scripted_buttons/un_buttons.txt`: the six programme and stance buttons refuse a
  suspended member.
- The gates beside Article 19: `un_resolution_triggers.txt`, `un_vote_events.txt` (`un_vote.1`,
  and `un_vote.2`/`un_vote.3` for compliance), `un_chamber_sguis.txt`, `un_script_values.txt`
  (`un_vote_eligible_member_count`), `un_propose_triggers.txt`, `un_docket_triggers.txt`,
  `un_lobbying.txt`, `un_mission_triggers.txt`, `un_hq_effects.txt`,
  `un_permanent_member_triggers.txt`.
- The ways in and the outsiders: `un_buttons.txt` (Join; the dues buttons), `un_ladder_effects.txt`
  (invitations; the privileges on joining and leaving), `un_events.txt` (`un_events.1`,
  `un_events.10`), `un_teeth_triggers.txt`, `je_united_nations.txt` (enrolment, pariah, the
  monthly check, dues and privileges in the member block, the General Assembly line).
- Dues: `un_dues_values.txt` (`un_dues_assessed_gdp`).
- Modifiers: `extra_modifiers.txt` (`un_member_modifier` emptied; `un_member_privileges_modifier`).
- Display: `un_script_values.txt` (`un_member_count`, `un_suspended_member_count`,
  `un_eligible_country_count`, `un_carried_seat_count`), `un_chamber_display_effects.txt`
  (dues lines), `extra_concepts.txt` (`concept_un_suspended_representation`),
  `extra_messages.txt` (the two notices), loc in `te_journal_entries`, `te_concepts`,
  `te_miscellaneous`, `te_notifications`, `te_events`.
- Debug: `te_debug_un.1` option v.
- `test_un_membership.py`: every Article 19 gate also asks `un_representation_suspended`; the
  eligible types; every way in; the dues values; the privileges on every join path; the
  counts and journal lines.

### Rulings

1. **Eligibility is diplomatic autonomy (decided).** `un_membership_eligible` (country):
   - the country is not decentralized, and
   - it is independent, or its subject type is dominion, protectorate or tributary.

   These are the vanilla subject types with `can_start_own_diplomatic_plays = yes`, less the
   chartered company. The engine offers no trigger for that field, so the list is written out.
   `te_mon_is_board_subject` groups subjects by `autonomy_level` instead. Do not reuse it here:
   a personal union is autonomy level 2 but cannot start its own plays, so the two rules
   disagree on it.
   - **Chartered companies are excluded (decided).** The UN's own decolonisation regime
     (`is_qualifying_colonial_subject`) already treats one as a colony.
   - **Personal unions, puppets, vassals, colonies and crown lands are not eligible.** The
     overlord conducts their diplomacy.

   The mod's own subjugation action (`te_force_become_subject`) produces only tributaries,
   dominions and protectorates. A member subjugated that way therefore stays represented.
   - **A government marked unrecognized is not eligible** (2026-12-24, for a 2026 start's Taiwan, Kosovo and the
     like). The mark is the country variable `un_unrecognized_government`, which a companion mod sets on each such
     country at its start (`set_variable = un_unrecognized_government`). Nothing in this mod sets it, so no other game
     changes. A marked country can't join by button, charter or treaty, and is no pariah for staying out;
     `remove_variable` opens the door. One that is a member already keeps its seat. Read it through
     `un_government_unrecognized`.
   - **`is_country_type = unrecognized` is not that mark.** It is the standing the great powers denied Qing China or
     Persia in 1836. Decolonization ends it (`tech_marker_grants_on_action`, monthly), so in a late start it would lapse
     at once, and gating the UN on it would shut those countries out of an early UN in ordinary games.
2. **One trigger for every way in.** These all ask `un_membership_eligible`, where each used to
   ask `is_subject = no` and not decentralized:
   - the Join button;
   - the charter invitations and `un_events.1`'s trigger;
   - the treaty enrolment in the journal entry's pulse;
   - `un_events.10`'s outsider option.

   A dominion, protectorate or tributary can therefore join and is invited to sign. The
   founding button keeps `is_subject = no`: a founder must be independent. It refuses a government
   marked unrecognized, and a refounding conference neither asks one to join nor seats a leading
   power that has stopped being eligible (2026-12-25).
3. **Suspended representation (decided).** `un_representation_suspended` is a member that is
   not eligible. It is computed live, so it takes effect the moment a member is subjugated and
   ends the moment it is released or promoted. It sits beside every Article 19 check
   (`un_dues_vote_suspended`), with its own tooltip. A suspended member:
   - **casts no ballot** (`un_vote_can_cast_ballot`, `un_vote.1`'s trigger, which copies it,
     `un_chamber_ballot_open`, the chamber's vote control);
   - **is not counted in the two-thirds** (`un_vote_eligible_member_count`);
   - **tables nothing** (the seven topic `un_propose_*_possible` triggers and
     `un_propose_own_motion_possible`, which the eighteen conventions share);
   - **is offered nothing by the docket** (`un_docket_can_be_offered`; the peacekeeping and aid
     asks, `un_docket_peacekeeping_power` and `un_docket_aid_power`; the lending facility,
     `un_docket_loan_candidate`);
   - **cannot be lobbied** (`un_secure_commitment_action`, both sides);
   - **is not asked to comply with or ratify a passed resolution** (`un_vote.3`). Ratifying is an
     act of foreign policy, and the overlord makes those. The conventions it ratified before its
     suspension still bind it.
   - **holds no permanent seat.** The seat is stripped at the next monthly update and refilled
     by prestige as usual. This can happen: a personal-union junior may be of major-power rank,
     and so may have been a great power;
   - **does not host the headquarters.** The headquarters moves at the next monthly update, and
     a suspended member is never picked to host it;
   - **sends no contingent at will** (`un_mission_volunteer_eligible`). The major-power gate
     already rules out all but personal-union juniors. Contingents already in the field stay
     until their mission ends or the member withdraws them.
   - **runs no UN programme and takes no stance (decided).** The six start buttons refuse it:
     peacekeeping, development, human rights, arms control, champion and undermine. The
     monthly check ends any it was running, as their stop buttons would.

   A suspended member keeps its standing record and its ratified conventions. It can still
   leave.
4. **The overlord carries the seat (decided).** A suspended member is never assessed dues
   itself.
   - If its **direct** overlord is a represented member, the subject's GDP is added to the
     overlord's assessment (`un_dues_assessed_gdp`). The overlord's weekly dues, what a month in
     arrears adds, the budget and both GDP terms of the funding pillar all read that figure.
     Each carried subject is therefore counted once, on its overlord's bill.
   - If that overlord is also paying (not withholding), the seat is **carried**. The subject
     draws the membership benefits (ruling 5).
   - An overlord that withholds its dues withholds its subjects' share too, and their benefits
     stop while it does.
   - If the overlord is not a member, or is itself suspended, nobody pays and nobody benefits.
     The seat is dormant until the subject is restored. This keeps chains simple: only a
     represented overlord carries a subject.

   Arrears a member ran up before its suspension stay on its books. They neither grow nor
   clear while it is suspended; it faces them again when restored. The Withhold and Pay buttons
   are hidden from a suspended member.
5. **Membership and its benefits are separated.** `un_member_modifier` becomes the membership
   record alone, with no effects, because 196 lines read it as "is a member". Its bonuses
   (relations speed, +5 leverage, prestige, influence, defender escalation) move to
   `un_member_privileges_modifier`. A member draws the privileges modifier while it is
   represented, or while suspended and carried (`un_member_draws_benefits`). The
   authority-scaled `un_membership_benefits_modifier` follows the same rule. The monthly
   member pulse is the refresh site. The join paths add the privileges modifier at once, and
   `un_membership_end_effect` removes it.
6. **Annexation passes nothing on.** An annexed member's journal entry, and its membership with
   it, ends with the country. Every count is computed live. The annexer gains no vote, no
   seat, no dues and no benefits. A member that forms a new tag, or unifies others into itself,
   keeps its one seat, and the seats of the countries it absorbed end.
   `un_leave_organisation` stays the only effect that ends a membership by choice.
7. **Counts and thresholds agree by construction.**
   - **Represented members:** members that are eligible (`un_member_count`).
   - **Suspended members:** members that are not (`un_suspended_member_count`).
   - **Eligible nations:** countries that are eligible (`un_eligible_country_count`, which
     replaces `un_independent_country_count`).

   The numerator's set is a subset of the denominator's, so "N of M" never exceeds M. A simple
   majority counts ballots cast. The two-thirds counts represented members who are not in
   Article 19 arrears, taken when the resolution closes. A ballot cast before its voter was
   suspended stands. Article 19 already behaves this way.
8. **The journal entry says who takes part (decided).** The General Assembly line reads:

   > **General Assembly:** 61 of 74 eligible nations are represented. 3 more member states have
   > suspended representation because they lack diplomatic autonomy. Members hold 83% of world
   > GDP and 78% of its population.

   The second sentence appears only when a member is suspended, in a singular and a plural
   form. The GDP and population shares count every member, suspended ones included, and the
   line says "members". A new concept, `concept_un_suspended_representation`, states the rule
   on hover. The General Assembly concept stops saying that every member casts a vote.
   - A suspended member's chamber status line says that its representation is suspended, and
     whether its overlord carries the seat.
   - An overlord carrying seats is told in its dues line that its assessment includes them.
   - The chamber's two-thirds passage rule, which already names Article 19, names suspended
     representation too.
9. **Transitions are announced once.** The journal entry's monthly pulse keeps a marker,
   `var:un_rep_suspended`. On a change it posts `un_representation_suspended_notice` or
   `un_representation_restored_notice`. While a member is suspended, the check also strips any
   permanent seat and ends its programmes; the member block of the same pulse removes
   `un_dues_modifier`.
   There is no country-scoped on-action for a change of subject type (colony to dominion),
   so the pulse is the authoritative check. The gates do not wait for it, because the trigger
   is live.
10. **Non-members that cannot join are not pariahs.** The non-member pariah modifiers, and the
   Supranational standing case against outsiders (`un_case_standing_applies`), apply only to
   eligible non-members. Before this, every puppet and colony carried the pariah penalty for
   staying out of an organisation it could not join. An expelled country, or one that walked
   out, is eligible by type, so it stays a pariah.
11. **No founding exceptions (decided).** Nobody holds an active seat as a subject by virtue of
    the founding. Rationale under *History and gameplay* below.
12. **Subjects that were never members get nothing (decided).** Treating a subject as part of
    its overlord could be read as giving every colony of a member the benefits, billed to the
    overlord. That would charge colonial empires dues on every colony and shift the balance
    widely. A suspended member differs from such a colony: it holds a seat on the roll, which
    reactivates when it regains its autonomy.
13. **The decolonisation regime is unchanged.** `un_regime_member_colony` reaches a qualifying
    colonial subject through its overlord's membership. An overseas protectorate of another
    heritage can now be a member itself. It then gets both the member terms and the colony's
    liberty term. That is coherent: the declaration reaches it through its overlord in either
    case. The comments that said a subject is never a member are corrected.
14. **One chance at the conventions passed during a suspension (decided).** A suspended
    member is not asked to ratify new conventions (ruling 3).
    - When it is suspended, `un_rep_convention_snapshot` marks the conventions in force then
      (`var:un_rep_had_<agency>`).
    - When it is restored, `un_events.36` offers the conventions passed since that it is not
      party to (`un_rep_any_convention_missed`). It can ratify them all, as a joiner would, or
      stay outside them.
    - Either answer forgets the snapshot, so it is asked once. A convention it refused before
      its suspension was in force then, so it is never offered again.
    - The convention list is `un_apply_ratified_conventions`'s, and `test_un_membership.py`
      keeps the two in step.

### Representative cases

| Case | Before | After |
|---|---|---|
| Independent member | Votes | Unchanged |
| Member made a protectorate, tributary or dominion (the mod's own subjugation action) | Kept its vote, counted as a "subject seat" | Represented: votes and tables, pays its own dues |
| Member made a puppet (vanilla war goal) | Kept its vote and any seat, veto or headquarters | Suspended at once. At the next month: notice, seat and headquarters gone, dues billed to the overlord if it is represented, benefits if the overlord also pays |
| Dominion member demoted to a colony, then promoted back | Voted throughout | Suspended, then restored. It pays its own dues again from the next month |
| Suspended member made independent | — | Restored |
| Personal-union junior member of major rank holding a permanent seat | Kept seat and veto | Suspended. The seat goes to the next great power by prestige |
| Member annexed | Seat gone; the old "N of M" could exceed M | Seat gone; both counts drop by one; the annexer gains nothing |
| Non-member puppet or colony | Pariah penalty; could not join | No penalty. Cannot join or be invited |
| Non-member dominion, protectorate or tributary | Could not join | Invited to sign if the UN is founded later; may join |
| British India (`BIC`) | Could never join as a subject | A chartered company, then the Raj (a colony): not eligible. A dominion or protectorate through `je_india_home_rule`: eligible. Independent: eligible |
| Philippines (`PHI`) | Could never join as a subject | A Spanish colony: not eligible. A dominion or protectorate (the fail branch of `je_philippines_main`): eligible. A personal union: not eligible. Independent: eligible |
| Ukraine (`UKR`), Belarus (`BYE`) | — | Released as puppets: not eligible. Released independent: eligible. No system in the game makes them Soviet subjects |

### Existing saves

- **The moment a save loads:**
  - Every subject member of a non-autonomous type loses its vote, its tabling and its place in
    the two-thirds. Subject members that are dominions, protectorates or tributaries keep
    voting.
  - The General Assembly line reclassifies at once. The old "seats held by members that have
    since become subjects" clause is gone.
  - A non-member puppet loses its pariah modifiers at its next pulse.
- **At the first monthly pulse:**
  - Suspended members get their notice, once.
  - A suspended permanent member loses its seat, and a suspended host loses the headquarters.
  - Dues move to the carrying overlords.
- **The privileges gap.** Because the bonuses moved off `un_member_modifier`, members of an
  existing save lack them until their first monthly pulse, for at most a month. Members that
  join after the update get them at once.
- **Votes.** A vote in progress keeps every ballot already cast.

### History and gameplay

The real UN admits "states" (Charter Art. 4) and keeps no rule for members that lose their
independence. Its founding shows how elastic that was. The UN library lists the Byelorussian
SSR, India, the Philippine Commonwealth and the Ukrainian SSR as founding members "not
considered states at the time" ([Ask DAG, "founding members"](https://ask.un.org/faq/243656);
[Growth in UN membership](https://www.un.org/en/about-us/growth-in-un-membership)).

- **India and the Philippines** were self-governing entities on a road to independence. In the
  game that road runs through dominion or protectorate status: `je_india_home_rule`, and the
  fail branch of `je_philippines_main`. The autonomy rule already seats them there, without a
  special case.
- **The SSRs** were separate votes for an overlord that conducted their foreign policy. That is
  the one thing this change removes, so the game does not reproduce it. Neither does it give
  every founder's subjects seats.
- **Suspension is a gameplay abstraction, not a Charter rule.** It borrows Article 5
  (suspension of the rights and privileges of membership, obligations continuing) and Article
  19 (the vote lost, membership kept). The overlord carrying the seat follows the owner's
  framing: a subject that cannot conduct its own foreign policy is part of its overlord
  abroad, like a territory. It stays a country in its own right for everything else.
- **Later precedents fit the rule.** Protected states that kept their own diplomacy held seats
  (Bhutan joined in 1971). A merger leaves one seat, as the United Arab Republic did.

### Known roughnesses

- **Proposer events do not re-check at the moment they are answered.** Neither Article 19 nor
  suspension stops a proposer event already sitting in the notification list (duration 3).
  The check runs when the docket makes the offer. This predates §0.8.
- **Conventions do not follow the overlord.** A suspended member keeps its own earlier
  ratifications. It does not take on its overlord's. The fully consistent version, where the
  overlord's conventions bind a carried subject, is a new mechanic and was not built.
- **Standing and authority pillars ignore suspension.** A suspended member's standing record
  runs on. Participation counts every member's power share. Commitment and funding read the
  stances and programmes a suspended member no longer holds (ruling 3). The order pillar
  already leaves subjects out.
- **A decentralized member** (colonial collapse can make one) is suspended "because it lacks
  diplomatic autonomy", which is loose wording for a country without a state apparatus.
- **The restoration offer is all or nothing.** `un_events.36` ratifies every missed convention
  or none; a member cannot pick among them.
- **Restated numbers:** the bonus list in `UN_JOIN_DESC`, and the eligible subject types in the
  join tooltip and the concept.

### IN-GAME VERIFICATION CHECKLIST (§0.8)

The debug console has an option for this (`te_debug_un.1` option v). With no subject member
of ours, it makes a random minor member our puppet. Otherwise it moves our subject member
along: puppet, then protectorate, then independent.

1. **Puppet a member** (option v). At once, the member's journal entry says "Member,
   representation suspended", its chamber vote control is greyed with the suspension reason,
   and its Propose rows are greyed. The General Assembly line reads "N of M
   eligible nations are represented. 1 more member state has suspended representation…".
2. **Next month:** the puppet gets the suspension notice. Its modifiers lose UN Membership
   Privileges only if we withhold our dues or are not a member. Our dues line says it includes
   a carried seat, and `un_dues_modifier`'s weekly figure rises by its share.
3. **Withhold our dues:** next month the puppet loses its privileges and benefits. Pay again:
   they return.
4. **Promote it to a protectorate** (option v): the vote control is live again. Next month it
   gets the restored notice and pays its own dues. Our line drops the carried seat.
5. **Make it independent:** still represented, and nothing changes.
6. **A non-member colony** shows no pariah modifier. Its journal entry says it is not eligible,
   and its Join button is greyed with the reason ("We conduct our own foreign policy…"). A
   non-member dominion sees the Join button enabled.
7. **An expulsion or reform vote** with a suspended member: the chamber's passage rule
   ("a two-thirds supermajority of all N members with a vote") counts one fewer than the
   members on the roll, and says why.
8. **Annex a member** (`annex` in the console): the line's N and M both drop by one, and the
   annexer's votes and modifiers are unchanged.
9. **Programmes.** Puppet a member (option v) and `tag` to it with the console. Its six
   programme and stance start buttons are greyed with the suspension reason. At the next month,
   any programme or stance it was running (for example UN Human Rights Champion or UN Arms
   Control Participant) is gone from its modifiers.
10. **Conventions in our absence.**
    - Puppet a member (option v).
    - While it is suspended, bring a convention into force. Option q sets up the International
      Criminal Court, if it is not in force yet.
    - Promote the puppet to a protectorate (option v).
    - At the next month the member gets `un_events.36`, with the ICC modifier under Ratify. To
      see it yourself, `tag` to the member before the month turns.
    - Once it is answered, the member carries the modifier if it ratified (the AI usually
      does), and the event does not come back.
11. **`error.log` / `debug.log`:** nothing from `un_rep_suspended`, `un_dues_assessed_gdp` or
   the new triggers.

---

## 0.7 Joining missions at will — rulings and open checks

Built 2026-09-25 on `feat/un-join-missions`, after phase 6, at the owner's request: a player
and the AI can join a mission in the field from the journal entry, without waiting to be asked.
Not yet seen in a running game. The same branch fixed two display bugs in the chamber
(rulings 7 and 8).

### Files

- `common/scripted_triggers/un_mission_triggers.txt`: the eligibility and acceptance tests,
  the display slots.
- `common/scripted_effects/un_mission_effects.txt`: `un_mission_volunteer`,
  `un_mission_withdraw`, `un_mission_service_refresh`, `un_mission_ai_monthly`,
  `un_mission_assign_slot`.
- `common/script_values/un_mission_values.txt`: the cost, the withdrawal debit, the AI's score,
  threshold and cap.
- `common/scripted_guis/un_chamber_sguis.txt`, `gui/journal_entry_widgets/un_chamber_widget.gui`:
  one row per mission, with a Join or Withdraw control; one row per archived resolution in
  Voting Details.
- `common/journal_entries/je_united_nations.txt`: the AI's month and the cost refresh, in the
  monthly pulse.
- `test_un_chamber_mission_slots.py`: the row tables agree in the widget, the sguis and the
  effects.

### Rulings

1. **Who may join:** a member of major-power rank or above that is not under the Assembly's
   sanctions (`un_mission_volunteer_eligible`). **Which mission:** an active one it does not
   host, whose host it is not at war with, that it does not already serve in, and that it has
   not left before (`un_mission_accepts_volunteer`). The rank matches every other way into a
   mission (the pledges, the appeals, the programme), because strength counts heads up to
   three and success pays a flat +3 standing each. Tunable in one trigger.
2. **Cost:** a volunteer pays `un_mission_service_cost`, a quarter of a percent of GDP a year
   for each mission (`un_mission_service_share` × the programme expense), for as long as it
   serves. The peacekeeping programme pays for its members' peacekeeping and stabilisation
   contingents (`un_mission_charges`), which gives the programme a use beyond the docket's
   offers. Pledgers and appeal-answerers are not charged again: they pay through their own
   path, and only `un_msn_volunteers` is billed. The cost is refreshed monthly and at once on
   joining or leaving; a country that leaves the UN stops paying at its next pulse.
3. **Rewards:** nothing up front. A volunteer is a contributor like any other, so it shares
   in success (standing, relations with the host), adds strength up to three contributors,
   and its covert networks in the host grow faster while it serves (§0.6 ruling 10).
4. **Leaving** (`un_mission_withdraw`): standing −2 (reason 35), relations −10 with the host,
   and the country cannot rejoin that mission (`un_msn_withdrawn`). A peacekeeping or
   stabilisation mission left with nobody fails at the next monthly update, which is the
   existing rule (§0.6 ruling 6), and the Withdraw tooltip says so. Any contributor may leave,
   pledgers included.
5. **The AI** runs the same trigger and the same writers from the journal entry's monthly
   pulse (`un_mission_ai_monthly`). About one month in ten it sends one contingent where
   `un_mission_ai_join_score` is highest, if that is above 10. The score reads what the
   mission lacks (5 for each missing contributor up to three), the ties to the host (the kinds
   the vote lean reads, plus overlordship, which it does not: alliance, bloc, overlord +15
   each; rivalry −20; relevance +5; relations ±10),
   the peacekeeping programme (+15 for peacekeeping and stabilisation), humanitarian law,
   great-power rank and authority of 40 or more (+5 each), from a base of −10. It serves in
   at most 2 missions at will (3 for a great power), and not while at war, in default or with
   scaled debt of 0.5 or more. Attacked, in default or at scaled debt 0.75, it brings one
   contingent home a month. Only contingents sent at will: a pledge made to the Assembly
   stands.
6. **The docket's events are unchanged.** Collapses are still offered to the peacekeeping
   programme's members first, and the appeals still open or join missions. The docket does
   not open missions itself: a collapse nobody answers still has no mission to join.
   **Follow-up if wanted:** open the mission when the docket takes the crisis up, and send the
   appeals only to the programme's members. That would put every docketed crisis in the field
   and change the balance.
7. **Display slots:** every active mission holds a slot, 0 to 7 (`un_msn_slot`, the lowest
   free one, `un_mission_assign_slot`), freed when it closes and backfilled monthly for old
   saves. The chamber draws one row per slot: the mission, our part in it, and the Join or
   Withdraw control. A trigger cannot hold a scope, so a row's controls name their mission by
   slot. A ninth mission waits for a slot and is listed under the rows meanwhile. Rows read
   `IsValid`, never `IsShown`, because a saved scope is only thinly evidenced to reach
   `is_shown` (gui_modding_guide.md gotcha #22).
8. **The duplicated contributors (bug fix).** A country serving in two missions was listed
   three times under the first and not at all under the second. In one `ExecuteTooltip` the
   engine gathers every line printed in a country's scope under its first appearance
   (gui_modding_guide.md gotcha #27). Contributors now print from the mission's scope, largest
   economy first, up to eight and then "and others" (`un_chamber_mission_contributor_at`). A
   contributor that no longer exists is left out, rather than named "a country no longer on
   the map". The archive's **Voting Details** had the same structure, one block with every
   member's ballot inside its own scope, so it now draws one row per resolution
   (`un_chamber_history_details_row_sgui`, 30 rows).
9. **"102 of 99 nations" (bug fix).** The count divided all members by the independent
   countries, but nothing revokes membership when a member becomes a subject. The count is
   now independent members of the independent, non-decentralized countries. When any member
   is a subject, a variant line adds "and N more seats held by members that have since become
   subjects" (`un_subject_member_count`). The GDP and population shares still include those
   seats. The treaty auto-enrolment (`country_un_membership_obligation_bool`) now requires
   independence, as the Join button always did. **Open question for the owner:** should a
   member lose its seat when it becomes a subject? `un_regime_member_colony` assumes a
   subject is never a member. **Answered in §0.8:** it keeps its membership. A member that no
   longer conducts its own foreign policy has its representation suspended. The line now reads
   "N of M eligible nations are represented", and the subject-seats clause is gone.

### Known roughnesses

- **Numbers are restated** in the tooltips: −2 standing, −10 relations, a quarter of a percent,
  up to +3, three contributors.
- **A withdrawn country re-enters through an event or a pledge.** `un_msn_withdrawn` bars only
  joining at will, and the row then shows it as serving.
- **No map or state-panel control.** Joining is from the chamber only. The state tile's
  contributor count shows the result.
- **A volunteer that later pledges or answers an appeal for the same mission** stops being
  billed as a volunteer (`un_mission_add_contributor` drops it from `un_msn_volunteers`), but
  the cost modifier only updates at its next monthly pulse, so for up to a month it pays both.
- **Within one resolution's row**, a country that both voted and holds a lobbying commitment
  still has both lines gathered under one header (gotcha #27). The lines stay together and
  readable, so this was left alone.

### IN-GAME VERIFICATION CHECKLIST (§0.7)

1. **The rows.** With missions in the field, Missions in the Field shows one row per mission,
   each with **Send a Contingent**. A non-member, a minor power or the host sees it greyed,
   with the reason ticked or crossed.
2. **A country in two missions** (open two with `te_debug_un.1` option u in two countries, and
   join both) is named once under each, not three times under the first.
3. **Join.** The tooltip names the mission, its host, the cost a week (or that the programme
   covers it) and what leaving costs. After clicking, the row shows "We serve in it", the
   control becomes **Bring Our Contingent Home**, `un_mission_service_cost` appears in the
   budget, and the host gets "A UN Mission Reinforced".
4. **The peacekeeping programme:** a member running it joins a peacekeeping mission and pays
   nothing more. It pays for an aid mission.
5. **Withdraw** from a mission we alone serve in. The tooltip warns that it fails. Standing
   drops by 2, and the chamber's reason reads "brought a contingent home". Relations with the
   host drop by 10. The mission fails at the next monthly update. The row, while it lasts,
   says we cannot send it back, and the cost ends.
6. **The AI.** Over a few years, AI major powers join missions hosted by their allies, bloc
   partners and subjects, and leave when they are attacked. `un_mission_service_cost` shows
   on their budgets.
7. **Voting Details** lists each archived resolution with its own voters.
8. **The Assembly line** reads "N of M nations" with N ≤ M, plus the subject-seats clause when
   a member has become a subject.
9. **`error.log` / `debug.log`**: no "Failed to fetch variable" or "Value of wrong type" from
   `un_msn_slot`, `un_msn_service_cached` or the chamber rows.

---

## 0.6 Phase 6 as shipped — rulings, deviations and open checks

Built 2026-09-25 on `claude/amazing-clarke-r5wz67`, after phase 5. Not yet seen in a running
game. Implements §9 (missions), the delivery that feeds on them (§3.2), the mission hosts'
covert price (§7.4) and the mission forms of §5.2's peacekeeping row.

### Files

- `common/script_values/un_mission_values.txt`: the mission types table, the tuning, the
  strength formula, and the state panel tile's values.
- `common/scripted_triggers/un_mission_triggers.txt`.
- `common/scripted_effects/un_mission_effects.txt`: every writer; the container schema and the
  call sites are at its top.
- `common/on_actions/un_mission_on_actions.txt`: the state monthly pulse.
- **Call sites changed:**
  - `un_vote.2` (a peacekeeping request carried in full, and an aid request carried, open
    missions);
  - `un_vote_apply_resolution_compliance` (pledgers join);
  - `un_events.4` A (stabilisation), `un_events.7` A (aid), `un_events.7` B (a flat token);
  - `un_events.102` (the host's welcome notes the covert price; resentment expels the mission);
  - `un_teeth_war_goal_surcharge` (a mission host is under protection);
  - `covert_nets_sync` (contributors' networks in the host);
  - `un_dissolve` (every mission ends).
- **Display:** the chamber's **Missions in the Field** register; a **UN mission tile** in the
  state panel (`gui/states_panel.gui`, after the antimatter tile); the delivery pillar's
  tooltip.
- **Console:** `te_debug_un.1` option u (a peacekeeping mission to our most devastated state).

### Rulings: where phase 6 deviates from, or binds, the sections below

1. **The container (§9)** is a script container in the mandate pattern.
   - It carries a type tag, an active tag closed as succeeded, failed or lapsed, the host, the
     state, months, progress, strength, the years it began and ended, and a contributor list.
   - It is filed in `un_mission_registry` (12 kept; active missions are never evicted).
   - The state carries `un_msn_here`, so a state holds **one mission at a time**.
2. **Three types, not six (deviation).**
   - Built: **peacekeeping**, **aid** and **stabilisation**. Each is tied to a situation that
     already reaches the Assembly: a peacekeeping request, an aid request or a famine, and a
     state collapse.
   - Not built: the refugee camp, heritage site and inspection missions. The refugee and
     heritage conventions and the NPT's inspections (§0.5 ruling 15) carry those ideas as
     regimes.
3. **Where a mission goes:**
   - **Peacekeeping** goes to the requester's most devastated state.
   - **Aid** goes to the requester's state most in need (the lowest standard of living, plus
     its devastation, since an aid request can be carried on devastation alone), or, for a
     famine, the famine state the docket named.
   - **Stabilisation** goes to the collapsing country's most populous state.
   - A second responder to the same crisis joins the mission already there.
   - If every state of the host already holds another kind, a resolution falls back to the
     country-wide modifier of old.
4. **Strength (§9, §7.2)** is written monthly on the mission and copied to the state
   (`var:un_msn_power`):
   `E × (1 − 0.5 × the withholders' share of the members' GDP) × (0.75 + 0.25 × contributors, up to 3)`.
   - At Moribund a mission does nothing.
   - Withheld dues starve every mission. This is how "the budget funds missions" shipped:
     through the dues' funding share, not a money amount, because GDP scales are too wide for a
     fixed budget line to mean anything.
5. **State modifiers (§9):** applied from `on_monthly_pulse_state`, the single refresh site, ×
   strength. The multiplier's variable is removed only after the modifiers are.
   - **Peacekeeping:** turmoil effects −20%, devastation recovery +50%.
   - **Aid:** SoL +1.5, food security +0.2, mortality −5%.
   - **Stabilisation:** turmoil effects −30%, SoL +0.5.
6. **Outcomes (§9):**
   - **Succeeds when:**
     - peacekeeping: 24 months of peace for its host (progress stalls while the host is at war);
     - aid: at least 6 months in, the state has no famine and its **underlying** SoL (the
       average less what the aid modifier itself adds, `un_mission_underlying_sol`) has reached
       its goal: 10, or 1 above what it was at opening if that is higher
       (`un_mission_aid_goal`). A mission cannot succeed on its own modifier, or in a state that
       never needed it (review fix);
     - stabilisation: 12 months after the collapse ends (48 while it lasts).
   - **Fails when** the host is attacked **after the mission opened** (at war, not as the
     initiator; `un_mission_attacked_since_open`), or for peacekeeping and stabilisation when
     every contributor it **had** is gone (`un_msn_staffed`). A mission sent into a war the
     host did not start (`un_msn_war_at_open`) is not failed by it; the flag clears at the
     host's first month of peace, and peacekeeping stalls meanwhile. A stabilisation mission
     also fails when its host **expels** it (`un_events.102` B, resenting the peacekeepers).
   - **Lapses** when its host loses the state or stops existing; when a host
     that requested it leaves the UN (`un_msn_requested`); or, for peacekeeping and
     stabilisation, when no member has joined it within 6 months (a resolution opens its
     mission before the pledges in `un_vote.3` arrive). A mission sent to a collapse or a famine
     may serve a country outside the UN.
   - **No time limit** (owner's ruling, 2026-09-30; the first design lapsed a mission after 60
     months). A mission the work of which is not done goes on while it keeps contributors, so a
     member that keeps paying for its contingent can keep it in the field for ever. Time works on
     the AI instead: `un_mission_ai_join_score` loses `un_mission_ai_age_weight` (0.5) points a
     month of the mission's age, and the option that joins a mission in `un_events.4` A and
     `un_events.7` A has its `ai_chance` halved at 36, 72 and 120 months (`un_mission_hosts_aged`).
     Contingents already in the field stay; a pledge or an appeal's contributors never leave on
     their own, so an AI-staffed mission that cannot finish stays until its host is attacked or
     loses the state.
   - **Success:** delivery +2 (institutional, reason 19), standing +3 for each contributor
     (reason 34), relations +15 with the host, and word to all of them.
   - **Failure:** credibility −1 (reason 20).
   - **Lapse:** nothing.
7. **Contributors:**
   - **Resolutions:** the members that pledge in `un_vote.3` join the mission their resolution
     opened (`un_res_mission`).
   - **Appeals:** the powers that answer a collapse or famine appeal in full join or open one.
   - **Pruning:** contributors that leave the UN or stop existing are dropped monthly.
   - **Deviation:** "the contributors withdraw" is read from membership, not from the
     programme toggles. The docket already offers collapses to the peacekeeping programme's
     members first, which is how §10's "programmes become mission contributions" shipped.
8. **One request per mission:** a country hosting an active aid or peacekeeping mission cannot
   table another request of that kind (`un_mission_hosts`, in the propose triggers).
9. **Protection (§5.2):** the host of an active peacekeeping or stabilisation mission counts as
   "under UN peacekeeping" for the war-goal surcharge, doubled from Strong (§0.5 ruling 8).
   **Not built:** the Supranational prohibition of war goals against a mission state.
10. **Covert (§7.4):** a contributor's covert networks in the host grow 25% faster
   (`iw_net_un_mult`), and the host's welcome event says so. The headquarters host's bonus
   (phase 5) takes precedence where both apply.
11. **Display (deviations):**
    - **Built:** the chamber's register (a host or state no longer on the map is named as such),
      and the state tile (`[concept_un_mission]` for its name, as the other status tiles; then
      the kind, months, strength, progress and a bar; a tooltip explaining the rules and the
      contributor count). The events' mission lines show only when a mission can be found or
      opened (`un_mission_can_join_host`), and otherwise say what stands in.
    - **The UN map mode is not built.** The mod's overlay system (`te_apply_map_mode_overlay`) is
      dormant: its decision is hidden, it has never shipped live, and waking it for one metric
      needs its own in-game test.
    - **Headlines are not built.**
12. **Delivery (§3.2)** stays a decaying ledger, as §0.1 ruling 3 planned until missions
    existed. Mission outcomes now feed it beside the old sources.
13. **Old saves:**
    - Country-wide received modifiers already running expire on their own.
    - The first missions open from the next carried request, collapse or famine.
    - A dissolution closes every active mission as lapsed and keeps the register, like the
      mandates'.

### Known roughnesses

- **One mission per state.** A peacekeeping request from a country whose every state already
  holds an aid mission gets the country-wide modifier instead.
- **The attack test is coarse:** any war the host did not start, once the mission is there,
  fails it, even one far from the mission's state.
- **An aid mission's goal is read against a SoL that moves with everything else** (prices,
  wages, other modifiers); only the mission's own share is taken out.
- **Mission modifiers restate numbers** in the tile's tooltip and the chamber's help (24
  months, SoL 10, five years).
- **The state tile** has not been seen: the `AddLocalizationIf` in its kind row, and its place
  in the status grid (it must fit the grid's two-column pairing), need a look.

### IN-GAME VERIFICATION CHECKLIST (phase 6)

1. **Open one.** `event te_debug_un.1` option u: a UN peacekeeping mission in our most
   devastated state, with the most prestigious other member contributing.
   - The next state pulse gives the state the peacekeeping modifier × strength.
   - The state panel shows the UN tile with its months, strength and progress.
   - The chamber's Missions in the Field lists it with its contributor.
2. **Progress.** Month by month, progress rises about 4 points while we are at peace, and
   stalls while we are at war.
3. **Failure.** Declare nothing; have a rival attack us: the mission fails at the next monthly
   update, the credibility debit shows in the ledger log, and the state modifier goes at the
   state's next pulse. A mission opened while we were already defending a war does not fail;
   it stalls until the war ends.
4. **A carried peacekeeping request** at Established opens a mission in the requester's most
   devastated state, and the pledgers in `un_vote.3` join it. Their contributor count shows in
   the tile's tooltip. With no pledger, the mission lapses after six months, without a debit.
5. **A famine appeal answered in full** opens an aid mission in the famine state. The next
   donor joins it rather than opening a second one.
6. **A collapse:** a power answering `un_events.4` in full opens a stabilisation mission. The
   host resenting the peacekeepers (`un_events.102` B) ends it as failed.
7. **The multiplier** `var:un_msn_power` on a state modifier refreshes month to month, with no
   "Value of wrong type" in `error.log`.

---

## 0.5 Phase 5 as shipped — rulings, deviations and open checks

Built 2026-09-25 on `claude/amazing-clarke-r5wz67`, after phase 4 and after PR #422 (permanent
seats by prestige, the named Security Council, and "refuse to ratify") had merged. Not yet seen
in a running game. Implements §7.2 (dues and Article 19), §5.2 (topic effects by tier, the
charter reforms' own teeth), §5.3 (convention regimes, the ICC indictment), §7.1 (sovereignty),
§7.4 (intelligence) and the emergency lending facility that §0.4 deferred from the docket.

### Files

- **Dues:** `common/script_values/un_dues_values.txt` (the rates, Article 19's 24 months, the
  budget, the funding pillar's dues term), `common/scripted_triggers/un_dues_triggers.txt`,
  `common/scripted_effects/un_dues_effects.txt` (every writer). Buttons
  `un_withhold_dues_button` and `un_pay_dues_button`.
- **Teeth:** `common/script_values/un_teeth_values.txt` (the table of what changes at each
  tier, the surcharge, the standing case), `common/scripted_triggers/un_teeth_triggers.txt`,
  `common/scripted_effects/un_teeth_effects.txt`.
- **Regimes, sovereignty, intelligence, the ICC:** `common/script_values/un_regime_values.txt`
  (the winners-and-losers table at its top), `common/scripted_triggers/un_regime_triggers.txt`,
  `common/scripted_effects/un_regime_effects.txt` (every writer and call site at its top).
- **The lending facility:** docket item 14 in `un_docket_values.txt` / `un_docket_triggers.txt`
  / `un_docket_effects.txt`.
- **Events:** `un_events.33` (the court indicts our leader), `un_events.34` (sovereignty first),
  `un_events.35` (an emergency lending facility). The Leave button's effect is now the shared
  `un_leave_organisation` (`un_ladder_effects.txt`), which `un_events.34` also calls.
- **Call sites changed:** the journal entry's pulse (dues in the member block; the regimes'
  re-reading for every holder; the blanket infamy modifier stripped; NPT disarmament by tier),
  `un_global_authority_on_action` (`un_teeth_monthly_update`, `un_regime_monthly_update`),
  `un_mandate_on_wargoal_added` (the surcharge, last), `un_vote.2` (condemnation and sanctions by
  tier, peacekeeping by tier, the veto-override line, the proposer ratifying on passage, the
  decolonisation regime), `un_resolution_decide` (veto restraint), `un_vote_apply_treaty_modifier`
  and `un_apply_ratified_conventions` (× E and the regimes' refresh), the propose triggers and
  `un_vote_can_cast_ballot` (Article 19), the covert network tick (`covert_nets_sync`,
  `covert_net_tick_gain`), the nuclear strike effects and `covert_warfare.1` (the ICC).
- **Chamber:** a new **Our Obligations** section (dues and arrears, the regimes' terms for us, the
  court's reach, sovereignty pressure); an overridden veto on the card and in the archive; the
  Supranational standing case in Our Exposure; the docket's item 14.
- **Console:** `te_debug_un.1` options o (raise the UN one tier), p (two years in arrears), q (the
  ICC indicts our ruler), r (the demand to leave), s (the lending facility offered to us).

### Rulings: where phase 5 deviates from, or binds, the sections below

1. **Dues (§7.2) as designed:** 0 / 0.1 / 0.2 / 0.4 / 1.0 % of GDP a year by tier, charged as
   the weekly expense `un_dues_modifier` × `var:un_dues_cached` (`un_dues_weekly_value`),
   re-applied every month in the journal entry's member block, the single refresh site. The
   cached variable is never removed while the modifier stands (the engine re-reads a stored
   multiplier; `modifier_multiplier_var_audit`).
2. **Withholding** (`un_withhold_dues_button`) costs standing −3 once (reason 32). Every month
   withheld **while dues are assessed** (above Moribund) is a month in arrears, and the month's
   dues are added to what is owed. Dues are billed by the month: withholding owes the current
   month at once (`un_dues_prebilled`, so the next monthly update adds no second one), so
   withholding and paying again inside a month saves nothing (review fix). The button needs a
   tier that assesses dues.
   **Paying** (`un_pay_dues_button`) settles all arrears at once through `add_treasury`.
   **Leaving keeps the arrears**: a member that walks out owing money rejoins still
   withholding. A dissolution writes them off.
3. **Article 19 (deviation):** after 24 months in arrears (`un_dues_vote_suspended`) the member
   casts no ballot (`un_vote_can_cast_ballot`, `un_vote.1`, the chamber's controls), **tables
   nothing** (the seven propose triggers, `un_docket_can_be_offered`), is left out of
   `un_vote_eligible_member_count` (the two-thirds rule), and is not a candidate for a
   permanent seat (`un_permanent_seat_candidate`, PR #422). The real Charter takes only the
   vote; tabling is barred too because tabling books the proposer's own yes vote. Standing −5
   once (reason 33), and a notification.
4. **The funding pillar (deviation).** §3.2 made funding the share of assessed dues paid,
   −10..+10. Shipped: the phase-1 programme proxy stays (−5..+10) and the dues **subtract**
   `15 × the withholders' share of the members' GDP` (`un_funding_arrears_share`), clamped to
   −10..+10. When every member pays, funding is exactly what it was in phases 1–4, so the
   tuning the owner has seen is untouched; the programmes keep a job until missions replace
   them (phase 6). Weighted by GDP because the assessment is. Nothing is withheld while nothing
   is assessed, so the dues term is 0 at Moribund.
5. **The budget:** `global_var:un_budget_weekly`, what the paying members pay a week together,
   snapshotted monthly. The lending facility lends from it; phase 6's missions will draw on it.
6. **Condemnation by tier (§5.2):**
   - Contested and Established are unchanged: the modifier × E, and the grounds already decide
     mandate eligibility.
   - **Strong (deviation):** "the target cannot join defensive pacts" has no modifier, and
     defensive pacts are treaty articles now, which script cannot bar. The condemned instead
     carry `un_condemned_isolation_modifier`: diplomatic reputation −6 × E, which the engine
     describes as the "tendency of other countries to sign treaties with or offer diplomatic
     play support to" it. Ten years, decaying.
   - **Supranational (deviation):** "members get a free defensive war goal" is not buildable.
     The condemned also carry `un_condemned_restraint_modifier` (play maneuvers −10%, infamy
     generation +10%, × E; five years). `country_disallow_aggressive_plays_bool` was rejected:
     the vanilla embargo pact requires both sides to be allowed aggressive plays, so it would
     have dissolved any UN embargo on the same country.
7. **Sanctions by tier:** from Strong a carried (un-vetoed) regime is also an **embargo**.
   - Every major-power member with diplomatic relevance to the target that voted for it
     creates the vanilla embargo pact against it; at Supranational every such member does.
   - Major rank and relevance, because the pact costs its holder 100 influence and requires
     relevance to stand: a minor could not hold one.
   - **The pact must be able to stand (review fix).** Vanilla's embargo holds only while
     relations are Poor or worse, neither side is isolationist, and no customs union, treaty
     trade privilege or investment right joins them. So the verdict first sours each called
     member's relations with the target by 30 (`un_embargo_relations_drop`), and a member
     embargoes only if the pact would then stand (`un_teeth_embargo_can_stand`: relations
     ≤ Poor, checked explicitly, and `can_create_diplomatic_pact`). A friend of the target that
     stays above Poor is not listed, and so cannot be busting.
   - Each such embargo is listed on the target (`un_embargo_by`). `un_lift_sanctions_button`
     and a dissolution remove exactly these, and no embargo a member chose for itself.
   - A member whose listed embargo is gone while the regime stands is **busting** it only if it
     broke it by choice (`un_teeth_embargo_busted`): the pact's forced year is over (the target
     carries `un_embargo_forced` for 365 days; before it only a failed requirement ends the
     pact) and the pact could stand again. Then dossier +8 and a credibility debit of 0.5 × its
     weight (reason 15). An embargo that broke on its own is struck from the list without
     either. Found by `un_teeth_monthly_update`.
   - The docket's trade-embargo dispute (item 12) ignores UN embargoes
     (`un_docket_embargo_counterpart`), so enforcing sanctions never brings arbitration.
   - **Not built:** "busting is a covert op" at Supranational.
8. **War without a mandate:** every war goal the **initiator** of a play adds without a bound
   mandate costs 2 / 4 / 10 infamy at Established / Strong / Supranational
   (`un_war_surcharge_value`), twice that from Strong against a country carrying
   `un_peacekeeping_received_modifier`. Subjects, plays against decentralized peoples and
   holders of a bound mandate are exempt. A human initiator is notified. It runs last in
   `un_mandate_on_wargoal_added`, after the mandate has had its chance to bind, so an
   authorized goal is never charged. It **replaces** `un_high_authority_infamy_modifier` (the
   flat +10% infamy generation every member carried at authority 50+), which the member pulse
   now strips from saves. **Not built:** the Supranational "war goal against a mission state
   is prohibited" (phase 6's missions) and the AI strategy weight (a nice-to-have, §14).
9. **Peacekeeping by tier:** below Established a carried request sends observers only (the
   vetoed form's outcome and text, and the chamber's "If it carries" line says so); from
   Established a full deployment. The state-mission forms wait for phase 6.
10. **Mandates by tier:** from Strong the holder of a bound mandate carries
    `un_mandate_war_support_modifier` (war support lost to casualties and defeats −15% × E),
    declared by `je_united_nations` at E while `un_teeth_mandate_support_applies` holds (#1404;
    it was re-added every month until 1.15), so a tier change reaches it within days. **Not built:** "cannot be contested by members" at Supranational.
11. **Veto restraint (Charter Reform II):** §4.1 names the reform but not the rule. Ruling: once
    the charter carries Reform II, a simple-majority topic that a veto would have downgraded or
    blocked carries in full when it also has a two-thirds supermajority of the members with a
    vote (`un_resolution_veto_restraint`, in `un_resolution_decide`; `un_res_veto_overridden`).
    The vetoer still pays for its veto. Reform I's teeth are the Strong tier it opens (embargoes,
    isolation, the surcharge ×2, dues at 0.4%); Reform II's are veto restraint and the
    Supranational tier, whose dues are the 1% levy.
12. **NPT disarmament** pressure on non-nuclear members moves from authority 80/75 to the
    Strong tier (the tier carries the hysteresis).
13. **The Supranational standing case (§4.2, §5.3):** an outsider of major rank, or one with a
    nuclear programme or arsenal, carries +50 in `un_case_strength` (`un_case_standing_term`):
    enough for sanctions on its own. Our Exposure names it. **§5.3's NPT half (#804):** so does a
    member outside the Non-Proliferation Treaty in force (`un_case_npt_standing_applies`). It
    refused to ratify it in `un_vote.3`, since every later joiner accedes. The case applies while it
    is a threshold state (a programme and no bomb), or while it holds a bomb it built outside the
    treaty (`un_npt_built_outside`, set on the first device), so succeeding keeps the case. A power
    armed before the treaty is not held to it. `un_nonproliferation_refusal_modifier` is not the
    test: it marks a refusal to *table* the treaty (`un_events.14`), lapses after five years, and
    exists before there is a treaty to be outside of. An AI threshold state at Supranational
    refuses ratification a quarter as often.
14. **Convention regimes (§5.3):**
    - Every convention's member modifier is declared by `je_united_nations` at
      `un_convention_multiplier`, E: ×0 at Moribund (off) and ×2.5 at Supranational. The mirror
      `<modifier>_on` **is** the ratification (the terms, the court's reach and the lean read
      it), so a Moribund spell takes the modifiers off and keeps every ratification. Until 1.15
      the modifier was the ratification, and the multiplier floored at ×0.01 so a ×0 copy could
      not be lost (#1404).
    - Each convention names a winner or a loser (`un_regime_*_modifier`, × E); the table is at
      the top of `un_regime_values.txt`. The refresh decides the terms and sets a presence
      variable per term; the entry declares each modifier from it, at its multiplier read live
      (#1404).
    - **Ratification binds (reconciled with PR #422):** the terms reach only members that carry
      the convention's member modifier. A member that chose "Refuse to ratify it" stays outside
      the convention: no benefit and no cost. The decolonisation declaration is a decision, not
      a convention, and binds every member.
    - **When the terms are read:** on a tier change and once a year (`un_regime_epoch`, bumped
      by `un_regime_monthly_update`; each country re-reads at its own monthly pulse), when it
      ratifies (`un_vote_apply_treaty_modifier`) and when it joins
      (`un_apply_ratified_conventions`). Leaving clears them.
    - **Treaty proposers ratify on passage,** in `un_vote.2`, after the agency is founded, like
      every other member. They no longer take the convention up front, which also ends §1.4's
      "treaty proposers keep their modifier when the vote fails".
    - **The lean weighs the terms** (`un_lean_regime`, part of `un_lean_interests`): an emitter
      leans against the climate accord, a host against the refugee convention, a space leader
      against the space treaty, and so on. The NPT and decolonisation were already weighed there.
15. **The regimes as shipped, with their deviations:**
    - **Climate:** "high emitter" is a market leader with 10% or more of world emissions
      (emissions are a property of the market, and only the leader's own
      `country_greenhouse_gas_emissions_mult` counts). It gets −8% × E emissions and −2% × E
      heavy-industry throughput. A low emitter (no market to lead, or under 2%) gets adaptation
      aid: a fifth of the `global_warming` modifier's harm per degree, inverted, × the anomaly ×
      E. The Emissions Reduction treaty's repeal lock is left to the article.
    - **NPT:** threshold states (running `je_nuclear_program` with no bomb) get
      `country_nuclear_program_progress_mult` −0.25 × E. States without the bomb get the
      security guarantee, `state_nuclear_weapon_defense_chance_add` +0.05 × E.
    - **Law of the sea (deviation):** the mod does not use vanilla piracy, so the pirates' side
      is not built. Great powers' naval prestige projection is curbed (−10% × E).
    - **Human rights:** a member with an ethnostate, outlawed dissent, penal labor camps or any
      slavery law loses 5 × E legitimacy and 5% × E prestige. The authoritarian interest groups'
      dislike is §7.1's job.
    - **Decolonisation:** now a standing regime (`un_regime_decolonization`, set when the
      declaration carries; the topic is closed while it stands). Colonial powers (running
      `je_colonial_empire`) get colonial stability drift −0.3 × E; qualifying colonial subjects
      of members get liberty desire +0.05 × E. A member that leaves takes it off its colonies at
      once (`un_membership_end_effect`).
    - **Refugees (deviation):** hosts and sources are read from GDP-per-head rank (the top 20
      host, below 60 are sources), not from migration flows. Hosts get migration pull +10% and
      turmoil effects +5%; sources get +0.25 SoL, all × E.
    - **Outer space:** the leader is the country with the most main-sequence milestones (at
      least 3; `un_space_top_score`, taken at each bump). It gets progress −5% × E; laggards,
      three or more milestones behind, get +10% × E. A member holding an orbital battlestation
      loses prestige and diplomatic reputation × E ("barred" in effect; a building cannot be
      forbidden by modifier).
    - **Heritage:** a member holding a wonder (`bg_monuments`) gets cultural pull +3, tourism
      throughput +5% and construction −2%, all × E.
    - **Pandemic:** × E only (a nice-to-have, §14).
16. **The ICC indictment (§5.3):**
    - **Reach:** the court indicts the ruler of a member that ratified the Rome Statute from
      Established, and of anyone at Supranational.
    - **Crimes:** a nuclear first or tactical strike (not retaliation), or an exposed
      regime-change operation (covert code 9). War crimes are not detected.
    - **Pace:** at most once a decade per country, a month after the crime
      (`un_regime_icc_note_crime` → `un_events.33`).
    - **Surrender:** the ruler is exiled (`exile_character`, owner decision 2026-09-24). An heir
      takes the throne first (`set_character_as_ruler`), so the accused is no longer the ruler
      when exiled; vanilla's own exile interaction is not offered on a ruler. With no heir the
      game picks the successor. The court does not indict an immortal ruler. Credibility +1.5 ×
      weight (reason 16), standing +, and the ruler's interest group is angered.
    - **Defiance:** `un_court_defiance_modifier` × E, dossier defiance +10, standing −5, and
      credibility −1.5 × weight (reason 17).
17. **Sovereignty (§7.1):**
    - **Resent and welcome:** from Strong, interest groups with the patriotic, jingoist,
      isolationist or sovereignist ideology carry `un_sovereignty_resentment_ig_modifier`
      (approval −2 at Strong, −4 at Supranational). Those led by a humanitarian or a pacifist
      carry `un_sovereignty_welcome_ig_modifier` (+1 / +2). Those two are leader ideologies in
      this game, not interest-group ones.
    - **The demand to leave:** a yearly check sends `un_events.34` when one resentful group is
      powerful and in government, or two are powerful. At most once a decade. The options are
      leave (the shared `un_leave_organisation`), concede (the resentful groups placated, and
      `un_sovereignty_concession_modifier` for five years), or hold the line (the resentful
      groups angered; credibility +0.5 × weight, reason 134).
    - **Deviation:** the populist party and `law_isolationism` are not separate triggers. The
      demand follows the interest groups' strength; the Leave button's own AI weights already
      read isolationism.
18. **Intelligence (§7.4):**
    - **Shared intelligence:** from Strong, members get +1 of each covert defense, ×2 at
      Supranational.
    - **The headquarters host:** its covert networks in members grow 25% faster
      (`iw_net_un_mult`, written by `covert_nets_sync`'s tick and read by `covert_net_tick_gain`).
      As with every network, growth needs an operation running against the target.
    - **Mission hosts** wait for phase 6.
19. **The emergency lending facility (deferred from §0.4 ruling 3):**
    - **Docket item 14 (score 45).** It is raised for the largest member with the banking cycle
      in a panic or in default during a contagion wave (hit by the last wave, or a Great
      Depression somewhere). It opens no resolution, is offered to no second member, and is
      offered to the same member at most once a decade.
    - **The loan:** the smaller of 2% of the borrower's GDP and 26 weeks of the budget.
    - **Repayment:** 110% of the loan over five years, as a weekly expense
      (`un_loan_repayment_modifier` × `un_loan_weekly_repayment_value`). It reads
      `var:un_loan_amount`, which outlives the modifier.
    - **Conditions** for as long: legitimacy −5, authority −50, trade unions and rural folk
      angered, industrialists pleased. The banking cycle gets `finreg_banking_stability` and
      +10.
    - **Delivery:** +1, institutional (reason 18).
    - **Deviation:** the facility lends from the dues-funded budget, not from named donors, so
      no member's treasury is drawn on without its consent.
20. **Not built in phase 5:**
    - breaches of a ratified convention as a dossier record (§5.1's list): a regime's loser pays
      through its modifier instead;
    - sanctions busting as a covert operation, a free defensive war goal against the condemned,
      and a mandate's war goal that members may not contest (all Supranational forms);
    - the pirates' side of the law of the sea, and the pandemic regime's winners and losers.

    Mission-state protection waits for phase 6.
21. **Old saves:**
    - Dues begin at the first monthly pulse.
    - The regimes are read at the first bump (the first month).
    - The blanket infamy modifier is stripped.
    - A decolonisation declaration carried before this version does not set the regime; the
      topic can carry it again.

### Known roughnesses

- **The loc restates numbers:** the rates, the 24 months, the surcharge's 2 / 4 / 10, the
  facility's 2% and 110%. Edit them with the script values.
- **Refusing to ratify stays cheap** (PR #422 kept the refusal's costs), so a convention's
  losers can stay outside it. That is the real-world tradeoff, and the refuser also gives up the
  member modifier, but it lets violators opt out of the human-rights regime.
- **The AI withholds by `ai_chance`,** and may withhold, pay and withhold again. Each withholding
  costs it standing. (Addressed in §0.13: one dues score with a band.)
- **Terms are re-read once a year:** a member that becomes a high emitter or a space leader
  mid-year waits for the next bump (or a tier change).
- **The space leader** is measured over every country, not only members.
- **UN embargoes cost their holders 100 influence each.** An AI member may drop one after the
  pact's forced year, and is then recorded as busting.
- **Busting is inferred,** not observed: a pact gone after its forced year, which could stand
  again, is taken as broken by choice. A requirement that failed and then recovered within the
  month reads as busting.
- **The embargo's relations cost falls on every called member,** including a friend of the
  target that stays above Poor and so does not embargo.
- **A Moribund UN's conventions keep 1% of their effect** (×0.01), the price of never losing
  a ratification to a ×0 modifier.

### IN-GAME VERIFICATION CHECKLIST (phase 5)

1. **Dues.** After a month with a founded UN above Moribund, every member carries "UN Dues" with
   a weekly expense of GDP × rate / 52, and Our Obligations shows it. The funding pillar's
   tooltip mentions dues.
2. **Arrears.**
   - Withhold: standing −3, and the months in arrears tick monthly.
   - `event te_debug_un.1` option p (two years in arrears): no `un_vote.1` for the next
     resolution; the chamber's vote controls refuse with the Article 19 line; the propose rows
     are disabled; the supermajority line counts one member fewer.
   - Pay: the treasury drops by what is owed, and the vote is back.
3. **Embargoes.** Option o twice (to Strong), then sanctions carried un-vetoed:
   - the major members that voted yes, with relevance, lose 30 relations with the target, and
     those now at Poor or worse hold embargo pacts against it (**VERIFY** that
     `create_diplomatic_pact = { type = embargo }` makes them, and whether
     `can_create_diplomatic_pact` reads the pact's requirements to maintain);
   - lifting the sanctions removes them;
   - cancelling one by hand after its forced year records busting next month; one that breaks
     on its own (raise relations above Poor from the console) is struck without it;
   - no embargo-dispute arbitration (`un_events.15`) is offered between an enforcer and the
     target.
4. **The surcharge.** At Established, start a play without a mandate: +2 infamy per war goal,
   and the notification. **VERIFY** that `on_wargoal_added` fires for the goals a play opens
   with, not only for goals added later.
5. **Condemnation at Strong:** the target carries "Shunned by the United Nations" at −9
   diplomatic reputation.
6. **Veto restraint:** with the charter at Reform II, a condemnation carried by two thirds over
   a veto applies in full, and the card says the veto was overridden.
7. **Regimes.** After option o, Our Obligations lists our terms, and each modifier's values are
   scaled by E. A member that refused to ratify has none of that convention's terms.
8. **The ICC.** Option q: `un_events.33`. Surrender crowns the heir and exiles the ruler.
   **VERIFY** that a republic and a one-party state, which have no heir, get a new head of
   state.
9. **Sovereignty.** At Strong, a nationalist interest group shows "Resents the United Nations".
   Option r sends `un_events.34`; leave through it runs the Leave button's effect.
10. **The lending facility.** Option s: `un_events.35` names the amount. Accepting adds it to the
    treasury and a repayment expense of 110% ÷ 260 a week.
11. **Intelligence.** The headquarters host's network in a member, with an operation running,
    gains about a quarter more a month than a comparable network elsewhere.
12. **Moribund.** Let authority fall to Moribund: ratified members still carry each convention
    modifier, at ×0.01, and ratify nothing afresh when it recovers.
13. **Dues billed by the month.** Withhold: Our Obligations shows one month owed at once; pay
    the same week: the treasury drops by that month.

---

## 0.4 Phase 4 as shipped — rulings, deviations and open checks

Built 2026-09-25 on `claude/un-rework-continuation-8xn1se`, after phase 3. Not yet seen in a
running game. Implements §8: the docket replacing the per-member random roll, the event rules,
docket prompts reaching human players, and the aggrieved party going first.

### Files

- `common/script_values/un_docket_values.txt`: the cadence, the thresholds and every score.
- `common/scripted_triggers/un_docket_triggers.txt`: the situation detectors, who may be offered
  what (`un_docket_may_propose_<topic>`, `un_docket_appeal_second`), and when a topic is open.
- `common/scripted_effects/un_docket_effects.txt`: the monthly update, the scan, one take-up per
  kind of item, the offers, and the two consequences that are not docket items (a veto, a
  walkout). The item table is at its top.
- **Events:**
  - `un_events.2` is rewritten as **An Appeal to the Assembly**.
  - `un_events.3`–`22` are rerouted: none is rolled any more.
  - `un_events.13` (the ideological confrontation) is deleted.
- **Hooks:**
  - the first-strike and tactical nuclear effects (`extra_effects.txt`) and `covert_warfare.1`
    note a grievance (`un_docket_note_grievance`);
  - `un_resolution_record_veto` fires `un_events.11`;
  - `un_leave_button` fires `un_events.20`;
  - adopted sanctions in `un_vote.2` fire `un_events.5`.
- **Chamber:** "The docket" lines (the last item and when the next is due), and for each
  topic raised as Assembly business, what raises it and whether it is in force.
- **Console:** `te_debug_un.1` options m (open the docket now) and n (stage a grievance against
  us and open the docket).

### Rulings: where phase 4 deviates from, or binds, the sections below

1. **The roll is gone.**
   - `un_events_on_action` keeps only its mandate-index hygiene.
   - `un_docket_monthly_update` runs once a month from the global pulse, after the resolution
     upkeep, so a lock it frees counts as a free floor.
   - It takes up at most one item every three months (`un_docket_cadence_months`), and
     Assembly business at most once in 24 months.
2. **Scores.** The gravest situation wins. Most kinds score a constant; three depend on the
   situation:

   | Item | Score | Goes to |
   |---|---|---|
   | nuclear strike (in the last two years) | 95 | the struck country, then a member with a stake (`un_events.2`) |
   | "never again": a war of 12+ months between great powers has ended | 75 | a proposer: human rights (`un_events.3`), else the ICC (`un_events.22`) |
   | war of aggression on a member, 6+ months, a state devastated past 30% | 40 + 100 × the power share at war with the aggressor, max 85 | the attacked member, then a member with a stake (`un_events.2`) |
   | warming threshold crossed (0.5 / 1 / 2 / 3 °C) | 50 / 55 / 65 / 75 | a proposer (`un_events.17`) |
   | a new nuclear power (first bomb built) | 60 | a proposer (`un_events.14`) |
   | severe covert operation exposed (in the last two years) | 55 | the target, then a member with a stake (`un_events.2`) |
   | state collapse (`failed_state_modifier` or `je_state_collapse`) | 50 | three peacekeeping powers (`un_events.4`) |
   | charter outgrown (`un_charter_reform_ripe`) | 50 | a great power (`un_events.6`) |
   | famine | 35 + 5 per famine state, max 60 | three donor powers (`un_events.7`) |
   | colonial collapse (`colonial_empire_collapsed_recently`) | 45 | a proposer (`un_events.12`) |
   | the first Moon landing or colony | 40 | a proposer (`un_events.19`) |
   | trade embargo between two members | 30 | the weaker party (`un_events.15`) |
   | Assembly business | 20 | a proposer: human rights, ICC (after the Declaration), heritage, pandemic, refugee, law of the sea or decolonisation |

3. **How the §8.1 table shipped:**
   - **War.** An aggressor is a war's `is_diplomatic_play_initiator`, as in the dossier. The
     docket counts war months itself (`un_dkt_war_months`), because the engine exposes no war
     duration.
     - **Deviation:** the design's Security Council session offered a ceasefire, a peacekeeping
       mission, a mandate or mediation. Ceasefires and mediation do not exist.
     - The appeal instead offers a condemnation, sanctions, a peacekeeping request (the attacked
       member only) or a World Court case.
     - The mandate stays in the chamber, under its own gates.
     - Each war is taken up once per aggressor, until it is at peace.
   - **Collapse and famine** are appeals to three major-power members, not missions:
     stabilisation and aid missions are phase 6. Devastation alone does not raise an aid appeal.
   - **Nuclear strike** is an appeal by the struck country. The order-pillar entry was already
     phase 1. Relief for struck states waits for missions (phase 6).
   - **Nuclear test (deviation).** The item is a *new nuclear power*: the first bomb built
     (`nuclear_weapons_program_first_nuke_done`), taken up as the NPT while the NPT is open.
     Once the IAEA exists, new nuclear powers pass silently until convention regimes exist
     (phase 5).
   - **Covert.** An exposed operation is an appeal by its target. The ICC referral topic does not
     exist, so the alternative to a vote is a World Court case (`un_events.8`, which now names
     its plaintiff).
   - **Banking contagion: not built.** An emergency lending facility is new machinery; it moves
     to phase 5.
   - **Decolonisation** is raised by a colonial collapse only; independence wars are not
     detected.
   - **Space (deviation):** the first Moon landing or colony, rather than only the first colony.
   - **Pandemics: not built** (a nice-to-have). The pandemic topic is Assembly business.
   - **Added:** "never again", the charter outgrown, trade embargoes, and Assembly business
     for the conventions no situation raises.
4. **Who goes first (§8.3).**
   - **An item with a wronged party (1–3)** goes to that party first. If it declines, or cannot
     table, the item passes to one member with a stake (`un_docket_appeal_second`): a permanent
     member, a rival of the accused, or an ally or bloc partner of the wronged. It never goes
     to anyone on the accused's side.
   - **Only to someone who can act** (1.9.1, `un_docket_appeal_can_act`): an appeal goes only to
     a country with at least one of its four actions open (condemn, sanction, peacekeepers,
     World Court). If nobody has one, the item lapses. A weak case against a country outside
     the UN used to arrive with only "It is not our quarrel".
   - **An item without one** goes to a human delegation first when one qualifies (the §8.3
     prompt), then to the strongest qualifying member.
   - **Offers.** An item is offered to at most two members (`un_docket_max_offers`), and a
     member offered it carries `un_dkt_offered` for 60 days.
   - **Deviation: no 30-day clock.** The appeal holds the floor until it is answered, as every
     proposer event always has, and passes on only when declined.
5. **The floor.** Items that would open a resolution wait for a free floor: no vote, no
   reservation and no recess (`un_docket_floor_free`). So the AI is never handed one during the
   recess. Appeals for aid or peacekeepers and embargo disputes open no resolution, and are
   taken up at any time.
6. **Event rules (§8.2).**
   - **Declining earns nothing.** Every proposer event's free exit (+0.5 credibility,
     sometimes with a bonus modifier) is replaced by "Leave it to another delegation", which
     passes the item on. Opposing passes it on too.
   - **The cheap answers cost money.** A token aid contribution and an observer mission cost
     a quarter of a programme's GDP-scaled expense (`un_humanitarian_token_cost`,
     `un_observer_mission_cost`).
   - **Deals outside the UN cost credibility.** A bilateral trade deal made outside the UN
     costs −0.5 credibility instead of adding +0.5.
   - **The defiant payoffs of §1.3 are cut:**
     - walking out: +250 → +100 authority;
     - refusing the human rights declaration: +100 → +50;
     - pandemic isolationism: +100 → +50, and −3% prestige;
     - resenting peacekeepers: +100 → +50, and −10% relations speed;
     - an independent space programme: +10% → +3% prestige.
   - **No event cooldowns.** Docket-fired events have lost their `cooldown`: the docket paces
     them.
7. **Consequences, fired where they happen:**
   - `un_events.5` goes to the enforcer 90 days after sanctions are adopted.
   - `un_events.11` goes to the proposer a week after a permanent member vetoes (not at
     Moribund).
   - `un_events.20` goes to every other great-power member when a great power leaves through
     the Leave button.
   - `un_events.8` is fired when a wronged member takes the accused to the World Court.
8. **Proposal pace (great powers and standing).** `common/script_values/un_propose_pace_values.txt`
   holds one multiplier, `un_propose_pace_mult`, read three ways:
   - the sponsor mark (`un_ga_resolution_modifier`, 5 years) and `un_request_cooldown` (10 years)
     run the base times the multiplier at every site that adds them (`un_propose_effects.txt`,
     `un_events.2`), through `un_propose_add_sponsor_mark` / `un_propose_add_request_cooldown`:
     a ladder of literal durations, since `add_modifier` read the computed script values they
     first passed as 0 days (2026-10-23). The sponsor mark also bars a second proposal, so the
     two are scaled together;
   - `un_docket_offer_order` ranks the members a convention is offered to (power share ÷ the
     multiplier), so a great power in good standing is offered first;
   - `un_docket_agenda_months_value` halves the Assembly-business cadence (24 to 12 months) while
     a great-power member is Respected or better.
   The multiplier is ×0.5 for a great power and ×0.7 / ×0.85 / ×1.25 / ×1.5 for Exemplary /
   Respected / Poor / Disgraced, floored at ×0.25 and one year. The global cadence
   (`un_docket_cadence_months`) is unchanged. Restated in the player guide, `je_un_standing_help_intro`,
   `je_un_chamber_propose_intro`, `je_un_chamber_raised_agenda` and `un_request_cooldown_desc`.
9. **Seeding.** The first time the docket runs for a UN, whatever has already happened is
   treated as history: existing nuclear powers, collapsed empires, warming thresholds already
   crossed and a space age already begun.
10. **Old saves.** The roll stops at once. Events it had already queued are checked against
   their new triggers:
   - those that now need a docket scope (2, 4, 7, 8, 11, 15, 20) fail harmlessly;
   - the proposer events still fire if their gates hold.
   - `un_events.13`'s modifiers stay defined for saves that carry them.

### Known roughnesses

- **In single player, a human who qualifies is offered every topic first.** This is the
  intended "player opportunity" rule, but it means the AI tables a convention only after the
  player passes on it.
- **A second victim of the same aggressor gets no appeal** while the first war runs.
- **Embargo direction is unverified.** Which way `has_diplomatic_pact = { type = embargo }`
  points is unverified. The weaker party gets the dispute either way.
- **The chamber restates numbers.** The docket intro and the grounds line restate "every three
  months" and the thresholds 30 / 50. Edit them with the script values.

### IN-GAME VERIFICATION CHECKLIST (phase 4)

1. **No stray warnings.** After a month with a founded UN, `un_docket_seeded` is set, and
   `debug.log` has no "used but never set" for `un_dkt_*` or `un_docket_*`.
2. **The appeal.** Run `event te_debug_un.1` and pick option n.
   - The next day `un_events.2` arrives, naming the strongest member.
   - Tabling the condemnation opens a vote.
   - Instead, "Leave the matter to the Council" sends the appeal to a permanent member or a
     rival of the accused.
3. **Parameter-built trigger names.** Option m, with a convention open and the player
   qualified, offers the convention to the player. This proves that `un_docket_may_propose_$TOPIC$`
   (a scripted-trigger name built from a parameter) resolves.
4. **Three donors.** A famine sends `un_events.7` to three donors and names the worst-hit
   state.
5. **Embargo.** Embargo a fellow member; within a few months the weaker party gets
   `un_events.15`, and the other side a notice naming it, one per option
   (`un_trade_arbitration_received`, `un_trade_deal_received`,
   `un_tariff_retaliation_received`). Option y of `te_debug_un.1` stages the dispute
   against the player at once, without the embargo.
6. **Veto and walkout.** A veto brings the proposer `un_events.11` a week later. A great power
   leaving brings the other great-power members `un_events.20`.
7. **Sanctions.** When sanctions are adopted, the proposer gets `un_events.5` about 90 days
   later, naming the target.
8. **Chamber.** "The docket" shows the last item and the countdown.
9. **Nothing else fires.** No member gets a UN event by any other route: the roll is gone.

---

## 0.3 Phase 3 as shipped — rulings, deviations and open checks

Built 2026-09-25 on `claude/un-rework-continuation-8xn1se`, after phase 2. Not yet seen in a
running game. Implements §5.1 (the dossier and grounds), §6 (the itemised lean, AI voting in
script, what the chamber prints) and the recess of §8.3.

### Files

- `common/script_values/un_dossier_values.txt`: the dossier's tuning, `un_case_strength`, the
  grounds thresholds, and the lean: one script value per term (`un_lean_*`) and their sum,
  `un_vote_lean`.
- `common/scripted_triggers/un_dossier_triggers.txt`: `un_case_supports = { TOPIC }`, the
  recess tests (`un_floor_open_to_ai`, `un_may_table_now`) and the AI's veto rule
  (`un_vote_ai_should_veto`).
- `common/scripted_effects/un_dossier_effects.txt`: the only dossier writer
  (`un_dossier_record`), the monthly update (decay, the war-without-a-mandate detector, the
  recess clock), the lean snapshot, the AI ballot, the dispatchers and the reason tallies.
- **Events:** `un_vote.4` (hidden: one member's lean, and the AI's ballot) and `un_vote.5`
  (hidden: sends the AI its ballots thirty days after a resolution opens). `un_vote.1` now goes
  to human members only, and its AI weights are gone.
- **Record hooks:** `un_vote.3` option C, `un_events.5` option C, `un_events.8` option C,
  `un_mandate_on_violated`, `covert_warfare.1`'s immediate, and the three nuclear strike
  effects in `extra_effects.txt`.
- **Chamber:** the grounds on the card, "How the Assembly reads our position", why the
  members voted, each voter's lean in the ballot, a new "Our Exposure" section, and the
  recess line in the proposal section.

### Rulings: where phase 3 deviates from, or binds, the sections below

1. **The dossier's records.** Five decaying country variables, each capped at 60, with a
   five-year half-life (`un_dossier_decay_factor` 0.98851 a month), plus 0.8 × infamy up to
   50: `un_dos_aggression` (a war begun without a bound mandate: 10 + 100 × the world power
   share at war with the aggressor, at most 30; recorded once per war by a monthly detector
   on `is_diplomatic_play_initiator`), `un_dos_defiance` (a binding resolution refused +10,
   sanctions busted +8, the court defied +6), `un_dos_violation` (a mandate violated or
   abandoned +20), `un_dos_covert` (a severe operation exposed, when the exposure is not
   costless, +15), `un_dos_nuclear` (first strike +40, tactical +20, retaliation +10). Records
   are written only while a UN exists. **Breaches of ratified conventions** wait for the
   convention regimes of phase 5. *(Phase 5 charges a regime's losers through modifiers
   instead, and records no breach; §0.5 ruling 20.)*
2. **Grounds.** Condemnation needs a case of 30, sanctions 50, a military mandate 60.
   The gates sit in the shared propose triggers and selectors, in `un_events.2`'s trigger
   and pick, and in `un_mandate_target_is_notorious`, whose old test (infamy 25 or already
   censured) is replaced by the mandate threshold. The ICC referral topic of the §5.1 table
   does not exist yet (the ICC topic founds the court); its threshold waits for it. The
   motion to strip a seat needs no dossier grounds: its case is the veto abuse its gate
   already requires.
3. **The lean** is the sum of eleven named terms: the habit of consensus (+10), the grounds
   (half the target's case above or below the threshold, −20..+30), the target itself
   (−50, +20 at Strong or above), ties to the proposer (alliance +20, bloc +20, rivalry −30,
   relevance +5, relations ÷ 10), ties to the target (alliance −60, bloc −35, rivalry +30,
   relations ÷ −10), glass houses (−10 at a case of 30, −20 at 50), the proposer's standing
   (±2 / ±5), a pledge (+100), the target's acceptance (+15), the burden of an aid or
   peacekeeping request, and the member's interests on the topic.
4. **Porting the old weights.** Every per-topic `ai_chance` modifier moved into
   `un_lean_interests` or `un_lean_burden`. One that sat on the yes option alone keeps its
   size; one that sat on both options is ported as **half** the difference, because the old
   vote was proportional and a lean decides outright. The full difference would have made
   every great-power permanent member veto every ICC resolution.
5. **The AI's ballot.** *(Superseded 2026-09-27 by the late ballots:
   `docs/superpowers/archive/specs/2026-09-27-un-vote-lobbying-design.md`. The AI now votes at month
   9, 10 or 11, the veto reads the lean without the pledge term, and `un_vote.5` only refreshes
   leans; see `journal_entry_systems.md`, "UN vote lobbying".)* `un_vote.5`, thirty days after a
   resolution opens, sent every AI member `un_vote.4`, which writes its lean and casts: a veto if it is a permanent member,
   the topic is binding, it pledged nothing and its lean is at or below −30 (−50 after a veto
   of its own, −10 at Moribund, where a veto costs nothing); otherwise yes when lean + noise
   > 0, the noise being one of −20 / −10 / 0 / +10 / +20. The monthly pulse sends the ballots
   two months in if `un_vote.5` did not fire. The ballot runs through the very
   `un_vote_cast_*` effects a human's vote does. The AI's target no longer accepts its own
   censure four times in five, as the old proportional weights made it do; it now almost
   never does.
6. **Human members** get `un_vote.1` as before, and see their own lean in the chamber from
   the day a resolution opens (`un_vote.4` is sent to them at opening and every month; it
   writes, it never casts).
7. **What the chamber prints (§6.3).** On the card: the target's case when the resolution
   was tabled against the topic's threshold, and its record now. Under the card: our own
   lean, term by term. In the ballot: every voter's lean, and a tally of the reasons that
   moved the members each way (a member counts once for every term of 10 or more in the
   direction it voted). **Deviation:** the design asked for the top three reasons each side;
   all are printed, which is simpler and as short in practice. **Deviation:** the exposure
   panel shows our record and which punitive topics it would support, but not "how the vote
   would likely go": that needs a hypothetical resolution to evaluate leans against, and was
   left out.
8. **The recess (§8.3).** When a resolution closes the floor is in recess for three months
   (`un_recess_months`). Every proposal path asks `un_may_table_now`: the propose triggers
   (so the AI's buttons and the chamber both) and every proposer event in the monthly roll.
   A human member may always table; the chamber tells it the floor is its own for now.
   Human members are notified when the floor opens. **Not built:** docket prompts reaching
   humans and the victim's first refusal, which belong to the docket (phase 4). *(Built in
   phase 4, §0.4 ruling 4. The monthly roll's recess gates went with the roll: the docket
   raises no resolution-opening item during the recess.)*

### Known roughnesses

- **The war detector sees one war at a time.** A country already recorded for a war it
  initiated is not recorded again for a second one begun before the first ends.
- **The words restate two numbers:** "−30 or below" and "give or take up to 20 points of
  chance" in `je_un_chamber_position_total`, and the thresholds in the exposure lines. Edit
  them with the script values.
- **Old saves:** a vote in session at the update is finished by the AI through the monthly
  fallback; un_vote.1 events already queued to AI members still fire, with the minimal
  weights left on the event, and count.

### IN-GAME VERIFICATION CHECKLIST (phase 3)

1. `scope:X = { add = sv }` inside a script value (`un_lean_grounds`) evaluates the script
   value in X's scope, as vanilla's `owner = { add = … }` does: a condemnation of a target
   with a heavy record shows a positive "case against the target" in our position.
2. `scope:un_vote_proposer.relations:root` inside a script value, evaluated in a hidden
   event whose ROOT is the voter, reads real relations.
3. A resolution opened by the AI: thirty days later every AI member has voted at once; the
   ballot shows each voter's lean; the reasons appear; our own position shows under the card.
4. `un_lean_tally_$LIST$` (a scripted-effect name built from a parameter) resolves: the
   reasons tally is non-empty after a vote.
5. A permanent member allied to a condemned target vetoes it; one merely rivalling the
   proposer does not.
6. After a vote closes, the proposal section shows the recess line for three months, the AI
   tables nothing in that time, and a notification says when the floor opens.
7. Starting a war against a great power without a mandate raises the aggressor's case by
   about 20 at the next monthly update ("Our Exposure").

---

## 0.2 Phase 2 as shipped — rulings, deviations and open checks

Built 2026-09-25 on `claude/un-rework-continuation-8xn1se`. Not yet seen in a running game.
Implements §4 (tiers, `E`, charter caps and reforms, the crisis, dissolution, refounding).

### Files

- `common/script_values/un_ladder_values.txt`: every phase-2 figure (tier floors and
  hysteresis, `E` by tier, charter ceilings, the reform clock, the crisis band and clock,
  founding values) and every derived value (`un_enforcement`, `un_charter_cap`,
  `un_tier_entry_value` / `_exit_value`, the crisis projections).
- `common/scripted_triggers/un_ladder_triggers.txt`: the tier tests
  (`un_tier_is_moribund`, `un_tier_at_least_contested` … `un_tier_is_supranational`, all
  numeric "at least" tests on `global_var:un_tier`), the charter tests, the crisis tests.
- `common/scripted_effects/un_ladder_effects.txt`: every writer of a phase-2 global (the
  table at its top), the monthly update, dissolution, the founding conference, and the
  shared `un_found_organisation` / `un_join_organisation` / `un_membership_end_effect`
  that the found, join and leave buttons now call.
- **Call sites changed:** `un_authority_monthly_update` (calls `un_ladder_monthly_update`
  after the step), `un_authority_target_value` (capped at `un_charter_cap`),
  `un_authority_step_value` (the collapse clock), `un_global_authority_on_action`
  (dissolution check last; bloc vacuum and conference every month), `je_united_nations`
  (tier status lines, crisis and dissolution lines, benefits and pariah re-keyed to tiers),
  `un_buttons.txt` (found / join / leave through the shared effects; a new charter-reform
  button), `un_vote_events.txt` (charter reform outcome and leans, `E` on condemnation and
  sanctions), `un_events.txt` (events 6, 10 reworked; 30–32 new; `E` on event 5),
  `un_vote_effects.txt` / `un_vote_cast_effects.txt` (supermajority, the free veto at
  Moribund), the chamber (op 6) and the authority widget (the ladder lines, the crisis
  panel).

### Rulings: where phase 2 deviates from, or binds, the sections below

1. **The tier is a stored global with hysteresis, capped by the charter.** `un_tier` (0–4)
   rises to the highest tier whose floor authority has reached and falls to the highest
   tier whose floor minus 4 it still holds. Both are capped at Established under the
   founding charter, Strong after Reform I. Only an old save can have authority above the
   ceiling; its tier is capped and its authority converges down.
2. **Where `E` applies (phase 2).** `multiplier = un_enforcement` on the Assembly's
   penalties: `un_condemned_modifier`, `un_non_binding_rebuke_modifier`,
   `un_sanctions_target_modifier`, `un_sanctions_voluntary_target_modifier` (un_vote.2), and
   the enforcers' bundles in `un_events.5` (`un_sanctions_enforcement_modifier`,
   `un_sanctions_partial_modifier`, `un_sanctions_busting_modifier`). **Not** applied to:
   `un_self_corrected_modifier` (the target's own act of contrition, at vote time), the
   conventions (§5.3 regimes are phase 5), membership benefits (still `authority / 50`,
   now paid from Contested up), `un_high_authority_infamy_modifier` (unchanged until the
   §5.2 mandate surcharge replaces it in phase 5), and NPT disarmament (still 80 / 75, which
   the ceiling now makes reachable only after Reform I). *(Phase 5, §0.5: the conventions
   and the surcharge now scale with E, the blanket infamy modifier is retired, and NPT
   disarmament follows the Strong tier.)* `un_enforcement` reads only
   globals, so the multiplier is sound in any scope; the loc prints it from the snapshot
   `un_enforcement_now` with `GetGlobalVariable`.
3. **Moribund.** A veto costs nothing: the credibility entry, the drain and isolation
   modifiers and the infamy are all waived; the proposer's anger (relations, catalyst)
   stays, because that is diplomacy, not the institution. Members receive no benefits.
   Every power bloc carries `un_bloc_vacuum_modifier` (+10 cohesion, +10% leverage
   generation), refreshed monthly by `un_ladder_bloc_vacuum_update`.
4. **Pariah steps (§4.2).** From Established a non-member carries
   `un_nonmember_pariah_modifier` (it was ≥ 60 / < 55); from Strong also
   `un_nonmember_pariah_strong_modifier` (−10% trade advantage, −10% leverage generation).
   The Supranational standing sanctions case waits for the dossier (phase 3).
5. **The charter reforms are the old `reform` topic.** It did nothing but book a
   credibility entry, so it was repurposed rather than duplicated. The resolution carries
   `un_res_charter_stage` (1 or 2, written by `un_charter_reform_open`), needs a two-thirds
   supermajority of all members (`un_resolution_needs_supermajority`, shared with
   expulsion; `un_vote_expulsion_passed` is renamed `un_vote_supermajority_passed`), and is
   flat-blocked by a veto as before. Tabling needs major-power rank and a ripe charter:
   24 consecutive months at or above `ceiling − 5` (a month below resets the count). Three
   paths share the gates: the chamber's Propose row (op 6), the new
   `un_propose_charter_reform_button` (the AI), and `un_events.6` (now "The Charter Has Been
   Outgrown", rolled only when ripe). Adoption is a credibility entry of +2 (reason 14) and
   raises the ceiling. **The reforms' own teeth** (embargoes, the mandate surcharge, the
   levy, veto restraint as a rule) are §5.2 / §7.2 material and wait for phase 5; for now
   a reform raises the ceiling and unlocks the tier. *(Built in phase 5, §0.5 rulings 7,
   8 and 11: embargoes and the doubled surcharge from Strong; veto restraint and the 1% levy
   with Reform II.)*
6. **AI leans on a reform:** champions, human-rights champions and humanitarian-law
   countries +20; minor powers +10; isolationists and underminers −30; permanent members
   −20 (and +25 to vote against) on Reform II only. Veto: +30 against a non-permanent
   proposer (existing), +20 on Reform II, −80 for a champion of the order.
7. **The crisis replaces `un_events.10`'s roll.** It opens below 10 and closes above 20.
   When it opens, every great power, member or not, receives `un_events.10` once (stand by
   it at a cost in influence; join it; wait; let it fall for influence), and every other
   member a notification. The widget's crisis panel lists every great power that could lift
   the target and by how much (`un_crisis_rescue_gain`: 25 × its power share, for joining,
   championing, or ending its undermining).
8. **The collapse clock (deviation).** "At 0 the UN dissolves" cannot happen under the
   phase-1 approach: a step proportional to the gap approaches a target of 0 but never
   reaches it. So while the crisis is open **and the target itself is below 5**
   (`un_collapse_target_line`), the step is at most −0.25 a month. A UN the world has given
   up on then reaches 0 in at most forty months from 10; one whose target is 5 or more
   lingers in crisis instead. Dissolution fires at authority 0 during a crisis, checked
   last in the global pulse so the month's upkeep runs against a UN that still exists.
9. **Dissolution (§4.3) as designed,** with these choices: the resolution history and the
   mandate register are kept as the record; the ledger log is destroyed; sanctions regimes
   lapse on both sides; timed condemnations run out on their own; standing is frozen (the
   variable stays, the tier modifiers go); `un_charter_signed` is cleared so the charter
   event can fire again. Power blocs receive `un_dissolution_vacuum_modifier` (+20
   cohesion, +20% leverage generation, ten years, decaying).
10. **Refounding.** After a dissolution the found button convenes a founding conference
    (`un_conference_open`) once the 20-year cooldown has run. The world's leading power —
    the highest-prestige great power, unless that is the convener — receives
    `un_events.31` (join / stay out / oppose). Opposing wrecks the conference, restarts the
    cooldown at ten years and tells the convener (`un_events.32`). Otherwise, twelve months
    on, the UN is refounded at 25 under the founding charter with no agencies, the
    convener as founder, the leading power as a member if it chose to join, and a fresh
    signing period for permanent seats (originally a five-year founding window; seats now go
    by prestige, see `common/scripted_effects/un_seat_effects.txt`). A convener that stops
    existing ends the conference without a new cooldown.
11. **Bug fix found on the way:** `un_propose_expulsion_button` was defined but never
    registered on `je_united_nations`, so the AI could never move to strip a permanent seat.
    It is registered now.
12. **Old saves:** the charter starts at level 0 and the tier is computed on the first
    monthly update. A save whose authority is above 70 keeps it and converges down to the
    ceiling.

### Known roughnesses

- **A lingering crisis can last for ever** if the target settles between 5 and 10; that is
  intended (the organisation limps on), but nothing ends it except the world changing.
- **An empty UN never dissolves.** With no members its target is about 10, so it hovers at
  the crisis line. Not reachable in ordinary play (the founder would have to leave too).
- **The pariah and benefits changes move thresholds** in existing games: pariah status now
  starts at 45 rather than 60, and benefits at 20 (Contested) rather than 30.
- **Whether a stored `multiplier` re-reads `E` live** is unverified. If it does, a
  sanctions regime strengthens and weakens with the tier; if not, it keeps the `E` of the
  month it was imposed. Either reading is acceptable.

### IN-GAME VERIFICATION CHECKLIST (phase 2)

1. After one month in a game with a founded UN: the journal entry shows a tier line; the
   widget shows the tier, the charter and the reform clock; `debug.log` has no "used but
   never set" for `un_tier`, `un_enforcement_now`, `un_charter_level` or
   `un_charter_pressure_months`.
2. `[GetGlobalVariable('un_enforcement_now').GetValue|1]` renders in the condemnation and
   sanctions tooltips (vote popup and chamber card).
3. A condemnation carried at Contested gives the target half the modifier's values.
4. `event te_debug_un.1` → *Put the next charter reform on the table*: the chamber's
   Charter Reform row enables; table it; the card names "Charter Reform I" and the
   supermajority rule; carried un-vetoed, the widget shows the ceiling at 85. A permanent
   member's veto blocks it outright.
5. A veto cast at Moribund shows the Moribund tooltip and books no ledger entry.
6. *Doom the UN*: at the next monthly update the crisis opens (great powers get
   `un_events.10`, other members a notification, the widget its crisis panel); authority
   falls a quarter point a month; at 0 the UN dissolves: `un_events.30` to every member and
   great power, the headquarters demolished, agencies gone, mandates void, both vacuum
   modifiers on every power bloc (`power_bloc ?= { add_modifier }` from country scope, as
   `te_unused_mandate_reserve_on_action` does), and the Found button greyed with the
   cooldown tooltip.
7. *Skip the refounding cooldown*, then Found: a conference opens and the leading power gets
   `un_events.31`. Opposing sends `un_events.32` to the convener and restores a ten-year
   cooldown. Otherwise, skipping again ends the conference's year: at the next monthly
   update the UN is refounded at 25, and the charter event goes out again.
8. The AI tables charter reforms and expulsion motions through the journal-entry buttons.

---

## 0.1 Phase 1 as shipped — rulings, deviations and open checks

Built 2026-09-24 on `claude/un-system-redesign-8t6kim` (PR #411) and play-tested: the
pillars, the ledger log and the nuclear hooks work in game.

### Files

- `common/script_values/un_authority_values.txt`: every figure and every pillar formula.
- `common/scripted_effects/un_authority_effects.txt`: the monthly update and every writer.
  The reason-code table is at its top.
- `common/scripted_effects/un_authority_display_effects.txt` and
  `common/scripted_guis/un_authority_sguis.txt`: the read-only display.
- `gui/journal_entry_widgets/un_authority_widget.gui`: the **Why UN Authority Is Moving**
  widget, in container 3.
- **Call sites converted:** `events/un_events.txt`, `events/un_vote_events.txt`,
  `common/scripted_effects/un_vote_effects.txt` (veto), `un_mandate_effects.txt` (the two
  hooks), `common/scripted_buttons/un_buttons.txt` (lift sanctions; the programme toggles;
  the permanent-member walkout), and `extra_effects.txt` (the three nuclear strike effects).
- **Supporting changes:** `gen_un_button_descs.py` learned to describe
  `un_ledger_actor_entry`. The old drift script values in `un_script_values.txt` are gone.

### Rulings: where phase 1 deviates from, or binds, the sections below

1. **Funding is a proxy until dues exist (phase 5).** It is the power-weighted share of
   major-and-above members running UN programmes (two programmes count in full), mapped to
   −5..+10, not the §3.2 −10..+10. Programmes feed **funding only**, never commitment, so no
   fact is counted twice. Commitment is stance (champion ±1, bloc alignment) × power share.
2. **Order.** The war half is `−40 × the share of world power at war with a fellow member`,
   floored at −15. The ledger half holds nuclear use only:
   - first strike: order −4 plus a direct shock of −3;
   - tactical strike: −1.5;
   - retaliation: −2;
   - all unweighted, because nuclear use is grave whoever does it.

   "Aggression without a mandate" waits for the dossier (phase 3).
3. **Delivery is a ledger until missions exist (phase 6).** *(Phase 6, §0.6 ruling 12: it
   stays a ledger, and mission outcomes feed it.)* It is fed by aid and peacekeepers
   delivered (`un_events.4` and `7`, options A/B), aid and peacekeeping resolutions carried,
   and mandates discharged.
4. **No charter cap yet.** The target is clamped to 0..100. The 70 / 85 / 100 caps arrive
   with the reform topics in phase 2, so phase 1 alone cannot make the NPT-at-80 rule
   unreachable. *(Superseded by phase 2, §0.2.)*
5. **Ledgers decay with a four-year half-life** (`un_ledger_decay_factor` 0.9857 a month;
   credibility alone moved to ten years in §0.10),
   not the fifteen-year entry life of §3.4. At the event rates surveyed in §1.1, the
   credibility and delivery stocks settle around +7 each in a quiet world, rather than
   saturating their caps.
6. **Conversions.** Every flat authority delta became a ledger entry:
   - **Event options:** half the old points, weighted by the actor. Aid and peacekeeping
     *delivered* go to delivery; everything else goes to credibility.
   - **Resolution outcomes:** unweighted "institutional" entries:
     - carried +1, or +1.5 for the treaties that found an agency;
     - carried in weaker form after a veto +0.5;
     - fell −1;
     - expulsion carried +1, expulsion fell −1;
     - aid and peacekeeping carried go to delivery.
   - **Veto:** −1.5 × the vetoer's weight, **every** veto, not only the first.
   - **Mandates:** discharged is delivery +2 × weight; violated is credibility −3 × weight.
   - **Lifting sanctions:** credibility −1 × weight.
   - **Programme toggles:** their ±2–3 authority is simply gone. A programme counts toward
     funding for exactly as long as it runs.
7. **World moments shipped:**
   - **A permanent member leaving** through the Leave button costs −4 × the leaver's weight,
     capped at ×2 (`un_shock_weight`). That is −4 for a typical great power, up to −8 for
     a superpower, and about −1 for a faded power still holding its seat. The owner asked
     for the weighting on 2026-09-25. A member absorbed by a merger or annexation never
     passes through the button, so it causes no shock.
   - **A nuclear first strike** costs −3, unweighted.
   - Both are logged.
8. **Old saves keep their authority** (§11 said reseed at the target). Their ledgers start
   empty, so the first target understates an established UN, and a reseed would have
   dropped authority by around twenty points in one month. They converge at the ordinary
   pace instead; `un_model_version` marks the conversion.
9. **Founding** still sets 50. A new UN therefore sinks toward roughly 30 until its programmes
   and ledgers fill: the young UN is weak.
10. **The per-member random events are unchanged** apart from their authority deltas.
    Replacing them is phase 4. *(Done: §0.4.)*

### Known roughnesses

- **The log records only sizeable entries.** It keeps the 12 most recent entries of at
  least 0.05 after weighting, so micro-states' gestures never appear. That is intended, but
  it means the log is not a complete record.
- **Displayed weights can drift slightly.** The event tooltips print the actor's weight from
  `var:un_power_share`, which is refreshed monthly, so a tooltip can differ in the second
  decimal from the weight applied on the day.
- **New countries have no weight yet.** A country created mid-month has no power share
  until the next update, so its acts weigh 0 for that month.

### IN-GAME VERIFICATION CHECKLIST (phase 1)

1. After one month in a game with a founded UN:
   - the widget shows a target and seven pillar values;
   - the JE status line reads "Moving toward …";
   - `debug.log` has no "used but never set" for `un_power_share`, `un_ledger_*`,
     `un_led_stage` or `un_pillar_*`.
2. `change_global_variable = { … multiply = … }` works on a global. The three ledgers should
   visibly shrink month to month with no new entries.
3. `set_global_variable` with an inline `value = { value = un_actor_weight multiply = N }`
   produces a non-zero entry: take a great-power option in any UN event and check the
   log.
4. `always = $WEIGHTED$` / `$WITH_ACTOR$` parameters select the right branch: an
   institutional entry logs "the General Assembly", an actor entry logs the country.
5. The event tooltips render
   `[ROOT.GetCountry.MakeScope.ScriptValue('un_actor_weight')|2]` as a number.
6. The powers list shows champions, underminers and outsiders, each with its share. An
   annexed actor in the log reads "a former member".
7. The history chart draws both series once a month has been sampled.
8. A nuclear first strike drops the order pillar and logs both entries. A permanent member
   leaving logs −4 × its weight (at most ×2).
9. There is no noticeable hitch on the first of the month: about seven `every_country`
   sweeps run once a month from the global pulse.

---

## 0. The goals in one paragraph

UN authority should read like a **verdict on the state of the world**, not like the sum of
two hundred countries' coin flips. It should rise when the powers that matter invest in the
institution and it delivers, and fall when they walk away, defy it or go to war around it.
**Its extremes should be hard to reach but reachable.** A sole superpower should be able to
drag the UN to either end over decades. At the top, the UN reshapes the game: acting outside
it is ruinous, and its institutions carry game-changing effects, good and bad. At the
bottom, it dissolves. **Everything it does costs someone something.** It should be tied to
the situations that actually occur (wars, famines, collapses, nuclear use, exposed
operations, crashes), and its effects should be visible **in the places where they
happen**. **Everything the Assembly does to a country must be explainable to that
country**: why it was tabled, why members voted as they did, and what it will cost.

---

## 1. Where the system stands (survey, 2026-09-24)

### 1.1 Authority is moved by who acts, not by the state of the world

`global_var:un_authority` (0–100) is one number. Almost every change is a **flat delta
applied no matter how big the actor is**. A micro-state withdrawing from arms control moves
world authority exactly as much as a superpower doing the same.

| Source | Size | Frequency |
|---|---|---|
| Programme toggles (human rights, arms control, peacekeeping, development) | ±2–3 per toggle, **no cooldown** | Any member with the qualifying law can toggle; the AI toggles as it enters and leaves wars |
| Standalone random events (`un_events.4/5/7/8/10/11/13/15/20`) | ±1–5 | about 7–10 a year worldwide |
| Declined vote-proposer events | +1 / −1 to −3 | about 1–2 a year |
| Vote outcomes (`un_vote.2`) | +5 / +10 on a pass, −3 on a fail, −5 on a veto | about 1 a year (the vote lock holds the floor for 365 days) |
| Systematic drift (`un_authority_drift_total`) | toward 50 at ±0.25/month (only outside 45–55); member wars up to −3/month; champion/undermine ±0.3–0.5/month per GP; bloc alignment | monthly |

Two mechanisms actively **resist** the extremes:
- the pull toward 50;
- `un_events.10`, which fires for **every** great power while authority is below 25 and
  mostly adds +3 to +5 each time.

History: `un_authority` began as a per-country variable and was converted to a global
(`docs/superpowers/archive/plans/2026-07-06-un-authority-global-variable-fix.md`). The per-actor
flat deltas were written for the per-country model and were never rescaled when every
actor started writing to one shared number.

### 1.2 Resolutions never scale with authority

- **Every resolution modifier is flat.** Only membership benefits
  (`× authority/50`), `un_high_authority_infamy_modifier`, non-member pariah status (≥ 60)
  and NPT disarmament (≥ 80, non-nuclear members only) read authority.
- **The conventions all give the same thing.** Human rights, heritage, pandemic, climate,
  refugee, space and law of the sea each give nearly every member a permanent +3–5%
  prestige and a small ministry bonus, so the relative effect is roughly zero.
- **Most agencies do nothing.** Six of the nine agency globals only feed the display.
- **The climate accord has no emissions effect.** `un_climate_binding_modifier` carries no
  `country_greenhouse_gas_emissions_mult`.
- **Nothing is state-scoped.** Peacekeeping and aid are country-wide modifiers; the only
  local UN effect is the headquarters building's state modifier.

### 1.3 Nearly everything is upside, and most events are generic

- **Joining costs nothing, and the conventions are pure bonus.**
- **Every vote-proposer event has a free exit:** "+1 authority, nothing else".
- **Several defiant options pay very well:** `un_events.13.a` and `20.c` grant +250
  domestic Authority; `3.c`, `16.c` and `102.b` grant +100.
- **Only three events describe a real situation:** condemnation of an actual aggressor (2),
  sanctions enforcement (5) and the authority crisis (10).
  - The peacekeeping event sends a contributor to a random war anywhere.
  - The humanitarian trigger ("any state anywhere below SoL 8") is always true.
  - The treaty topics are gated only by technology and authority.
- **Covert warfare, cultural hegemony, state collapse and banking have no UN link at all.**

### 1.4 Bugs fixed before the redesign (shipped on this branch, commit `958de82`)

- **Aid and peacekeeping pledges were free.**
  - The aid cost was stripped monthly by `legacy_je_modifier_cleanup_effect`.
  - The peacekeeping levy recomputed the cost in journal-entry scope, where `gdp` reads
    `'none'`, from a loop whose ROOT was another country.
  - Pledges are now charged at pledge time, in `un_vote.3`.
- **A vetoed reform still paid out.**
- **Leaving the UN lifted sanctions against the leaver**, and kept the aid prestige
  marker while dropping its cost.
- **Vetoed sanctions gave the target the enforcer's token-compliance modifier**, which
  grants +2% leverage. The target now gets its own modifier.
- **`un_events.4`'s duplicate check looked at the wrong country**, and `un_events.5` could
  act on an empty scope.

Deliberately left for the redesign, because the phases below rewrite the code involved:
- Treaty proposers keep their modifier when the vote fails.
- The lifetime pledge counters make the AI permanently reluctant to vote aid.
- `un_expelled_cooldown` is never applied.
- The on_action and event triggers disagree for events 2, 8 and 12.
- The aid-recipient modifier's inline multiplier reads `prev.var:temp_giver_gdp`, which
  does not survive re-evaluation.
- The defiant options' domestic Authority payouts.
- The "compliance" modifiers pair +15% infamy decay with +10% infamy generation. The
  pattern is consistent enough to read as intended ("the moral high ground brings
  scrutiny"), but the redesign should decide it on purpose.

---

## 2. Principles

1. **Weight by power.** Every country-caused change to authority is scaled by that
   country's share of world power (§3.1). Rounding a micro-state to zero is correct.
2. **Lasting change lives in the pillars; headlines fade.** Authority approaches an
   equilibrium computed from the world (§3). A direct shock moves the value but not the
   equilibrium, so it decays unless the world changed underneath it.
3. **Strength means reach, not just size.** High authority changes *what* a resolution
   does (a trade penalty becomes an embargo), not only its multiplier (§5).
4. **Nothing is free.** Every benefit has a payer or a loser, and every event option has a
   cost.
5. **Explain everything to the country it happens to.** A punitive resolution needs
   grounds that can be read on the card. Every vote comes from one itemised lean that the
   chamber can print (§6).
6. **Situations, not dice.** UN business arises from real situations, is addressed to the
   countries involved, and names the place (§8).
7. **Local effects are local.** Missions sit in states and show in the state panel (§9).
8. **One implementation per rule.** The AI and the display read the same script values;
   no rule is restated in a second place that can drift (the house rule already used by the
   chamber and mandates).

---

## 3. Authority as a verdict on the world

### 3.1 Power share (decided: prestige)

`un_power_share` is `prestige / Σ prestige` over every country that is neither decentralized
nor unrecognized. **(decided: prestige, because it folds GDP in with rank, military and
standing)** The global UN pulse computes it once a month and caches it as a country variable,
because both the pillars and the display read it. **(proposed)**

### 3.2 The equilibrium (target) **(proposed)**

`un_authority_target` is the sum of the pillars below, clamped to `[0, charter cap]`
(§4.1). The global pulse computes it monthly and stores it for display.

| Pillar | Range | Computed from |
|---|---|---|
| **Base** | 15 | constant |
| **Participation** | 0 … +25 | `25 × Σ power_share` of members |
| **Great-power commitment** | −25 … +25 | `25 × Σ stance × power_share` over **members only**. Stance: champion **+1**, neutral **0**, undermine **−1**. A member's stance also gains `country_un_institutional_alignment` (the Multilateral Institutions bloc principle), so that hook survives |
| **Credibility** | −25 … +25 (was −15 … +15, §0.10) | a rolling record of binding decisions enforced vs. defied, vetoed or ignored (§3.4) |
| **Funding** | −10 … +10 | the share of assessed dues actually paid, weighted by the size of each assessment (§7.2) |
| **Peace & order** | −20 … 0 | wars between members weighted by power share (the existing `un_member_wars_weight` shape, made power-weighted); aggression without a mandate; nuclear use. Each decays |
| **Delivery** | 0 … +10 | missions concluded successfully in the last ten years, minus failed ones, weighted by mission size (§9) |

**Non-members count only against participation (decided 2026-09-24).** Participation says
who is in; commitment says what the members do. A great power outside the UN therefore shows
up once in the breakdown, not twice. Obstructing from inside and walking out also stay
distinct choices:
- An obstructing member keeps its veto and its voice, drains commitment, and pays standing.
- A leaver loses its seat and its benefits, and drains participation.

What a hostile outsider does is still charged to it, through the other pillars: wars without
a mandate go to order, defiance goes to credibility.

The existing drift components fold into the pillars:
- champion and undermine → commitment;
- member wars → order;
- institutional alignment → commitment;
- the humanitarian-law "democracy" bonus → dropped, or folded into credibility
  **(proposed: dropped)**.

### 3.3 Approach, and what a shock is **(proposed)**

- **Approach.** Each month authority moves toward the target by `(target − authority) /
  un_authority_approach_months`, capped at `±un_authority_max_step` a month. With 48 months
  and a 1.0 cap, a jump of 40 in the target closes by half in about 2.8 years.
- **World moments** change authority directly and rarely: a permanent member leaving, a
  nuclear strike, the Assembly ending a great-power war, a veto crisis. They are headlines.
  The value then drifts back toward the target unless the moment also moved a pillar, and
  most do (a defied resolution is a credibility entry; a strike is an order entry).
- **Nothing else writes `un_authority`.** Programme toggles, per-country events and votes
  move pillars in proportion to the actor's power share. All writes go through two helpers,
  in the shape `un_standing_gain` / `un_standing_loss` already use, so the audit trail is
  one grep.

### 3.4 The credibility ledger **(proposed)**

A global list of entries, each carrying a sign, a weight and a timed decay (15 years), in
the same capped-list shape as `un_resolution_history`.
- **Credit:** a binding resolution carried *and* complied with (the target complied, or
  was sanctioned and the regime held); an authorised mandate discharged as written; a
  sanctions regime that ends with the target's compliance.
- **Debit:** defiance of a binding resolution; a veto, weighted by the vetoer's power
  share; a violated mandate; a sanctions regime collapsing under busting; a resolution that
  lapsed because nobody enforced it.
- **Weighting:** each entry is weighted by the power share of the actor who earned it. A
  superpower defying the Assembly is a crisis; a minor one is a footnote.

### 3.5 Worked examples (to hold tuning against) **(proposed)**

Terms are in pillar order: base, participation, commitment, credibility, funding, order,
delivery.

**A normal multipolar world.** 90% of power in the UN, stances mostly neutral, dues paid,
some small wars, a few missions.
`15 + 22.5 + 0 + 0 + 10 − 5 + 3 ≈ 46`.

**A sole superpower, all in.** 40% of world power; member, championing, paying,
enforcing; two allies championing; 95% of power inside.
- `15 + 23.75 + 12.5 + 10 + 10 − 2 + 8 ≈ 77`.
- That is capped at 70 until the first charter reform (§4.1).
- To pass 90 it also needs both reforms, the other great powers eventually championing,
  and full credibility and delivery.
- That is decades of work, and other permanent members can veto the reforms along the way.

**The same superpower, all out.** It has left, and wages wars without mandates. Some members
it still leads are undermining from inside. 55% of power remains in the UN.
- `15 + 13.75 − 2.5 − 10 + 2 − 10 + 0 ≈ 8`.
- That opens the dissolution crisis (§4.3) within a few years, unless others step in.

The owner's test: **(decided)** a sole superpower must be able to push the UN to either
extreme within decades. The swing between the last two examples is about 70 points.

### 3.6 Display **(proposed)**

- **Journal-entry header:** actual vs. target, the charter cap, and a one-line "why it is
  moving".
- **Pillar breakdown:** one bar per pillar with its value, and for the two power-weighted
  pillars the three largest contributors by name.
- **History chart:** authority and target, using `te_history_record_global_sample` and the
  existing `te_history_chart` widget. The chart's recipe in `mod_systems/history_charts.md` § "History
  Store and Charts" already anticipates a UN series.
- **World-moment markers** on that chart (`te_history_record_global_marker`).

---

## 4. The ladder, the ceiling and the floor

### 4.1 Tiers and charter caps **(proposed)**

| Tier | Authority | Enforcement `E` | Character |
|---|---|---|---|
| **Moribund** | < 20 | 0 | Resolutions are recommendations only. A veto costs nothing. Power blocs fill the vacuum: bonus to bloc cohesion and leverage |
| **Contested** | 20–45 | 0.5 | Today's UN, roughly |
| **Established** | 45–70 | 1.0 | Binding resolutions bite |
| **Strong** | 70–85 | 1.5 | Needs **Charter Reform I**. Sanctions become embargoes by the members that voted for them. Wars without a mandate carry an infamy surcharge. Agencies gain teeth (§5) |
| **Supranational** | 85–100 | 2.5 | Needs **Charter Reform II**. Sanctions become embargoes by every member. A mandate is effectively the only legitimate route to war. The UN levy is real. The ICC can indict leaders |

The **charter cap** clamps the target: 70 under the founding charter, 85 after Reform I, 100
after Reform II.
- **Reform I**, "Standing Mandate Force / Compulsory Jurisdiction", and **Reform II**,
  "Veto Restraint / UN Levy", are binding topics.
- They are vetoable, so the other permanent members must be won over or outlasted. This is
  where a hegemon spends decades.
- They need a two-thirds supermajority, like expulsion.
- They can be tabled only after authority has sat within 5 points of the current cap for 24
  months ("the organisation has outgrown its charter").

`E` is **one script value** read by every resolution's effects. It replaces the flat
modifiers with `multiplier = E`, and it gates each threshold change in form. Thresholds carry
hysteresis (enter at 70, leave at 66) so a UN hovering near a line does not flicker.

### 4.2 Membership benefits and burdens scale together

The membership modifier keeps scaling with authority, but it now brings its own costs (§7):
- dues, which grow with the tier;
- sovereignty friction with nationalist interest groups;
- exposure to binding decisions.

Non-member pariah status grows in steps: relations and prestige at Established; trade and
leverage at Strong; at Supranational, a standing sanctions case against any non-member of
major-power rank or above.

### 4.3 The floor: crisis and dissolution **(decided in outline; mechanics proposed)**

- **Crisis.** Below 10, a **UN crisis** situation opens, replacing `un_events.10`. It
  shows months to collapse at the current trend, and which great powers could save the UN
  by what action. It closes if authority climbs back above 20.
- **Dissolution.** At 0, **the UN dissolves**:
  - the HQ building is removed;
  - agencies and conventions lapse;
  - mandates are voided;
  - standing is frozen and hidden;
  - power blocs receive a one-time "vacuum" bonus.
  - A world-moment event goes to every former member.
- **Refounding (decided).** A new UN can be founded after a cooldown **(proposed: 20
  years)**.
  - The highest-prestige great power must not oppose the refounding. Opposing is an
    explicit choice at a founding conference, so the USA-and-the-League case is
    representable: the top power may stay out, but it must not block.
  - A refounded UN starts at low authority **(proposed: 25)** under the founding charter,
    with no reforms and no agencies.
  - The mechanics **(proposed)**: the founder tables a founding conference lasting 12
    months. The top power gets an event with the options *join*, *stay out* and *oppose*.
    *Oppose* ends the conference and restarts the cooldown at 10 years.

---

## 5. Resolutions with teeth

### 5.1 Punitive resolutions need grounds **(proposed; owner requirement: "votes must make sense and be transparent")**

Every country carries a **dossier**: a case-strength score (0–100) built from objective,
dated records, each decaying.
- infamy;
- wars declared without a mandate in the last ten years, weighted by the victim's power
  share;
- binding resolutions defied;
- mandates violated;
- sanctions busting;
- exposed severe covert operations (§7.4);
- nuclear use;
- breaches of conventions the country ratified (§5.3).

Each punitive topic has a minimum case strength before it can be tabled at all
**(proposed)**:

| Topic | Minimum case |
|---|---|
| condemn | 30 |
| sanctions | 50 |
| military mandate | 60 |
| ICC referral | 70, and a qualifying act |

The existing notoriety test (`un_mandate_target_is_notorious`) becomes a case threshold.

**A country with a clean record cannot be targeted.** The chamber shows every member its
own dossier ("Your exposure": which punitive topics could be tabled against you today, and
how the vote would likely go). That makes "sanctioned while the world likes me" impossible
by construction, and makes a real case visible before it lands.

### 5.2 Topic effects by tier **(proposed)**

| Topic | Contested (`E` 0.5) | Established (1.0) | Strong (1.5) | Supranational (2.5) |
|---|---|---|---|---|
| **condemn** | prestige and relations penalty | + infamy-decay penalty, mandate-eligible | + target cannot join defensive pacts | + members get a free defensive war goal against the condemned aggressor **(VERIFY IN-GAME: feasibility)** |
| **sanctions** | trade-advantage penalty × `E` | × `E`, plus influence | **embargo pacts** from every member that voted yes (`create_diplomatic_pact = { type = embargo }`, **VERIFY IN-GAME**) | embargo pacts from every member; busting is a covert op |
| **war without a mandate** | nothing | +infamy surcharge on war goals added (`on_wargoal_added`, the hook mandates already use) | surcharge × 2 | surcharge × 5. The surcharge is the requirement: the AI already weighs infamy before adding goals or starting wars. An AI strategy weight against wars without a mandate is a **nice-to-have (decided 2026-09-24)** |
| **mandate** | as today | as today | the mandate holder gets war support | the holder's war goal also cannot be contested by members |
| **peacekeeping** | observer mission | state mission (§9) | the mission state carries a war-goal infamy surcharge | a war goal against a mission state is prohibited for members **(VERIFY IN-GAME)** |

Costs fall on the enforcers too. An embargo is symmetric: the members who embargo lose the
trade as well. That is the free-rider tension in §7.2 made concrete.

### 5.3 Conventions become regimes with winners and losers **(proposed)**

Each convention stays a ratified global regime (the agency global plus the member modifier),
but its effect is multiplied by `E` and it names who pays.

| Convention | Winners | Losers / cost | Hook |
|---|---|---|---|
| **Climate (UNEP)** | vulnerable, low-emission states: less warming damage | high emitters: a binding `country_greenhouse_gas_emissions_mult` cut, paid in industrial output | Emissions read the **market leader's** modifier only (`gw_emission_multiplier_script_value`), so the accord must bind at market-leader level. Repeal is locked only by an Emissions Reduction treaty in force (`gw_bound_by_emissions_treaty`) |
| **NPT (IAEA)** | non-nuclear states get a security guarantee | nuclear-threshold states: inspections apply `country_nuclear_program_progress_mult` −(0.25 × `E`); at Supranational, a non-signatory proliferator is an automatic sanctions case | the nuclear system's modifier types; strike effects for the order pillar |
| **Law of the Sea (ITLOS)** | coastal and trading states: port connection cost, a merchant-marine throughput edge | naval powers lose freedom of action; **pirates**: vanilla `country_piracy_income_add` and `character_piracy_goods_capacity_mult` cut for members; piracy counts toward the dossier | vanilla piracy (`non_piracy_agreement` / `abandon_piracy` articles) |
| **Human rights (UNHRC)** | acceptance, as today, × `E` | members holding ethnostate, slavery or outlawed-dissent laws: standing and legitimacy pressure; authoritarian interest groups dislike it | law triggers; `ig_approval_effect` |
| **Decolonisation** | subjects: more liberty desire | colonial powers: `country_colonial_stability_drift_add` −× `E` | the colonial-empire system's modifier types |
| **Refugees (UNHCR)** | source states; hosts gain migration pull | hosts: turmoil and SoL strain in the receiving states | migration crowding |
| **Outer space (UNOOSA)** | laggards: shared progress | the leading space power: `building_orbital_battlestation` barred for members; colony claims registered, not sovereign | space-race globals |
| **Heritage (UNESCO)** | site states: tourism and cultural pull (`country_cultural_pull_add`) | site states: a construction penalty in protected states | tourism, cultural hegemony |
| **ICC** | small states get protection | members' leaders can be indicted for nuclear use, exposed regime-change operations or war crimes. **An indicted ruler is exiled (decided 2026-09-24)** with the vanilla `exile_character` effect, which sends the character to the exile pool. **VERIFY IN-GAME** that exiling a ruler installs the heir cleanly under every government type | covert exposure codes; nuclear strike effects |
| **Pandemic (WHO)** | members coordinate: faster containment | members accept restrictions (lockdown costs) | **Nice-to-have (decided 2026-09-24).** Hook into vanilla's Spanish Flu, not a new system: `je_spanish_flu`, `plague_modifier` on states, the `plague_lockdown` / `plague_measures` country variables, the `spanish_flu_response` decision and the `plague.*` events. For example, WHO members advance `plague_restrictions_tracker` faster. Until then, keep the topic minor |

Treaty proposers no longer get their modifier up front. Everyone ratifies on passage.

---

## 6. Voting that makes sense, and says why

### 6.1 One itemised lean **(proposed)**

`un_vote_lean` is a script value per (voter, resolution), built as a sum of named terms.
Each term has a loc key, the way `un_secure_commitment_action`'s `ai.accept_score` already
itemises lobbying.

| Term | Rough weight |
|---|---|
| **grounds** (the target's case strength vs. the topic's threshold) | dominant |
| relations with the target | |
| relations with the proposer | |
| alliance / bloc / rivalry with either | |
| ideology distance to the target | |
| **cost to me** (for sanctions: my trade with the target; for a levy topic: my assessed share) | |
| **glass houses** (my own dossier is similar to the target's) | |
| the proposer's standing | |
| lobbying commitments | |
| topic-specific interests (colonial powers on decolonisation, emitters on climate, nuclear states on NPT) | |

### 6.2 The AI votes by the same lean **(proposed)**

AI members cast their ballot in script at day 30 (a hidden effect, not `un_vote.1`'s
`ai_chance`). The rule: yes if `lean + noise > 0`, a veto if the voter is a permanent member,
the lean is below the veto threshold and the topic is binding.

This does three things:
- The projection the chamber shows is the rule that decides, so they cannot drift.
- It sidesteps the unproven "named script value in `ai_chance`" question
  (`scripting_best_practices.md`).
- It keeps `un_vote.1` for human voters only.

### 6.3 What the chamber prints **(proposed)**

- **On the card:** grounds, as the dossier entries that support the case; the projected
  tally; and the top three reasons for each side, aggregated across voters ("Opposed:
  trade ties with the target (12 members); allied to the target (4)").
- **For a human voter:** their own lean with every term, so the popup explains the AI's
  view of their position.
- **For the target:** why each large member is voting as it is.

---

## 7. Real tradeoffs

### 7.1 Sovereignty: domestic politics **(proposed)**

From Strong upward, membership carries interest-group reactions scaled by tier, applied
through `ig_approval_effect`:
- **Resent it:** interest groups holding `ideology_patriotic`, `ideology_sovereignist`,
  `ideology_isolationist` or `ideology_jingoist`.
- **Welcome it:** those holding `ideology_humanitarian` or `ideology_pacifist`.
- **Leaving becomes a political demand.** The populist party ("anti-globalization") and
  `law_isolationism` make leaving a live issue, through an event when those interest groups
  are strong and authority is high.

### 7.2 Free riders: dues and the budget **(proposed)**

- **Assessed dues** are `GDP × rate(tier)`: 0 when Moribund, 0.1% when Contested, 0.2% when
  Established, 0.4% when Strong, and 1.0% when Supranational (the "UN levy"; **the 1% was
  decided 2026-09-24**). They are applied as a country-scoped expense, charged where ROOT is
  the country.
- **Dues fund the budget, and the budget funds missions (§9).** A mission's strength scales
  with the budget it draws.
- **Withholding** is a journal-entry button. It saves the money, hurts the funding pillar in
  proportion to the withholder's assessment, and costs standing.
- **Article 19:** after 24 months in arrears, the member loses its General Assembly vote,
  as in the real Charter. The chamber shows "in arrears".
- **Programme contributors** (peacekeeping, development) pay on top of dues and are the
  ones credited with delivery. Everyone gets the stability; a few pay for it.

### 7.3 Situational losers

These are the convention losers in §5.3, plus the embargo symmetry in §5.2.

### 7.4 Spies **(proposed)**

- **HQ host:** its covert networks in every member grow faster (the delegations are in its
  capital).
- **Mission hosts:** hosting a peacekeeping or inspection mission lets each contributor's
  network in the host grow faster. Accepting help has a price, and the event that offers
  the mission says so.
- **Shared intelligence:** at Strong and above, members get a small
  `country_covert_defense_*_add`, following the `intelligence_sharing_pact` shield pattern.
- **Exposure is grounds:** an exposed severe operation (`covert_code_tier_severe`, at the
  `covert_warfare.1` choke point) is a dossier entry for the operator and a docket item for
  the victim (§8).

---

## 8. The docket: fewer events, driven by real situations

### 8.1 Replace the per-member random roll **(proposed)**

`un_events_on_action`'s monthly random roll for every member is removed.
- **The scan:** a global monthly pulse scans for situations and scores them by severity and
  by how much power is involved.
- **The pace:** it raises **at most one new docket item every three months**, which is about
  3–5 a year worldwide.
- **Who gets it:** each item goes to the countries actually involved (belligerents,
  neighbours, permanent members, donors with relations) and names the place.

| Situation | Source | Docket item |
|---|---|---|
| A war between members lasting 6+ months with heavy devastation | wars, state devastation | Security Council session: ceasefire resolution, peacekeeping mission, mandate, or mediation (a mediation success finally gives standing its missing source) |
| A state collapse | `je_state_collapse`, `failed_state_modifier` | stabilisation mission |
| Famine / devastation in specific states | `has_famine`, state devastation | donor appeal: an aid mission in those states |
| Nuclear test or strike | `nuclear_first_strike` / `_response_strike` / `_tactical_strike` | emergency session; an order-pillar entry; relief for states carrying `nuclear_strike_aftermath` |
| A warming threshold crossed (0.5 / 1 / 2 / 3 °C) | `temperature_anomaly_display` | climate summit with real emissions stakes |
| A severe covert operation exposed | `covert_warfare.1` | the victim's complaint: condemnation, or an ICC referral |
| A banking contagion wave / Great Depression | `great_depression_wave_*` | emergency lending facility, with conditions (the `debt_receivership` precedent) |
| An independence war / colonial collapse | the colonial-empire system, decolonisation events | trusteeship or decolonisation resolution |
| First space colony claimed | `sr_colony_*` | Outer Space Treaty |
| *(nice-to-have)* Vanilla Spanish Flu spreading across countries | states carrying `plague_modifier` | WHO coordination (§5.3) |

### 8.2 Event rules **(proposed)**

- Every option costs something. The free "+1 authority" exits are removed.
- Events move pillars and standing, weighted by power share (§3.3), never authority
  directly.
- Flavour events for the countries involved (the host welcoming or resenting peacekeepers,
  the aid recipient) stay, and carry the §7.4 covert and §7.1 domestic consequences.

### 8.3 Player opportunity: proposal pacing **(owner requirement; mechanics proposed)**

- **Recess:** when a resolution closes, the floor is in recess for three months. Only human
  members may table during recess; AI proposal paths (scripted buttons and docket prompts)
  gate on `un_floor_open_to_ai`.
- **Docket prompts reach humans too.** A human who is party to a situation gets the same
  "you could table X" prompt the AI acts on, with the grounds attached.
- **Notice:** when the floor opens, human members get a notification
  **(VERIFY IN-GAME: custom message type vs. a lightweight event)**, and the chamber shows
  the recess countdown.
- **The victim goes first:** for a situation's own docket item, the aggrieved party gets
  first refusal for 30 days.
- **Conventions on our own motion (shipped after phase 6):** a human member may also table
  any of the eighteen conventions from the chamber (ops 7–19, 29 and 31–34; the physical protection of
  nuclear material joined on 2026-09-26), under the docket's own gates plus
  the costs every own-motion proposal takes. The AI still reaches them only through the
  docket, so its pacing is unchanged. See `journal_entry_systems.md` § Chamber Widget.

---

## 9. Missions: the UN happens in places **(proposed)**

- **The container:** a mission is a script container, in the mandate pattern
  (`un_mandate_effects.txt`).
  - Type: peacekeeping, aid, stabilisation, refugee camp, heritage site or inspection.
  - Host state(s) and host country.
  - Contributors list, budget share, months, progress, outcome.
  - A capped global registry.
- **State modifiers:** effects are state-scoped and refreshed from **`on_monthly_pulse_state`**
  (the CLAUDE.md rule for state-scoped scaling), with multipliers from the mission's budget
  and `E`.
  - Peacekeeping: turmoil −, devastation decay +.
  - Aid: SoL and food security +, mortality −.
  - Refugee camp: migration pull, turmoil.
  - Heritage: tourism + and construction −.
  - Inspection: the covert exposure in §7.4.
- **Outcomes:**
  - Peacekeeping succeeds after N months of peace with low turmoil. It fails if the host is
    attacked, the contributors withdraw, or the host expels the mission.
  - Aid succeeds when the state's SoL recovers above its threshold.
  - Outcomes feed the delivery and credibility pillars. Contributors get standing, as today.
- **Display:**
  - A **"UN Presence" tile** in the state panel, built with the existing library
    (`gui/te_state_panel_widgets.gui`, following the tourism card): mission type,
    contributors (flags), months, a progress bar, and effects with their breakdown.
  - A mission register in the chamber, beside the mandate register.
  - A **UN map mode** through the existing overlay (`te_apply_map_mode_overlay`): missions,
    or members by standing.
  - **Headlines** for world moments.

---

## 10. What happens to the existing subsystems

| Subsystem | Fate |
|---|---|
| **Military mandates** | Kept. At Strong and above, a mandate becomes the legitimate route to war (§5.2). Case eligibility reads the dossier (§5.1) instead of the notoriety trigger |
| **International standing** | Kept, and it stays separate from authority (the existing principle). Its sources gain mission delivery and mediation; its losses gain arrears. Standing is the per-country record, authority the institution's worth |
| **Lobbying** | Kept. Commitments become a term in the lean (§6.1). Opposition lobbying becomes possible once leans are itemised |
| **Chamber widget** | Kept, extended: grounds, projected vote with reasons, exposure, recess, docket, missions. The same scripted-GUI pattern |
| **Programme buttons** | Peacekeeping and development become mission contributions. Human rights and arms control become convention ratifications. The toggle-for-authority buttons are removed |
| **Champion / undermine** | Kept as the great-power stance feeding the commitment pillar |
| **Security Council / veto / expulsion** | Kept. A veto becomes a credibility entry weighted by the vetoer's power share. Charter reforms (§4.1) are binding and vetoable |
| **HQ** | Kept. Its host gets the covert growth in §7.4. It is removed on dissolution |

---

## 11. Saves **(decided: old saves must load; disbanding and refounding them is acceptable)**

- **Migration runs once**, on the first global pulse after the update, guarded by a
  migration-version global.
- **What carries over:** membership, seats, standing, mandates and ratified agencies.
  Authority is kept and converges on the target at the ordinary pace (as shipped in phase
  1, §0.1 ruling 8; the first draft reseeded it at the target).
- **What is dropped:** the removed programme modifiers go, through the existing
  `legacy_je_modifier_cleanup_effect` hook, and the old event cooldowns.
- **Fallback:** if a save's UN state cannot be reconciled, dissolve it with the world-moment
  event and waive the refounding cooldown for that one case.

---

## 12. Phasing **(decided: bug fixes, then this document, then implementation in this order)**

| Phase | Content | Why here |
|---|---|---|
| **1** | Power share; the pillars and target; approach; the two authority write helpers; every flat per-actor authority delta converted to a pillar entry; the credibility ledger; the display breakdown and history chart; the save migration | Everything else reads authority, so it must mean something first |
| **2** | Tiers and `E`; charter caps and the two reform topics; the crisis situation, dissolution and refounding | Makes the extremes real |
| **3** | Dossier and grounds; the itemised lean; AI voting in script; the chamber's reasons and exposure panel; recess and notifications | Must land **before** teeth (§5.2) get sharp, or high-tier sanctions will feel arbitrary (owner requirement) |
| **4** | The docket replacing the random roll; the event rewrite | Needs the lean and pillars to route consequences |
| **5** | Tradeoffs: dues and Article 19, interest-group sovereignty, covert hooks, convention regimes (§5.3), topic effects by tier (§5.2). *Shipped, §0.5; with the lending facility deferred from phase 4* | Needs `E`, grounds and the docket |
| **6** | Missions, the state tile, the map mode, delivery feeding the pillars. *Shipped, §0.6; the map mode is not built* | The largest new surface; everything it feeds exists by then |

Each phase ships a playable UN. Each is documented in a §0-style "as shipped" block at the top
of this file, as `monetary_policy_design.md` does.

---

## 13. Tuning constants **(all proposed)**

| Constant | Value | Section |
|---|---|---|
| `un_authority_approach_months` | 48 | §3.3 |
| `un_authority_max_step` | 1.0 / month | §3.3 |
| pillar ranges (base 15, participation 0–25, …) | see §3.2 | §3.2 |
| ledger decay (delivery, order) | 4-year half-life, ×0.9857 a month (phase 1; §0.1 ruling 5) | §3.4 |
| ledger decay (credibility) | 10-year half-life, ×0.99424 a month (§0.10) | §3.4 |
| credibility range | −25 … +25 (§0.10) | §3.2 |
| policy pillar | `country_un_authority_target_add` × `un_actor_weight`, summed, −25 … +25 (§0.10) | §3.2 |
| policy grants | Rules of War −2 … +1.5, Isolationism −1.5, International Aid +0.15 a level, doctrine +0.5 … −1.5, Burden of the Bomb −1 × burden, HQ +1, Peace Palace and Palais des Nations +0.5 (§0.11) | §0.11 |
| actor weight: reference share / cap | 0.10 of world prestige = ×1 / ×5 | §3.1 |
| funding proxy until dues | −5 + 15 × programme ratio (§0.1 ruling 1) | §3.2 |
| tier boundaries | 20 / 45 / 70 / 85 | §4.1 |
| tier hysteresis | 4 points | §4.1 |
| charter caps | 70 / 85 / 100 | §4.1 |
| reform eligibility | within 5 of the cap for 24 months | §4.1 |
| `E` by tier | 0 / 0.5 / 1.0 / 1.5 / 2.5 | §4.1 |
| crisis threshold / exit | 10 / 20 | §4.3 |
| collapse line / minimum fall while the clock runs | target < 5 / 0.25 a month (phase 2; §0.2 ruling 8) | §4.3 |
| bloc vacuum (Moribund or dissolved) / at dissolution | +10 cohesion, +10% leverage / +20, +20% for 10 years | §4.1, §4.3 |
| pariah steps | Established: relations and prestige; Strong: also −10% trade advantage and leverage | §4.2 |
| refounding cooldown / cooldown after an opposed conference / starting authority | 20 y / 10 y / 25 | §4.3 |
| case thresholds (condemn / sanctions / mandate / ICC) | 30 / 50 / 60 / 70 | §5.1 |
| dues by tier | 0 / 0.1% / 0.2% / 0.4% / 1.0% of GDP (the 1.0% is decided) | §7.2 |
| arrears before losing the vote | 24 months | §7.2 |
| dossier: half-life / record cap / infamy weight and cap | 5 years / 60 / 0.8 up to 50 (phase 3; §0.3 ruling 1) | §5.1 |
| dossier points: aggression / defiance / busting / court / violation / covert / first strike / tactical / retaliation | 10 + 100 × share, max 30 / 10 / 8 / 6 / 20 / 15 / 40 / 20 / 10 | §5.1 |
| lean: consensus / veto line (recent veto, Moribund) / noise / reason size | +10 / −30 (−50, −10) / ±20 in steps of 10 / 10 | §6.2 |
| docket cadence | ≤ 1 new item per 3 months (phase 4) | §8.1 |
| docket: Assembly business / offers per item | ≤ 1 per 24 months / 2 (phase 4; §0.4 rulings 1, 4) | §8.1, §8.3 |
| docket: war threshold | 6 months at war and a member's state devastated past 30% (`un_docket_war_devastation` = 0.3; phase 4) | §8.1 |
| docket scores | see §0.4 ruling 2 | §8.1 |
| token aid and observers | a quarter of a programme's GDP-scaled expense (phase 4) | §8.2 |
| recess | 3 months | §8.3 |
| victim's first refusal | 30 days (phase 4: no clock, the appeal waits for an answer; §0.4 ruling 4) | §8.3 |
| funding pillar's dues term | −15 × the withholders' share of the members' GDP; pillar −10..+10 (phase 5; §0.5 ruling 4) | §3.2, §7.2 |
| standing: withholding / Article 19 | −3 once / −5 once (phase 5) | §7.2 |
| war-goal surcharge | 2 / 4 / 10 infamy at Established / Strong / Supranational; ×2 against a peacekept country from Strong (phase 5) | §5.2 |
| condemnation from Strong / at Supranational | diplomatic reputation −6 × E / play maneuvers −10% and infamy generation +10% × E (phase 5) | §5.2 |
| Supranational standing case | +50 to an outsider's case (phase 5), and to a member outside the NPT that builds or built a bomb outside it (#804) | §4.2, §5.3 |
| climate emitter / low emitter | ≥ 10% / < 2% of world emissions, as market leader (phase 5) | §5.3 |
| refugee hosts / sources | GDP-per-head rank ≤ 20 / > 60 (phase 5) | §5.3 |
| space leader / laggard | the most milestones, at least 3 / 3 or more behind (phase 5) | §5.3 |
| headquarters host's network growth in members | ×1.25 (phase 5) | §7.4 |
| lending facility: loan / repayment / score | min(2% of GDP, 26 weeks of the budget) / 110% over 5 years / 45 (phase 5) | §8.1 |
| missions: register / lapse / peacekeeping / stabilisation / aid | 12 / no time limit (was 60 months) / 24 months of peace / 12 months after the collapse (48 during) / no famine and SoL 10 after 6 months (phase 6) | §9 |
| mission strength | E × (1 − 0.5 × arrears share) × (0.75 + 0.25 × contributors, up to 3) (phase 6) | §9 |
| mission outcomes | success: delivery +2, contributors' standing +3; failure: credibility −1 (phase 6) | §9 |
| contributors' network growth in a host | ×1.25 (phase 6) | §7.4 |

---

## 14. Owner decisions, 2026-09-24

The five questions left open by the first draft, as answered:

1. **Supranational war rule:** the infamy surcharge is the requirement. The AI already
   weighs infamy before adding war goals or starting wars. An explicit AI strategy weight
   against wars without a mandate is a nice-to-have (§5.2).
2. **Non-members:** they count only against participation, not commitment. This was Claude's
   recommendation; the owner was indifferent. The base and participation were rebalanced to
   15 and 0–25 so the §3.5 examples hold (§3.2).
3. **ICC:** an indicted ruler is exiled, not killed (§5.3).
4. **The levy at Supranational:** 1% of GDP (§7.2).
5. **Pandemics:** a nice-to-have. If built, the WHO hooks vanilla's Spanish Flu rather than a
   new outbreak system (§5.3, §8.1).
