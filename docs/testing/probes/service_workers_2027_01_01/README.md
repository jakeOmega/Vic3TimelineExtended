# Service Workers: does a ninth interest group vote, and does the politics panel show it?

**Run once (January 2, 2027, build b284febc6, from October 1, 2026).** With the rule off, an old save kept its eight groups (`service_workers_absent` OK). With it on, the group appeared and the panel showed it, but it had no party anywhere: it came into the only campaign of the test with nobody in it, and the engine lets groups choose a party only as a campaign opens, and a marginal one only with 3% of the people. Script now finds it one (`te_service_workers_join_party`). 

**Run again (same day, build c10fc6d13, rule on, to March 23, 2027).** In a party in 16 countries, with clout to match (France 0.4%, then 4.7%). In 11 the engine refused the join, in the same second and every month again (the United States, Britain, Sweden, Spain and others), and in four of those the group governed without a party. In the refused ones `party_to_join` in the save named the party already. Now script takes the group out and adds it again after a refusal, then asks the next best party, then waits three months, and the group enters a government only once it is in the party.

**Third run (same day, build fe67acd15, rule on, to April 6, 2027): passed.** All 11 refused countries, and four more, got in "at the second try, taken out first", with no error line. In a party in 31 countries on March 1 and 37 on April 1, and governing in none without its party. Clout on March 1: United States 4.9%, Britain 4.8%, France 6.2%, Sweden 5.4%, Singapore 7.9%, Spain 2.2%, at most 16.3% (Kosovo). Germany's group stayed under 3% of the people until April. Nothing is left to run; the steps below are the third run's.

## What it needs

- The October 1, 2026 save again. Not the second run's saves: in them the group already governs without a party.
- `scripts/analysis/qa_build_variant.py <folder>/sw_on` from this branch, with one line changed in its `common/scripted_triggers/te_service_workers_triggers.txt`: `always = yes` in place of `has_game_rule = te_service_workers_enabled` (the save holds no setting for the new rule). And the 2026 start's folder as it was when the save was made.

## The launch: the rule on

Start as Germany, with the setup `sw_list`. Advance to March 23, 2027, as in the second run, where every refusal came by March 1. Save on March 1. Picture of the politics panel's overview, as a country whose group is in a party. `stop`.

| Question | Yes if |
|---|---|
| Does a refused group get in? | After `asks the …_party`: `got in at the second try, taken out first` (then the plan for the next campaign was the cause), or `got into the next best party`. `was refused by every party it asked` is a no. The countries to read are the 11 of the second run: the United States, Sweden, Singapore, Britain, Belgium, Spain, Costa Rica, Uruguay, Lithuania, Croatia, Seychelles |
| Does it govern only with its party? | In the March 1 save no country has the group in government with no `party`. `enters the government with its party` lines name the ones that followed |
| Does taking it out log an error? | No error.log line names `remove_ig_from_party` |

A country refused by all is not a failure of the trial: the engine joins the group by itself as the next campaign opens.

## End

`stop`, always. Report the `QA SW`, `TE_SERVICE_WORKERS` and `TE_SELF_CHECK` lines, every distinct error line that names `service_workers`, a party or an interest group, and the pictures. Then remove the folders and the copied save. One known line is vanilla's: `is_in_government`, wrong scope, `common/ideologies/modified.txt:4092` (Vanguardist, `docs/vanilla/vanilla_known_bugs.md`).
