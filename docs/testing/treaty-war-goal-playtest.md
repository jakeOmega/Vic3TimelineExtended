# Treaty war goal play-test checklist

What the next play-test should look at in war goals that enforce a treaty article (2026-11-08). In-game checks do not
gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds
what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the
commit that fixed it.

Nothing here can be read from script, so there is no self-check line.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **A quick case.** Any play in which the AI presses an enforce goal: an 1860s great-power war draws in subjects and
  unrecognized minors, which the AI picks goals against. As a player, open a play against an Agrarian or Traditionalist
  country while running Laissez-Faire or Interventionism, research Stock Exchange, and add Enforce Privatization.

## AI demand weights for the other enforceable articles (2026-11-08)

Privatization's fix, extended: every enforceable article now gives the AI a weight that is 0 where the demand buys
nothing, read by `proposal_weight` and `wargoal_score_multiplier`, or carries a reviewed exemption
(`docs/systems/mod_systems/treaties.md`, "AI demand weights", lists each with its test). An article that names a company
or state reads the chosen one (`scope:article.input_company` / `.input_state`) and, with none bound, asks whether any of
the source's would do. Forced Disarmament, Free Port Concession and Emissions Reduction are then weighted by the source's
GDP rank, as Privatization is (`treaty_ai_demand_economy_factor`), so the "GDP rank reads" check above covers
them too. Minority Protection's protector bloc, Religious Mission Rights' missionary bloc and Excavation
Concession's Romanticism test moved into `possible`, and Seize Company's company list leaves out any type the receiver
already has (`company_valid_trigger`).

| Check | Expect | If it fails |
|---|---|---|
| **No empty demands.** Watch AI plays and wars for a while (observer, or a save where great powers fight), and hover each enforce goal. | No Forced Disarmament of a country with under 10 battalions and flotillas and no arms industry; no Free Port Concession in a state without a port or in the demander's own market; no Religious Mission Rights in a state of the missionary's faith; no Minority Protection where the protector's people and faith aren't discriminated; no Seize or Disband Company of a company under 5 levels; no Emissions Reduction of a country under 1% of world emissions; no Imposed Currency Peg of a pegged country, nor Debt Receivership of one already under a receivership. Forced Disarmament, Free Port and Emissions Reduction fall mostly on large economies. | As Privatization's "No empty demands": the engine ignores `wargoal_score_multiplier` for goals added to a running play, and the fix is a large negative `inherent_accept_score` term for the demander when the weight is 0. |
| **Still demanded where it matters.** A great-power AI at war with a rival that has a large army, or with an Agrarian neighbor whose border state holds Barracks. | The AI sometimes adds Forced Disarmament or a Demilitarized Zone, as before. | `scope:source_country` or `scope:target_country` isn't bound where the engine reads the weights, so they are 0 for everyone. The nuclear and Privatization weights read the same scopes: drop the fields from every article together and keep the `possible` tests. |

## Breaking a one-off treaty (2027-01-01)

| Check | Expect | If it fails |
|---|---|---|
| **The receiver pays.** Get a colony (or a company) by a treaty with a binding period and a Money Transfer the other way, then hover the break button. | The penalties list the article's own infamy and relations beside the Money Transfer's. The giver's side of the same treaty lists none for the article. | `scope:target_country` isn't bound in `on_break`: read `scope:article_options.target_country`, as Renunciation of War does. |

## Renunciation of War (2026-12-25)

A country bound by the article starts no diplomatic play and joins no side that started one
(`docs/systems/mod_systems/treaties.md` § "Renunciation of War"). Most of this was seen in game on 2026-12-25
([steps and results](probes/renunciation_2026_12_25/README.md)): the plays a country could start before are refused, sides
are judged rightly, and pacts stand. What is left:

| Check | Expect | If it fails |
|---|---|---|
| **Self-check** `renounced_plays` | No line in ordinary play. `TE_SELF_CHECK BROKEN renounced_plays` names the first bound country that started a play. | Find the play's type. Add `te_has_renounced_plays = no` to that play's `possible`; for a play one of vanilla's events starts, accept it (script skips the rule). |
| **Enforcing a treaty article.** Bound, demand an article of a country by a play. | Refused, with "Not bound by a Renunciation of War". | Add `te_has_renounced_plays = no` to `dp_default_treaty_article`'s `possible`. |
| **A bound subject** at 90 Liberty Desire seeks independence. | The play opens. | The exemption `is_direct_subject_of` isn't reached. |
