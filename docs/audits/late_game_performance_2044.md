# Late-game performance: the Logothesion of 2044

A working report, started 2026-12-06 and written as the session goes, so
that a session cut short still leaves its findings. Earlier saves are in
[`late_game_performance.md`](late_game_performance.md) (1931 to 2032) and
[`late_game_performance_2050.md`](late_game_performance_2050.md) (the USA of
2050); this file is the owner's Logothesion game alone.

**Goal (owner, 2026-12-06):** "do your best to improve late game
performance, using my latest save for benchmarking." Changes that leave
gameplay as it is go in this PR; each change to gameplay gets a PR of its
own with its timings. Vanilla files may be overridden where a measurement
shows the cost is vanilla's.

## Status

**2026-12-06 04:45 MST.** The save is copied and the first baseline session
is loading. The owner's own play is measured (below).

## The save and the method

- **Save:** `te_qa_copy_perf_20261206.v3`, a byte-for-byte copy of the
  owner's exit save of 2026-12-06 04:36 (23 January 2044, the Logothesion of
  the Romans, tag `BYZ`), 1.15.3, `main` at `30ee362e9` deployed. The owner's
  own save is never loaded.
- **Session:** `python3 -m game_qa start --as BYZ --save <copy> --playset
  current --game-arg disable_renderframeifneeded --unresponsive-s 120`, then
  `profile start`, `advance 35`, `profile dump end`. Speed 5, no panel open,
  sub-tick rendering off (as the owner plays).
- **Data:** `/mnt/d/vic3te-data/perf-2026-12-06/` (`run.sh NAME [--add-mod
  WINPATH]... [--setup S=FILE --run-setup S]`; `runs/<name>/`,
  `variants/<name>/`, `setups/`; `frames.py` for the wall clock by frame
  kind, `outside.py` and `tasks_by_kind.py` for the tick tasks; `owner/` for
  the owner's own server logs).

## The owner's own play, 18 April 2042 to 23 January 2044

From the owner's `dedicated_server.log` of the session that wrote the save
(no harness, no debugger, speed 5; pauses taken out; `frames.py`): **2.61 s
a game day, 18.2 s a week** over 645 days.

| Frame | Each | Share |
|---|---|---|
| Hour 0 of the weekly day (89) | 7.3 s | 38% |
| Sub-ticks, hours 6, 12 and 18 (1,936) | 0.27 s | 31% |
| Other hours 0 (535) | 0.82 s | 26% |
| Hour 0 of the 1st (21) | 1.9 s; 16.5 s on a weekly day; 6.5 s on 1 January | 5% |

The weekly day's hour 6 is 1.3 s against 0.1 to 0.2 s for any other
sub-tick. The session was not even: 1.8 s a day through 2042, 3.3 and 4.7 s
in the first two quarters of 2043 (weekly hours 0 of 9 and 14 s), 2.1 to
2.4 s after.
