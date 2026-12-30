# Test runs on Jake's PC, 2026-12-29, first slot

Mod at e0c8acb8a. Text results only; saves, dumps and full logs stay on the PC.

| Folder | Run | Played |
|---|---|---|
| `ottoman_2014` | copy of a save from about version 1.8.0 | Feb 28 to July 11, 2014 |
| `tonga_1974_try2` | 1974 save with the TE_ONL log variant, 20 s rounds | Feb 7 to June 17, 1974 |
| `tonga_1974_try5_frozen` | same, 90 s rounds; froze after March 28 | Feb 7 to March 28, 1974 |
| `tonga_1974_long` | from try 2's April 1 save, 20 s rounds | April 1, 1974 to October 9, 1975 |

- `read_onl.txt`: summary of the log variant's lines. `self_checks.txt`: TE_SELF_CHECK lines.
- `te_lines.txt.gz`: every log line with `TE_` in it. `script_errors.txt`: script errors by file, our files first.
- `freeze/`: CPU samples every 3 s, and call stacks of every thread at three moments of the freeze (module + offset; return addresses found by scanning the stack, so some may be stale).
- The freeze came three times out of three with 90 s rounds, at the same game date, and not with 20 s rounds. Its cause is not known.
