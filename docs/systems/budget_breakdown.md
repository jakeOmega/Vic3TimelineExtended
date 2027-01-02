# Budget Breakdown

The Budget panel's sixth tab, **Breakdown**, is available under every rule
setting. It reads the weekly income forecast and expense total from Overview,
then subtracts Investment Pool Transfer from both totals and from Construction
Goods. These are public-budget totals: private construction funding is excluded
from income, expenses, residuals and chart denominators. Each side has a pie and
an expandable list with currency amounts and percentages, sorted largest amount
first within each level. Groups start collapsed. Zero leaves and entirely empty
groups are hidden; groups with offsetting nonzero components remain expandable.
Negative adjustments remain in the list and are excluded from the positive
chart denominator. The headers are
the signed public-budget totals. Other Income/Expenses reconcile uncategorized and
temporary flows to those public totals.

## Expandable groups and pies

Income groups Taxes (including war-profit tax receipts) and Diplomatic Income.
Expenses group Administration (institutions plus General Administration),
Military, Shipping and Connections, Programme Costs and Diplomatic Payments.
Military expands into Army, Navy and Other Military Costs; Army and Navy each
expand again into Wages plus Materials and Support. Shipping separates
supply-ship construction, maintenance and port connections. Every original accounting
category occurs exactly once in the tree, except Military and Shipping whose
existing totals are subdivided into new leaves.

Branch wages are the engine's predicted branch total minus its goods expense.
The native branch getters can omit logistics-centre and naval-fortification
upkeep even though the main military goods total includes it. Read support
building deficits once a frame, selecting only Army
Logistics Centers for Army, and Naval Logistics Centers plus Naval Fortifications
for Navy: each sum walks the country's states and reads the one building of its
type with `b:<type>`, never every building of the country (2026-11-24,
`docs/audits/late_game_performance.md` § "The Budget Breakdown tab"). Barracks, conscription centers and Naval Administration are excluded:
the native branch amounts already cover their costs. Private industry and other
government buildings are also excluded. Nonnegative profits contribute zero.

Materials and Support = native branch goods + full support-building deficit.
Navy also adds warship construction and maintenance. Support combines its own
wages, goods and any slave upkeep; scripts cannot read those components
separately, so the label and tooltip identify the combined amount. Do not
subtract the native branch forecast from the support deficit: barracks unit
wages can be charged separately without appearing in building `weekly_profit`.
An all-branch building sum therefore cannot safely replace the native totals.

For example, £18,600 of barracks wages plus £29,800 of Army logistics goods and
£1,060 of logistics wages gives Army £49,460: Wages £18,600 and Materials and
Support £30,860. Subtracting barracks wages from that support balance would show
only £12,260 of support and leave an artificial £18,600 in Other Military Costs.
The regression fixture reproduces this case with zero barracks `weekly_profit`,
matching separate unit-wage accounting rather than assuming a building deficit
contains the branch's wages.

Weekly support balances can still differ from budget forecasts, so Other Military
Costs remains a signed reconciliation of the original total against Army plus
Navy. Supply-ship costs stay in Shipping; military-ship costs go to Navy once.
The original military total and both public headers retain their prior formulas.

A collapsed group contributes one slice; expanding it replaces that slice with
its visible descendants. Pie weights sum positive **terminal** leaf amounts,
so the denominator never changes during expansion. Group percentages sum their
children's percentages; their signed monetary totals can differ from that
positive sum when costs and refunds offset. A zero-net group can therefore have
a positive slice and expandable nonzero components. Hidden descendants retain
their GUI-local expansion flags; collapsing an ancestor hides every descendant
slice, including descendants previously expanded.

## Journal systems and source amounts

Banking, Covert Actions, Cultural Hegemony, Colonial Development, the United
Nations, International Organizations, Nuclear Program, Nuclear Civil Defense, Space Race, Drug Shortage
Response, Family Policy, Old-Age Pensions, Archaeological Digs, Climate Policy and
Energy and Industry Programs each have a separate expense category. Nuclear Civil
Defense also carries the two reactor-meltdown bills, Covert Actions the security
state built after a terrorist attack, Space Race the event laser sweeps and the
national space colony, and Energy and Industry Programs the event subsidies,
reserve-power costs and labor-standard concessions, and Private Actors' relief
lines, one modifier a firm type named "<company> Relief Line", whose names
`_private_actors_relief_lines` reads from the Private Actors generator's output
(`private_actors.md` § Relief). UN grants, Strategic Reserve
sales, war-profit taxes and spectrum auctions have separate income categories.
Hover a row for the engine's applied modifier sources and amounts.

Each row's hover is about that row (GUI audit, 2026-10-27). A row with the
same figure as an Overview row (the taxes, tariffs, minting, welfare,
subsidies, interest, the diplomatic and treaty flows) carries the Overview's own
graph template, `TOOLTIP_TEMPLATES` in the generator, on its amount as the
Overview does. Every other leaf has a line of its own (`ROW_TOOLTIPS`), a
group says it includes the rows below, and an institution gives its level and
share of the institution pool, whose figures are on the Administration group's
row once. Other Expenses is what the engine's total holds beyond the rows; its
hover adds a line while `GetWelfarePaymentsExpenses` reads 0, since in one game
that figure read 0 in a week whose total held the payments (#2012, cause unknown). The rules are stated once, as subheaded notes (`HOW_TOPICS`, drawn by
`te_budget_breakdown_help_body` in `gui/te_budget_breakdown.gui`) on the Help
page (`te_budget_breakdown_help_popup`, 2026-11-02), which the "?" in the
tab's header opens: the tab mounts `te_budget_breakdown_tab_body`, a frame with
a header, since the link at its foot went (2026-11-03). The tab's rows
and notes are 17 and its subheadings 20 (`te_budget_fontsize_row` /
`_heading`), with a 291 label column that wraps rather than elides
(`test_budget_breakdown.BreakdownWidthBudgetTest`).

Each contributing static modifier has a `script_only` accounting field with
the same coefficient as its native `country_expenses_add` or
`country_tax_income_add`. The engine applies the same multiplier, stacking,
duration and decay to both fields. These fields have no economic effect. The
panel reads their current sums, then subtracts them from Additional
Expenses/Income once. Only the unattributed remainder appears in Other
Additional Expenses/Income. No live formula is reevaluated to guess what a
timed modifier currently charges.

A new static modifier with `country_expenses_add` or `country_tax_income_add`
must join a category: list it in `SOURCES` in
`scripts/generators/gen_budget_breakdown.py` and give it that category's
accounting field (`test_budget_breakdown.py` fails on a monetary modifier left
out). Adding a name to an existing category changes no generated file, so the
generator need not be rerun; a new category regenerates the values, the charts
and the loc. It needs no new pie color: slices take the sixteen textures in
turn, by position. The Global Commons put the
seabed royalties under United Nations and the Antarctic station's upkeep under
Space Race for that reason.

The copy field also appears in the source modifier's ordinary tooltip, beside
the native line, so every cost or income modifier shows its amount twice. No
modifier-type key hides a field (vanilla's
`common/modifier_type_definitions/modifier_types.md` documents them all, and
`boolean = yes`, the one display that drops the number, accepts only `yes`).
The generator therefore makes the second line read as a label: it is named
"Breakdown: <system>" (shortened from "Counted in the Budget Breakdown under
<system>" in the 2026-10-27 GUI audit), its description says the
native line (Government Expenses or Tax Income) already includes the amount,
and it is printed with the native type's `decimals` and prefix, so both lines
show the same figure. It stays `color = neutral`, so it is not tinted red or
green like the native line.

Reading each system's cost from its own script values instead would drop the
copy fields but cannot follow every source: 24 of the 38 are timed event
modifiers, 19 of them decaying, whose multiplier (mostly an event-size value
scaled to the economy) is fixed when applied, so no script value holds what
they charge now.

Only money in the weekly budget is included. One-time `add_treasury` payments
and costs in innovation, influence or other resources are excluded. Two
banking tools' bills, Sterilization's and Emergency Import
Financing's, are weekly charges in the budget since 2026-10-27 (the owner;
they were monthly `add_treasury` payments) and sit under Banking. FX
Surrender's purchase of gold for the bank stays a monthly `add_treasury`, the
same sum the vault receives that day; the Banking row names it under the weekly
amount (`OUTSIDE_THE_BUDGET`, reading `banking_external_surrender_purchase_display`). For example,
Space Race's recurring `sr_space_program_cost` spends innovation, not money;
its monetary debris-clearance response is attributed to Space Race. Space Race
also carries the Space Program building's own running cost (below), which is
the only source row that holds money from outside Additional Expenses.

## Administration allocation

Only `building_government_administration` enters the administration pool.
Its negative `weekly_profit` supplies its operating cost: its production methods
produce bureaucracy and tax capacity, not saleable goods. This includes wages,
goods and any slave upkeep. Other government buildings remain in Other Civil
Buildings, except the Space Program and Air Bases (next sections). The actual administration cost is capped at the Overview's civil
wage/goods/slave total because wages there are predicted while the building's
balance is from the latest week.

Let A be that administration cost, B be `produced_bureaucracy`, U be
`Country.GetInstitutionInvestmentBureaucracyCost`, and L the sum of current
institution investments. When B and L are positive:

- institution pool = min(A, A × max(U, 0) / B)
- institution i = pool × current investment i / L
- General Administration = A − sum(all institution allocations)
- Other Civil Buildings = Overview civil expenses − A, before the Space Program and Air Bases leave it

When B or L is zero the institution pool is zero. Using the sum of allocations
for the remainder also conserves currency after fixed-point truncation.
Institution-specific bureaucracy discounts affect U but deliberately do not
change the level-based split. Target levels awaiting implementation do not count.

With A = £39,000, B = 2,800, U = 1,400, Education level 3 and National Bank
level 2, the pool is £19,500: Education £11,700, National Bank £7,800 and
General Administration £19,500.

## Space Program

The Space Program (`building_space_program`, a monument) is paid through the
same civil getters as Government Administration, but the Breakdown shows its
cost under Programme Costs, in the Space Race row, beside the system's other
charges. Its missions output country modifiers only, so its negative
`weekly_profit` is its wages plus Launch Capacity, as for administration.

With S the summed deficit of the country's Space Program buildings
(`te_budget_space_program_actual`) and D the Space Race modifier charges:

- Space Program cost = min(S, max(Overview civil expenses − A, 0))
- Space Race = D + Space Program cost
- Other Civil Buildings = Overview civil expenses − A − Space Program cost − Air Base cost (next section)
- Other Additional Expenses subtracts D only, since the building cost was never
  in Additional Expenses

The generator's `CARVE_OUTS` table maps a source row to the building cost it
carries; `te_budget_values.txt` measures and caps it. The cap keeps the two
moves together inside the civil getters when wages change between the forecast
and last week's balance.

## Air Bases

The Air Base (`building_air_base`, the Strategic Air War's) is a government building, so the engine pays it through the
civil getters, but it serves the war. The Breakdown gives it a row of its own under Military. It sells nothing, so its
negative `weekly_profit` is its wages plus the goods its wings use.

With F the summed deficit of the country's Air Bases (`te_budget_air_base_actual`):

- Air Bases = min(F, max(Overview civil expenses − A − Space Program cost, 0))
- Other Civil Buildings gives up the same amount, so the total stays the Overview's

A country without an Air Base has a zero row, which is hidden. The Overview tab is the engine's and still counts them as
government buildings.

## Seat of Government

The building ([seat_of_government.md](mod_systems/seat_of_government.md)) buys goods for several systems, and the engine
pays for it through the civil getters. Each purchase is listed on its own system's row (owner, 2027-01-01), as a line of
that row's hover, shown only while it is bought. `SEAT_PURCHASES` in the generator is the whole list.

Script can't read what a building paid for one good, so each purchase is an estimate: the order (the variable its refresh
effect sets each month) × the goods in a set at the capital state's prices × the building's `occupancy`. With E the sum
of the estimates and F the building's weekly deficit (`te_budget_seat_actual`):

- Scale = min(E, F, max(Overview civil expenses − A − Space Program cost − Air Base cost, 0)) ÷ E
- Each purchase = its estimate × Scale, added to its row
- Other Civil Buildings gives up the same amounts, so the building's wages (100 people) and any difference stay there

Additional Expenses takes off each row's modifier charges alone (`scope:<row>_0`), since a building's cost was never in it.
A save from before this stores `yes` in some of the variables until the next month begins, and those lines are wrong until then.

## A game's first week

Until the first weekly update `PredictGovernmentShareLosses` reads 0, though the weekly total already holds those
losses: about 30% of the United States' budget sat in Other Expenses as a 2026 game opened (2027-01-02). Nearly all of
it is Construction Sectors without orders. Until then the row takes:

- First-week losses = min(S, max(total − every other row, 0)), where S is the deficits of the country's Construction
  Sectors × the share of each owned by a country (`te_budget_first_week_losses_actual`)

It applies only while `te_budget_first_week` is set, seven days from the start, and the engine's figure is 0. The cap keeps
it from taking more than Other Expenses would show. Other nationally owned buildings' losses stay in Other Expenses, whose
hover adds a line that week for a country with a Construction Sector of its own (`te_budget_first_week_note`). The amount's own
hover is the engine's graph and still has nothing that week. The self-check `first_days_budget` reports whether the
balances read that early.

## Files and regeneration

`scripts/generators/gen_budget_breakdown.py` contains the income/expense
catalogue and discovers every institution from the committed vanilla snapshot
and mod definitions, and takes the money types' display format from the same
snapshot. Run it explicitly after editing the catalogue or adding an
institution. It writes `te_budget_generated_values.txt`,
`te_budget_generated_charts.gui`, `te_budget_generated_types.txt` and
`te_budget_l_english.yml`. Localization's
organizer preserves the generated BUDGET category. Hand-written calculation
rules are in `common/script_values/te_budget_values.txt`; the panel layout is in
`gui/te_budget_breakdown.gui`.

Each section binds the engine getters into a `TopScope`. The administration,
Space Program, Air Base and Seat of Government building sums, the Seat's purchases and their scale, military support-building deficits, total institution levels,
allocated pool and positive chart total are passed as value scopes before the charts are drawn, so nested cumulative
values do not scan buildings or repeatedly recalculate the whole denominator.
There are no effects, saved variables, pulse hooks or journal-entry dependencies.
Every amount is computed once a frame, where the list's outermost context binds
it (`row_<key>`); every value read per row, slice or slot reads that binding
(`test_budget_breakdown.PerFrameWorkTest`). A group's rows and pie slices sit
under one container shown only while the group is open, so a closed group's
are not read.

The list binds every signed amount once, then caches each subtree's visible row
count. Each row's display rank counts preceding sibling subtrees at every
ancestor level and adds the ancestor headers. Amounts sort descending; catalogue
order breaks ties. This produces the same order as a sorted preorder traversal.
One flat set of normal flow slots selects rows by cached rank and visibility,
avoiding nested slot grids that multiply widget instances. Zero and hidden rows
consume no space. The engine determines list height and positions; expressions
inside brace-vector components are unsupported and collapse rows onto each
other. Rows have a 28-pixel minimum and grow for wrapped labels, with indentation
at each level. Expansion flags live only in `GetVariableSystem`, never saves.

The palette stays in catalogue order so sorting never changes category colors.

Historical stacked bars are deferred: script pulses expose aggregate budget
values but not the GUI getters needed for exact monthly category snapshots.
Recording only when Breakdown is open would leave gaps and miss closed-tab
months. The horizontal current-week bar has been removed.

The palette reuses Cultural Hegemony's existing pie textures and colors; it
repeats with many institutions, so category names and percentages remain visible.

## Validation and in-game checks

`test_budget_breakdown.py` executes the actual script values in a strict offline
harness: the requested example, shortages, zero production, absent and zero-level
institutions, current-level changes, reduced civil wages, negative adjustments,
tied row amounts, zero rows, category reconciliation, military branch accounting
and modern support buildings, every combination of expansion flags, sorted preorder ranks, zero-net groups,
cumulative pie layers and private-spending exclusion. GUI lint and reference audits cover local names, localization, braces and textures.
Source tests also verify separate simultaneous JE charges, signed banking
offsets, exact mirror coefficients, complete attribution of the mod's recurring
monetary sources, and unchanged economic fields. The Space Program tests move
its cost from Other Civil Buildings to Space Race, subtract only the debris
charges from Additional Expenses, and cap the move at the civil pool left after
administration. The Air Base tests do the same for its row under Military, after both.

Engine rendering and accounting still require an in-game check:

1. Open Breakdown with banking/tax rules both disabled, then enabled. Check all
   six tabs fit, zero rows disappear, long institution names wrap and tooltips
   retain the parent `TopScope` context. Check sorted flow slots and list
   height after a tax change: rows must move without overlap or gaps, with equal
   amounts in catalogue order and negative adjustments below positive amounts.
2. Compare administration's `weekly_profit` against the sum of those buildings'
   wages and goods, including a construction-good input under FMC. Confirm that
   treasury funding does not turn that profit into zero.
3. Compare all list amounts and public totals with Overview minus Investment Pool
   Transfer after a weekly tick, a wage change,
   institution investment completing and an administration building changing PM.
4. Check pie colors/shares match the sorted list; no-production and zero-
   budget countries have empty charts. Test a bureaucracy shortage and a country
   with an institution-specific bureaucracy discount.
5. Open the panel in a large country and check frame time. All intermediate
   GUI bindings must refresh with current values while sharing them with children.
6. Expand every group and nested Army/Navy, then collapse Military while Army
   remains open. Check pies show exactly the visible frontier and restore the
   child expansion state on reopening. Confirm totals and denominators stay
   unchanged, including an offsetting Programme Costs refund. Check arrows,
   indentation, wrapped labels and frame time with Administration expanded.
7. Compare modern military upkeep against Overview's building-type tooltip.
   Army logistics must appear in Army's Materials and Support; naval logistics
   and fortifications must appear in Navy's. Check an empty branch, conscription,
   a wage change and slave upkeep. Confirm native barracks/conscript/Naval Administration costs are not added
   twice or deducted from support upkeep, and public totals remain unchanged.
8. Apply Banking and Covert Actions charges together. Check their rows and source
   tooltips against Additional Expenses, including JE-owned modifiers, decaying
   charges, refunds and removal. On an existing save, verify modifier-definition
   changes are picked up; otherwise let the owning system refresh its modifier.
9. Hover a source modifier (Colonial Development Spending, a banking charge, a
   UN grant). Its Government Expenses or Tax Income line and its "Breakdown: …"
   line must show the same figure, the second
   untinted. Then hover that system's Breakdown row and check the source list
   from `GetDescFor` reads sensibly under the row's own header.
10. Hover the amount of Income Taxes, Tariffs, Welfare and Interest: each shows
   the Overview's graph tooltip (a vanilla template on a row's amount textbox,
   as the Overview has it). If one renders nothing, move the `using` onto the
   row flowcontainer, or back to a row tooltip of its own.
11. Six event costs became weekly expenses on 2026-11-09 (PR #1562). Fire
   `society_technology_events.23` (a level 3 nuclear plant, no fusion) and hover
   Evacuate the region: the option lists Meltdown Evacuation Costs with a
   Government Expenses line near 0.003% of GDP, and no government wage line.
   Take it and check the bill sits under Nuclear Civil Defense and shrinks as
   the modifier decays. Then take Subsidize priority output in
   `repeatable_events.90`: Energy and Industry Programs appears with a swatch,
   a slice and a hover that lists Quantum Subsidy Payments. If the option shows
   an expense of 0 or 1, the `sv_money_flow_event_tiny` / `_modest` values did
   not read (five decimals is the engine's limit).
12. Three more followed on 2026-11-11. Hear their grievances in
   `society_technology_events.10` lists Labor Concession Costs under Energy and
   Industry Programs; Expand the security apparatus in
   `society_technology_events.11` lists Security Apparatus Costs under Covert
   Actions; Conduct a laser sweep in `repeatable_events.70` lists Laser Sweep
   Costs under Space Race. None of the three options shows a wage line.
