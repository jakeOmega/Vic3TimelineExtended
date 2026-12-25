# Nationalization of Foreign Property

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Widens two things that were there before: vanilla's nationalization, which takes one building at a time (or a whole country's by a war goal), and the mod's Nationalization Question (`decolonization_events.15`), which moved no property. A country in which foreigners own much of the economy gets the Foreign Property entry, can take an industry or one owner's property, chooses what to pay, and answers for it.

## The Switch and the Files

**The switch** is the Nationalization of Foreign Property game rule (`te_nationalization_rule`, **off by default**, 2026-12-25, until it has been played), read only through `te_nz_on` (`common/scripted_triggers/te_nz_triggers.txt`), which tests for the enabled setting, so a game begun before the rule plays as it did. Off: no entry, no pulse, no event, and `.15`, the AI's strategy and the covert action read variables nothing sets. Vanilla's Nationalize button, `dp_force_nationalization` and the Question's own effects are never changed.

Files, all `te_nz_*`: triggers, `common/script_values/te_nz_values.txt` (every figure), `common/scripted_effects/te_nz_effects.txt` (its header lists every variable), buttons, messages, modifiers, on-actions, the bar, a custom loc for the industry's name, `events/te_nationalization_events.txt` and the entry `je_te_foreign_property`. `te_nz_generated_effects.txt` and `te_nz_generated_triggers.txt` come from `scripts/generators/gen_nationalization.py`: which of six industries a building belongs to, and its production methods. Tests: `test_nationalization.py`. Play-test list: `docs/testing/nationalization-playtest.md`.

## The Entry

- **Who.** An independent country, not decentralized, in which countries of minor power rank and up own 5% of GDP (`te_nz_share_open`). It stays down to 3%, and as long as a claim, a debt, an order or a guarantee is left (`te_nz_stands`, which both adds and ends it).
- **The survey** (`te_nz_survey`, yearly and after a takeover): the foreign share, the three largest owners, and for each industry the foreign levels a takeover would get and their price. The price is vanilla's own for nationalizing with compensation: `NATIONALIZATION_PER_LEVEL_COST` for each point of construction, doubled under Traditionalism and halved under a Command Economy.
- **Pressure** (`te_nz_pressure_value`, 0 to 100, the bar): the foreign share, the economic law, who is in government, radicals, Nationalism, Socialism and the decolonization era. At 60 a player's public asks for a takeover (`te_nationalization.20`, at most every eight years).

## The Takeover

Ordered in two choices, what and on what terms, and carried out a day later in the hidden `te_nationalization.90`; `.91` reads the result three days on.

| What | How it moves |
|---|---|
| One industry (`te_nz_kind` 1, `te_nz_pick` 1 to 6: oil, mines, plantations, transport, utilities, manufacturing) | Each building of it that is mostly foreign is removed and raised again at its level and on its methods, all of it the government's (`te_nz_take_b`, through Private Actors' `te_pa_gen_pz_gov_write`). A building half or more in home hands is left alone. Its staff are hired afresh |
| One owner's property (`te_nz_kind` 2, `te_nz_who`) | A `dp_force_nationalization` play against the owner, resolved in our favor in the same effect (`te_nz_transfer`), so the engine moves every level and the buildings stand as they were. Where the play can't run (either side at war or in a play, a truce), or `.91` finds the levels still theirs, the rebuild takes what the owner holds half of |

| Terms (`te_nz_terms`) | Paid, over five years, into the owners' investment pools | Infamy | Relations | Claim |
|---|---|---|---|---|
| 1 In full | all | 0 | −10 | none |
| 2 A third | a third | 3 | −30 | two thirds |
| 3 Nothing | nothing | 8 | −60 | all of it |

Five more infamy if a treaty promised the owner investment rights (`te_nz_treaty_broken`). Terms 3 need a law without `country_disable_nationalization_without_compensation_bool`, and any takeover one without `country_disable_nationalization_bool`. Lenders ask up to 20% more interest for up to five years (`te_nz_investor_distrust`). One takeover at a time: none while a claim is open or a bill unpaid, and none for five years after the last (ten for an AI).

With Private Actors on, the foreign concessions a takeover reaches end through `te_pa_cn_nationalize_close`, as they do in the Nationalization Question.

## The Quarrel

Unless paid in full, the owner that lost the most speaks for all (`te_nationalization.10`). It can let the matter go, press its claim, organize a boycott (major powers and up: `state_trade_advantage_mult` −25%, wearing off over ten years, and 50 influence of its own for five) or open a `dp_humiliation` play. The country then pays, offers half (`.12` lets the claimant answer) or refuses, in `.11` or later from the entry's buttons. Humiliated, it owes the whole claim; if the play or its war ends otherwise, the claim is void. A claim nobody settles lapses after ten years. An unpaid claimant's AI is also likelier to choose regime change in the covert actions.

**Guarantee Foreign Property** is the other way: for ten years no takeover, 10% less interest, 25 influence and better relations with the three largest owners.

## The AI

Once a year from pressure 50 up, with a chance of 15% at most (`te_nz_ai_chance`). It aims at one owner that holds a tenth of the economy and isn't on amicable terms with it, otherwise at the industry with the most at stake. A Command Economy, Council Republic or Cooperative Ownership seizes outright where the law allows it. `te_nz_hold` (ten years) puts its `nationalization_desire` between vanilla's thresholds for nationalizing and privatizing, so it doesn't sell what it took (`edited_default_strategy.txt`).

## Ordering a Takeover from Other Script

Set `te_nz_kind`, then `te_nz_pick` or `te_nz_who`, on a country where `te_nz_on` holds, and call `te_nz_order = { TERMS = 1 | 2 | 3 }`. `te_nz_quiet` leaves out the infamy, relations and public reaction when the caller has its own, as the Nationalization Question does: seizing everything takes all the largest owner holds unpaid, and the strategic sectors take the industry with the most at stake (`te_nz_pick` 0) for a third.

The 1946 companion's stand-ins (British coal, Iran's oil, Bolivia's tin, Argentina's railways) can move over with one such call each once this is on by default. Until then they stay as they are.

## Script Cost

About 100,000 tokens expanded at load on 2026-12-25 (172.06 to 172.16 million, `expansion_cost.py --deployed`). A production method list is written once a building, in the generated file, and one level writer is shared with Private Actors, so a new industry costs what its buildings' methods do.
