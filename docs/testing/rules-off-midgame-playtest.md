# Play-test: a game rule switched off mid-game (2026-11-08)

A game rule can be changed mid-game, from the screen that changes country, and `disable_evaluation` touches only
inactive journal entry records: an active entry ran on after its rule was switched off, with its modifiers, pulses and
events. A Workshop player found Banking doing it (`banking-playtest.md`, "The rule switched off mid-game"). Every
rule-pruned entry now ends on its rule, through a hidden invalid outcome (the Nuclear Program by deactivating), and
each system clears what it left on the country, its states or the world (`scripting_best_practices.md`, the
`disable_evaluation` bullet; `test_journal_entry_shape.py`, `test_rule_off_teardown.py`). Culture merges and an
interstellar probe's transit pause instead.

**How to run a check.** Start a game with the rule on, play until the system is running for the player (the setup line
in each section), save, then set the rule off from the screen that changes country and play on. "Within a week" is the
entry's next update; "within a month" is the first monthly pulse. Each section's last check sets the rule on again.

**What this list can't settle offline.** That `add_journal_entry` brings back a type the country has concluded was
unverified until 2026-11-12, when the Colonial Empire's `ce_reentry` self-check read OK with `ended_before=yes` three
times in one game (`colonial-holdings-playtest.md`). Every "switched back on" check below that expects the entry
back rests on it; Banking's "Switched back on" row still checks its own entry.

## Social movements (Social Movements)

Setup: research Civil Rights Movement (or Mental Health Awareness) and let a debate start; under Civil Rights, switch on
a policy button.

2. **Civil Rights' policy modifiers go** (Grassroots Organizing and the rest, and Cooptation's marker): none is left in
   the country's modifier list.

## Heir Education

Setup: a monarchy with an heir and the entry running; turn on two focuses.

1. **The entry closes** within a week; the focus modifiers (Trait, Ideology and Interest Group Focus) are gone.

## Grand Monuments

Setup: a dedicated monument and a construction site.

2. **The states' modifiers go** within a month: the monument's state has no Grand Monument tourism or dedication
   modifier (`gm_state_rule_off_on_action`), and the building pays no maintenance (its upkeep exemption stays).

## Cultural Hegemony

Setup: the Ministry of Culture, program funding raised, one program (World Exposition) running.

2. **Programs are shut down** (funding 0, no program variable), and no movement carries the hegemon's model pressure
   (`ch_remove_hegemon_model_pressure`).

## World War

Setup: World War on, two great powers of opposed ideologies, the entry in its leadup or a world war under way.

2. **Variables clear** within a month on every belligerent, the war's target and late joiners included
   (`world_war_events_on_action`).
5. **Off and on during a world war** or its three-year aftermath: switch the rule off, then on again before a month has
   passed. The entry's outcome clears the war's variables from every belligerent, and the monthly sweep any it missed. A
   month later, no country should still hold `ww_peace_concluded` or `ww_active_phase`, and three months later no country
   should hold the entry (`scripts/analysis/save_country_probe.py <save> --var "^ww_"`; global `ww_ended_by_rule` set). A
   stale `ww_peace_concluded` would stop every later return through `world_war_events_on_action`, a stale
   `ww_active_phase` every later world war (`world_war_conditions_met`), both without a log line.
6. **Off for a month and on again in the leadup**, no world war yet: within two months every great power whose gate is
   met holds the entry (`ww_entry_return` below).

## Colonial Empire (Decolonization)

Setup: a great power with colonies, the entry running, a pressure band reached (Strained or worse), one program raised.

2. **Subjects and movements are clear:** no colonial subject carries a Strained, Crumbling or Collapsing modifier, and no
   civil-rights movement a colonial radicalism modifier.

## Covert Warfare

Setup: funding at 1 or more, two operations running (one hostile), an agent network built.

3. **Networks are gone**: the agent-network map is empty, and the Space Race's intelligence tier reads none.

## Nuclear Weapons

Setup: an armed country (a warhead built), a nuclear guarantee for a partner, and if possible a crisis open.

2. **Within a month**, the Nuclear Power modifier is gone, the strike actions aren't offered, the guarantee and basing
   treaties lapse, and an open crisis closes with no outcome notice.

## Space Race

Setup: Full Colonies, two milestones running (one with a funding level), Space Command built, orbital debris above 0,
and a probe launched toward another star.

2. **Debris modifiers go** within a month (Orbital Debris and both cleanup prestiges), on countries without an entry too.
3. **Space Command** keeps no fleet upkeep or pause modifier.

## United Nations

Setup: a UN founded, the player a member with a seat, a convention ratified, a mission or mandate running.

4. **International Oversight** holders are moved to National Licensing.
5. **On again:** within two months a power with the founding technology holds the entry with no UN in it and can found
   one; once it does, every other country gets the entry within two more and can join (`un_entry_return` below).

## Legislated Tax Code

Setup: Tax Code Enabled with a bill passed (a rate changed), and a second game under Light Tax Code with a tax set below
its law's rate.

1. **Full code.** Within a month the Legislated Tax Code gives way to the base-game taxation law its code was closest
   to, the tax-level buttons are live, and tax income doesn't fall to nothing at any point (check the weekly income the
   week the rule goes off: the amendments must not drop off before the law is replaced).
2. **Light code.** The entry closes within a week, the relief and the interest groups' reaction modifiers are gone, and
   the taxation law is unchanged. *Partly run through the harness, 2026-11-12 (`game-qa-results-2026-11-12.md`): with
   the rule switched from Light to Disabled in a copy of a fresh save, the rule-off branch ran for all 291 countries
   within the month. The entry, the modifiers and the law were not looked at.*
5. **The Tax Code tab after the rule is switched on during play** (2026-11-13, a Workshop report: the tab greyed for
   ten years under the full code, its tooltip saying the conditions were met and the entry was not running). A game
   started with the rule Disabled, switched to Tax Code Enabled a few months in; and the game of item 4. Within two
   months the Budget panel's Tax Code tab opens, the Tax Code entry is in the journal, and `debug.log` has a
   `TE_TAX full_entry_net` line for each country the net reached. Failing: the tab still greyed with "Its conditions
   are met" after two months: read `has_journal_entry` and `has_inactive_journal_entry` for `je_tax_code` on the
   country; if an inactive copy exists that the engine never activates, the net's last condition is what stops it.
   **Self-check:** `TE_SELF_CHECK BROKEN tax_entry_inactive_stuck country=… months=3` in `debug.log` (either
   setting; there is no OK line) says exactly that for the country named: the code in force, the entry not active
   and an inactive copy held for three months running. The greyed tab's tooltip cannot tell this from a country
   with no record, which is why the line exists. If it appears, the nets do not cover the reported bug; the fallback
   is the owner's call (the candidates: take the entry off `disable_evaluation` so the record is never pruned and
   re-made, or open the tab on the code being in force instead of on the entry).

## Banking: Full to Simplified

The banking rule has a third setting: Simplified keeps the entry and the cycle and switches off the monetary layer
(`banking_cycle.md`, "Full to Simplified mid-game"). Setup: Banking set to Full, a national bank on fiat money with
inflation above the comfort band, a loose or tight stance, Sterilization on, and, in a second game, a gold
standard the peg crisis suspended. For row 6, sign a swap line (drawn on in a crisis, if one comes), a lender of last
resort and, against a defaulted country, a debt receivership, inside their binding periods, and note both parties'
infamy, relations and legitimacy. Switch the rule to Simplified.

1. **The entry stays**, and within a month none of the inflation-band, stance-politics, real-wage, minting, exchange-rate
   or arrangement modifiers is left on the entry or the country. The rate paid is still there.
6. **The monetary treaties end** soon after the switch: a "… invalidated" notification for each swap line, lender of
   last resort, receivership and peg, and the article is gone from its treaty (a treaty with nothing else in it is
   gone). Nobody is charged for it: neither party's infamy rises and no relations hit or "treaty broken" line appears,
   on either side. The receivership's debtor gets its 10 legitimacy back, and the leverage lines are gone from the
   influence breakdown. A swap line that was drawn on is settled in one payment, with both parties' notices. The next
   imported crash is not eased by the old guarantee. A bloc keeps a monetary-union principle it held.
   Read `TE_SELF_CHECK mon_rule_switch_treaties` (below).

## Private Actors

Setup: a game with Private Actors Enabled, played a year so every firm has taken a turn, with a firm of the player's
past 40% of its sector or failing (its notice posted), and, played on, a cartel (open or secret) and a foundation
somewhere (the console can set `te_pa_share` to 0.6 on a Dominance firm before its turn), a petition under way with its
alert showing, one of the state's actions taken (a suit or an inquiry), and some firm's patronage on an interest
group (a "Patronage from Firms" modifier on the country), a petition for a law or a tariff taken up, so some firm
holds the government's pledge (`te_pa_pl_kind`; its tariff, if one, set), and a firm's laboratory (a "<company>
Laboratory" modifier), a company town of either kind on some state ("<company> Company Town", with or without
"(Harsh)"), a state under "Strikebreakers" (Send Troops on a firm seeking Labor Peace gives one, with "Troops Sent
Against Strikers" on the Trade Unions), and a rescued firm drawing a relief line (a "<company> Relief Line" modifier on
the country and "<company> Relief Works" on its seat state; the console can set `te_pa_s_survival` to 90 on a large
failing firm before its turns), and a concession abroad (a "<company> Concession" modifier on a foreign state, or on
the frontier a "<company> Trading Post" on its home's colony state; the console can set a Dominance firm's
`te_pa_funds` high before its turn) with an expulsion declared somewhere (a player host's Expel button). Note a few
firms' `te_pa_goal`, `te_pa_funds`, `te_pa_cartel`, `te_pa_found`,
`te_pa_lab`, `te_pa_town`, `te_pa_rl_until` and `te_pa_turn_in` and the player's `te_pa_ledger`.

1. **Within a month** the country's `te_pa_rows` list and its containers are gone, `te_pa_q_in` is gone, and no firm
   holds `te_pa_row`, `te_pa_n_failing` or `te_pa_n_big`. No modifier of the system's is on the country or its states:
   no "<company> Cartel" or "Restricted Supply (author unknown)" on any country, no "<company> Foundation" on any state,
   and `te_pa_cartels` is gone. The declared move's variables (`te_pa_move_firm`, `te_pa_move_months`,
   `te_pa_move_hand`) and the month's candidates are gone, so neither top-bar alert shows, and no interest group holds
   "State Action Against Its Firm" or "Resents a Monopoly Charter". No "Patronage from Firms: <group>" is on any
   country, the Politics section's rows (`te_pa_pol_view`), `te_pa_presses` and `te_pa_elect_end` are gone. The
   petition's record (`te_pa_pt_firm` and the rest of `te_pa_pt_*`) is gone, and no firm holds an ask
   (`te_pa_move_ask`). A firm the government pledged to keeps its pledge (`te_pa_pl_kind`, `te_pa_pl_until`) and its
   backing at the next election (`te_pa_pl_back`), and the country holds `te_pa_off_month`, the month the rule went
   off. A firm the government pledged investment rights keeps that pledge too (`te_pa_rp_state`, `te_pa_rp_until`)
   and the ask it rests on (`te_pa_cn_ask`), and a firm the government pledged protection keeps that pledge
   (`te_pa_gp_*`, its months held); a petition for rights awaiting its answer is gone with the other
   declared moves, and the country's `te_pa_rights_marked` with it. A tariff a pledge set stays at its level. No "<company> Laboratory" is on any
   country. No "<company> Company Town" of either kind and no "Strikebreakers" is on any state, and no interest group
   holds "Troops Sent Against Strikers", "Strike Put Down" or "Blood at a Favored Firm’s Gates". No "<company> Relief
   Line" is on any country, so the Budget breakdown's Energy and Industry Programs row loses it, and no "<company>
   Relief Works" is on any state; no firm holds `te_pa_retrench` or a standing nomination for relief
   (`te_pa_rl_stand`), and a relief line's `te_pa_rl_weekly` reads 0. No
   "<company> Concession" and no "<company> Trading Post" is on any state, no "Concession Subsidies" is on any country
   (so the Budget breakdown's Energy and Industry Programs row loses it too), the global lists `te_pa_concession_states`
   and `te_pa_post_states` are gone, the host's expulsion (`te_pa_ex_months` and the rest of `te_pa_ex_*`) is gone, and
   the Abroad section's rows (`te_pa_ab_here`, `te_pa_ab_out`) are gone. The Map Room's Concessions pick leaves the
   page, and the seat and laboratory marks (`te_pa_st_seat`, `te_pa_st_lab`) lapse within a hundred days. No country
   holds "Defiant Firm Abroad", "Broken Pledge Abroad", "Reversed Order Abroad" or "Pressing a Pledge"; a
   protector's countdown (`te_pa_pp_months`, its slot's `te_pa_c<N>_seek`), a candidate's request
   (`te_pa_pq_*`) and the marks of moves abroad (`te_pa_fm_*`, so the "A Move Abroad" alert) are gone.
4. **Switched back on**, within a month the rows are back (one a firm), the turns count down from where they stopped,
   and a firm still past a threshold posts its notice once more. A case under way (`te_pa_case_end`) reaches its
   verdict at the next month if its time has passed; a levy, an inquiry and a charter resume from the firm's record.
   A petition that was under way counts as ended at the switch, so the next waits 12 months from it. The foundations',
   the company towns' and a strikebreaking still within its year's modifiers are back at the next month,
   the cartels', the laboratories' and the patronage modifiers at the next quarter, at the strengths and totals the records held; a
   press, the sides on a law and a patronage wager resume from the records (`te_pa_press`, `te_pa_side_law`,
   `te_pa_bet_ig`); an election campaign under way at the switch is dropped with its parties' records and the firms'
   wagers on it, so the next campaign's rows start from nothing.
   A pledge resumes where it stood (2026-11-29): at the first month back `te_pa_off_month` is gone, each pledge's
   `te_pa_pl_until` (and `te_pa_pl_set_month`, `te_pa_pl_speed_month`, `te_pa_pl_back_until` where held) is later by
   the months the rule was off, so its months left on the row are what they were at the switch, and none is broken
   that month for a deadline that passed while the rule was off. A pledge of investment rights the same way: its
   `te_pa_rp_until` is later by the months off, and it is kept at the first month back if a legal basis stands
   in its host by then, or lapses if the state changed hands. A firm refused rights waits its five years as
   though the rule had stayed on. A firm may petition again once the twelve months have passed.
   A relief line comes back at the next quarter if its five years are not out (they kept running while the rule was
   off, and the months off credit the firm nothing), its lift at the next state pulse after that; a firm still
   seeking Survival begins retrenching again at its next turn. The concessions' and trading posts' modifiers are back at
   the next state pulse, and a host's Concession Subsidies at its first quarter after each concession's firm has had
   its own; `te_pa_concession_states` is rebuilt at the first quarter of a firm that holds one, and the
   expulsion that was under way counts as ended (the host may declare again after a year). A defiance that still
   stands puts "Defiant Firm Abroad" back at the next quarter, and a pledge or a protector's flag holds as it was,
   a protection pledge's months left what they were at the switch; a protector's countdown and the marks of moves
   abroad do not come back (the concession stays as it was). Every pledge's journal entry ended at the switch
   returns a month or two after the rule is back on.

## Self-checks

Every other check above is a look at the panels and the modifier list. A failure's fallback is in the system's own doc,
under its "Switched off mid-game" note.

| Self-check | OK means | BROKEN means, and the fallback |
|---|---|---|
| `covert_entry_return` (Covert Warfare, items 4 to 7; per add, OK once a game, logged by the monthly pass after the net added the entry) | the entry the net added last month is running: `add_journal_entry` brought it back and the outcome did not end it again | the entry is not running though the country is still due it: it ended at once (read the `TE_COVERT_ENTRY ended` line before it, whose `branch=` and `on=`/`late=`/`early=`/`off=` fields say what the outcome read; `branch=neither`, or `on=0` beside the BROKEN line's `on=1`, is a rule read that differs between an outcome and an on_action, and two settings at 1 a setting name no rule file defines), or the add failed (no `ended` line between the `adding` line and BROKEN). A first BROKEN (`strike=1`) marks the country for 400 days (`iw_entry_net_strike`) and the net tries again; a second while the mark stands (`strike=2`) holds the net off it for a year (`iw_entry_net_hold`), so the loop the Workshop player saw slows from monthly to twice in sixteen months, and a player's quick double switch (item 7) gives one `strike=1` and no hold. The fallback is the owner's: what the fields show decides it (`covert_warfare.md`, Coming back) |
| `ch_entry_return` (Cultural Hegemony, item 3; as above) | the entry the net added last month is running | as `covert_entry_return`, for `je_cultural_hegemony` (`ch_entry_net_strike`, `ch_entry_net_hold`), with the same `strike=` and `on=`/`late=`/`early=`/`off=` fields and `late_gate` (some country has Mass Media); its outcome writes no line of its own, so the BROKEN line's fields are the reading |
| `ww_entry_return` (World War, item 6; per add, OK once a game, from `te_entry_net`) | the entry the net added last month is running | as `covert_entry_return`, for `je_world_war` (`ww_entry_net_strike`, `ww_entry_net_hold`), without the rule's readings: `ww_entry_due` holds yet the entry ended at once, or the add failed |
| `un_entry_return` (United Nations, item 5; as above) | the entry the net added last month is running | the same for `je_united_nations` (`un_entry_net_strike`, `un_entry_net_hold`, `un_entry_due`) |
| `mon_rule_switch_treaties` (Banking: Full to Simplified, row 6; logged once a game, one to two months after the switch, by a country that held a swap line, guarantee or receivership on its last Full pulse) | the country stands in none of the three articles any more: the `te_mon_full_system` requirement ended it | the article is still in force: the engine does not end an in-force article on a failed requirement, or not this soon. Script has no penalty-free way to end one article (`withdraw` is a treaty effect, and inside the binding period it is a break), so the fallback is the owner's: withdraw the treaty from `te_monetary_leave_full_system` (step 4) and accept what that charges, or leave the articles in force with their mechanics stopped, as before #1507. The same if row 6 shows a penalty |
