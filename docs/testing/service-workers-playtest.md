# Service Workers: play-test list

A ninth interest group behind `te_service_workers_rule`, off by default (2027-01-01). System notes: `docs/systems/mod_systems/service_workers.md`. In-game checks don't gate a merge (CLAUDE.md, "In-game checks").

## Self-checks

| Line in `debug.log` | When | BROKEN means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN service_workers_absent` | The second month of any game with the rule off | The engine keeps a group in the country though its `enable` is false. It holds nobody (`pop_potential`), but it can have a leader, and script that walks every group meets it | Take the group's file out of the mod until it is wanted, or ship it as a companion mod |
| `TE_SELF_CHECK OK\|BROKEN service_workers_present` | The second month with the rule on | No country with a vote has the group with 1% of the clout and a party. The lines `TE_SERVICE_WORKERS` say what each major power has | None of those lines: `enable` never passed, so try `always = yes` in it. Clout but no party: its ideologies and leaders, by `party_model.py` |

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | The group votes, and the politics panel shows it | The staged check in `docs/testing/probes/service_workers_2027_01_01/README.md`, two months of 2026 | The idea stops here |
| 2 | Switched off mid-game | The rule switched off from the change-country screen while the group is in a government: within a month it is gone, and the government stands | Say in the rule's text that it is fixed at the start |
