# Power Bloc Identities: Play-Test List

What only the running game can show for the Creditors' Consortium and the Research Commons
(design: `docs/superpowers/specs/2026-11-16-power-bloc-identities-design.md`). Nothing here gates a merge;
the play-test before a release works through it. Each self-check prints one `TE_SELF_CHECK OK|BROKEN <name>`
line to `debug.log` once a game; the fallback for each is in its table.

## Diplomatic Framework

System: `docs/systems/mod_systems/power_blocs.md` § "Diplomatic Framework". A long AI run prints one
`TE_DIPLOMATIC_FRAMEWORK census` line a year for each union, with every cohesion term.

| # | Check | How | Expected |
|---|---|---|---|
| DF1 | AI members stay and AI leaders keep them | The census lines of a long run | Members don't fall away year after year at a cohesion of 20 to 40. If they do, raise `te_df_ai_belongs` |
| DF3 | AI countries change blocs, but seldom | Who sits in which bloc at the start and end of a long run | A few leave failing or hostile blocs and hardly any leave a strong one. If nobody ever moves, lower the `te_tie_*` weights |
| DF2 | AI unions grow, but not without end | The same lines | A few entries a decade among neighbors. If none, lower `te_df_consent_share` or raise `te_df_opinion_base`; if a union takes in a continent in ten years, raise the weight of `te_df_pace` |
| DF3 | The threat rises and fades | `threat=` in the lines around a great power's war | Up within a month of a war on a member's border, gone about five years after it |

### Self-checks

| Self-check | OK means | BROKEN means | Fallback |
|---|---|---|---|
| `df_tenure` | `tenure_in_current_power_bloc_years` reads as a value: a leader of a year or more reads at least 1 | It reads 0, so years together add nothing | Build `te_df_member_years` from comparisons, one `if` for each three years |
| `df_standing` | The bloc stands a month after its leader fell below major power | The bloc was gone within the month, so the rule isn't read as expected (void if the leader dissolved it) | None in script: say in the identity's text that the leader's rank decides |
| `tie_leaving` | `can_leave_power_bloc` is no above a Leverage Advantage of 30 in vanilla's blocs and yes at 30 or below | It doesn't follow the leverage, so a union's invitation is barred or open for the wrong members | In `te_tie_not_held`, compare `te_tie_leverage <= 30` instead |

## Creditors' Consortium

System: `docs/systems/mod_systems/power_blocs.md` § "Creditors' Consortium". Script: `te_creditors_consortium_*.txt`.
The console event `event te_debug_cc.1`, as a member or the leader, reads out the country's place in the consortium; its
option b sends the default call to the leader as if the member had defaulted, and option c runs a Development Lending
pulse. Play under the Banking System game rule set to Enabled (the Full monetary layer); the identity is hidden otherwise.

| # | Check | How | Expected |
|---|---|---|---|
| CC2 | The identity hides with the rule | Switch the Banking System rule to Simplified mid-game | No new bloc can pick it; an existing consortium keeps its name, and no member's guarantee shows in its premium breakdown |
| CC10 | Development Lending | A consortium with the group and members on both sides of the bloc's GDP per head; `te_debug_cc.1` option c | The richer members' investment pools fall and the poorer ones' rise by the same total; from tier II the poorer members carry the Development Lending construction modifier; the bloc's cohesion target carries the principle's +5 to +40 (rising toward it about a point a week) and the leader's influence the principle's +10% to +30%; inviting an AI country below the bloc's GDP per head shows "Its richer members would invest in us" at +5 a tier in the acceptance breakdown, and so does a join treaty proposed to one |
| CC15 | Overlords still impose laws | An AI overlord with a puppet or dominion that lacks its economic system, trade or tax law, with no consortium anywhere near; watch a few years | The AI overlord imposes those laws as often as before the consortium: the new `ai_impose_chance` blocks on the 15 laws are 0 outside the consortium case, which assumes a law with no `ai_impose_chance` was never imposed by the AI (vanilla's own on Cooperative Ownership and Command Economy start at `value = 0` too). If overlords stop imposing them, the blocks need vanilla's default weight outside the consortium |

### Self-checks

| Self-check | Engine fact (spec § 11) | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `cc_receivership_treaty` | 1: `create_treaty` with `debt_receivership` enters into force without a war and runs its `on_entry_into_force` | The member is the source of an in-force `debt_receivership` three days after it accepted | No such article: the treaty was not made in force | Already shipped: the check sets the receivership directly (`te_cred_set_direct_receivership`), which the monetary discovery honors with the article's conditions and exit ramp. If BROKEN, make that the only path |
| `cc_monopoly_treaty` | 3: `create_treaty` carries `acquire_monopoly_for_company` with a company and a building type chosen by script | At least one such article with the member as source is in force three days on, for a member that held none before the rescue | None is | The leader asks for monopolies in the treaty screen; drop `te_cred_demand_monopolies` and give the member's AI an acceptance bonus for its receiver's monopoly requests |
| `cc_company_order` | `ordered_company` with `order_by = prosperity` walks every company of a country, the most prosperous first (vanilla never uses the iterator) | It walked as many companies as `every_company` and the first is more prosperous than the last. Logged at the first rescue that demands monopolies from a leader whose first and last companies differ in prosperity | It walked fewer companies, or the least prosperous first | Already shipped for the first case: that rescue picks over `every_company` (`te_cred_mono_unordered`), so only ties between two companies of one industry go the engine's way. If BROKEN, drop the `ordered_company` branch of `te_cred_walk_companies` |
| `cc_adjustment_imposition` | 2: a `can_impose` added to a vanilla law by `INJECT` makes the engine grant the imposition | `has_law_imposition_rights` holds for at least one law the leader has and the member, in its receivership with the adjustment term and not its subject, lacks | It holds for none | `start_enactment` of one of the leader's laws from the rescue (an option per law group in `te_cc.2`'s acceptance). Until 2026-11-19 the check wrote the trigger's field as `type =` (the engine docs' example), which the engine refuses at load (`law_type: field not set`, 16 lines): a verdict logged before that build is void |
| `cc_dl_bloc_gdppc` | The members' GDP is read inside `power_bloc ?= { every_power_bloc_member = { … } }` through a one-line script value (`te_cred_dl_member_gdp`). Written as `add = gdp` there, the engine refused the link at load (`Invalid scope types for event target link, link: gdp`, 2026-11-19), so the bloc's GDP per head read 0 and no member could receive | Logged once a game at a Development Lending leader's first monthly pulse: the bloc's GDP per head is above 0 | It is 0: the read still gives nothing, so every member counts as above the bloc's average and Development Lending moves no money | Sum the GDP in the pulse's effect walk instead (`root = { change_variable = { name = … add = scope:te_cred_dl_m.te_cred_dl_member_gdp } }`, as the population sum already is) |

## Research Commons

System doc: `docs/systems/mod_systems/power_blocs.md` § Research Commons. To set one up fast: a country with
Intergovernmental Organizations and the Ministry of Science law (Nuclear Weapons) that leads a power bloc, switched to the
Research Commons, with two or three members invited, at least one of them well behind in technology.

| # | Check | Expect | If not |
|---|---|---|---|
| 3 | **Technology spread at −1000% research speed** (§ 11 fact 5, no self-check: script can't read spread progress) | A member's spread still advances technologies (the research screen's spread figure, or a technology arriving by spread within a few years) | Smaller penalty (−0.9) on `non_leader_modifier`, or none and a larger contribution share; owner's call |
| 10 | **Cohesion reads the leader's share** (§ 11 fact 8, no self-check) | The bloc's cohesion breakdown carries the leader's-share line ("Leader's share of the bloc's innovation"), not 0; it rises when the leader builds universities and doesn't fall when the leader raises its own Space Race or nuclear funding | Fallback: a unit static modifier on `power_bloc_cohesion_add`, added to the bloc by the leader's pulse with `multiplier` from `te_rc_leader_share` (spec § 11 fact 8's fallback) |
| 12a | The leader dissolves the bloc, or the leader is annexed | No former member gets Institutes Left Behind; the entries end within days | `te_rc_has_left_commons` (the former leader no longer leads a Commons, or no longer exists) |
| 13 | A member's revolution wins and leaves the bloc, which still stands | The new country carries Institutes Left Behind from its first monthly pulse (rebuilt from `te_rc_member` and `te_rc_leader`, which it inherits) | the pulse's backstop in `te_rc_monthly_country` |
| 20 | The AI | AI leaders with Intelligentsia in government or a high Ministry of Science pick it now and then; small countries far behind accept invitations; great powers mostly decline | the identity's `ai_weight`, `ai_power_bloc_identity_score(_treaties)` in `modified.txt` |

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … rc_contribution_lands` | once a game, at a Commons leader's monthly pulse, on the first member that has paid at least 10 a week for two months | the member's add lines (`adds`) read about a third of its contribution (`ratio` 0.1 to 0.8; 0.33 expected): the entry's declaration lands once, `modifier:country_weekly_innovation_add` reads as a value, and the contribution is computed from the gross with itself added back (the fixed point, `te_research_commons_values.txt`) | `ratio` 1.33 or more: the declaration never lands, so members pay nothing and the leader's pool is unpaid. Below 0: it lands twice. `adds=0`: the modifier read gives nothing, and the contribution decays a quarter a month | not landing: move the three modifiers to the dynamic-modifier pattern, removed and re-added by `te_rc_leader_pulse` with `multiplier = var:te_rc_contributed` (each member) and the pool sum (the leader) for two months, and drop the entry's three `scaling_modifiers_while_active`; the fixed point is unchanged. Read giving 0: band the add lines with trigger comparisons, as `nuclear_exchange_values.txt` does (§ 11 fact 4's fallback) |
| `TE_SELF_CHECK … rc_grant_lands` | once a game, at the pass after one that granted a member ten or more technologies (a newcomer's first pulse, usually) | the next pass gave that member fewer than half as many (`next` against `first`): `add_technology_researched` grants land, in the ladder's prerequisite order (§ 11 fact 6) | as many again: the grants don't land, or the engine refuses some for missing prerequisites; `error.log` names the effect if it refuses | if prerequisites are the cause, check `gen_research_commons_sync.py`'s order against the technology files (a missing prerequisite edge); if grants don't land at all, the sharing can't work as built: give members `country_tech_spread_mult` scaled by the bloc's technology gap instead (owner's call) |
| `TE_SELF_CHECK … rc_grant_hook` | once a game, once 20 grants have been made in any Commons | `fired=inside`: `on_acquired_technology` fires inside the grant, while `te_rc_granting` is set, so the headline, Cultural Hegemony's world first and agricultural diffusion skip it. `fired=never`: it doesn't fire for a scripted grant, and there is nothing to guard (§ 11 fact 7) | `fired=after`: it fires after the effect, when the guard is gone, so a grant can post a headline, count as a world first, and run the ladder once more per grant (a newcomer's 200 grants: 200 extra passes) | make the guard a timed variable (`set_variable = { name = te_rc_granting days = 1 }` in `te_rc_grant`, no `remove_variable`), which also skips a country's genuine discoveries for that day |
| `TE_SELF_CHECK … rc_entry_add` | once a game, at the leader's pulse a month after it added the entry to a member that lacked it | the entry is running | `add_journal_entry` didn't take, or the entry ended at once (its invalid outcome read true): the member pays nothing | read the outcome's trigger (`te_rc_in_commons`) for that member; if the entry can't be added, the dynamic-modifier pattern above carries the transfer without it |

## Regime principles (2026-12-18)

System doc: `docs/systems/mod_systems/power_blocs.md` § Regime principles. To set one up fast: lead a bloc, adopt
the regime group the picker offers, then change Governance Principles (or the laws your model reads) by console and
wait a month.

- A leader that becomes Mixed / Other keeps its group and can still upgrade it.
- A revolution that changes the leader's model swaps the principle within a month of its end.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … regime_principle_swap` | once a game, at a bloc leader's monthly pulse a month after its first swap, if its model has not changed again | the bloc holds its leader's family's group: `add_principle` after `remove_principle` in one effect takes | it doesn't: the add didn't take, and the bloc lost its regime principle | add the new principle from a pulse a day later (mark the bloc with the family and tier owed), or drop the swap and only close the old group's upgrades |

