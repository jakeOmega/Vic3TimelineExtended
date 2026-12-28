# Nationalization of Foreign Property

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Builds on two things that were there before: vanilla's nationalization, which has no other side to it (withdraw from the investment treaty, press the button, and the owner's government never answers), and the mod's Nationalization Question (`decolonization_events.15`), which moved no property. The system moves nothing by itself. Property changes hands through vanilla's Force Nationalization play or its Nationalize button; the mod adds notice, the owner's answer, the terms, and what its government does afterward.

## The Switch and the Files

**The switch** is the Nationalization of Foreign Property game rule (`te_nationalization_rule`, **off by default**, 2026-12-25, until it has been played), read only through `te_nz_on` (`common/scripted_triggers/te_nz_triggers.txt`), which tests for the enabled setting, so a game begun before the rule plays as it did. Off: no entry, no pulse, no event, and the readers elsewhere (`decolonization_events.15` and `.19`, Private Actors' petition and pledge, the AI's strategy, the covert action) test variables nothing sets.

Files, all `te_nz_*`: triggers, `common/script_values/te_nz_values.txt` (every figure), `common/scripted_effects/te_nz_effects.txt` (its header lists every variable), buttons, messages, modifiers, on-actions, the bar, `events/te_nationalization_events.txt` and the entry `je_te_foreign_property`. Tests: `test_nationalization.py`. Play-test list: `docs/testing/nationalization-playtest.md`.

## The Entry

An independent country, not decentralized, in which foreigners own 5% of GDP (`te_nz_share_open`) gets the Foreign Property entry. It stays down to 3%, and as long as a claim, a debt, a notice, an agreement or lenders' distrust is left (the entry carries the distrust, so without it a seizure of everything would clear it at once), even for a country that has since become a subject (`te_nz_stands`, which both adds and ends it). A yearly survey ranks the three largest owners. **Pressure** (`te_nz_pressure_value`, 0 to 100, the bar) adds up the foreign share, the economic law, who is in government, radicals, Nationalism, Socialism and the decolonization era. At 60 a player's public asks for something to be done (`te_nationalization.20`, at most every eight years).

## Notice and the Owner's Answer

1. **Notice** (the entry's button and `.1`, the AI's yearly turn, or the Question's second option): one of the three largest owners holding 2% of GDP or more. Not a subject, not under a truce with us, and not a bloc member whose principle gives it investment rights here, since no treaty of the host's could end those. One matter at a time, and none while a claim is open, a bill unpaid or an agreement running. The notice itself costs 10 relations with that owner and a year of lenders' distrust, so it isn't a free look at the answer.
2. **The answer** (`.2`, to the owner's government): a fair price, a share in the profits, or a refusal. An AI owner offers the share readily only to a country whose pressure is 50 or more; below that it takes the notice for a bluff and mostly refuses.
3. **The decision** (`.3`):

| Decision | Paid over five years | Infamy | Relations | Claim |
|---|---|---|---|---|
| Accept the share (only if offered) | The owner keeps its property and pays 4% a year of the GDP it owns here, for ten years | 0 | 0 | none, and no notice to anyone while it runs |
| Full value | the construction price (below) plus 15% interest | 0 | −5 to −25 by levels, none if the owner agreed to sell | none |
| A third | a third of the price | half of the next line's | −15 to −50 | the rest |
| Nothing | nothing | 5 to 15 by the share of the economy taken | −30 to −80 | all of it |
| Withdraw the notice | | | | none, and no new notice for two years |

**The price** (owner, 2026-12-28; vanilla's £500 a construction point before): the property's construction points at the price of construction, without Development Cost Scaling, which would multiply it several times in a rich country. `te_nz_point_price` is the price the construction panel shows (`te_pa_pz_point_price`; the base price, £1,000, under direct construction) over `te_cc_scale_now`; the small-economy rule's discount stays in. `nationalization_cost` times that price over vanilla's rate (`te_nz_price_rate`) is what the property is worth, so vanilla's own modifiers still count: Traditionalism doubles it, Command Economy halves it, the investment principles and newly liberated states lower it. It is never below vanilla's rate, since the construction good is worth next to nothing in a market where nobody builds. The rate is set at the notice and kept until the bill (`te_nz_rate`), so waiting for a cheaper week gains nothing. A third and the claim are shares of the same sum: a third is £333 a point at the base price, less than vanilla's full price. The interest stays because the money comes over five years. That `nationalization_cost` is a rate a point and not a level is read from the define and the way vanilla uses it, not seen in game: the self-check `te_nz_price`.

What didn't follow: vanilla's Nationalize button, with compensation, still charges £500 a point, so where no treaty bars it, it is the cheaper way for a player.

Laissez-Faire (`country_disable_nationalization_bool`) bars every takeover, as it does vanilla's button. Five more laws, Traditionalism and Interventionism among them, bar vanilla's button from paying nothing (`country_disable_nationalization_without_compensation_bool`). Its own Force Nationalization goal doesn't ask, and a ban here would leave the quarrel out of reach until a socialist law. So the last two decisions are open under those laws at a price, a soft cap: 5 more infamy (half that for a third) and `te_nz_law_broken`, 10 less legitimacy for five years.

## The Takeover

`te_nationalization.90` ends the treaty that gives the owner's investors rights here (vanilla's `foreign_investment_rights` article bars its button and its war goal alike), for 5 infamy unless the owner agreed to sell. A day later it opens `dp_force_nationalization` and resolves it for the host in the same effect (`te_nz_run_play`), so the engine moves every level, staff, methods and companies' limits as it would after a war. A signed decree waits, asked again each month, while the host is at war, either side is in a play, or a truce stands between them. A player can withdraw it from the entry, and after two years it lapses.

`.91` reads the result three days on: the truce the play left and vanilla's `recently_won_war` mark go, and the infamy the play charged, read in the same effect that ran it (`te_nz_inf1`), is made up or given back to the table's (`te_nz_infamy_fix`), so nothing charged for anything else is ever refunded. If the play moved nothing (self-check `te_nz_transfer`), nothing is owed, only a treaty's end costs infamy, and the host rests two years. The owner has no rights left here, so vanilla's Nationalize button is open, and the notice says so.

## Vanilla's Button and War Goal

- **The Nationalize button** works as before. No on-action tells script about it, but it costs 1 relation a level with compensation (2 where the owner is a government) and three times that without. So for a player, and a law that allows it, `te_nz_watch` compares each month what the three largest owners held and how relations stood: five levels gone and relations down by 2.5 times as many, or to −100 by more than paying for them can cost, means property taken without pay, and its government claims it as it would after a decree. It looks before and after a notice, an agreement, a withdrawal and a decree too (`te_nz_look`), so none of them hides what was taken, and a claim found this way ends the matter under way. Paid nationalization by the button answers itself. What it misses: anything while a bill is unpaid, or in the rest of the month after a takeover, a claim's end or the Question, fewer than five levels in a month, a second owner in the same month, and an owner whose relations are too near −100 to tell the two apart. Vanilla caps neither fall, so a cap on what is asked (40 until 2026-12-25) claims against a player who paid for forty levels.
- **A real Force Nationalization war** settles the matter by itself, so nothing follows from it.

## The Quarrel

Unless paid in full, the owner's government gets `.10`: let the matter go, press its claim, organize a boycott (`state_trade_advantage_mult` up to −25% by the claimant's rank, weaker each month until the claim lapses, at 50 influence of its own for five years or until the claim ends, one boycott at a time) or, unless bound by Renunciation of War, open a `dp_humiliation` play. The host pays, offers half (`.12`) or refuses in `.11`, or pays later from the entry. Humiliated, it owes the whole claim; if the play or its war ends otherwise, the claim is void. An open claim keeps lenders' distrust (`te_nz_investor_distrust`, up to 20% more interest) from fading, comes back to the claimant after three and six years, and lapses after ten. A claimant that becomes a subject leaves its claim to its overlord, its boycott included, which then costs nobody influence (`te_nz_month` drops `te_nz_boycott_kept` from whoever has no claim with a boycott left), and one overthrown by a revolution leaves it, like what it is owed, to the winner (`te_nz_repair_after_civil_war`); a host's winner keeps its debts and claims, but a notice or decree under way lapses. An unpaid claimant's AI is also likelier to choose regime change in the covert actions.

**One quarrel over one taking.** The play a decree opens is no attack to the [organizations](organizations.md) (`te_nz_is_decree_play`), so the host keeps the seats it shares with the owner and nobody is called against it. `te_nz_quarrel_with` is read by the systems that answered a nationalization before: The Crisis (`decolonization_events.19`) doesn't come from that owner, its firms don't petition for protection (`te_pa_pr_nat_petition`), and a pledge to protect a concession waits while the claim is open, its deadline included, and is honored once the claim is paid (`te_pa_gp_avenge_month`). A takeover ends the concessions of that owner's firms only.

## The AI

A host gives notice once a year at most, from pressure 50 up, with a chance of 20% at most, half as much against an owner it is on friendly terms with (`te_nz_ai_chance`; raised on 2026-12-25, after a ten-year game with one notice and no takeover), and rests ten years after a takeover. It decides in `.3` by weight: a share first, full value or a third only where a month's payment is under 15% of its income (as it pays a claim), a third of the price more often when the owner would sell and the full price is out of reach, seizure mostly under a Command Economy, Council Republic or Cooperative Ownership. `te_nz_hold` (ten years) puts its `nationalization_desire` between vanilla's thresholds for nationalizing and privatizing, so it doesn't sell what it took, nor buy out the railways, whose own desire is 0.5 (`edited_default_strategy.txt`).

As a claimant (`.10`), it organizes no boycott without 50 influence to spare, since a country short of influence leaves its organizations, and sends no ultimatum to a country it shares an organization with (`te_nz_shares_seat`), which would expel it. An ultimatum is half as likely against a member of a defense organization.

## Ordering a Takeover from Other Script

Set `te_nz_who` on a country where `te_nz_on` holds and call `te_nz_order = { TERMS = 1 | 2 | 3 }` (full value, a third, nothing), or `te_nz_give_notice = { OWNER = <country> }` to start with the talks. `te_nz_quiet` leaves out the infamy, relations and public reaction when the caller has its own, as the Nationalization Question does: its first option decrees the largest owner's property unpaid, its second gives that owner notice.

The 1946 companion's stand-ins for Iran's oil and Argentina's railways, both mostly British property, can move over with one such call each once this is on by default. Britain's coal and Bolivia's tin can't: the first was domestic property and the second one industry, and this system takes all that one country owns.

## What Was Left Out

The first version could take a whole industry by removing and rebuilding each building. A review dropped it (2026-12-25): it took home investors' and third countries' shares with it, could close a foreign company by taking its last levels, and was nine tenths of the script's load. Vanilla's own button takes chosen buildings once the treaty is gone. A second review (2026-12-25) asked for the share in the profits to come from the owner's investment pool: nothing in the engine's docs says that `add_investment_pool` takes a negative sum, so it still comes from the treasury, and pauses while the owner is in default. A Guarantee Foreign Property button went too, as a free bonus beside vanilla's investment rights treaty.
