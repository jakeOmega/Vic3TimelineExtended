# Power Bloc Identities: Play-Test List

What only the running game can show for the Creditors' Consortium and the Research Commons
(design: `docs/superpowers/specs/2026-11-16-power-bloc-identities-design.md`). Nothing here gates a merge;
the play-test before a release works through it. Each self-check prints one `TE_SELF_CHECK OK|BROKEN <name>`
line to `debug.log` once a game; the fallback for each is in its table.

## Creditors' Consortium

System: `docs/systems/mod_systems/power_blocs.md` § "Creditors' Consortium". Script: `te_creditors_consortium_*.txt`.
The console event `event te_debug_cc.1`, as a member or the leader, reads out the country's place in the consortium; its
option b sends the default call to the leader as if the member had defaulted, and option c runs a Development Lending
pulse. Play under the Banking System game rule set to Enabled (the Full monetary layer); the identity is hidden otherwise.

| # | Check | How | Expected |
|---|---|---|---|
| CC1 | The identity shows and founds | Found a bloc as a country with a National Bank, no Command Economy, not in default | Creditors' Consortium is offered, with the Trade League icon as a placeholder; a country without a National Bank sees it greyed with the founder line |
| CC2 | The identity hides with the rule | Switch the Banking System rule to Simplified mid-game | No new bloc can pick it; an existing consortium keeps its name, and no member's guarantee shows in its premium breakdown |
| CC3 | The standing guarantee | A member with debt, in the Banking tab's premium breakdown | A Monetary Arrangements line cuts its premium; the leader's own premium rises by a share of it |
| CC4 | The default call | `te_debug_cc.1` option b as a member, or a member's real default | The leader gets "A Member Defaults" with the options its Conditionality tier allows, each listing the terms. A bloc without Conditionality gets one-term options, and its concessions line names no monopoly. With Conditionality every option spends all the bloc's terms (2 to 4): concessions alone, or adjustment or privatization or both with concessions for the rest, and each concessions line gives the tier's monopolies times the terms spent on them |
| CC4a | The monopolies picked | Accept a rescue with two or more terms on concessions, as a leader with several companies; read the member's treaties | The monopolies are over the building types the member has most levels of, among those the leader's companies work in; no building type twice; where two of the leader's companies share a type, the more prosperous has it |
| CC5 | The member's answer | Rescue from the leader | The member gets "The Consortium's Terms"; Accept moves the money (both treasuries) and makes the treaties in the diplomacy panel; the leader gets "Our Terms Are Accepted" |
| CC6 | A refusal by the leader | Refuse in `te_cc.1` | The bloc loses 20 cohesion at once, the leader carries the Reneged modifier, no member's premium shows the guarantee for five years, and the member gets "Our Bloc Leaves Us to Our Creditors" |
| CC7 | A refusal by the member | Refuse in `te_cc.2` as a player member | It stays in default; it may leave the bloc at once whatever the leverage; no guarantee for ten years, also after rejoining |
| CC8 | Structural adjustment | After a rescue with the adjustment term, as the leader, open the member's diplomacy actions | Impose Law offers the leader's economic system, trade policy and tax laws the member lacks; it stops once the receivership ends |
| CC9 | The receivership's exit | A member in receivership that recovers | It ends after the months the tier gives (12 to 36) out of default with debt under a quarter of the ceiling; the remittance stops |
| CC10 | Development Lending | A consortium with the group and members on both sides of the bloc's GDP per head; `te_debug_cc.1` option c | The richer members' investment pools fall and the poorer ones' rise by the same total; from tier II the poorer members carry the Development Lending construction modifier; the bloc's cohesion target carries the principle's +5 to +40 (rising toward it about a point a week) and the leader's influence the principle's +10% to +30%; inviting an AI country below the bloc's GDP per head shows "Its richer members would invest in us" at +5 a tier in the acceptance breakdown, and so does a join treaty proposed to one |
| CC11 | The law locks | As a consortium's leader, open the law panel | Command Economy and abolishing the National Bank are greyed with "We do not lead a Creditors' Consortium" |
| CC12 | The Debt Conference | Convene a summit as the leader | Option p, "Hold a conference on the members' debts", gives every member the summit modifier; the members get the communiqué |
| CC13 | Can't leave in receivership | As a member in the leader's receivership, try to leave; then accept a rescue and try at once, before the next day | Greyed both times with the receivership line, the second before the receivership shows in the Banking tab |
| CC14 | Subjugation | As the leader, Subjugate a member in your receivership | The Subjugate tooltip shows the Creditors' Consortium line at +0.40 |
| CC15 | Overlords still impose laws | An AI overlord with a puppet or dominion that lacks its economic system, trade or tax law, with no consortium anywhere near; watch a few years | The AI overlord imposes those laws as often as before the consortium: the new `ai_impose_chance` blocks on the 15 laws are 0 outside the consortium case, which assumes a law with no `ai_impose_chance` was never imposed by the AI (vanilla's own on Cooperative Ownership and Command Economy start at `value = 0` too). If overlords stop imposing them, the blocks need vanilla's default weight outside the consortium |
| CC16 | Ending a treaty-less receivership | A member holding the direct receivership (`te_debug_cc.1` reads it), five years on | The decision "End the Consortium's Receivership" shows from the start, greyed with the five-year line until then; taking it ends the remittance and the leader's right to impose laws next month |
| CC17 | The statue | Build two statues as a member, the Creditors' Consortium method in each | Each gives +3 prestige and +10% capitalists' investment pool efficiency in its own state; no risk premium line in the Banking tab's breakdown (the headquarters' Clearing House keeps its −0.5 points) |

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
| 1 | The identity in the bloc screen | Offered once the leader has Intergovernmental Organizations; can't be chosen without the Ministry of Science law | `identity_research_commons`'s `visible` / `possible` |
| 2 | A member's research | Its research speed reads −1000% (the identity's non-leader line); the leader's is unchanged | `non_leader_modifier` in 1.15 (members other than the leader) |
| 3 | **Technology spread at −1000% research speed** (§ 11 fact 5, no self-check: script can't read spread progress) | A member's spread still advances technologies (the research screen's spread figure, or a technology arriving by spread within a few years) | Smaller penalty (−0.9) on `non_leader_modifier`, or none and a larger contribution share; owner's call |
| 4 | The Research Commons journal entry | Every member and the leader hold it within a month of the switch or of joining; a member's line gives what it sends and its weekly innovation before multipliers, the leader's the pool, the cap rise and its share | `TE_SELF_CHECK … rc_entry_add` below |
| 5 | A member's innovation tooltip, the second month | A "Research Commons: Contribution" line of 75% of the add lines before it; what's left is a quarter of them | `rc_contribution_lands` below |
| 6 | The leader's innovation tooltip | "Members' Research" equal to the members' contributions summed, and the cap up by a tenth of it, an eighth with a fully staffed Joint Research Institute | the pool reads `te_rc_bloc_pool_sum`; check each member's entry is active |
| 7 | A newcomer behind in technology | At the leader's next monthly pulse it holds every technology any member holds; anything it alone knew reaches the others too | `rc_grant_lands` below |
| 8 | The leader researches a technology | Every member holds it the same day | `te_rc_on_acquired`; the monthly ladder still shares it within a month |
| 9 | Grants are not discoveries | No "first to research" headline or Cultural Hegemony world-first credit for a member that was granted a technology | `rc_grant_hook` below |
| 10 | **Cohesion reads the leader's share** (§ 11 fact 8, no self-check) | The bloc's cohesion breakdown carries the leader's-share line ("Leader's share of the bloc's innovation"), not 0; it rises when the leader builds universities and doesn't fall when the leader raises its own Space Race or nuclear funding | Fallback: a unit static modifier on `power_bloc_cohesion_add`, added to the bloc by the leader's pulse with `multiplier` from `te_rc_leader_share` (spec § 11 fact 8's fallback) |
| 11 | Leaving | A member can leave only once the bloc's leverage advantage over it is 10 or less; on leaving, Institutes Left Behind reads −50% research speed (one copy, not two, in the modifier list) and falls to nothing over ten years; joining any Commons again ends it at that leader's next monthly pulse | `te_rc_entry_ended`, `te_rc_detect_leaver`, `te_rc_ilb_refresh`, `te_rc_ilb_new` |
| 12 | The bloc changes identity | No member gets Institutes Left Behind; the entries end within days | `te_rc_has_left_commons` (the former leader no longer leads a Commons) |
| 12a | The leader dissolves the bloc, or the leader is annexed | No former member gets Institutes Left Behind; the entries end within days | `te_rc_has_left_commons` (the former leader no longer leads a Commons, or no longer exists) |
| 13 | A member's revolution wins and leaves the bloc, which still stands | The new country carries Institutes Left Behind from its first monthly pulse (rebuilt from `te_rc_member` and `te_rc_leader`, which it inherits) | the pulse's backstop in `te_rc_monthly_country` |
| 14 | The leader's laws | No Ministry of Science can't be enacted while it leads a Commons, with the tooltip naming the identity | `law_no_ministry_of_science`'s `can_enact` |
| 15 | Technology Controls I | Modernization Aid and Extensive Modernization Aid can't be proposed to a country outside the bloc (greyed, with the Technology Controls line); to a member they can | the two articles' `possible` |
| 16 | Technology Controls III | The leader's diplomatic actions list Technology Embargo; once placed, the target shows the Technology Embargo modifier with a spread cut of (bloc share of world innovation × 50), at most 50%, refreshed each month, and loses it the day the pact ends, or at the next refresh if it joins the bloc; another Commons' embargo on the leader doesn't stop the leader placing its own; in an era-7 or later game the target's technology spread falls by the cut with its Global Technological Development line counted in, not the base alone (if the base alone, the embargo fades in late eras: cut research speed beside spread) | `te_rc_embargo_refresh`, the pact's `monthly_effect` |
| 17 | Scientific Congress at a summit | Option `q` for a Commons leader; every member, the leader included, gets +10% weekly innovation for ten years and members get the communiqué | `te_pb_summit.1` option q, `te_pb_summit.2`'s `d_science` |
| 18 | Statue and headquarters | The statue's Research Commons method and the headquarters' Joint Research Institute appear once the identity is chosen; the statue lifts university throughput 10% in its own state only, and the institute's tooltip reads "Members’ Research on the Innovation Cap +2.5%", which the leader's Joint Laboratories cap line follows (a half-staffed institute, half of it) | `unlocking_identity` on both methods |
| 19 | Performance | No visible stutter on the 1st of the month or when the leader finishes a technology, with five or more members (a pass is 738 member checks, about 369 × N member reads), nor the day a newcomer far behind is given its technologies (one census and one arable-land refresh per member that received any, not one per technology) | move the on-acquired pass to the pulse only (drop `te_rc_on_acquired`'s call), or run the ladder quarterly |
| 20 | The AI | AI leaders with Intelligentsia in government or a high Ministry of Science pick it now and then; small countries far behind accept invitations; great powers mostly decline | the identity's `ai_weight`, `ai_power_bloc_identity_score(_treaties)` in `modified.txt` |
| 21 | Programs on pooled innovation (spec § 6.2) | Watch whether the leader's Space Race and nuclear funding grow out of proportion on the pool | owner's call on the cap share or a program penalty |

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … rc_contribution_lands` | once a game, at a Commons leader's monthly pulse, on the first member that has paid at least 10 a week for two months | the member's add lines (`adds`) read about a third of its contribution (`ratio` 0.1 to 0.8; 0.33 expected): the entry's declaration lands once, `modifier:country_weekly_innovation_add` reads as a value, and the contribution is computed from the gross with itself added back (the fixed point, `te_research_commons_values.txt`) | `ratio` 1.33 or more: the declaration never lands, so members pay nothing and the leader's pool is unpaid. Below 0: it lands twice. `adds=0`: the modifier read gives nothing, and the contribution decays a quarter a month | not landing: move the three modifiers to the dynamic-modifier pattern, removed and re-added by `te_rc_leader_pulse` with `multiplier = var:te_rc_contributed` (each member) and the pool sum (the leader) for two months, and drop the entry's three `scaling_modifiers_while_active`; the fixed point is unchanged. Read giving 0: band the add lines with trigger comparisons, as `nuclear_exchange_values.txt` does (§ 11 fact 4's fallback) |
| `TE_SELF_CHECK … rc_grant_lands` | once a game, at the pass after one that granted a member ten or more technologies (a newcomer's first pulse, usually) | the next pass gave that member fewer than half as many (`next` against `first`): `add_technology_researched` grants land, in the ladder's prerequisite order (§ 11 fact 6) | as many again: the grants don't land, or the engine refuses some for missing prerequisites; `error.log` names the effect if it refuses | if prerequisites are the cause, check `gen_research_commons_sync.py`'s order against the technology files (a missing prerequisite edge); if grants don't land at all, the sharing can't work as built: give members `country_tech_spread_mult` scaled by the bloc's technology gap instead (owner's call) |
| `TE_SELF_CHECK … rc_grant_hook` | once a game, once 20 grants have been made in any Commons | `fired=inside`: `on_acquired_technology` fires inside the grant, while `te_rc_granting` is set, so the headline, Cultural Hegemony's world first and agricultural diffusion skip it. `fired=never`: it doesn't fire for a scripted grant, and there is nothing to guard (§ 11 fact 7) | `fired=after`: it fires after the effect, when the guard is gone, so a grant can post a headline, count as a world first, and run the ladder once more per grant (a newcomer's 200 grants: 200 extra passes) | make the guard a timed variable (`set_variable = { name = te_rc_granting days = 1 }` in `te_rc_grant`, no `remove_variable`), which also skips a country's genuine discoveries for that day |
| `TE_SELF_CHECK … rc_entry_add` | once a game, at the leader's pulse a month after it added the entry to a member that lacked it | the entry is running | `add_journal_entry` didn't take, or the entry ended at once (its invalid outcome read true): the member pays nothing | read the outcome's trigger (`te_rc_in_commons`) for that member; if the entry can't be added, the dynamic-modifier pattern above carries the transfer without it |

## Diplomatic Framework: invitations weigh relations (2026-11-18, #1863)

The identity's term in the AI's invitation score read `scope:source_country`, which the invite action never sets, so it
never paid. It now reads the inviter (`scope:actor`) in `ai_power_bloc_identity_score`, and the bloc's side
(`scope:target_country`) in the join treaty's `ai_power_bloc_identity_score_treaties`, which had no term at all.
`test_pb_identity_ai_scores.py` holds every identity branch to its value's scope.

| # | Check | Expect | If not |
|---|---|---|---|
| 1 | Invite an AI country into a Diplomatic Framework bloc you lead | The acceptance breakdown has a "Diplomatic Relations" line of 10 plus its relations with you: about 60 at relations 50, −40 at −50 | No line: the identity test fails (the bloc is read in the wrong scope). A line of 10 alone: `"relations(scope:actor)"` reads nothing as a value there; use `scope:actor.relations:root` |
| 2 | Propose the join treaty to the same country | The treaty's acceptance breakdown has the same "Diplomatic Relations" line | As above, with `scope:target_country` |

## Statue defaults for the mod's three identities (2026-11-19, #1916)

Vanilla's statue pieces list the identities each is a default for, which the AI's random statue draws from, and name
only vanilla's six. Each mod identity now takes the pieces of its nearest vanilla identity (owner): the Creditors'
Consortium the Trade League's (globe and octopus heroes, pedestals 1 and 2), the Research Commons the Cultural
identity's (armillary, dancing lady and globe, pedestal 6), Diplomatic Framework the Military Treaty Organization's
(pointing man and prancing horse, pedestals 3 and 4). The two files under `gfx/map/power_block_statues/` INJECT the
mod identities into those pieces' lists. Whether this database takes `INJECT`, and whether an injected list adds to
vanilla's, is unread: the 1.12 digest's list names five `gfx/map` databases, not this one. The engine's own load lines
answer it at the next launch, and the log triage reports them (their registry entries were removed).

| # | Check | Expect | If not |
|---|---|---|---|
| 1 | The first launch's log (`log_triage.py`, Untagged) | None of the six `Identity 'identity_creditors_consortium' / 'identity_research_commons' / 'identity_diplomatic' is not default for any hero!` (and pedestal) lines, and no line naming `te_statue_hero_defaults.txt` or `te_statue_pedestal_defaults.txt` | The six lines and a line naming a file: the database takes no `INJECT`; add mod pieces in files of their own that reuse vanilla's entities (issue #1916, option 2). The six lines gone but `Identity 'identity_trade_league'` (or another vanilla identity) now logged: the INJECT replaced vanilla's list; restate vanilla's identities in each INJECT |
| 2 | An AI bloc of each mod identity founded in play: open its statue (power bloc panel) | A statue drawn from its pieces above, e.g. a globe or an octopus on pedestal 1 or 2 for a Consortium | Another piece: the AI draws from more than the default list |

## Vassalization IV and V: Peaceful Integration for every member (2026-11-23)

Peaceful Integration (`annex_subject_peaceful`, `extra_diplo_actions.txt`) was open only to the bloc leader. Tiers IV
and V now put `country_can_peacefully_annex_subjects_bool` in `member_modifier`, and the action reads it on the
annexing country, so any member can integrate its own puppet or colony. The engine fact this rests on: a principle's
`member_modifier` reaches the leader as well as the other members, as vanilla's Vassalization I–III already assume.

| # | Check | Expect | If not |
|---|---|---|---|
| 1 | As a member that isn't the leader, in a bloc with Vassalization IV, with a puppet under 25 liberty desire, cordial relations and under a tenth of your GDP: open the puppet's diplomatic actions | Peaceful Integration is offered and annexes it | Greyed or missing: read `modifier:country_can_peacefully_annex_subjects_bool` on the member in the console; if it is 0, the principle's block isn't reaching it |
| 2 | The same as the leader | Peaceful Integration is still offered | Missing for the leader alone: `member_modifier` doesn't reach the leader; put the flag in `leader_modifier` as well |
| 3 | Hover Vassalization IV in the principle picker | "Can Peacefully Annex Subjects" under All Bloc Members, and no "Leader Can Peacefully Annex Subjects" line under Power Bloc | The raw key: the loc moved files (`organize_loc.py`); check `te_miscellaneous_l_english.yml` |
| 4 | Leave the bloc as that member | Peaceful Integration is no longer offered | Still offered: the flag outlives membership |

## Regime principles (2026-12-18)

System doc: `docs/systems/mod_systems/power_blocs.md` § Regime principles. To set one up fast: lead a bloc, adopt
the regime group the picker offers, then change Governance Principles (or the laws your model reads) by console and
wait a month.

- The picker offers only the group of the leader's political model, and the other seven show the requirement line.
- A month after the leader's model changes family, the bloc holds the new family's group at the same tier, the slot
  count is unchanged and the leader has the notification.
- A leader that becomes Mixed / Other keeps its group and can still upgrade it.
- A revolution that changes the leader's model swaps the principle within a month of its end.

### Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … regime_principle_swap` | once a game, at a bloc leader's monthly pulse a month after its first swap, if its model has not changed again | the bloc holds its leader's family's group: `add_principle` after `remove_principle` in one effect takes | it doesn't: the add didn't take, and the bloc lost its regime principle | add the new principle from a pulse a day later (mark the bloc with the family and tier owed), or drop the swap and only close the old group's upgrades |

