# First Past the Post: play-test list

`amendment_first_past_the_post` (2026-10-25) replaces vanilla's culture-hardcoded American two-party system with an
amendment on the voting laws. It passed the offline gate (`test_first_past_the_post.py`, the CI audits); what the
join weights do in a running game only the game shows. In-game checks don't gate a merge (CLAUDE.md, "In-game
checks"). Design: `docs/superpowers/specs/2026-10-25-first-past-the-post-design.md`; system notes:
`docs/systems/mod_systems/amendments.md` § First Past the Post.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **Party affiliation**: Politics panel → hover an interest group's party icon, then a party's line for its breakdown.

## Self-checks

| Line in `debug.log` | When | BROKEN means | Fallback |
|---|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN fptp_major_parties` **OK 2026-12-16** (the QA harness, fixture b31d8d0e047e, run 20261216T091945Z: two largest of `parties=3` marked, the second's `clout=0.24`; OK in all 22 runs that read it, 16 fixtures since 2026-12-11) | The first monthly pulse at which some country has three or more active parties (once a game) | The two largest parties weren't marked from `ordered_active_party` by `te_fptp_party_clout`: wrong count, an unmarked party larger than a marked one (compared pairwise), or every clout 0 (the `every_member` sum failed). `control=0` instead means the pairwise comparison itself didn't read (`save_temporary_scope_value_as` in a script value's `limit`), not the ranking | Order by the party's `momentum` instead of its members' clout (`te_fptp_refresh_major_parties`, `te_fptp_second_party_clout`) |

## Checks

| # | Check | What to look for | If it fails |
|---|---|---|---|
| 8 | How far it spreads | In a long observer run, count the AI countries holding First Past the Post (the voting law's amendments). Negotiation can add it wherever the two largest parties hold 60% of the clout. | Too many: tighten `would_sponsor` (more clout, or powerful groups only). |
| 9 | A revolution | A USA revolution that wins on a new voting law asks "Counting the Votes" at its end (`te_fptp_repair_after_civil_war`); a USA that had repealed it doesn't get it back from the rebels. | No event: the merge didn't hand `te_fptp_var` over, or `te_civil_war_on_won` didn't reach the repair. |

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

Item 4 OK both ways (keep, then decline and no second ask), with `activate_law` standing in for enactment. Self-check `fptp_major_parties` OK.
