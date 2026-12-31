# Banking play-test checklist

What the next play-test should look at in the banking cycle. In-game checks do not gate a merge (CLAUDE.md, "In-game
checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here.
Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Logs.** Read `debug.log`, not `error.log`, for the self-check lines; `error.log` carries the script errors.
- **Saves.** `scripts/analysis/save_country_probe.py <save> --tag <TAG> --var '^(banking_crisis_wave_|banking_contagion_|crash_severity|contagion_crash|finance_cycle_)'`
  reads a country's banking state without the game. The contagion event's options leave modifiers whose start
  dates give the cascade tier: a pulse's contagion events land on the 7th (reached by the crash that started the
  wave), the 14th (by a first-tier crash), the 21st and the 28th.

## Self-checks (every game)

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … contagion_one_open` | BROKEN once a game, when a contagion event opens for a country that already has one open. OK once a game, when a contagion event closes alone after a wave that reached its country while it was on its way or open was turned away (`turned_away=N`); a game with no such reach logs no OK | one contagion event per country at a time: the mark the spread sets when it sends the event (`banking_contagion_pending`) turned the second wave away, and the event answered for both | two contagion events open at once, so two rolls and two popups again; the line gives `date`, `open` and `turned_away`. Find both events for that country in `debug.log`. Within a week of loading a save made before the block, it can be a pair sent under the old rules: no fault. If the first had been open more than 120 days, the mark ran out under it. If both were sent while the mark stood, something sent the event past the spread, or removed the mark (a loyalist win re-running `je_banking_cycle`'s `immediate` would) | Mark ran out: raise `days` in `banking_contagion_mark_pending` above the event's real lifetime. Mark not seen or removed: make the mark untimed and count monthly passes instead, as `covert_open_event_stale_passes` does, or drop the revolution clear in `je_banking_cycle`'s `immediate` if a loyalist win caused it. The event `trigger` the owner sketched first (a mark set in `immediate`) is no fallback for the same-pulse case: both copies are sent before either opens |
| `TE_SELF_CHECK … contagion_roll_scope` **OK 2026-12-14** (the QA harness, fixture 9003171e3e66, run 20261214T193235Z: `country=SAR open=1`) | Judged only for a contagion event that was alone: no other copy open for the same country between its roll and its answer (`open=1`), which since the block (`contagion_one_open`) is every one. OK once a game, when the first country a contagion cascade reached (a contagion crash spreading on, not an origin crash) has its own roll crash; BROKEN each time a lone event's options and its roll disagree. A copy open beside another is not judged: `contagion_one_open` reports that | the event's own `save_scope_as = contagion_crashed` replaced the upstream country's inherited one, so a cascade target's crash plays as a crash. The 2026-10-17 autosave already shows this: targets two and three tiers out had taken the crash-only options | `roll=crash read=scare open=1`: the save did not replace the inherited scope, so in a cascade only the first tier can crash. `roll=scare read=crash open=1`: a scare took the crash options, the 2026-10-16 bug. A country whose copy never resolved (annexed first) is not judged until the spread sends it the next one | A BROKEN with `open=1`: drop the saved scope and read the roll from `var:contagion_crash` in the text, options and cascade. With one contagion event at a time the variable is the event's own roll, so this no longer changes play. The old fallback, a saved scope *value* set on both outcomes, stays withdrawn: it needs the same replacement, and where that fails a scare inherits the upstream country's crash, the 2026-10-16 bug |
| `TE_SELF_CHECK … banking_entry_everywhere` | Once a game, 30 days after the first yearly pulse (an old save's first after this change) | every country that should hold `je_banking_cycle` (under the rule, not decentralized, not a rebel) does, and the safety net added none: the engine activated every record | `missing=` countries still without it (each named on a `TE_SELF_CHECK INFO … missing:` line after it, `record=inactive` for one holding an inactive copy the engine has yet to activate, `record=none` for one with no record), `added_by_net=` how many the net has added (each logged as `TE_BANKING: the safety net added …`). The engine left records out (or, for `missing`, a country formed in the last two weeks); the net carries them, a month late at most. The net adds only where there is no record: over an inactive copy `add_journal_entry` is refused with an error, so it leaves that copy to the engine (#1416). **Read BROKEN `missing=3 added_by_net=0` on August 4, 2045 in the owner's EU game (2026-10-17), so the fallback below is in: the net runs monthly** | ~~Add the entry from a monthly pulse instead of the yearly one (`te_banking_entry_net` in `te_banking_entry_on_actions.txt`), so a country waits a month at most~~ (done 2026-10-17). Next: a `TE_BANKING: the safety net added` line for each named country within a month says the net carries them. A `record=none` country the net never adds, while still named a month on, means `add_journal_entry` fails for it: read its type and status in a save. A `record=inactive` country still named a month on holds a copy the engine does not activate though `is_shown_when_inactive` holds (`possible` is `always = yes`): read the copy in a save |
| `TE_SELF_CHECK … mon_union_issuer` | Once a game, on the second monthly pulse of the first bloc leader at Monetary Union tier II or above that can issue a currency (fiat or digital money, a policy rate of its own) and has an adopter worth at least 1% of its own GDP. The 1% keeps out a union too small to pay anything; the second pulse, because a modifier added in one block is not visible to it. A leader that stops qualifying after its first pulse (its adopter leaves) starts again from a first pulse when it next qualifies | the leader's discovery counted its adopters and summed their GDP, its seigniorage and its risk-premium cut are above zero, and Common Currency, Seigniorage from the Common Currency and Issuer of the Common Currency are on its banking entry. The line gives `adopters`, `adopter_gdp_m`, `seigniorage` (pounds a week), `cut` (points), `points` and `credit` **Read OK on February 10, 1982 in the owner's USA game (2026-11-19, 1.15.2): `country=USA adopters=11 adopter_gdp_m=1302.8 seigniorage=1482676 cut=0.112 points=2 credit=0`** | a sum is zero or a modifier is missing; the line gives the same figures | `adopters` or `adopter_gdp_m` at 0: the discovery's sum, read across scopes in an op slot, failed. In `te_monetary_discover_union` write the member's GDP into its `te_mon_work_gdp_m` and add `prev.var:te_mon_work_gdp_m` inside `root = { }`, as the global anchored-GDP pass does. Both above 0 and `seigniorage` or `cut` at 0: `te_mon_union_reach`'s nested `divide = { }`; compute the denominator into a variable in the effect and divide by it. All four above 0: a scaled modifier did not land on the entry; read which is missing, and apply the three on the country instead. **No line** in a game where a leader's Monetary Union row shows such an adopter: the walk of the bloc's members never holds; use the stored count (`var:te_mon_union_adopters >= 1`) in `te_mon_union_is_issuer` |
| `TE_SELF_CHECK … cw_sob_survives_build` | Once a game, a week after `banking_law_cascade_on_uprising` (`extra_effects.txt`) enacted State-Owned Banking for an uprising that came out of its build with Command Economy and no State-Owned Banking (its `TE_BANKING: the uprising … enacting it` line); no verdict if the uprising has left Command Economy by then | the law enacted at `on_revolution_start` held: the hook runs after the engine's last copy of the origin's laws, as vanilla's own `on_revolution_start` assumes when it reads the uprising's Single-Party State | the uprising holds Command Economy and another banking law, so the engine copied the origin's Financial Regulation in after `on_revolution_start` as well, and this write is lost too | Enact it a day later: `trigger_event` a hidden event on the uprising with `days = 1` whose `immediate` runs the same test and `activate_law` |

## Every country holds the banking entry (2026-10-17)

The entry is every country's from the first weeks of a game, dormant until its financial cycle starts: Stock Exchange and
an Urban Center of level 5, the test that used to activate the entry
(`docs/superpowers/archive/specs/2026-10-17-banking-always-on-design.md`).

17. **Rebels.** During a revolution the rebels hold no banking entry. When they win, the nation's cycle carries on where
    the loser left it.

## Inflation's reach: the deficit cap and the 60% dial (2026-10-20, #1084)

The bond-finance deficit term is capped at 1.5 points (3 at war) and is 0 while a country is dollarised or in default;
a dollarised country's prices are pulled to the 2% anchor, not to 0. The free dial (fiat, digital, suspended gold)
reaches 60, the rate drifts a sixth of the distance a month and never less than a third of a point, and the stance
term in the inflation sum has its own tight clamp of 10. No engine fact here is new to the mod (`in_default` is read in
several places, and every value is ordinary script-value arithmetic), so there is no self-check line. Read them with
the console event `te_debug_monetary.1` on the country in question.

24. **The late-game count-median falls.** In a save past 2040, count live tags with inflation at or above 50%. Before,
    about a third of tags (31–36) sat there and the count-median was 21–31%; expect a handful at most, the median near
    the 2–4% the big economies run. A tag in the hyperinflation band now should owe it to monetisation, cost-push or a
    trap of its own, not to its deficit.
## A scare is shown once in two years (2026-10-22)

The owner's call: "if a spread happens and it does not trigger a crash, do not fire the relevant event unless it has
been at least 2 years since the last time it fired." The crash-or-scare roll moved out of the popup's `immediate`, which
is too late to hold a popup back, into a hidden event (`minor_events_timelineextended.9`) that the spread now sends six
days out. It sends the popup a day later, so it still lands a week after the reach, for a crash, and for a scare the
country has not been shown in 730 days
(`banking_contagion_scare_cooldown`, set when the scare is sent). A scare inside the cooldown ends there: no popup, no
cycle drop, no radicals. Every engine fact it rests on is used elsewhere in the mod (a hidden event, a delayed
`trigger_event`, a timed country variable, saved scopes riding into a triggered event), so there is no self-check line.

31. **A held-back scare leaves nothing behind.** After a spread whose scare is held back, the country shows
    `banking_crisis_wave_scared` and `banking_crisis_wave_hit` but no `banking_contagion_pending`, `contagion_crash` or
    `banking_contagion_turned_away`, and its cycle value is unchanged by it. The next wave can reach it again.
## The rule switched off mid-game (2026-11-08)

A Workshop player set the Banking System rule to Disabled and found the entry, its bonuses and its bubble-pressure
events still running. Start a game with banking Enabled, play until a country's cycle runs (Stock Exchange and a
level 5 Urban Center), use a tool, then set the rule to Disabled from the screen that changes country.

1. **The entry closes.** Within a week the Banking Cycle entry leaves the journal, and the modifier list shows no
   phase, bubble-inertia, stance-band or tool modifier.
3. **Switched back on.** Set the rule to Enabled again: within a month the entry is back, and a country that meets the
   start test begins a fresh cycle at 50 (Stable). If the entry never returns, `add_journal_entry` doesn't re-add a
   type the country concluded: give `te_banking_entry_net` a different route back, or say in the rule's text that
   switching it off is for good.

## Event-sweep follow-ups (#448, #798; listed 2026-11-12)

Two checks carried from #798's test plan. Neither has a vanilla precedent.

1. **`clear_scaled_debt` takes a script value.** In a market economy with debt over a quarter of its credit limit,
   fire `banking_cycle_events.10` (Sovereign Debt Scare) and take C, "Default on part of the debt". The debt falls by
   a quarter, and neither `error.log` nor `debug.log` mentions `clear_scaled_debt`. The sovereign debt crisis's
   write-offs (`banking_debt_effects.txt`, reprofiling and the deep haircut) rest on the same answer. If the debt
   does not move, the effect takes only a literal: fall back to a few `scaled_debt` bands with a literal each.
## The arrangement events, one namespace to a file (2026-11-12, #1403)

`events/te_monetary_arrangement_events.txt` declared two namespaces, `te_lolr` and then `te_union`; the `te_union`
events now have their own file, `events/te_monetary_union_events.txt`. Nobody has established what the engine did
with the second `namespace` line, and none of these four events has been seen in a running game. If the old file
was dropping one namespace's events, they fire for the first time with this change, so each needs seeing once. The
only earlier mention of The Question, P5-17 in `monetary_policy_design.md` ("fewer than ~6 times a campaign"), passes
if it never fires.

1. **The Question of the Common Currency (`te_union.1`) fires at least once.** As a member of a bloc whose leader
   runs a common currency at Monetary Union tier II or above, hold out; have the leader Press for Convergence (play
   the leader in a second game, or wait for an AI leader to). The event opens on the pressed human holdout within
   the month, names the leader, and Adopt and Refuse each do what their tooltips say. If it never opens:
   `error.log` for `te_union`, then `te_monetary_update_union`'s step 9b.
3. **The Guarantee Is Called (`te_lolr.1`) fires on the guarantor.** Sign a Lender of Last Resort treaty as the
   guarantor of a country that then defaults (P5-9 has the rest: once in five years, and what reneging does). The
   event opens on the guarantor when the ward defaults and names the ward.
## A common currency pays its issuer (2026-11-14)

The leader of a bloc whose common currency a member has adopted now carries what its adopters carry, mints a share of
its own GDP and has risk premium cut in proportion to its currency's reach, holds up to four more intervention points,
and shares a common capital market with its adopters (`monetary_policy_design.md` § 0.14). The script is run offline
by `test_monetary_union_leader.py` and `test_banking_overdraft_shed.py`; these are what only the game shows. Play a
bloc leader on Fiat Money with a national bank, take Monetary Union to tier II or above, and get a member to adopt
(Press for Convergence, or an AI minor inside your market). Read `TE_SELF_CHECK mon_union_issuer` (the table above).

10. **Simplified mid-game.** Switch the banking rule to Simplified: within a month none of the modifiers in 2 is on
    the entry or the country, and the budget is the law's and the bank's alone. The principle's Leader lines still
    print; nothing pays them.
11. **The AI.** In an observer game, count the blocs whose leader is on Fiat Money or Digital Currency with a
    national bank and that hold a Monetary Union principle, against none before. A leader on gold should not take
    tier II. Leaders at tier III should go on to IV and V when the technologies land (T-10 in § 0.11).
## Five timed monetary modifiers survive a revolution (2026-11-12, #470)

A revolution's winner inherits no modifier, so a rebel win used to clear the Break the Peg premium
(`te_mon_peg_broken_premium`), Devalue's inflation pressure (`te_mon_peg_devaluation_pressure`), a currency reform's
premium (`te_mon_currency_reform_premium`), the bloc-currency exit premium (`te_mon_union_exit_premium`) and a holdout's
`te_mon_union_independence`. Each now has a `te_mon_*_months` counter, set where the modifier is added and ticked down by
`te_mon_cw_tick_penalty_clocks` each month, and `te_monetary_inherit_central_bank` re-adds it from that counter. The two
decaying ones come back at the share of their term left, read off a ladder of literal months and multipliers
(`te_mon_cw_restore_decaying_24` / `_120`), as `cr_rebuild_outcome_modifier` rebuilds the civil-rights outcome modifiers.

1. **Each comes back.** In a game where a country holding one of these loses a revolution to its rebels (the console's
   `te_debug_monetary` options or a save with a revolution about to end), compare a save before and just after the win
   with `save_country_probe.py --diff <before> <after> --tag <TAG> --var '^te_mon_.*_months$'`. The winner holds each
   counter at the loser's value, and the modifier is on the winner with roughly that many months left (within three
   months above six). If it is missing: `te_mon_cw_restore_timed` / `_decaying` in `te_monetary_civil_war_effects.txt`.

## A revolution's winner keeps its banking tools (2026-12-19, proposal item 3)

The winner inherits no modifier, so a rebel win used to switch every dashboard tool off (civil-war audit F8). Each tool
in force is now recorded monthly in `banking_kept_<modifier>`, and the inherited entry's first pulse adds back each
recorded tool the winner may hold (`banking_revolution_effects.txt`).

1. **The tools come back.** In a game where a country running two or three tools loses a revolution to its rebels, open
   the Banking tab within a month of the win: the same tools are under Active Policies, with no new radicals. A save just
   after the win and one a month later, compared with `save_country_probe.py --diff`, show the `banking_kept_*`
   variables arriving with the merge and the modifiers on the entry by the second. If the variables arrive and the tools
   do not: the entry's `immediate` did not set `banking_tools_restore_pending`, or ran before the merge; set the mark from
   `te_civil_war_on_won` instead.

## A dollarized AI re-founds its currency after ten quiet years (2026-12-19, proposal item 2)

An AI almost never enacts the monetary law that ends dollarization, so `te_mon_credibility_monthly` re-founds it after
120 months with no war and no default (`te_monetary_credibility_effects.txt`).

1. **Some AI countries leave.** In a save from a game run a decade or more past this change, count dollarized AI countries
   (`te_mon_dollarised = 1`) and how many hold `te_mon_dollarised_quiet_months`. Some that were dollarized and solvent
   ten years before now hold their own currency with Currency Reform on. If none ever leave while their counters reach
   120: the re-founding did not run, so check `in_default` and `is_at_war` read as expected on them. If they leave and
   fall straight back into hyperinflation within a few years, raise `te_mon_refound_quiet_months` or add a deficit test
   to the quiet month.

## Every intervention costs a little to switch, and the same (2026-11-14)

The owner's rule: switching any intervention on and off again costs something, Moral Suasion and the other economies'
three 1-point tools excepted, and the routine tools all net the same small round trip, 0.5% of pops radicalized
(`banking_toggle_radicals_value`) or 0.2% of GDP for the lending tools (`banking_toggle_treasury_cost`), paid on
switching on. `test_banking_toggle_costs.py` holds the script to it; these are what only the game shows.

2. **The radicals land.** Note a state's radical count (its pops panel), raise margin requirements, and read it again
   next day: up by about half a percent of the state's pops. Nothing at all: a fraction this small is lost in the
   engine's rounding, so the friction needs a larger value (1%, vanilla's `very_small_radicals`).
## External & Currency: Sterilization and surrender on a floating currency (2026-11-14, PR 2)

Sterilization halves how fast a floating index moves toward its target (`banking_external_fx_adjust_factor` in
`te_mon_fx_shadow_step`); the surrender requirement adds up to 4 points to a floating target
(`banking_external_surrender_fx_term`); Restrict Speculative Inflows, Sterilization and the surrender requirement need
gold flows or a floating currency with a national bank; Limit Foreign-Currency Borrowing is hidden on metal at par.
The script scenarios in `test_banking_external_tools.py` run each formula; what follows only the game shows.

1. **Sterilization slows the index.** On Fiat Money with a national bank and the index well away from its target
   (the Exchange Rate tooltip's "Where it is heading" ten points or more from the index), note the index for two
   months, enable Sterilization, and note two more: each monthly move is about half the one before it would have
   been, the tooltip's first lines carry "Sterilization: the index closes a twenty-fourth of the distance a month",
   and the tool's "On this currency" figures are the move now and half of it. The weekly bill shows under Banking in
   the budget. *If the index moves as fast as before:* the funded flag is unset when step 5b reads it; check
   `banking_external_monthly_update` runs before `te_monetary_update_fx` in the monthly update.
## An adopter's inflation follows its leader's (2026-11-15)

A common-currency adopter's core inflation is pulled toward its leader's by a point of pressure for each point between
them (`monetary_policy_design.md` § 0.15). `test_monetary_union_price_pull.py` runs the branch and step 6 offline;
these are what only the game shows. Play a bloc at Monetary Union tier II or above with a member that has adopted.
Core inflation is hidden, so read it with the console event `te_debug_monetary.1`, on the adopter and on the leader.

1. **The copy reads the leader's core.** The adopter's regime-pull line in `te_debug_monetary.1` equals the leader's
   core less the adopter's, to the decimal, give or take the month the leader's own pulse moved it. *If it reads the
   adopter's own core negated (the leader's figure as 0) or the seed's 2 for good:* `scope:te_mon_anchor_now.var:
   te_inflation_core` is not read across countries in step 1c, the same read as the rate copy in P5-1.
## Leftovers of the monetary layer (2026-11-15, #1812)

Five things left over from the Monetary Union's leader benefits (`monetary_policy_design.md` § 0.16). The script and
the texts are held offline by `test_monetary_union_leader.py` (`RegulatorTest`, `OtherMintingFiguresTest`) and, for
the reserve currency's cut at the floor (checks 9 and 10, added 2026-11-16), `test_monetary_reserve_floor.py`; these
are what only the game shows. No self-check: the change rests on no engine fact the mod does not already use the same
way (a law test in a scripted trigger; a scripted trigger in a custom localization's `trigger`).

5. **Trade advantage: one line or two (ruling G9; the owner's switch waits on this look, ruling L19).** The adopter's Common Currency modifier carries "+5% Trade
   Advantage for Exports" and "+5% Trade Advantage for Imports"; the design asked for one "+5% Trade Advantage". To
   decide the switch, open a trade center's advantage breakdown for an export and for an import in two countries: an
   adopter, and a country in a bloc with External Trade (which gives the overall "Trade Advantage" +25%). If the
   overall figure appears in both the export and the import breakdown, in the same list as the directional ones and
   added the same way, the two forms are the same benefit and the switch is safe (G9 lists what it touches). If the
   overall figure is applied apart from them, or to one direction only, keep the pair.
11. **Watch: imposed pegs and a tier-V leader's reach (ruling L18).** None of the 31 peg articles in the three saves
    is imposed. If a leader at Monetary Union V is seen imposing pegs to raise its reach (Common Currency Reach on
    its Monetary Union row), note how many and what share of its reach they make: the owner's answer to farming is
    to count imposed pegs at a discount, not to exclude them (`monetary_policy_design.md` § 0.16 item 3). Imposed
    pegs also count toward the reserve cut, so an anchor on its floor is now paid for them too.

## One copy of a tool, however fast the clicks (2026-11-27, #1811)

A 1957 save held three copies of Moral Suasion on its banking entry, holding 3 intervention points where one holds 1:
a second press passed the tool's gate before the first one showed. Every switch-on of the 38 tools now marks the tool
for a week (`banking_pending_<modifier>`), the tool's `banking_possible_*` refuses while the mark is there, and the
tool's own Disable or a law's lift clears it. `test_banking_tool_roster.OneCopyTests` and
`test_banking_external_tools.OneCopyScenarios` hold the script; these are what only the game shows.

3. **Copies already in a save.** On a save that holds a stacked tool (the 1957 Singapore save: Moral Suasion ×3),
   Disable it once and read the entry's modifiers: if a copy is left, one `remove_modifier` takes one copy, and such
   a save needs a monthly collapse of duplicates (the repair #1811 describes); if none is left, Disable already
   repairs it. Since 2026-12-11 the overdraft check doesn't help a player here either: their count sees one copy, so
   the extra ones are never lifted, and the Points Free tooltip says for good that its total is behind.

## The budget follows a press on a paused game (2026-12-11)

The Budget cell and the Enable buttons stood still while the game was paused, whatever the player switched: the engine
works out a country's modifier sums only as days pass. A player's gates and the cell now count what is on
(`banking_points_free`; `banking_cycle.md`, "The budget follows a press on a paused game").

**Run with the QA harness on 2026-12-11** (1.15.3, a fresh 1836 save, Great Britain given Prudential Banking and the
technologies it needs, 8 points; run folder `runs/20261212T015617Z/`), all of it paused:

| Check | Result |
|---|---|
| Enable Raise Reserve Requirements by its button with 2 points free | **OK.** "8 used, 0 free" at once, the line "No intervention points free" over the rows, every Enable gray; its tooltip's red line asks for the points. The engine's sum still read 2 |
| Disable Mutual Aid Fund Deployment (4) by its button | **OK.** "4 used, 4 free" at once, and every tool the law allows at 4 points or less opens, with the engine's sum still at 2 |
| A crash event's intervention, added on the country | **OK.** 2 points held at once |
| The count against the engine's sum once days had passed | **OK**, four times out of four (0, 6, 6 and 2 points free) |
| France and the United States, AI | **OK.** Their count is the engine's sum (5 and 3) |
| The free figure's tooltip (run folder `runs/20261212T021445Z/`) | **OK.** "The total below does not include the latest changes yet" stands over the engine's total while the two differ, and is gone when they agree |
| What the count costs, the Banking tab open, paused, load average 0.1 | 74.7 frames a second against 79.7 without the change (six readings each, the same steps and state): about 0.8 ms a frame, and nothing with the tab shut |

The review of PR #2557 led to two more changes, and a last session checked them with the Command Economy's panel (run
folder `runs/20261212T024930Z/`):

| Check | Result |
|---|---|
| The same crash response (Nationalize, 4 points) twice in a week, by its effect | **OK.** One copy: the count and the engine's sum both read 4 free of 8 after each |
| An overdraft of 5 points under Unregulated Banking, by the monthly check, which now goes by the count | **OK.** Nationalize went on 1 February and Moral Suasion on 1 March, the budget then read 0, and April lifted nothing |
| Command Economy, paused: Central Distribution Upgrade (4), then Emergency Plan Revision (3), by their buttons | **OK.** "7 used, 1 free", every Enable gray but Coordination Protocol's (1 point). The engine's sum still read 8 |

## The common currency's opt-out (2026-12-31)

Nothing logs a failure here. In a game with an AI bloc at Monetary Union tier II or above:

1. **The amendment follows the promise.** After an opt-out is granted, the member's Fiat Money or Digital Currency shows
   Common Currency Opt-Out within a month, keeps it through a switch between those two laws, and loses it when the
   member leaves the bloc. If it never shows, look at `te_mon_union_sync_opt_out`.
2. **AI members do not all ask.** About a decade in, count the holdouts with the amendment. All of them, or a bloc where
   nobody ever adopts, means `te_mon_union_support` sits too low: read its terms in the Monetary Union row's tooltip.
