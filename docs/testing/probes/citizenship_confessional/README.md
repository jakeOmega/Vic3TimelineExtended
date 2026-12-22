# In-game check for PR 2898 (Confessional Citizenship, Naturalization by Residence)

Build: branch `claude/project-thread-eey37g` (it has main merged in). Fresh 1836 game, played as Prussia, one launch.

    python3 -m game_qa start --permission "<his words>" --as PRU \
      --setup cit_on=cit_on.txt --setup cit_read=cit_read.txt --setup res_on=res_on.txt --setup res_read=res_read.txt

1. `run-setup cit_read` (before: `pops` above 0, all at 80 or more), `run-setup cit_on`, `enter-game`, `advance 2`,
   `run-setup cit_read`, `advance 6`, `run-setup cit_read`, `advance 42`, `run-setup cit_read`, `selfchecks`.
2. Leaving the law: `run-setup res_on`, `advance 2`, `run-setup cit_read`, `advance 40`, `run-setup cit_read`.
3. The amendment passed on 2026-12-22 (off, then on after the pick). Only a shot of its event is missing:
   `console "event amendment_petition_events.29"`, then `shot`: it must have a picture and real text. Then `stop`.

| `TE_QA_CF` read | Clean | Not clean |
|---|---|---|
| 2 days after the law | `capital_delta` about 40: the engine phases the law in | 0: it does not, so natives are held at 100 some other way |
| 8 and 50 days after | `capital_delta` 0, `at_80_or_more=0`, `below_80` above 0 | Anything else; send all the lines |
| `selfchecks` | `confessional_primary` OK | BROKEN: send the line, with `phase_in` |
| 2 days after leaving | `capital_delta` about -40, or already 0 | |
| 42 days after leaving | `capital_delta` 0, `below_80=0` | Natives stay low after the law is gone |

Also send `error.log` lines naming `te_citizenship`, `te_cit_`, `confessional` or `cultural_acceptance_delta`.

How many AI countries take the law can't be seen in a short run; it waits for the long one.
