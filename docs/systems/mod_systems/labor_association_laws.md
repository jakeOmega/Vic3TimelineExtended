# Labor Association Laws

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Labor Association Laws (`lawgroup_labour_associations`)

- **What (owner, 2026-12-22, #632):** the base game's six laws, and Sectoral Bargaining (`law_sectoral_bargaining`, `common/laws/te_labor_association_laws.txt`, from Political Agitation, era 4): one agreement on pay for a whole industry. The base game had nothing between a union's right to exist and works run by councils. All the numbers are first proposals, none tried in game.
- **Its lines:** Trade Unions +15% political strength and radicals from movements −15% (Right to Associate: 10%), a minimum wage 10% higher, 5 points off the pay penalty of each of the four less accepted groups of cultures, and wage pressure +0.4 (`monetary_policy_design.md` § 9.4). It has no line for the labor movement's support, since a movement that has its law has less to ask for, and none against investment: the higher wages already cost the owners.
- **A law of its own, not a variant**, because a variant takes its parent's stances. Stances: `LABOR_ASSOCIATION_STANCES` in `ideology_modifications.py`, for all 40 vanilla ideologies with a view on the group; no mod ideology has one. Whoever backs unions within the existing order strongly approves and only approves of Right to Associate, so somebody asks for it (the lesson of National Quotas, `pops_and_migration.md` § Migration Laws). Revolutionaries and corporatists disapprove; individualists and market liberals strongly.
- **Names:** Corporatized Unions reads State-Controlled Unions (the key stays `law_corporatized_unions`), and the descriptions of Right to Associate and Factory Councils say whom an agreement binds and who runs the works (`replace/timeline_extended_override_l_english.yml`).
- **Private Actors:** strikebreaking in secret, a harsh company town held to 40 and a Union's ceiling, all as under Right to Associate; Labor Peace's pressure at three quarters (`te_pa_p_labor_sectoral`). The law is numbered after every other law a firm rates (`private_actors_config.LAWS_APPENDED`), so a save's petitions and pledges keep their numbers.
- **Vanilla content that names the old laws, left alone:** `enacting_more_permissive_labour_associations_law` and its opposite, which gate some of the debate events on this group, name only vanilla's laws, so those events don't come up while Sectoral Bargaining is being enacted or left. `country_is_abolishing_factory_councils` doesn't count a country leaving Factory Councils for it. The favored-law lists by which leaders become radicals, reformers or state socialists still count Right to Associate only.
- **Worker Board Seats** (`amendment_worker_board_seats`, `extra_amendments.txt`): on Right to Associate and Sectoral Bargaining, from Modern Management Techniques (era 6), not under Command Economy, Cooperative Ownership or Industry Banned. Trade Unions +5%, radicals from movements −5%, company construction efficiency −5%. Script reads it twice: no firm breaks a strike (`te_pa_sb_barred_law`), and Displaced Workers drain 0.02 a month faster. Not under State-Controlled Unions, whose delegates would be the state's. Ways in: `extra_law_events.93` while either law is debated, and the petition `amendment_petition_events.29` (`amendments.md`).
- **The Wage Pact** (`te_labor_events.1`, from `te_wage_pact_yearly`, 25% a year): under Sectoral Bargaining, at 8% inflation or in a banking-cycle panic or downturn, with no strike running, and at most once in ten years (`te_wage_pact_recent`, a variable, so a revolution's winner keeps it). Brokering it gives `te_wage_pact_modifier` for five years: wage pressure −0.6 (so −0.2 with the law's own +0.4), minimum wage −10%, and Displaced Workers drain 0.02 a month faster; Industrialists +2 and Trade Unions −2 approval. Refusing gives the reverse approvals and nothing else. A pact runs its five years even if the law is replaced.
- **Party-Led Unions** (`amendment_party_led_unions`, `extra_amendments.txt`; 2026-12-31): on State-Controlled Unions under a Single-Party State, the ruling party appoints the unions' leaders, so the Trade Unions' approval follows the party's. See the section below.
- **To watch:** whether AI countries take the law, and what a minimum wage 10% higher does to jobs and the investment pool.

## Party-Led Unions (`amendment_party_led_unions`)

It stands for the Soviet unions, the All-China Federation of Trade Unions and the union federations of Vietnam and Cuba. It was proposed in "Hard-coded country rules in the 2026 start" (section 5, 2026-12-31) to replace a +9 approval that start gave China alone for ten years. No script names a country. The figures are first proposals, not tried in game.

- **What it does.** Each month `te_party_led_unions_monthly` (`te_labor_on_actions.txt`) puts `te_party_led_unions_shift` on the Trade Unions, sized to carry their approval all the way to the ruling party's, by at most 10 points either way (`te_plu_max`). The ruling party is every group in government except the Trade Unions, and its approval is their average weighted by clout (`te_plu_party_approval`). It works downward too: a discontented party has discontented unions. While the Trade Unions govern alone there is no one to follow, and nothing is moved.
- **The multiplier is `root.var:te_plu_shift`.** A bare `var:` was read on the interest group, which holds no variable, and the shift counted as 1 (fixed 2026-12-31).
- **No loop.** The unions' own approval is what they show less what the shift adds (`te_plu_unions_own`), so last month's shift isn't counted again. That is why the monthly pulse is the only refresh site: a second run on the same day would read an approval that doesn't show the first one yet.
- **Its price:** radicals from movements +10%, for the grievances the unions no longer carry.
- **Gained by:** a start date (below); `extra_law_events.97`, while State-Controlled Unions is enacted in a one-party state; the petition `amendment_petition_events.33`, 10% a year where the party is at least 3 points more content than the unions; and an interest group's own sponsorship during the enactment. AI countries answer both events, and accept three times in four and four in five.
- **Lost by:** a new Labor Associations law; the end of the Single-Party State (the monthly pulse lifts it, since `possible` is read only when an amendment is added); a repeal, which takes a government group that opposes the Single-Party State, the amendment's parent law; the AI repeals it when such a group governs. A revolution's winner that keeps both laws keeps it too (`te_civil_war_on_won`).

### Giving it to a country at a start date

Which countries begin with it is a starting fact. In history, once both laws are active:

```
c:CHI ?= {
	activate_law = law_type:law_single_party_state
	activate_law = law_type:law_corporatized_unions
	active_law:lawgroup_labour_associations ?= {
		add_amendment = { type = amendment_party_led_unions sponsor = PREV.ig:ig_trade_unions cooldown = 60 }
	}
}
```

- Nothing else is needed: no variable, no modifier. Without either law the amendment is silently not added.
- The shift arrives with the first monthly pulse, so the unions show their own approval for the first weeks.
- The groups that govern beside the Trade Unions decide the result. A start that seats a discontented group as the ruling party gets discontented unions, so read that group's approval before dropping a hand-set bonus. A bonus left on the unions does no harm, because the shift only makes up what is missing.
- Candidates: China, Vietnam, Laos, Cuba and North Korea in 2026; the Soviet Union, Albania, Mongolia and Yugoslavia in 1946. All of them have both laws in those starts. In 1946 the Chinese Communists have Right to Associate, which can't carry it.
