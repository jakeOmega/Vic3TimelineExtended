# In-game check for PR 2898 (Confessional Citizenship, Naturalization by Residence)

Build: branch `claude/project-thread-eey37g` (main merged in, with the language laws' homeland change of PR 2922). Fresh 1836 game, played as Prussia, one launch.

    python3 -m game_qa start --permission "<his words>" --as PRU \
      --setup cit_on=cit_on.txt --setup cit_read=cit_read.txt --setup res_on=res_on.txt --setup res_read=res_read.txt

1. `run-setup cit_read` (before), `run-setup cit_on`, `enter-game`, `advance 2`, `run-setup cit_read`, `advance 43`,
   `run-setup cit_read`, `selfchecks`.
2. Leaving the law: `run-setup res_on`, `advance 2`, `run-setup cit_read`.
3. The amendment passed on 2026-12-22. Only a shot of its event is missing: `console "event amendment_petition_events.30"`,
   then `shot`: it must have a picture and real text. Then `stop`.
4. A shot of a north German Catholic pop's acceptance tooltip in Brandenburg while the law is in force, if it can be
   reached in a click or two: it lists every contribution.

**Passed on 2026-12-22** (commit 0ce8a3292, two pops counted): January 2, before the law, `below_100=0`, `homeland=5`;
January 9, `below_100=0`, `homeland=-5`; February 11, `confessional_primary` OK (below 70, above 69); February 23, both
pops `below_75`. `capital_delta` was 0 throughout. A week
after leaving for Assimilatory Citizenship `homeland` read 5 again and the pops still read `below_75`: the way back lags too.

What the capital's Catholics should read, by the sums in `docs/systems/mod_systems/citizenship.md`:

| `TE_QA_CF` read | Expected | Otherwise |
|---|---|---|
| Before the law | `below_100=0`, `homeland=5` | Another `homeland`: the sums start from the wrong laws |
| A week after | `homeland=-5`, `capital_delta` 0; the pops may still read `below_100=0`, since they catch up later in the month | `homeland` unchanged: the law's line did not apply |
| 45 days after | All pops `below_75` (69), and `confessional_primary` OK | `below_75=0` with all `below_90`: the homeland line did not cancel (79). `below_100=0`: the language line comes on top of the 60, or natives always stand at 100 |
| 2 days after leaving | `capital_delta` says whether the way back is slow | |

Also send `error.log` lines naming `te_cit_` or `confessional`.

How many AI countries take the law can't be seen in a short run; it waits for the long one.
