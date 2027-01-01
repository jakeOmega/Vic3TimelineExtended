# Service Workers: does a ninth interest group vote, and does the politics panel show it?

Two short launches from one save of the 2026 start. Nothing else needs playing. Each passes about 65 days: the game asks a group's `enable` once a month, and the check that reads it waits for the second month. **Needs the owner's or the coordinator's word for the turn.** Read `.claude/skills/game-qa/SKILL.md` first.

## What it needs

- A save of the 2026 start from its first months, made without this branch, copied as `te_qa_copy_sw`. Any of the 2026 project's will do. It must be a save and not a new game: that is the only way to see what the group does to an existing save, and new games have been freezing as they load.
- The save's own build or a later one. This branch is main 73440c26e plus the group.
- `scripts/analysis/qa_build_variant.py <folder>/sw_off` from this branch, and the 2026 start's folder as it was when the save was made.
- A copy of `sw_off` as `sw_on`, with one line changed in its `common/scripted_triggers/te_service_workers_triggers.txt`: `always = yes` in place of `has_game_rule = te_service_workers_enabled`. The save holds no setting for the new rule, so this stands in for it.

## Launch 1: the rule off (an existing game must not change)

Start as Germany with `--save te_qa_copy_sw`, `--add-mod` for `sw_off` and for the 2026 start, and both setups: `--setup sw_vote=…/sw_vote.txt --setup sw_list=…/sw_list.txt`.

1. `run-setup sw_vote`, `run-setup sw_list`, `advance 35`, `run-setup sw_list`, `advance 30`, `run-setup sw_list`: the same votes and dates as launch 2, so that the parties' shares can be compared.
2. Picture of the politics panel's overview. `stop`.

**Right if** the log has `TE_SELF_CHECK OK service_workers_absent`, each country lists eight groups each time, the panel shows eight, and error.log has no line with `service_workers`.

## Launch 2: the rule on

The same with `sw_on` in place of `sw_off`.

1. `run-setup sw_vote`, `run-setup sw_list`.
2. `advance 35`, `run-setup sw_list`. Pictures: the politics panel's overview with the group's tile, its tooltip, and the election section during the campaign.
3. `advance 30`, `run-setup sw_list`, a picture of the result. `stop`.

| Question | Yes if |
|---|---|
| Does the group appear in an existing save? | `TE_SELF_CHECK OK service_workers_present`, and Germany, France and Poland list nine groups after step 2 |
| Does the panel show it? | The pictures: a ninth tile with its name, a leader, no raw key, nothing overlapping |
| Does it vote? | In step 2 it has a party, and that party polls votes. Best proof: a party whose only member it is. Otherwise compare the party's share and the unions' clout with launch 1's |
| How large is it? | The `clout=` lines. The values are first guesses; 5 to 20% is plausible |

If it has clout but no party in all three countries, look at the `TE_SERVICE_WORKERS` lines of the other major powers before calling it a no.

## End

`stop`, always. Report the `QA SW`, `TE_SERVICE_WORKERS` and `TE_SELF_CHECK` lines, every distinct error line that names `service_workers` or an interest group, and the pictures. Then remove the folders and the copied save.
