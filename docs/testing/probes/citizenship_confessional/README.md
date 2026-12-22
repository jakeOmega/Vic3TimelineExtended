# In-game check for PR 2898 (Confessional Citizenship, Naturalization by Residence)

Build: branch `claude/project-thread-eey37g` (it has main merged in). Fresh 1836 game, played as Prussia, one launch.

    python3 -m game_qa start --permission "<his words>" --as PRU \
      --setup cit_on=cit_on.txt --setup cit_read=cit_read.txt --setup res_on=res_on.txt --setup res_read=res_read.txt

1. `run-setup cit_read` (before: `pops` above 0, all at 80 or more), `run-setup cit_on`, `enter-game`, `advance 45`,
   `run-setup cit_read`, `selfchecks`.
2. `run-setup res_on`, `advance 3`, `run-setup res_read` (off), `console "event amendment_petition_events.29"`,
   `pick 0 amendment_petition_events.29`, `run-setup res_read` (on). A shot of the event before picking: it must
   have a picture and real text.
3. A shot of the law's tooltip in the Laws tab if it is quick, then `stop`.

| Read | Clean | Not clean |
|---|---|---|
| `TE_SELF_CHECK … confessional_primary` | OK | BROKEN: the game keeps natives at 100. No crash, but the law's figure needs the fallback in `docs/testing/citizenship-playtest.md` |
| `TE_QA_CF` after | `law in force`, `at_80_or_more=0` | Law not in force: say so, and send error.log lines naming it |
| `TE_QA_RES` | off, then on | Still off after the pick |
| `error.log` | nothing naming `confessional`, `te_cit_`, `residence` | Send the lines |

How many AI countries take the law can't be seen in a short run; it waits for the long one.
