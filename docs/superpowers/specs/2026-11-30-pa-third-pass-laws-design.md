# Private Actors, third pass: campaign first, petition when the law can pass

Track 2 of three (rights, laws, Favor). Branch `pa3-laws`. Closes #2169.

## Why

The owner, 2026-11-30, after playing with about six firms in the mid twentieth century:

> law enactment: they often want something infeasible to pass. Usually, for me so far, they have wanted to move to combination acts. This would often cause a strong socialist pushback, or even revolution, which seems counter to what they want (especially since it is often "labor peace." I think pushing for the law makes sense, but a law enactment like that is a big deal, and with ~6 companies in the mid 20th century, I get a law petition too often I think. I think it'd be nice if there was some way they could push for the law prior to the petition, and only petition when it would probably pass and wouldn't backfire. I am not a democracy (technocracy) so election effects wouldn't matter in my case, but are good. Perhaps funding movements and/or messaging against movements opposed?

The owner then approved this outline: a firm campaigns first with the patronage and press it has, plus funding the movement for the law and working against the one opposed; it petitions only once the law would probably pass and no strong, angry movement stands against it; a Labor Peace firm weighs a labor law by the unrest it would cause; the campaign is visible on the firm's page; a country-wide wait of five years between law petitions.

## What is true today (check each against the files)

- A petition for a law (kind 3, asks 1, 4 and 5; § Politics at Home, "The petition for a law or a tariff") needs a goal score of 70, 40 Connections, no pledge held and five years since that firm was last refused. The only test on the law is that the country may enact it (`te_pa_gen_law_n_open`, the `can_enact` mirror). Nothing reads the chance it passes or who opposes it.
- A Labor Peace firm asks for the labor law it likes most (`te_pa_pt_ask_labor`, `te_pa_gen_labor_law_pick`): Combination Acts is +1 in the law table (`private_actors_config.py`, `lawgroup_labour_associations`), the top of its group. Issue #2169: that pick stores no stance on the law being enacted, so it can ask for a law it likes no more than the one being enacted; and it keeps the first of several tied laws where the general pick draws.
- One petition at a time a country, twelve months after the last (`te_pa_move_gap`). No wait is specific to law petitions across firms.
- Campaign money exists in two forms, momentum for a party during an election campaign and patronage for an interest group otherwise (`te_pa_campaign_spend`, `te_pa_cm_pick`), split open and secret by the Electoral Finance law. The patronage modifier family (`te_pa_patronage_<group>`, one refresh site at the quarter, totals fading by 0.8 a quarter) is the pattern to copy.
- #2181 (merged today) added a Watch line under the goal on the firm's page and trends on holdings. Build the campaign's line beside it, in its style.

## Engine facts read in the game today

See the working brief's last section: `enactment_chance_for_law = { target = law_type:<law> value > N }`, scale 0 to 1, 0.05 for a law in force or one that cannot be enacted, any other key silently 0; movements' stance on a law, support and radicalism read in `any_political_movement`. The quoted call form also compares (`"enactment_chance_for_law(law_type:law_free_trade)" > 0.2` read yes and `> 0.3` no, against 0.24; this form takes `>` and `<`, not `>=`). Whether it can be stored as a number (`set_variable = { … value = "enactment_chance_for_law(law_type:<law>)" }`) is **unverified**: the game hung on the reload of the setup that would have shown it. So the generator writes a ladder of comparisons in steps of 0.05 for each law of the table (evaluated only for a firm's own campaign law, once a turn, and cached), and the surfaces show the step reached ("about 20%"). Radicalism and support are fractions too: in that game the largest movement's support read 0.15 and one movement's radicalism 0.20, none insurrectionary.

Read later the same day (the coordinator, after the break-it review): `stall_chance_for_law` has the same two forms, and the quoted calls store exact numbers (`"enactment_chance_for_law(law_type:<law>)"`, the `root.` form, and `root.enactment_chance_for_law(scope:x)` with a saved law type, as vanilla's `negotiation_values.txt` does). So the build reads both chances as numbers, drops the ladder, and makes ripeness also need the chance to advance to exceed the chance to stall by `te_pa_pt_margin_min` (0.10), since vanilla's own pass estimate is their difference. An enactment under way does not change another law's readings.

## Goals

1. A law petition reaches the government only when taking it up is a real option: the law would probably pass and passing it would not set off the unrest the firm fears.
2. Before that, the firm visibly works toward it, by means that work under any form of government.
3. Law petitions are rarer.

Not goals: the pledge and its deadline, the petition's sides, the tariff asks (2 and 3, which stay on the frame's twelve months and need no campaign: a tariff is set at the answer), the AI government's answer.

## The rules

All numbers are first guesses and named values (in `te_pa_politics_values.txt` or a new `te_pa_campaign_values.txt`).

### L1. The campaign

A firm that would today ask for a law (asks 1, 4, 5: its goal, its pick and everything in `te_pa_can_declare_law` except ripeness, L2, and the Connections) **campaigns** for that law instead of petitioning while the law is not ripe. The campaign is firm state: the law's table index, the month it began, and the last readings (chance, the movements found). It begins with a ledger line ("begins to campaign for <law>"), ends with one when the goal or the pick changes or the law is in force, and is cleared wherever a firm's politics are cleared.

While campaigning, at its turn and with the money rules campaign money already has (`te_pa_campaign_spend`: sizes, the Electoral Finance split, the Boldness test for secret money, the press's +25%), it does the first of these that applies:

1. **In an election campaign**: momentum, as today.
2. **Back the movement**: where a political movement of the country stands for the law (`law_enactment_stance` above neutral) with support of at least `te_pa_camp_mv_min` (0.02), it funds the largest such movement.
3. **Work against the movement**: otherwise, where a movement stands against the law with support at or above `te_pa_camp_mv_min`, it spends against the largest.
4. **Patronage**: otherwise, the interest group that stands best on its law, as today.

A firm with a press alternates 2 and 3 where both apply (the press carries its message against). This is the owner's "funding movements and/or messaging against movements opposed".

**What movement money does.** One generated country modifier a movement type, "Firms' Money: <movement>" (name is yours), carrying that type's pop-support modifier (`state_pop_support_movement_<type>_mult`: validate the exact name for every vanilla and mod movement type with `scripts/query.py modifier-search`; the mod already uses `state_pop_support_movement_labor_mult` and `_anti_slavery_mult`), positive for money behind it and negative for money against it, from **one signed total a movement type** (firms on opposite sides cancel), scaled so that `te_camp_mv_full_units` (10 units, as patronage) is ±0.25 at full. It follows the patronage family exactly: one refresh site at the quarter, the total keeping 0.8 of itself a quarter, removed below 0.05 units, a secret part held apart and taken back on exposure, an entry in the Nation tab's generator, the registered modifier types. A movement type with no support modifier gets no branch and its firms fall through to patronage.

The effect is deliberately indirect: money moves pops' support for the movement, the movement's support moves the interest groups it influences, and that moves the chance. It is slow, visible, and works under a technocracy.

### L2. Ripe: when the campaign becomes a petition

`te_pa_can_declare_law` gains ripeness for asks 1, 4 and 5. A law is ripe when both hold:

- **It would probably pass**: `enactment_chance_for_law` for it is at least `te_pa_pt_chance_min` (0.25). Read today in 1836 Britain: Free Trade 0.24, Right to Associate 0.30, Census Voting 0.30.
- **It would not backfire**: no movement stands against it (`law_enactment_stance` below neutral) with support at or above `te_pa_pt_mv_support` (0.10) and radicalism at or above `te_pa_pt_mv_radical` (first guess 0.25; read vanilla's defines for where a movement turns from agitating to revolutionary and set the line a step below it), and none that is insurrectionary at any support.

The chance and the opposition are read at the firm's turn and cached on the firm for the surfaces, but the declaration itself reads them live.

The ripeness test is the same for a player's country and an AI's. It should also raise how often an AI government keeps a law pledge; say in the report whether `te_pa_ai_withhold_law` can now be simplified, and leave it in place.

### L3. Labor Peace asks for peace

For a firm whose goal is Labor Peace (ask 5):

- **Its pick leaves out a law a strong movement opposes**: among the labor laws it could move to, it considers only those no movement stands against with support at or above `te_pa_lp_mv_support` (0.05, half the general line). With none left it has no law to campaign for and keeps to what it has: welfare, the company town, arbitration (§ The Workforce). So facing a strong labor movement it does not ask for Combination Acts; where labor is weak it may campaign for it, and petitions only when ripe.
- **#2169**: the labor pick stores its stance on the law being enacted, as the general pick stores `te_pa_g_law_enacting`, and asks only for a law it likes strictly more; it draws fairly among tied laws as the general pick does (`te_pa_gen_law_pick_open`'s reservoir draw). Add the test beside `test_a_law_is_asked_for_only_above_the_one_being_enacted`.

### L4. Rarer

A country-wide wait between law petitions: no firm declares a petition for a law (asks 1, 4, 5) within `te_pa_pt_law_gap_years` (5) of the last one's answer in that country, whoever filed it and however it was answered. Tariff asks and the other kinds are not held by it. A firm held by the wait goes on campaigning.

### L5. Visible

- **The firm's page**, under its goal beside the Watch line: "Campaigning for <law>" with the chance now and the line it waits for ("18%, petitions at 25%"), and who stands against it by movement name with a word for its mood, as hover detail. Read from the firm's cached readings, refreshed at its turn; the law's name is a link to the Politics panel as #2181's arrows are. When the country-wide wait is what holds it, say so.
- **The petition box and `te_pa.4`**: the chance to pass and the opposition, read live at the answer. The owner must be able to see that this petition is one that can be met.
- **The Politics section**: a row a movement with firms' money on it, as the interest groups have, signed, with the secret part unnamed as secret campaign money is.
- **The ledger**: begins and ends a campaign; funds a movement; spends against a movement (each rewriting the firm's newest line of the same verb and movement, as 43 and 44 do; the secret part `KNOWN 0`). Codes 180–199.
- **The law tooltip's Firms block** (#2175) is not changed.

### L6. Self-checks, tests, docs

- Self-check `law_camp_chance`: at the first turn of a campaigning firm whose law is open to its country, the chance read is above 0.05 and at most 1; and across the first ten such firms not every reading is equal. Fallback: ripeness from interest-group stances alone (the clout of the groups in government for the law less those against, the form `te_pa_ai_lean_law` already reads).
- Self-check `law_camp_mv_modifier`: a quarter after a movement modifier is first applied, a state of the country reads it (`modifier:state_pop_support_movement_<type>_mult`). Fallback: movement money becomes patronage for the interest group the movement most influences.
- Tests (`test_private_actors_petition.py`, `_politics.py`, a new `test_private_actors_campaign.py`): the gate in `te_pa_can_declare_law` for the three law asks and not the tariff asks; `target =` and no other key in every generated chance read (the silent-zero trap); the campaign's order of spends; one signed total and one refresh site a movement type; secrecy; the Labor Peace filter and #2169; the country-wide wait; teardown and resume with the rule; every generated movement modifier's type exists.
- A lesson for `docs/guides/scripting_best_practices.md`: the working form of `enactment_chance_for_law` and its silent zero.
- System doc § Politics at Home and § The Workforce; play-test items 295–309; the player guide's petition text in `03-economy.md`.

### L7. Once private ownership has ended

Added 2026-11-30 from the owner's question; the rule is the owner's, "for now" ("I think quiet for now makes sense"). Companies still exist under Command Economy and Cooperative Ownership (`te_pa_private_ownership_ended`), where a firm already spends no money on politics (`te_pa_cm_allowed`), but `te_pa_can_declare_law` had no such guard and the law table's −2 on both laws stayed after they passed, so a firm there sought A Friendly Law and asked for the law that would restore private ownership.

- **One test**: `te_pa_camp_law_allowed = { VAR }` (`te_pa_campaign_triggers.txt`) answers "may this firm campaign or petition for this law". Both law picks read it for each law they weigh, as do a campaign's start and its going on and `te_pa_can_declare_law`'s law asks.
- **The rule**: while private ownership has ended in its country, under either law, a firm neither campaigns nor petitions for a law of the economic system group or of the labor groups (`private_actors_config.LABOR_LAW_GROUPS`; generated families `te_pa_gen_law_n_econ_system` and `te_pa_gen_law_n_labor`). Its other asks stand: a trade policy, the tariffs, Antitrust Enforcement where it could apply. Since the picks leave those laws out, neither its goal's pressure nor its stake rests on them.
- **No money**: the campaign's money path already refuses there, so nothing is spent and no line is written; the page's campaign line says it presses through its Connections alone.
- A fuller model of state enterprises and cooperatives is later work.

## Left to the builder

Where the campaign's state lives and is cleared; whether the chance ladder or a direct value is used (the coordinator will say); how the movement of a law is found and named in loc (a movement's name is the country's own custom loc in places: #2181's PR notes that a party has no stable name a variable can hold, and a movement may be the same; a type's name from the generator is fine); the exact widths on the page; whether `te_pa_do_back_side` (money on the law being enacted) needs any change (it should not).
