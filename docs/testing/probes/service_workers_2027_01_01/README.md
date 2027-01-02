# Service Workers: does a ninth interest group vote, and does the politics panel show it?

**Run once (January 2, 2027, build b284febc6, from October 1, 2026).** With the rule off, an old save kept its eight groups (`service_workers_absent` OK). With it on, the group appeared and the panel showed it, but it had no party anywhere: it came into the only campaign of the test with nobody in it, and the engine lets groups choose a party only as a campaign opens, and a marginal one only with 3% of the people. Script now finds it one (`te_service_workers_join_party`). What is left is one launch with the rule on. **Needs the owner's or the coordinator's word for the turn.** Read `.claude/skills/game-qa/SKILL.md` first.

## What it needs

- The save the first run's launch 2 ended on (rule on, January 2027), if it was kept: then leave out step 1. Otherwise the October 1, 2026 save again.
- `scripts/analysis/qa_build_variant.py <folder>/sw_on` from this branch, with one line changed in its `common/scripted_triggers/te_service_workers_triggers.txt`: `always = yes` in place of `has_game_rule = te_service_workers_enabled` (the save holds no setting for the new rule). And the 2026 start's folder as it was when the save was made.

## The launch: the rule on

Start as Germany with both setups, `sw_vote` and `sw_list`.

1. `advance 65`: the group appears and grows.
2. `run-setup sw_list`, `advance 35`, `run-setup sw_list`: the group should have joined a party by now. Picture of the politics panel's overview.
3. `run-setup sw_vote` (Germany, France and Poland vote in two months), `advance 35`, `run-setup sw_list`.
4. `advance 35`, `run-setup sw_list`. Picture of the politics panel after the election. `stop`.

| Question | Yes if |
|---|---|
| Does it join a party? | `TE_SELF_CHECK OK service_workers_present`, a line `TE_SERVICE_WORKERS … joins a party`, and after it `is in the …_party`, once a country has the group with 3% of its people. A country that logs `joins a party` every month is losing it again: report it |
| Does it vote? | Its clout after step 4 is well above what it was before the vote, for about the same people: in the first run 3.7 million Germans gave it 0.6% |
| Does the government stand? | Where its party governs, `governs` beside it in `sw_list`, and no government has fallen in the month it joined |

## End

`stop`, always. Report the `QA SW`, `TE_SERVICE_WORKERS` and `TE_SELF_CHECK` lines, every distinct error line that names `service_workers`, a party or an interest group, and the pictures. Then remove the folders and the copied save. One known line is vanilla's: `is_in_government`, wrong scope, `common/ideologies/modified.txt:4092` (Vanguardist, `docs/vanilla/vanilla_known_bugs.md`).
