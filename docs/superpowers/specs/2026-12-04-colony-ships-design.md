# Colony ships: colony fleets as real fleets

Status: design, 2026-12-04, with the owner's answers to its ten decisions the same day (on PR #2339; § 13 quotes each, and the body follows them). Nothing is built. It answers package S3 of the play-test notes plan (`docs/superpowers/plans/2026-12-03-playtest-notes.md`) and the plan's decision S-a. It covers Full Colonies only: Simple Colonies and Races Only keep today's colony fleets (§ 4). § 14, added the same day after Stage 3, replaces the counted colony ships with colony ship strength, the owner's rule of that day; where § 14 and an earlier section differ, § 14 holds.

Builds on the colony fleets of the population and transit design (`docs/superpowers/specs/2026-10-25-solar-colonization-population-and-transit-design.md`, slices 2 and 3), the fleets design (`docs/superpowers/archive/specs/2026-10-26-solar-colonization-fleets-design.md`), the fleets' clock and battles (`docs/superpowers/specs/2026-11-25-space-fleet-clock-and-battles-design.md`), space forces personnel (`docs/superpowers/specs/2026-11-24-space-forces-personnel-design.md`) and `docs/systems/mod_systems/space_race.md` §§ Colony fleets and Fleets, Space Command and combat.

The owner's note:

> "Idea: make 'colony fleet' built in the solar colonization phase of the space race spawn actual fleets, with a special 'colony' ship type, and have it travel and colonize the same way as fleets travel and land troops."

Two related notes from the same play-test, which another track of the 2026-12-04 wave builds (the coordinator's "space-rules"); § 9 says how this design fits them:

> "I think it would make sense to have the Rapid Response ships be able to carry Marines, but in very small quantities - e.g. 1 battalion per 10 strength."

> "We need to make clear how much tenders increase propellant. I think we may want to increase their supply amount too, but make supplies be used in transit. They would therefore be needed for any long-range missions before advanced drives."

## 1. What exists

### 1.1 Colony fleets today

Checked against the code on `main` at `a18414154`.

- **Building and launching.** Solar System Colonization's progress is the colony fleets' budget. Each month the running programme calls `sr_launch_month` (`sr_launch_window_effects.txt`), which under Simple and Full calls `sr_cf_launch_month` (`sr_colony_fleet_effects.txt`): at most one fleet a month, for the country's target (`sr_cf_target`, when `sr_cf_target_ready` holds) or else the automatic pick (`sr_cf_pick_auto`, the eligible world with the best `sr_cf_score_<key>`). Nothing leaves while `sr_launches_barred` holds (Earth blockaded or the launch site lost).
- **The price.** A world's cost is its stage's goal (300 for the Moon up to 800 for the Kuiper Belt, `sr_colonization_goal_stage_<n>`) times one plus its body's off-window premium (`sr_cf_cost_<key>`); the dispatch spends it from the bar. The premium, Nuclear Thermal Propulsion's smaller premium, propellant depots and the approach's judgment of when an off-window launch is worth it all live in this price.
- **Six slots.** The dispatch (`sr_cf_dispatch`, generated; `sr_cf_dispatch_ungated` for Mercury) fills one of six country slots, `sr_cf_<n>_site`, `_depart` and `_arrive` in months (`sr_cf_store_new`), and adds to the world's inbound record. With all six in flight the bar waits (`sr_cf_has_free_slot`). A lunar world takes no slot: `sr_cf_dispatch_lunar` founds it the month the fleet leaves.
- **Transit.** The months come from the launch-window tables by the country's drive (`sr_cf_arrival_<key>` from `sr_transit_months_<body>`): 9 months to Mars by chemical rocket, 33 to Jupiter, 192 to Uranus. The automatic pick only takes worlds within 180 months (`sr_cf_horizon_months`).
- **Landing.** The global monthly step (`sr_sites_global_monthly`) runs `sr_cf_global_arrivals` under Simple and Full. A fleet whose month has come founds its world (`sr_cf_arrive_<key>` → `sr_site_found_<key>`, `sr_cf_after_found`). If the world was taken first, it founds the first free world of the same launch-window body (Mars, Jupiter, Saturn, Uranus, Neptune, the Kuiper Belt) and a player hears of it (`space_race_events.92`); with none free, or bound for an asteroid, Venus or Mercury, it is lost with its progress.
- **Never caught.** A colony fleet in flight is a set of numbers: nothing can fight it, intercept it or stop its landing.
- **The AI** never sets a target (only the target popup's Target button does), so every AI colony fleet is the automatic pick's.

### 1.2 Fleets today (Full Colonies only)

- Nine slots of country variables, `sr_fl_<n>_*` (`gen_space_fleets.SLOTS`, `SLOT_VARS`), with five roles of continuous strength (`ROLES`: warships, rapid response, siege ships, assault carriers, tenders), each `_<role>` now and `_<role>_full` at full.
- **Marines are a counted cargo** of a slot (`sr_fl_<n>_marines`, battalions), carried in the assault carriers' room (2 a point), filled at Earth, landed and taken off through the Marines popup (`te_sr_land_popup`, `sr_fleet_land_on_sgui` → `sr_fl_land_pick_at`), and lost with the fleet.
- **Moving.** A fleet at a location picks a destination and goes (`sr_fl_<n>_may_depart_<loc>`, `sr_fl_dispatch`) on the fleets' clock, four ticks a month, landing at the first tick at or past its `_arrive` (`sr_fl_arrive_at`). The leg costs delta-v from the fleet's propellant (the drive's capacity times one plus the tenders' share); from Earth a closed window only raises the delta-v. A leg costs no supply in flight today (#2057).
- **Gates on Go.** At least `sr_fl_minimum_strength` (0.05), not refitting, the leg's delta-v covered, not leaving Earth while `sr_launches_barred`, and an operational Space Command (`sr_sc_operational`).
- **The minimum.** A slot below `sr_fl_minimum_strength` is cleared in its month (`sr_fl_month_at`, its crews booked dead), and a fleet destroyed below it in battle drops out.
- **Presence.** Every slot at a location counts in that location's records (`sr_fl_note_at`): `sr_fl_at_<loc>`, which decides who takes part in a battle there (`sr_bt_armed_here`), whose fleet holds orbit against a blockade, what the alerts and the AI's estimates count.
- **Battles** pair units by stance and pace (`sr_bt_paired`: both engage, or one engages and is at least as fast, or the other is tied to the location; Earth always ties), then run the square law in steps; losses go half destroyed and half damage.

### 1.3 The plan's reading, checked

The plan's "what the script does now" holds: six abstract slots (`sr_cf_<n>_site`, `_depart`, `_arrive`), landing through `sr_cf_arrive_<key>`, never intercepted; fleets of nine slots and five roles; Land through `sr_fleet_land_on_sgui` → `sr_fl_land_pick_at`. Its two traps are real (a slot below the minimum is cleared; a colony ship in a fleet can be caught). Five more traps follow from the code, each answered below:

1. **Go needs a Space Command** (`sr_sc_operational` in every `may_depart`). The AI builds one only as a top-three space power (`sr_sc_may_build_government`), and a player needs Space Militarization first. A colony ship that travels "with Go" as the plan says would strand most AI programmes and every player without a Space Command (§ 3.6).
2. **A fleet of colony ships alone would count as a military presence** in the location records: it would hold orbit against a blockade, take part in battles as a zero-strength unit that can't lose anything, and raise the hostile-fleet alerts (§ 3.6).
3. **The AI's fleet orders would pick colony fleets up**: the defence's "such fleets strongest first", the return of fleets short of supply or propellant (§ 5).
4. **Six slots become a share of nine**: warfleets and colony fleets would compete for the same slots (§ 3.1, § 5).
5. **Rapid response pace**: a fleet of rapid response hulls alone flies one drive ahead (`sr_fl_<n>_all_rapid`); with the other track's marines aboard rapid response, a "seize and settle" fleet of rapid response and colony ships must not fly at the rapid pace if colony ships can't (§ 9).

## 2. The choice: a counted cargo, shown as a ship type

What the player sees, the two conditions on which the owner accepted this choice (C-2):

- **A colony ship is displayed as a ship type.** On the fleet card and in the Fleets window it is drawn as a ship type of its own, Colony Ships, with its own icon beside the five roles: the "special 'colony' ship type" the note asks for.
- **A fleet of colony ships alone is allowed.** A fleet may hold one or more colony ships and no warships. Such a fleet moves, founds and can be caught like any other fleet (§ 3.6).

In script a colony ship is a **counted cargo** of a fleet slot, `sr_fl_<n>_colony` (whole ships), as marines are `sr_fl_<n>_marines`.

Why not a sixth role:

- **A role is continuous strength; a colony ship is a whole thing.** Roles are damaged and repaired by fractions, cut by shares in battle and moved by Transfer at any amount. Half a colony ship founds nothing.
- **Every role loop would need an exception.** A sixth entry in `ROLES` would put colony ships into Space Command's build mix and order table (they come from the colonization bar, not the yards), the ground reserve, upkeep (full strength ÷ 10), personnel (100 a point), the battle's square law (an unarmed hull soaking fire as strength), the screens' order, the forecast, the AI's strength tests, the alerts, the endurance minimum and the tenders' share (a colony ship's strength would dilute the escort's propellant). Each would be wrong for it and need an exception.
- **The marines are the precedent.** They are a counted cargo that a fleet fills at Earth, carries, lands through a popup and loses with the fleet. Colony ships follow that path: the variables, the Transfer row, the card's figure, the popup, the loss.

A colony ship has **no strength, no fire, no crew and no upkeep**. It carries one more figure, its **stage**, `sr_fl_<n>_colony_stage` (0 to 5): the stage whose goal paid for it (§ 3.1). One fleet carries colony ships of one stage. A third variable, `sr_fl_<n>_colony_site`, marks a colony fleet the programme dispatched (§ 3.3) and names its site. All three join `SLOT_VARS`, so a cleared slot clears them.

## 3. The design under Full Colonies

### 3.1 Building a colony ship

A colony ship is built from the bar, as a colony fleet is today, in one of two modes, chosen in Colony Fleets by a new control, **Dispatch: Automatic / By hand** (`sr_cf_by_hand`, a country variable; absent means Automatic, the default; `sr_cf_dispatch_mode_sgui`, `ai_is_valid = no`).

- **Automatic (the default, and the AI's).** Today's rule decides when a ship is built and what it costs: the pick, the target, the window gate, the premium and the approach's judgment of an off-window launch, at `sr_cf_cost_<key>`. One condition joins it (the owner, C-7): the trip must be one the fleets' delta-v rule allows a fleet of that colony ship alone, so Automatic never launches a trip that would be impossible by hand. The test is the leg's delta-v this month at the country's drive against that drive's propellant (`sr_leg_dv_<drive>_earth_<loc>` at most `sr_fl_capacity_<drive>`; a generated trigger a location, `sr_cf_reach_<loc>`), in each world's `sr_cf_eligible_<key>` and in its arm of `sr_cf_target_ready`. A lunar world has no leg and needs none. § 3.3 gives what the condition changes. What changes besides is where the ship goes: under Full, `sr_cf_store_new` puts a colony fleet into the lowest empty fleet slot instead of one of the six abstract slots (§ 3.3). `sr_cf_has_free_slot` reads a free fleet slot under Full. One more hold joins the launch under Full: no colony ship goes up while a fleet of a power at war with us is at Earth (`sr_earth_hostile_present`), as the reserve's Auto-launch already waits, since a ship alone there would be caught at once (§ 3.5).
- **By hand.** The programme builds a colony ship once progress covers its destination's stage goal, the target's or, with no target, the lowest stage with a site we may target (`sr_cf_targetable_<key>`). It pays the stage goal alone (`sr_colonization_goal_stage_<n>`), with no premium: a fleet that leaves outside a window pays in propellant (§ 3.3). The Moon Landing's discount on one lunar site comes back at Found, through the refund (§ 3.4). The ship goes up into our colony fleet of that stage waiting at Earth, or else the lowest empty slot, at Earth with no orders. The same holds as Automatic apply (launches barred, an enemy fleet at Earth, no slot free); while one holds, progress stays staged.

At most one colony ship a month in either mode, as today. Switching modes changes only what the programme does next: ships already up keep their mode.

### 3.2 Loading at Earth

Colony ships are always in a fleet; there is no ground reserve for them. To escort them, the player moves them with **Transfer**, which gains a Colony Ships row: whole ships, − and + on the construction market's keys as the marines' row has, held to 0 and the ships aboard (`sr_det_amt_colony`, read through `sr_fl_<n>_xf_colony`). Transfer refuses, in one line, colony ships of one stage into a fleet carrying another stage's. A fleet that takes ships from a programme-dispatched fleet becomes the player's: Transfer clears `_colony_site` on both.

### 3.3 Travel: propellant, supply, pace and orders

- **A programme-dispatched fleet** (Automatic) is one colony ship in a fleet of its own, in flight from the month it is built: `_dest` its site's location, `_depart` the tick, `_arrive` the tick of today's landing month (`sr_cf_arrival_<key>` × 4, the 1st of the month today's fleet would land), `_drive` the nation's drive, stance Avoid, `_colony` 1, `_colony_stage` its site's stage, `_colony_site` its site. It leaves Earth with full propellant, and its leg spends the leg's delta-v as any fleet's does; § 3.1's condition made sure the leg fits. It lands on the date today's colony fleet would. It is a fleet like any other in every other way: it shows on the Fleets tab and the system map, it lands on the fleets' clock, and it can be caught where it lands (§ 3.5).
- **A fleet the player orders** follows the fleets' rules: Go, the leg in quarters, its delta-v from the fleet's propellant. Colony ships add nothing to a fleet's strength, so they don't change its tenders' share, its propellant or its endurance: an escort carries colony ships at its own range. A fleet of colony ships alone has the propellant of its drive's capacity (`sr_fl_capacity_<drive>`), refilled at Earth like any fleet's.
- **Supply.** A colony ship draws no supply: its settlers' provisions were part of its price. A fleet of colony ships alone shows no supply figure and takes no attrition. An escort draws its own supply, under the rule the space-rules track built (§ 9): a month of supply for each month in flight, through `sr_fl_supply_month_at`, which a fleet of colony ships alone skips.
- **Pace.** A fleet carrying colony ships flies at its drive, never one ahead: `sr_fl_<n>_all_rapid` adds "no colony ships aboard".
- **Space Command.** A fleet of colony ships alone may depart without an operational Space Command: in `may_depart` the term becomes `OR = { sr_sc_operational = yes  sr_fl_<n>_colony_alone = yes }`. The colony ships are the Space Program's, not the military's. A fleet with any warship strength still needs one. A fleet of colony ships alone never refits (its drive is the one it was built with) and has no posture, target, stance or pursuit order.
- **Launches barred.** `sr_launches_barred` stops a fleet carrying colony ships leaving Earth, as it stops every fleet.

**What the delta-v condition changes (C-7).** The condition binds only on chemical rockets. Every fusion leg from Earth is planned within 30 km/s against a fusion fleet's 60, and the torch's and antimatter's legs are within their capacities, so from Fusion Power on, Automatic launches exactly as today. A chemical fleet carries 13 km/s (`sr_fl_capacity_chemical`; 12 until the space-rules track, when the owner raised it: "I think 13 km/s is achievable with chemical rockets IRL without anything too extreme"). The chemical legs from Earth, by months from the window's optimum (from `gen_launch_windows.plan_legs`, the table behind `docs/engine/launch_windows_report.md`; a window is the optimum and the month on either side):

| From Earth to | Delta-v at the optimum, km/s | Months in which 13 km/s covers the leg | At 12 km/s, before |
|---|---|---|---|
| Mercury and Venus | 4.7 | Every month | Every month |
| Mars | 4.4 | Every month but 7 to 11 before the optimum and 14 after | Every month but 7 to 12 before and 13 and 14 after |
| The Asteroid Belt | 12.6 (12.5 the month after, 13.1 the month before) | The optimum and the month after | None |
| Jupiter | 8.2 | From 2 before to 5 after | The same |
| Saturn | 9.0 | From 2 before to 5 after | From 1 before to 4 after |
| Uranus, Neptune | 9.2, 9.6 | From 2 before to 4 after | From 1 before to 4 after |
| The Kuiper Belt | 15.0 (14.5 the month after) | None | None |

So, under Full Colonies with Automatic:

- **The Kuiper Belt waits for Fusion Power.** A chemical programme settles the Moon, Mars, Venus, Mercury, the Asteroid Belt (leaving at the optimum or the month after), Jupiter and Saturn; Uranus and Neptune lie past the pick's 15-year reach by chemical rocket, as today. By hand, a player can reach the Belt a month earlier with tenders in the escort: a tender share of 1.2% lifts 13 km/s to 13.15.
- **Cislunar Infrastructure** (launches in a window only) works as today everywhere else, since every window month fits.
- **Asteroid Mining and Shackleton's Propellant Depot** (launches outside a window at a premium) still let a fleet leave outside a window at today's premium. For the outer planets that holds only as far from the window as the leg fits: Jupiter and Saturn up to 5 months after the optimum and 2 before, Uranus and Neptune up to 4 after and 2 before, and the Belt only in the optimum's month and the next. For Mars, Venus and Mercury they work as today.
- **Nuclear Thermal Propulsion** keeps its smaller premium in the same months. It doesn't raise the propellant a fleet carries.
- **Fusion Power, Compact Fusion Reactors and Antimatter Production** work as today.
- **The approach** (Safe, Standard, Ambitious) judges an off-window launch as today, among the months the leg fits.

The owner took the one lever this design named: `sr_fl_capacity_chemical` from 12 to 13 km/s (the space-rules track, 2026-12-04), so the Belt stays open to chemical programmes as today. It is every fleet's figure, so warfleets reach the Belt without tenders too.

### 3.4 Found

**Found** is the colony ships' order, on the pattern of Land. A fleet at a location with colony ships aboard shows a Found button (`sr_fleet_found_sgui`, gated on `sr_fl_<n>_can_found`), which opens the slot's Found popup (`te_sr_found_popup`, `te_popup` = `sr_found_<n>`; bodies generated one a slot, as `te_sr_land_popup_body`). A row a site at the fleet's location, each with a Found button (`sr_fleet_found_on_sgui`, `scope:op` the slot, `scope:pick` the site's index → `sr_fl_found_pick_at` → `sr_cf_found_from_fleet_by_index`). Found is possible when:

- the site is unclaimed and not ruined, and we may target it (`sr_cf_targetable_<key>`: the Mars Landing beyond the Moon, Deep Space Exploration or a colony beyond the Moon for stages 3 to 5);
- its stage is at most the ships' stage;
- no fleet of a power at war with us is at the location (`sr_loc_ai_enemy_fleets_<loc>` = 0). A battle there settles that first.

Found takes one colony ship, founds the site (`sr_site_found_<key>`, `sr_cf_after_found`: the claim, the founding event, the charter, the stage) and puts back into the bar the difference when the site's own goal (`sr_cf_goal_<key>`, which carries the Moon Landing's discount) is lower than the ship's stage goal, so a stage 3 ship spent on a stage 2 site wastes nothing (`sr_cf_found_refund`). A programme-dispatched fleet paid its own site's cost, so it gets no refund there. The popup stays open, so a fleet of three ships can found three sites. A fleet left with no colony ships and below the minimum strength is cleared.

**A programme-dispatched fleet founds by itself on landing** (`sr_fl_arrive_at` → `sr_fl_cf_land_at`), with no click: its site if Found is possible there, else another free site at the same location within its stage (any of the location's sites, not only its launch-window body's as today), one a ship. With an enemy fleet there, it waits and founds once the location is clear (it may be caught first, § 3.5).

**With no site there it may found, it stays at that location as an ordinary fleet** (the owner, C-9): `_colony_site` is cleared and a player hears of it (`.92`). The fleet then takes orders like any other fleet. The player can pick another site there from the Found popup once one frees, or give it a destination and Go to another location or home to Earth. Today's fleet is lost with its progress in this case. An AI's fleet follows the owner's rule for the AI (C-9, § 5): it founds there if it can, goes home to Earth if not, and is deleted if it can do neither.

Interdiction doesn't bar Found: it is a posture at peace, and no battle happens at peace. A site founded where another power interdicts us is blockaded by the interdiction rules that already exist.

### 3.5 Battles: beaten or intercepted

Colony ships can be lost in battle, which today's colony fleets never are (the plan's S-a recommendation, which the owner took: C-4).

- **Escorted.** A fleet that carries colony ships and fights loses the same share of its colony ships as of its strength in the battle: ships × (1 − its strength at the end ÷ what it brought), times `sr_cf_battle_loss_mult` (1), rounded to the nearest ship, and every ship when the fleet is destroyed. Damage counts as well as destruction, since a colony ship has no armor. So an escort that breaks at half its strength under Engage loses one ship in two, and one that breaks at three quarters under Hit and Run loses one in four. A broken escort retreats with what it has left. A fleet whose military strength falls below the minimum keeps its surviving colony ships as a fleet of their own: its roles are cleared and their crews booked dead, as today.
- **Alone: caught or not.** A fleet of colony ships alone never fights. After each tick's battles, at every location where powers at war meet, it is **caught** when an enemy unit there engages and is at least as fast, or the colony fleet is tied to the location (a colony of its owner's there; Earth always), which is the battle's own pairing rule (`sr_bt_paired`) with the colony fleet as an Avoid unit at its drive's pace. A caught fleet loses every colony ship (`sr_cf_caught_at = { LOC CODE }`). One that isn't caught, because its drive is faster, survives and waits. A fleet that flies a better drive than the enemy's can therefore slip past; a slower one needs an escort.
- **Destroyed, not captured.** The ships are lost. No one gains them, and no people are booked dead. A colony starts with no people, so a colony ship is best read as an automated system that sets up the colony's infrastructure (the owner, C-4); a colony's people come later, by emigration.
- **Told.** The battle report (`.101`) gains a line for colony ships lost; a fleet of colony ships alone caught gets a notice of its own (the `.92` pattern: the site, the location, the enemy).

### 3.6 A fleet of colony ships alone

Five rules make a fleet of colony ships with no military strength (`sr_fl_<n>_colony_alone`: colony ships aboard, strength below `sr_fl_minimum_strength`) a fleet that travels without becoming a military one:

| Today's rule | For a fleet of colony ships alone |
|---|---|
| A slot below the minimum strength is cleared each month (`sr_fl_month_at`) | Kept; cleared once its last ship founds or is lost |
| Go needs the minimum strength and an operational Space Command (`may_depart`) | Needs neither (§ 3.3) |
| Every slot at a location counts in the location records (`sr_fl_note_at`) | Counts in none: it holds no orbit, blockades nothing, takes no part in a battle as a unit and raises no hostile-fleet alert, at Earth or elsewhere |
| The month's refit, repair and supply | None |
| The AI's fleet orders may pick any slot | Never picked (§ 5) |

The first row is the plan's first trap (its second, battles, is § 3.5). The third row matters most: without it a colony fleet would lift a blockade or impose one.

### 3.7 Seizing and settling in one trip

A fleet may carry marines and colony ships together (S-a: yes). Nothing new is needed: the fleet closes in on a hostile world and seizes it with its marines by today's rules (`sr_site_assault_step`), and once no enemy fleet is left at the location it founds the free sites there with its colony ships. With the other track's rule, rapid response hulls carry marines too, so a fast fleet of rapid response and colony ships can do both; it flies at its drive, not the rapid pace, while colony ships are aboard (§ 3.3).

### 3.8 The Moon

The Moon's sites sit at Earth. Automatic keeps today's lunar path: the site is founded the month the ship is built, with no fleet and no slot (`sr_cf_dispatch_lunar`). By hand, the ship waits at Earth like any other, and Found from Earth lists the Moon's sites, as Land from Earth lists the lunar colonies.

### 3.9 With nothing left to found

When every site is claimed, a player's colony ships wait where they are. A site released later can be founded with them. Nothing of a player's is scrapped, and staged progress follows today's rule. An AI's colony fleet that no site could take is deleted (§ 5), so it never holds one of the nine slots.

## 4. Simple Colonies and Races Only

Both keep today's path unchanged (S-a: yes). Under Simple Colonies colony fleets stay the six abstract slots, with today's transit, landing, diversion and loss, and are never caught; there are no fleets under Simple. Under Races Only a colony is founded the month its fleet leaves. `sr_cf_store_new`, `sr_cf_has_free_slot` and `sr_cf_launch_month` branch on `sr_colonies_full_enabled`; the abstract arrival step keeps running under both Simple and Full (§ 7).

## 5. The AI: a dispatch-only path

The AI runs Automatic and never by hand: the toggle has `ai_is_valid = no`, and the programme's month drops `sr_cf_by_hand` from an AI country (one inherited from a player) before the launch, as `sr_sc_month` drops `sr_sc_orders_only`. That is the plan's dispatch-only path. The AI's colonization is the automatic pick's, as today; the only difference is that each colony fleet is a fleet slot. The AI never escorts and never puts colony ships into a warfleet.

Every way a real-fleet colony ship could strand the AI's colonization, and the guard against it:

| Risk | Guard |
|---|---|
| No Space Command (most AI powers have none) | A fleet of colony ships alone needs none (§ 3.3) |
| A site out of a lone colony ship's reach (on chemical rockets, the Kuiper Belt's 15.0 km/s against 13, or the Asteroid Belt's 13.1 a month before its optimum; § 3.3) | The pick passes over it and takes the best site in reach. With none in reach, the bar stays staged, as it does while windows are closed. This can't strand the programme: the Moon needs no leg, Mars, Venus and Mercury are within 13 km/s in nearly every month, and Fusion Power (era 11) brings every leg within reach. Only the Kuiper Belt's five sites wait for it, and the Belt's five for the optimum's month or the next. Colony ships draw no supply |
| Personnel short | Colony ships need no crews |
| All nine fleet slots taken | The bar waits, as it does today with six fleets in flight. The AI's review then transfers its smallest idle fleet at Earth into another fleet there (`sr_fl_ai_free_slot`, `sr_fl_transfer_into`), so a slot frees within a month. A lunar site takes no slot |
| Its own fleet orders pick a colony fleet (defend, attack, garrisons, bring home) | Every AI picker reads `sr_fl_<n>_ai_military` (strength at least the minimum and no colony ships aboard) |
| The site taken first, or every site at the location taken | Another free site there if one is; else the fleet stays there with no orders (§ 3.4), and the next row applies |
| A war: caught where it lands, or an enemy at Earth | The automatic pick skips a site whose location holds an enemy fleet or has one on its way (`sr_loc_ai_enemy_fleets_<loc>`, `sr_loc_hostile_inbound_strength_<loc>`), and no ship goes up while an enemy fleet is at Earth (§ 3.1). For a player's target the same holds, with a reason line |
| A colony fleet with no orders (one that found nothing to found, or a player's inherited by an AI) | The owner's rule (C-9): found if it can, return to Earth if not, and delete the fleet if neither is possible. The AI's review, each month (`sr_fl_ai_cf_orders_at`): **found** a site there it may found (at Earth, a lunar site); **else go home** to Earth, the first month the leg home fits its propellant (`sr_fl_<n>_may_depart_earth`; a Spaceport on a propellant world of ours there refuels it first); **else, if it can never do either, delete the fleet** (`sr_fl_clear_at`): no site there it may found, and no month's leg home fits the propellant it has left (the leg's best month, a generated constant a location and drive, `sr_leg_dv_best_<drive>_<loc>_earth`) with no Spaceport there to refuel it. At Earth the programme reuses it: Automatic's next launch to a site within its stage sends that fleet instead of building a new one (in `sr_cf_store_new`), takes no new slot and puts a ship's price, the site's stage goal, back into the bar, so the trip spends only an off-window launch's premium. A fleet at Earth that no site anywhere could take (every site of its stage or below claimed) is deleted too. A waiting fleet holds back its own ships alone, never the programme: the bar goes on building new ones |

What the C-9 rule does in practice, from the leg table (`gen_launch_windows.plan_legs`). A programme fleet lands with its propellant less the outbound leg's delta-v. On chemical rockets (13 km/s), one that reached Mars or the inner planets in a window month keeps about 8.2 to 8.6 km/s, and the leg home needs 1.9 to 6.6 from Mars and 1.8 to 13.5 from the inner planets, by month, so it goes home within one synodic period. One that left far from the window may keep too little and is deleted. One at Jupiter or beyond keeps at most 4.8, and the legs home need at least 5.5, so with no Spaceport of ours there it is deleted the month it finds nothing to found. On fusion (60 km/s) every leg is about 30 out and 30 back, so it nearly always goes home. The case itself is rare: Automatic's landing first tries every free site at the location within its stage (§ 3.4).

The skip at war is an automatic rule, the same for a player on Automatic; a player who wants to colonize through a contested location switches to By hand and escorts.

## 6. The GUI

### 6.1 Colony Fleets (Fleets tab)

Under Full the section lists colony ships in fleets in place of the six slots, adds the Dispatch control and keeps the destination row, the drive and the target buttons. Under Simple it is unchanged.

```
 Colony Fleets                                                       [-]
 ----------------------------------------------------------------------
 Our target   Ganymede (Jupiter) · stage 2           [Change] [Clear]
 Drive        Fusion
 Dispatch     [ Automatic ][ By hand ]
 Colony ships 3 in 3 fleets
 ----------------------------------------------------------------------
 (ship) Fleet 4   Ganymede      1 ship · stage 2    lands in 14 wk  [>]
        [=================>------------------------------]
 (ship) Fleet 6   At Earth      2 ships · stage 1   awaiting orders [>]
 (ship) Fleet 2   Jupiter       1 ship · stage 2    with escort     [>]
        [===========================================>----]
 Launched before the update
        Ceres                                      lands in 5 months
```

- A row a fleet slot carrying colony ships (generated, `te_sr_cf_fleet_rows`): the fleet's number, its site (a programme-dispatched fleet) or its location, the ships and their stage, the weeks to landing or "awaiting orders", the transit track (`sr_disp_fl_<n>_transit_frac`), and the go-to arrow that opens the Fleets window on it (`fl_open`). "With escort" when the fleet has strength.
- **Dispatch** is two buttons in vanilla's selected-tab look, as Space Command's modes. Each button's hover says what it does, in the owner's plain style of 2026-12-04, for example: "With Automatic dispatch, the Space Program sends each new colony ship to our target or to its own pick. The colony ship founds the colony when it lands." and "With By Hand dispatch, each new colony ship waits at Earth for our orders. We send it, escort it and found the colony ourselves."
- The legacy rows (today's `sr_disp_cf_slot_<n>_*`) show under "Launched before the update" only while an abstract fleet is in flight (§ 7).
- The reason line when a ship can't go up names the hold: no fleet slot free, an enemy fleet at Earth, Earth blockaded, or the target out of reach ("The trip to the Kuiper Belt needs 15.0 km/s this month. A colony ship carries 13 km/s."). For a target out of reach, the hover adds that By hand, with tenders in an escort, can make the trip.

*As built in Stage 1 (review of the colony ships PR):* the row reads "waits for the enemy fleet to leave" (a world there it will found, an enemy fleet there), "waits for our next launch" (a fleet of only colony ships at Earth with no site), "awaiting orders" (elsewhere), "lands this week", "lands in N weeks" below 8 weeks, else "lands in N months (YEAR)", as the legacy rows. Its line reads "Colony Ships: N (stage S)", and its hover gives one rule for every slot. The hold line (`je_space_race_widget_cf_hold`) is read live and names four holds: an enemy fleet at Earth (none for a lunar target, decision D2), every slot taken with no colony fleet waiting at Earth to reuse, the target never in reach on our drive (with the best month's leg and our capacity), and the target out of reach this month (with this month's leg). It doesn't name the month the leg next fits: the legs are offset trees over each body's phase, so finding the next month is a search, not a lookup. Earth blockaded already shows as a launch held (`sr_launches_barred`). The By hand sentence waits for Stage 3. The target picker marks a site never in reach on our drive in its hover and still lets the player choose it.

### 6.2 The fleet card and the Fleets window's page

```
 +-- 4  Jupiter  Fusion -------------------------------------- [>] [^] --+
 | [=================>----------------------]  Ganymede in 14 wk           |
 | (ship) Colony Ships 1 · stage 2                                         |
 | Propellant [########--]                                                 |
 +------------------------------------------------------------------------+

 +-- 2  Jupiter  Fusion -------------------------------------- [>] [^] --+
 | (war) 12.0  (rapid) 4.0  (tender) 3.0  (ship) 2 · st. 2                 |
 | Strength [#########-]  Propellant [######----]  Supply [#######---]     |
 | Marines [####------] 2 of 6                                             |
 | [Destination v] [Go]   [Transfer]   [Land] [Embark]   [Found]           |
 | Posture: [Station][Stand off][Close in][Interdict]   Stance: Engage      |
 +------------------------------------------------------------------------+
```

- The Colony Ships cell sits after the roles (`te_sr_fl_role_cell`'s look, its own icon; a placeholder until one is painted), the count and the stage on the cell, its hover the concept and "Each ship founds one site of stage N or lower."
- **Found** sits after Land and Embark, greyed with the reason: in flight, no colony ships, no site here it may found, an enemy fleet here.
- A fleet of colony ships alone shows the destination, Go, Transfer and Found and no combat controls, and of the four bars only Propellant (`sr_disp_fl_<n>_dv_frac`).
- The Fleets window's page takes the same blocks (`gen_space_fleets._fleet_blocks`), plus a Colony Ships tile under Ships and a caption for Found under Orders.
- Space Fleets' note for a country with no operational Space Command adds that a fleet of colony ships alone still takes orders, while one exists.

### 6.3 The Found popup

```
 +-- Found a Colony: Fleet 2 at Jupiter ------------------------- [x] --+
 |  Colony ships aboard: 2, built for stage 2                             |
 |  ----------------------------------------------------------------      |
 |  Io             stage 2   Unclaimed                  [ Found ]         |
 |  Europa         stage 2   Ours                       [ Found ] (grey)  |
 |  Ganymede       stage 2   (flag) Germany             [ Found ] (grey)  |
 |  Callisto       stage 2   Unclaimed                  [ Found ]         |
 |  Himalia        stage 2   Ruined: 17 years           [ Found ] (grey)  |
 |  Amalthea       stage 2   Unclaimed                  [ Found ]         |
 +------------------------------------------------------------------------+
```

A `te_ui_popup`, instanced in `te_popups` after the Fleets window, as the four pickers are, so it draws over the window. Rows in Solar System's order, shown while the fleet is at the site's location. The site's name carries its hover from the colony target popup (people room, Habitat cap, specializations). A greyed Found names its reason: claimed, ruined, stage above the ships', the Mars Landing or Deep Space Exploration needed, an enemy fleet here. A Found on a lower stage says the refund: at Mercury and Venus, a stage 3 ship's Found on Venus (stage 2) reads "Founding Venus returns 75 progress to the bar."

### 6.4 Elsewhere

- **Transfer**: the Colony Ships row (§ 3.2).
- **Solar System's inbound cell** and the system map's dart read the inbound record, now rebuilt from fleet slots with `_colony_site` as well as the legacy slots, in months rounded up from ticks.
- **Notices**: `.92` (a programme fleet founded another site there, found nothing to found and waits for orders, or was caught) and `.101`'s colony ships line.
- **Concepts**: `concept_sr_colony_fleet` rewritten for Full; a new `concept_sr_colony_ship`.

## 7. A game in progress

- **Abstract fleets in flight** under Full land as they would have: `sr_cf_global_arrivals` already runs under Simple and Full, so they keep landing on the abstract path until the last one is down. No new abstract fleet leaves under Full. Their rows show under "Launched before the update" and the inbound record counts them. Nothing is converted, so no fleet slot has to be found for them.
- **Staged progress and targets** keep their meaning: the bar and `sr_cf_target` are read as before.
- **The rule changed mid-game.** Full to Simple: fleets stop under Simple, colony ships in them included, and resume when Full returns (the owner's standing rule for rules switched off: pause, then resume); the bar launches abstract fleets meanwhile. Simple to Full: the abstract fleets in flight land as above.
- **A revolution's winner** inherits colony ships with the fleet variables.

## 8. Cost to the script budget

- **Scripted effects.** The mod has 6,095 of a measured budget of 68,117 (`scripted_effect_budget.py`, 2026-12-04). This design adds about 15: hand-written `sr_cf_store_fleet`, `sr_fl_found_pick_at`, `sr_fl_cf_land_at`, `sr_fl_ai_cf_orders_at`, `sr_fl_cf_new_at`, `sr_fl_cf_battle_loss_at`, `sr_cf_caught_at`, `sr_cf_found_refund`, `sr_fl_ai_free_slot` and the Transfer row's step; generated `sr_cf_found_from_fleet_by_index` (one chain over the sites) and `sr_cf_found_any_at_<loc>` (one a location with sites, eight). Each per-slot action is one effect called with `N`, through the dispatchers that exist (`SLOT_ACTIONS`).
- **Triggers and values.** About ten a slot (`colony_value`, `colony_stage_value`, `colony_alone`, `carries_colony`, `can_found`, `ai_military`, the display values), ninety in all, and the delta-v condition's `sr_cf_reach_<loc>`, one a location beyond the Moon (eight). The AI's review adds `sr_leg_dv_best_<drive>_<loc>_earth`, a generated constant a drive and location (32).
- **GUI.** The Found popup is the Marines popup's size: nine bodies of a row a site. The card gains one cell. The Colony Fleets rows go from six to nine.
- **Per month and per tick.** Building a ship replaces filling an abstract slot: the pick and its tests are unchanged. The caught pass runs only where powers at war meet (behind `sr_bt_here`) and reads only that location's slots. The legacy arrival step runs over at most six slots a country until they land. Battles gain one multiplication a fleet carrying colony ships. *Corrected in the review of the colony ships PR:* this is not true of Stage 1. The landing pass (`sr_fl_cf_land_all`) runs every tick over every fleet power with colony ships aboard; the hold line and the per-world slot test (`sr_cf_slot_for_<loc>_<stage>`, nine slots read in each eligibility) are read monthly by every country under Full; and a fleet of only colony ships made its country a fleet power, so the AI's Survey Colony Defences ran its `will_propose` for it (now gated on a military fleet or a Space Command). The play-test list measures the per-tick cost in an observer run.

## 9. Fit with the space-rules track

That track gives rapid response hulls room for marines (1 battalion per 10 strength, `sr_fl_rapid_strength_per_marine`), raises the tenders' supply (months × (1 + share × `sr_fl_tender_supply_factor`, 6), tenders alone 84) and makes supply run down in transit (`sr_fl_month_at`'s in-flight branch calls `sr_fl_supply_month_at`), and raises `sr_fl_capacity_chemical` to 13 km/s. This design fits it as follows:

- **Marines and colony ships together.** A fleet of rapid response hulls and colony ships may carry both. Its pace is its drive's while colony ships are aboard (§ 3.3), so the rapid pace stays a warship-only advantage.
- **Supply in transit.** Colony ships draw none and take no attrition. A fleet of colony ships alone is therefore not limited by supply: PR 1 skips `sr_fl_supply_month_at` for `sr_fl_<n>_colony_alone`, in flight and away. An escort is: its own tenders set its range, so before advanced drives a player who escorts colony ships to the outer system needs tenders, as the owner's note intends.
- **Tenders' propellant.** Colony ships add no strength, so they leave the tenders' share, and with it an escort's propellant and supply, as the tenders set them. The text the other track writes on how much tenders add holds for a fleet with colony ships aboard.
- **Order of building.** This design's PR 1 touches the slot record, `may_depart`, `sr_fl_month_at` and `sr_fl_note_at`, which the space-rules track also touches. Build it after that track merges.

## 10. Tests and in-game checks

- `test_space_fleets.py`: the three slot variables in `SLOT_VARS`; `sr_fl_month_at` spares a slot with colony ships; `may_depart`'s strength and Space Command terms for a fleet of colony ships alone; `sr_fl_note_at` skips it; `all_rapid` reads the colony ships; every AI picker reads `ai_military`; Transfer's colony row and its stage refusal, and `TransferRunTest` with colony ships in fixed point.
- `test_space_fleet_battle.py`, in fixed point: an escort's colony ships lost by its strength's share, rounded, and all when destroyed; a fleet of colony ships alone caught by an engaging enemy at least as fast, caught at Earth whatever the pace, and not caught by a slower one.
- A new `test_colony_ships.py`: under Full the launch fills a fleet slot, never an abstract one, at today's price and landing tick; under Simple the abstract path is untouched (the generated dispatch's body, `gen_solar_sites.effect_body`); By hand's price is the stage goal; Found's gates match `sr_cf_targetable_<key>` and the stage; the refund; Automatic's landing founds its site, then another at the location, and with nothing to found stays with `_colony_site` cleared; the delta-v condition: a world is eligible only where `sr_leg_dv_<drive>_earth_<loc>` is at most `sr_fl_capacity_<drive>`, no Belt or Kuiper Belt world is ever eligible on chemical rockets, and every fusion leg is within reach (read from the generated legs table); the AI's review of a waiting colony fleet founds where it can, else sends it home, else deletes it, never sends it to another site, and at Earth the next Automatic launch reuses it with the stage goal refunded; the AI drops `sr_cf_by_hand`; the legacy slots still land under Full.
- `test_space_fleet_window.py`: the window's pickers are five (`sr_found_<n>` added), the page's blocks include Found. `test_space_race_layout.py` and `test_space_race_labels.py`: the new rows' widths.
- **Self-checks** (`docs/testing/solar-colonies-playtest.md`): `colony_ship_found` (OK on the first programme fleet that founds on landing; BROKEN if one sits at its location with a site it may found and no enemy there for two months) and `colony_ship_caught` (OK the first time a fleet of colony ships alone is caught, logging both paces).
- **Play-test list**: a colony fleet shows on the Fleets tab and the map from the month it leaves, and lands on the date the old one would have; Found founds and the popup stays open; By hand stacks ships at Earth; an escort's ships lost in a battle; an AI programme without a Space Command keeps colonizing under Full (an observer run, counting AI colonies founded per decade against a run from before the change).

## 11. The player guide

`docs/player_guide/16-space.md`:

- **Colonizing the solar system**: the opening paragraph's Full Colonies sentence (colony ships in fleets).
- **Launch windows**: under Full Colonies, Automatic sends a colony ship only where a lone ship's propellant covers the leg, so on chemical rockets the Kuiper Belt waits for Fusion Power and the Asteroid Belt for its optimum's month or the next, and off-window launches to the outer planets stay within a few months of the window (§ 3.3).
- **Colony fleets in flight**: a Full Colonies part: colony ships as a ship type, Automatic and By hand, Found, a fleet that finds nothing to found waiting for orders, escorts, the battle rule, the slots shared with warfleets. The sentence "So a chemical program settles Mars, the asteroids and Jupiter" gets a Full Colonies exception. The Simple Colonies text stays as it is.
- **Moving fleets**: Found beside Land, and that a fleet of colony ships alone needs no Space Command.
- **Battles in space**: a paragraph on colony ships lost and caught.
- **How the AI races**: one sentence (the AI dispatches automatically and never escorts).
- `17-reference.md` if it lists the fleet orders.

## 12. Build plan

Four PRs, each a merge on its own. Build after the space-rules track merges (§ 9).

1. **Colony ships in the fleet record, Automatic only.** The three slot variables; the exemptions of § 3.6; under Full `sr_cf_store_new` fills a fleet slot; the delta-v condition (`sr_cf_reach_<loc>`); the programme fleet's landing, found, or stay with no orders, and the AI's orders for such a fleet; the inbound record from fleet slots; the legacy slots keep landing; the AI's exclusions and free slot; the card's Colony Ships line and Colony Fleets' rows. After this PR the owner's idea holds for the default path: colony fleets are real fleets that travel and found on landing.
   *As built (review of the colony ships PR):* any colony fleet at a location founds a free world there its ships may found, with or without a site of its own (the AI's and a player's alike; at Earth a free Moon site too), so a player's waiting fleet is not a dead slot before Stage 3's popup; an Automatic launch, a player's as the AI's, reuses a colony fleet waiting at Earth; the Belt worlds off Ceres's leg (Vesta, Psyche, Pallas, Hygiea) launch under Full on the Belt's reach alone (decision D1); the enemy-at-Earth hold sits in each world's eligibility beyond the Moon, not in the launch month (D2); and Colony Fleets names the hold (§ 6.1).
2. **Battles.** ✓ The escort's share, the caught pass, Found barred under an enemy fleet, the pick's skip at war, the notices. Fixed-point tests.
   *As built (Stage 2):* the escort's share is measured against the strength the fleet joined the battle with, before the batteries fire, so their fire costs colony ships too; it is taken once, after the retreats: the whole ships of the share, and one more with a chance of the part left over, so the loss expected is the share for any number aboard (the review: rounding made it a threshold, and a single ship was never lost under half the strength lost). An escort that breaks gives up its site: its errand is over. A fleet that ends the battle below the minimum strength is the battle's destroyed and loses every ship, so § 3.5's "falls below the minimum keeps its surviving colony ships" happens only outside a battle (Siege Defences' fire, a month's strip). A fleet of colony ships alone gets a location record of its own (`sr_fl_cf_at_<loc>`) so a battle runs where it meets an armed enemy; it is still no unit of the battle, holds no orbit and lifts no blockade. The caught pass is `sr_cf_caught_pass = { LOC }` per location and `sr_cf_caught_at = { N }` per slot, after the escorts' losses and before the records; the Orbital Battlestation catches (it engages and is tied at Earth), the ground batteries don't (no unit). An AI enemy's stance is its own choice each battle, so an AI fleet catches whatever stance it shows. Catching gives the catcher no war support and no notice. The pick's skip at war is `sr_cf_war_clear_<loc>` in each world's Full term, as the enemy-at-Earth hold; Colony Fleets names it as hold 5. Since the review it is a soft hold, § 3.5's "a better drive slips past": it holds only for an enemy fleet there or bound there at least as fast as our drive (`sr_cf_fast_enemy_bound`), or for any where our colony ties the ship, so a slow picket holds nothing. The AI's programme fleet waiting under an enemy fleet keeps its site six months (`sr_cf_ai_enemy_wait_months`), then takes C-9's orders; a world there it may found still counts against the delete, since the enemy's presence is temporary, and its go-home order waits while Earth is hostile to it (`sr_cf_earth_hostile`: an enemy fleet there, or an enemy's Orbital Battlestation). The AI's slot merge waits for a world that wants the slot (`sr_cf_any_wants_slot`). A colony fleet's arrival already renewed contact with our colonies there (every fleet's arrival does, `sr_fl_arrival_contact_at`); kept.
3. **By hand and Found.** ✓ The Dispatch control, By hand's build and stacking at Earth, Transfer's row, the Found popup and its handlers, the refund, the Fleets window's page.
   *Note from Stage 2's review:* By hand stacks colony ships at Earth, so its hold must count a hostile Orbital Battlestation, which catches every colony fleet at Earth (`sr_cf_earth_hostile`, not `sr_earth_hostile_present` alone). Stage 2's escorts carry one ship each; the 2- and 4-ship cases of the escort's share are Stage 3's to play-test.
   *As built (Stage 3):* By Hand builds one ship a month and takes no count: the stepper (click 1, shift 10, ctrl 100) is Transfer's colony row, where colony ships are split and merged. A ship's stage is the target's while the target is valid, else the lowest stage with a world we may target; its price is that stage's goal, with no premium and no Moon Landing discount, which Found's refund gives back at the landing site. Ships of one stage stack in one fleet at Earth; the hold is `sr_cf_earth_hostile` and the room, and the hold line names both (6, 7). The arrival rule: only a programme fleet (Automatic, with a site) or an AI's fleet founds by itself on landing; a player's fleet with no site waits for Found (C-9), so Stage 1's "a player's waiting fleet founds where it can" is gone. Found's refund is the ship's stage goal past the world's own (the review dropped the case for a programme fleet's own world: below), and only Found refunds. A Transfer that moves colony ships clears both fleets' sites and marks, and colony ships join only ships of their stage. The reuse skips a fleet that an enemy there or bound there would catch at the fleet's own drive. The `.92` caught notice keeps its own variables and is shown by the `.92` that claims it, so it and a waiting or diverted notice pending together each show once. The 2- and 4-ship escort cases are fixed-point tests (`LossChanceTest`).
   *Review of Stage 3 (the coordinator's decisions for the owner):* the player's Go ends a programme fleet's errand (`sr_fl_cf_drop_errand`: its site and marks), so a fleet sent elsewhere founds only by Found, and Go's hover says so; Transfer shares the effect, and no other order moves a fleet. A By Hand stack takes a new ship only on our drive now, since a fleet of colony ships alone never refits. Automatic reuses only a lone ship (an AI's inherited stack too), puts back the ship's own stage goal rather than the world's and relabels the ship to the world's stage, so the total paid is the world's cost; Found's refund is then one rule (the ship's stage goal past the world's, at least 0), with no case for a programme fleet's own world, and the popup shows what the click pays. Founding any world ends a programme fleet's errand, and the landing loop asks before each ship whether the fleet founds by itself, so only an AI's ships left aboard found on, and no waiting notice follows a diverted one. Under By Hand the bar's goal is the next ship's price, a fleet idle at Earth awaits orders (so does a stack under Automatic), and a Next Ship row replaces "chosen at launch". An AI's inherited escort founds with its colony ships or drops them and is a warfleet again. By Hand pays no off-window premium and is never dearer than Automatic (§ 3.1); before Fusion Power it can gather launches into one window (the PR's exploit lens).
4. **Text and guide.** The concepts, the guide's sections (§ 11), the play-test list and the self-checks' rows; `space_race.md` § Colony fleets.

## 13. Decisions (owner, 2026-12-04)

The owner answered all ten on PR #2339, and C-9 a second time for the AI. Each answer is quoted; the last column says what the spec does with it.

| Id | Question | The owner's answer | In the spec |
|---|---|---|---|
| C-1 | Build this now, or after the space race's open work (the plan's S-a)? | "After is fine" | After the change that gives Rapid Response ships marines and uses supply in transit (another track of this wave) merges; then PRs 1 to 4 (§ 12) |
| C-2 | Colony ship as a counted cargo shown as a ship type, or a sixth role? | "I think this is fine? It is still displayed as though it were a ship type and a fleet of only one or more colony ships is still allowed? If so, that's fine. If not, I think I need more info." | Both hold, stated at the head of § 2: a colony ship is displayed as a ship type, and a fleet of colony ships alone is allowed. Counted cargo |
| C-3 | Simple Colonies and Races Only keep today's path? | "yes" | § 4 |
| C-4 | Can colony ships be lost in battle, and how? | "as recommended (the colony starts with no people, so I think it is fair to think of it as an automated system that sets up the colony's infrastructure - no booked death makes sense in this case)" | An escort's ships by its strength's share; ships alone, all, when caught by an enemy at least as fast; destroyed, not captured; no people booked dead (§ 3.5) |
| C-5 | The AI's path | "as recommended" | Dispatch only: Automatic, never By hand, never escorted, with the guards of § 5 |
| C-6 | One fleet carrying marines and colony ships, to seize and settle in one trip? | "as recommended" | Yes, at its drive's pace while colony ships are aboard (§ 3.7) |
| C-7 | Automatic's launch: today's window, premium and dates, or the fleets' delta-v rule? | "I'd lean towards today's rule, as long as the trip is possible with the fleets' delta-v - it shouldn't allow something that would be impossible By Hand" | Today's rule, plus the condition that a lone colony ship's propellant covers the leg (§ 3.1). It binds only on chemical rockets: the Belt and the Kuiper Belt wait for Fusion Power, and off-window launches to the outer planets stay near the window (§ 3.3). It can't strand the AI (§ 5) |
| C-8 | A fleet of colony ships alone: no Space Command, crews, supply or upkeep? | "yes" | § 3.6 |
| C-9 | A programme fleet that finds nothing to found: lost as today, or go on and come home? | "it should just be a fleet at that location - you can order it home, use a command like the land marines button to select a new site, etc. ideally"; and for the AI: "I'd recommend they found if they can, return to earth if not. If neither is possible, just delete the fleet for AI."; on reading "neither is possible" as never possible: "agreed - good clarification"; on reusing a waiting AI fleet at Earth and deleting one that can never be used: "good ideas" | It stays at the location as an ordinary fleet, with the Found popup and the usual orders (§ 3.4). The AI's review founds there if it can, else brings the fleet home to Earth, where the next Automatic launch reuses it, else deletes it; it never sends the fleet on to another site (§ 5) |
| C-10 | Fleet slots: colony fleets share the nine, or more slots? | "share the 9" | Share the nine; the bar waits when none is free; the AI frees one by merging idle fleets at Earth (§ 5) |

## 14. Colony ship strength (owner, 2026-12-04, after Stage 3)

The owner's rule, given while Stage 3 (#2380) was in review:

> "One option I just thought of - we convert progress point directly into "strength" or count of colony ships. Colonizing somewhere that costs 800 points now uses 800 colony ship strength. If the fleet has less than 800, it cannot found. If it has more, the remainder is left over (e.g. if a fleet has 1000 before, it'll have 200 after)."

And on the unit:

> "true - if there are any items like that, and if all our costs are round numbers (e.g. multiples of 50), we could make each colony ship strength point be equal to the greatest common divisor of the costs. If there isn't anything like that, though, then no need."

No reader needs a larger unit, and the Moon Landing's 225 makes the goals' greatest common divisor 25, so one progress point is one point of colony ship strength. The PR that built this section lists each choice below with its alternative.

**The rules.**

1. A fleet slot holds one figure, `sr_fl_<n>_colony_strength`: no count, no stage. The card reads "Colony Ships: N", a strength figure as each role's; its hover gives each location's goal, read live.
2. Founding a world uses its goal (`sr_cf_goal_<key>`, the Moon Landing's discount included) and needs at least that aboard. The rest stays aboard; a fleet left below 1 unloads to a warfleet, or is cleared if it has no warships. There is no Unload order.
3. Automatic: each launch is a new fleet on our newest drive carrying exactly its world's goal. The launch's cost (the goal and any off-window premium) is drawn first from our stores, the fleets of colony ships alone waiting at Earth with no site, lowest slot first, in whole points, and then from the bar. The premium is spent, never carried. A player's store is drawn as an AI's. A store drawn to nothing is cleared, so its slot is free for the launch; with every slot full and the first store bigger than the cost, the launch holds (hold 2). Warships are never drawn. A fleet is a store only under Full Colonies: under Simple a fleet left waiting at Earth keeps its strength, counts in no funds and is drawn again when Full returns (game rules change mid-game: off pauses, on resumes). So every launch the funds allow leaves the bar at 0 or more.
4. By Hand: each month every whole goal on the bar (the bar's own goal, the same figure as under Automatic: the target's, else the goal of the lowest stage with a world still unclaimed) goes aboard our lowest store, or a new one, with no premium. A backlog built up under a hold loads the month it lifts (the owner's default: progress made while blocked is kept).
5. A store takes our newest drive each month, its propellant full. Points have no hulls of their own; a store has no warships, so no warship gains a drive by it.
6. Transfer's colony row moves any amount of strength into any fleet (no stage to match); it opens at 0, since half of one world's goal founds nothing.
7. Battles: an escort loses the exact share of its colony ship strength that it lost of its own strength, rounded to a whole point, with no roll. Caught or destroyed, it loses all of it.
8. The AI founds while its strength pays for a world there, else goes home, where the next launch draws it, else is deleted; a store at Earth is deleted only when no world is left unclaimed.
9. Migration, for saves made on `main` between #2374 and this section: once a game (global `sr_cf_points_migrated`), at the head of every entry point that reads a slot (the fleets' month and ticks, a fleet power's month, the programme's month under Full), each slot's count of colony ships times its stage's goal becomes its strength, and the count and the stage go. Self-check `colony_points_migrated`.

**What it supersedes.** The counted cargo of § 2 (a colony ship is still displayed as a ship type, and a fleet of colony ships alone is still allowed: C-2 holds); § 3.1's ship of a stage, one a month, and the stack per stage and drive; § 3.4's one ship per founding, the stage gate on Found and Found's refund; § 3.5's whole ships and the roll for the part left over; § 6's Built for Stage tile and Next Ship row; and Stage 3's reuse of a lone ship at Earth, with its refund of the ship's stage goal (§ 12, item 3's *Review of Stage 3*). The self-checks `colony_ship_found` (now on the founding's figures, against the goal read apart from what the founding takes), `colony_store_draw` (the sum and the order: the bar pays only once no store is left) and `colony_points_migrated` are in the play-test list's table.
