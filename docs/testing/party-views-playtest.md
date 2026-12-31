# Party positions: play-test list

Every party's `join_weight` gained two terms on 2026-12-31: what a group and its leader make of the party's positions, and
the issue of the day. They passed the offline gate (`test_party_views.py`, the CI audits). System notes:
`docs/systems/mod_systems/party_views.md`. In-game checks don't gate a merge (CLAUDE.md, "In-game checks").

## Self-checks

| Line in `debug.log` | When | BROKEN means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN party_leader_views` | The first refresh at which a group in a country with a franchise has a Market Liberal leader (once a game) | `law_stance` in a character's scope didn't read the leader's ideology, or a local variable changed inside `leader` didn't hold | Read the group's stances alone: `te_party_views_group_weight = 4`, the leader's 0 (they include the leader's) |
| `TE_SELF_CHECK OK party_issue_of_the_day` | The first issue any country picks (once a game) | There is no BROKEN line. None after a year of play means `law_stance` or `political_movement_support` didn't read in a movement's scope | Read heat from the movement types, as `te_jud_lc_t_movement` does |
| `TE_SELF_CHECK OK\|BROKEN party_split_vote` | The first split group in any campaign (once a game), with the momentum before and after | `add_momentum` from the monthly pulse didn't take, though Private Actors' `momentum_from_pulse` saw it work on 2026-12-14. No line at all after several elections under wide suffrage means no split is ever found: the local variables don't reach the party's scope | Save the push on the country as a variable and read that |

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 1 | Groups changing party too often | In a long observer run, how often the big democracies' groups change party. The issue of the day changes at most yearly, but a group near the line could go back and forth | Lower `te_party_issue_weight`, or hold an issue for longer than 365 days |
