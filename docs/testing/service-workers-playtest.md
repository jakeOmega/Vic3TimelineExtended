# Service Workers: play-test list

A ninth interest group behind `te_service_workers_rule`, off by default (2027-01-01). System notes: `docs/systems/mod_systems/service_workers.md`. In-game checks don't gate a merge (CLAUDE.md, "In-game checks").

## Self-checks

| Line in `debug.log` | When | BROKEN means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN service_workers_absent` | The second month of any game with the rule off | The engine keeps a group in the country though its `enable` is false. It holds nobody (`pop_potential`), but it can have a leader, and script that walks every group meets it | Take the group's file out of the mod until it is wanted, or ship it as a companion mod |
| `TE_SELF_CHECK OK\|BROKEN service_workers_present` | The month after some country with a vote first has the group with 3% of its people | The group has no party in any of them (it was so in the first run, before `te_service_workers_join_party`). The lines `TE_SERVICE_WORKERS` say what each major power has | `asks the …_party` lines but still none: the engine refuses it, so give the group a campaign instead (`call_election`) |

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | The group votes, and the politics panel shows it | Done (2027-01-02, `docs/testing/probes/service_workers_2027_01_01/README.md`): a ninth row and tile, a party in 37 countries, and clout to match | The idea stops here |
| 2 | Switched off mid-game | The rule switched off from the change-country screen while the group is in a government: within a month it is gone, and the government stands | Say in the rule's text that it is fixed at the start |
