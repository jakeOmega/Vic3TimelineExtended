# Service Workers: does a ninth interest group vote, and does the politics panel show it?

**Run once (January 2, 2027, build b284febc6, from October 1, 2026).** With the rule off, an old save kept its eight groups (`service_workers_absent` OK). With it on, the group appeared and the panel showed it, but it had no party anywhere: it came into the only campaign of the test with nobody in it, and the engine lets groups choose a party only as a campaign opens, and a marginal one only with 3% of the people. Script now finds it one (`te_service_workers_join_party`). 

**Run again (same day, build c10fc6d13, rule on, to March 23, 2027).** In a party in 16 countries, with clout to match (France 0.4%, then 4.7%). In 11 the join was queued and never finished (`party_to_join` in the save, no `party`; the United States, Britain, Sweden, Spain and others), and in four of those the group governed without a party. Now the script asks once, waits three months and then asks another party, and the group enters a government only once it is in the party. Left: one launch with the rule on.

## What it needs

- The October 1, 2026 save again. Not the second run's saves: in them the group already governs without a party.
- `scripts/analysis/qa_build_variant.py <folder>/sw_on` from this branch, with one line changed in its `common/scripted_triggers/te_service_workers_triggers.txt`: `always = yes` in place of `has_game_rule = te_service_workers_enabled` (the save holds no setting for the new rule). And the 2026 start's folder as it was when the save was made.

## The launch: the rule on

Start as Germany, with the setup `sw_list`. Advance to July 1, 2027, about 270 days: first asks came between December and March, and a second ask comes three months after the first. `run-setup sw_list` every 90 days. Save on March 1 and at the end. Picture of the politics panel's overview, as a country that is in a party. `stop`.

| Question | Yes if |
|---|---|
| Does a queued join finish when it is left alone? | `asks the …_party`, up to two `waits for the party it asked`, and no more of either: the country is in. By country in the end save: `party` set, `party_to_join` empty |
| If not, does another party take it? | A second `asks the …_party` line with another party, then none |
| Does it govern only with its party? | No country of the end save has the group in government with no `party`. `enters the government with its party` lines name the ones that followed |

For a country still waiting at the end, the end save's `party_to_join`, whether that party governs, and the date of its last government reform or election would say what the engine waits for.

## End

`stop`, always. Report the `QA SW`, `TE_SERVICE_WORKERS` and `TE_SELF_CHECK` lines, every distinct error line that names `service_workers`, a party or an interest group, and the pictures. Then remove the folders and the copied save. One known line is vanilla's: `is_in_government`, wrong scope, `common/ideologies/modified.txt:4092` (Vanguardist, `docs/vanilla/vanilla_known_bugs.md`).
