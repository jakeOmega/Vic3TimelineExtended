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

**2026-12-06 10:40 MST.** Seven findings; the branch holds the one neutral
change, two gameplay changes are proposed in their own pull requests, and
no vanilla file or define is overridden.

1. **A test run in WSL beside the game is the largest single cost found**
   (finding 1). The slowest stretch of the owner's session, weekly ticks of
   15 to 30 s through the spring of 2043, was another Claude session's
   `preflight.py --changed`, 32 test workers, over the same twelve minutes.
   The same dates replayed with the machine idle: 1.90 s a day against the
   owner's 5.76, and beside 32 busy processes 5.70. Even 4 cost the game
   23%. **Fixed on this branch:** a test run keeps itself to an eighth of
   the CPUs while Victoria 3 is running (`game_running.py`).
2. Undisturbed, the owner's own play and the harness agree: 1.6 to 1.9 s a
   game day, 11 to 13 s a week (finding 2). A week of early 2044 is 7.5 s
   of tick tasks and 3.3 s between them.
3. **The mod's own monthly and yearly pulses are about 6% of the week, and
   its HUD nothing** (finding 3). Two engine settings tried as knockouts
   gave nothing worth an override (finding 4).
4. **The investors' pass is still the largest tick task, and most of its
   picks are single levels that batching turns away** (finding 5). Two
   changes to batching were drafted and then run for a quarter on both
   saves:
   - **#2435**, a pick of a building with its tenth queued stands for a
     hundredth of it: shortens the ordinary passes of 2043 (a week of April
     11.2 s against 12.3 to 12.5; nine weeks 11.9 s against 13.2) and
     changes nothing in 2044. A modest gain, the owner's call.
   - **#2436**, a reserve of 40 slots, not 100: weeks with batching on
     are 11% faster, but the month in which batching switched itself off
     (item 6) cost three times as much, and the 2044 quarter was 17%
     slower. **Not recommended as it is.**
5. **About one weekly pass in five takes 8 to 9 s because the investors
   are buying government-owned levels** (finding 6): 1.5 s a week in the
   spring of 2043, and the largest cost left in the pass. The only lever
   found is a vanilla define, and both values tried end such purchases
   altogether, so nothing is proposed. Follow-up: #2437.
6. **Batching switches itself off for a month while the queue is still
   full** (finding 7): on 13 March 2044 in every run of the 2044 copy, the
   unchanged one included, because the investors had placed under 400
   levels at home that month. The month without it cost about 8 s more
   than a month with it, then it came back on. Not changed here: when
   batching should stop is a rule the owner set. **Draft PR #2439** keeps
   it on while the queue is full: 9% off 11 weeks' tick tasks in its one
   run (7.6 s a week against 8.4), no fewer levels built. Issue: #2438.

## The save and the method

- **Save:** `te_qa_copy_perf_20261206.v3`, a byte-for-byte copy of the
  owner's exit save of 2026-12-06 04:36 (23 January 2044, the Logothesion of
  the Romans, tag `BYZ`), 1.15.3, `main` at `30ee362e9` deployed. The owner's
  own save is never loaded. A second copy, `te_qa_copy_perf2043q2_20261206.v3`,
  is the same game's autosave of 1 April 2043, taken from the harness's
  snapshot store.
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
2.4 s after. Finding 1 explains the slow half-year.

## Baseline

Session `20261206T114154Z` (`base1`), 23 January to 27 February 2044, 35
days, and `20261206T114734Z` (`long1`), 180 days from the same save.

| Measure | Value |
|---|---|
| Wall time | **1.54 s a game day, 10.8 s a week** over the 35 days; 1.57, 1.81, 1.63 and 1.77 s a day over the four stretches of the 180 (no drift with the length of the session) |
| Tick tasks | 1.11 s a day |
| Paused frame | 8.3 ms (120 FPS) |

| Frame kind | Tick tasks each | Largest tasks |
|---|---|---|
| Weekly day, hour 0 (5 frames) | 4.23 s | `HandleAutonomousInvestment` 1.49 s (0.87 to 2.46), `UpdateStateTrades` 1.26 s, `UpdateEmployment` 0.47 s, `UpdateWorldMarket` 0.29 s, `RecalculateModifierNodes` 0.16 s |
| Ordinary day, hour 0 | 0.31 s | `RecalculateModifierNodes` 0.15 s, `UpdatePopGrowth` 0.04 s, `CreateNewPoliticalMovements` 0.03 s |
| Hours 6, 12, 18 | 0.08 s | `ProcessEconomicMigration` 0.044 s |
| The 1st, hour 0 | 0.54 s | `MonthlyPulseJournalEntries` 0.15 s, `RecalculateModifierNodes` 0.15 s |

So a week is about 7.8 s of tick tasks (the weekly tick 4.2, six other day
starts 1.9, twenty-one sub-ticks 1.7) and about 3 s outside them. The flat
script profile holds 17.7 s over the 35 days, CPU summed over threads, with
no entry above 0.6 s.

The Logothesion on 27 February 2044: GDP 698 billion, an investment pool of
1.13 trillion taking in 1.6 billion a week, 1,000 private levels queued, a
cap of 1,410 a project a week (Excess Private Construction's raise 1,145).

## Findings

### 1. A test run on every CPU beside the game triples its ticks

The owner's session ran 1.8 to 2.0 s a day for its first nine months of game
time, then 3.3 s and 4.7 s in the first two quarters of 2043, then 2.1 to
2.4 s. Week by week the slow stretch runs from 6 March to about 12 June
2043, and inside it every kind of frame is slower at once, sub-ticks and
ordinary day starts as much as the weekly tick: a machine short of CPU, not
one pass grown heavier.

| | 1 April to 31 May 2043, the owner's play | The same dates replayed, machine idle (`q2base`, `20261206T120054Z`) |
|---|---|---|
| A game day | **5.76 s** | **1.90 s** |
| Weekly hour 0 | 16.1 s (to 29 s) | 7.4 s |
| Other hours 0 | 1.63 s | 0.51 s |
| Sub-ticks | 0.57 s | 0.13 s |

The owner's clock puts 6 March 2043 at about 04:10 and 12 June at about
04:22. Another Claude session, working on the same machine in WSL, ran
`scripts/preflight.py --changed` from 04:10:03 to about 04:21 (its
transcript's time stamps): the whole test suite on 32 pytest workers, one per
CPU thread of a 16-core machine. One of that run's tests failed on its own
timing (`test_econ_sim_data`'s `test_load_is_fast`), the same contention
seen from the other side.

WSL's `nice` cannot help here. Windows sees the whole VM as one process and
gives it every core its processes ask for.

**Fixed on this branch.** `game_running.py` looks for a running
`victoria3.exe` (one `tasklist.exe` call, 0.16 s, shared between a run's
workers and reused for 20 s). While one is running:

- `scripts/preflight.py` and `scripts/run_audits.py` with no `--jobs` run
  their tests and audits on an eighth of the CPUs (4 of 32) and say so;
- `pytest -n auto` starts on that many workers (`conftest.py`);
- a run that was already going on more workers has each one rest between
  tests in proportion to the time its tests took, so the run as a whole uses
  about that many CPUs. That covers a game started in the middle of a run.

`VIC3_GAME_THROTTLE=off` or an explicit `--jobs N` runs at full speed.
Nothing changes where `tasklist.exe` is not on the PATH (CI, a cloud
container).

**How many CPUs a run may keep.** The 2044 copy over 24 January to 26
February beside N processes of allocation-heavy Python in WSL (`burn.py`;
runs `load32`, `load16`, `load8`, `load4`, against `base2`):

| Busy WSL processes | A game day | A week | Against none | Weekly hour 0 | Other hours 0 | Sub-ticks |
|---|---|---|---|---|---|---|
| None | 1.54 s | 10.8 s | | 4.3 s | 0.60 s | 0.13 s |
| 4 | 1.89 s | 13.3 s | +23% | 5.3 s | 0.75 s | 0.16 s |
| 8 | 2.16 s | 15.1 s | +40% | 5.3 s | 0.93 s | 0.19 s |
| 16 | 3.82 s | 26.7 s | +148% | 10.0 s | 1.49 s | 0.35 s |
| 32 | 5.70 s | 39.9 s | +270% | 14.4 s | 2.25 s | 0.53 s |

Thirty-two reproduce the owner's 5.76 s. The game gives ground long before
the machine's 16 cores are taken: four busy processes cost it a quarter. The
tick tasks and the time outside them slow in the same proportion, so it is
the machine (shared caches and memory, the cores' lower clock when more of
them are busy, the VM's scheduling), not one contended thread. So the
allowance is small, one CPU in eight, and a whole suite beside the game is
left to CI: on four workers it takes over an hour. The owner's alternative,
if agents' test runs matter more to them than the quarter, is
`CPU_DIVISOR` in `game_running.py`.

### 2. Where an undisturbed week goes, to the millisecond

The game's server log stamps ticks to the second. `stamp.py` follows the log
and notes when each `Processing Tick` line arrives, good to a few
milliseconds, so every tick's wall time can be set against its tick tasks
(`frames_ms.py`). Run `base2` (`20261206T121659Z`), 24 January to 26 February
2044:

| Frame kind | Wall each | Tick tasks | Outside the tasks | A week: wall, of it outside |
|---|---|---|---|---|
| Weekly hour 0 (5) | 4.34 s | 3.80 s | 0.54 s | 4.5 s, 0.6 |
| Other hours 0 (28) | 0.60 s | 0.31 s | 0.28 s | 3.4 s, 1.6 |
| Sub-ticks (99) | 0.13 s | 0.08 s | 0.05 s | 2.6 s, 1.0 |
| Hour 0 of the 1st (1) | 1.23 s | 0.55 s | 0.68 s | 0.25 s, 0.14 |
| **A week** | | 7.5 s | 3.3 s | **10.8 s** |

By tick task over the five weeks of `base1`: `HandleAutonomousInvestment`
1.64 s a week (21% of the tasks), `UpdateStateTrades` 1.26 (16%),
`RecalculateModifierNodes` 1.24 (16%, a flat 150 ms at every day start),
`ProcessEconomicMigration` 0.94 (12%, on hours 6 and 18 of every day in
1.15.3, not one weekly frame as in 1.15.2), `UpdateEmployment` 0.47,
`UpdateWorldMarket` 0.29, `UpdatePopGrowth` 0.28, `UpdateAI` 0.24.

### 3. The mod's pulses and its HUD are not where the time is

Two knockouts over the same dates as the two unchanged runs (52 and 53 s of
wall time over 24 January to 26 February):

| Run | Change | Wall, same dates | Reading |
|---|---|---|---|
| `noact` (`20261206T120739Z`) | All 96 of the mod's `common/on_actions/` files emptied | 53 s | Batched investment's hook went with them, so the first weekly pass took 7.9 s against 2.0 and the weekly ticks 4.5 s more in all. Net of that, the pulses are about 3.5 s of the 33 days: **0.1 s a game day, 6% of the week**, as in 1931 (0.08 s). That is the ceiling for all pulse trimming together |
| `guivan` (`20261206T121223Z`) | Every mod `gui/` file emptied, or vanilla's copy where vanilla has the file | 53 s | Nothing: the mod's HUD costs no time with no panel open |

The same run shows what batching buys on this save: the first weekly pass
without it is 7.9 s, with it 2.0.

### 4. Two engine settings tried, neither worth an override

Both as variant mods over the same dates of the 2044 copy, against the
unchanged runs' 10.8 and 11.1 s a week (`base2`, `bi_44`):

| Run | Setting | What it was meant to cut | Result |
|---|---|---|---|
| `tradefail1` (`20261206T130329Z`) | `NAI.AUTONOMOUS_TRADE_WEEKLY_TRADES_FRACTION_USED_FOR_FAILED_TRADE` 0.2 → 1.0 | `UpdateStateTrades`, 1.26 s a week | Nothing: the task's five weekly passes sum to 4.6 s in both. Wall 10.5 s a week, inside the runs' spread |
| `mig09` (`20261206T130811Z`) | `NPops.MARKET_MIGRATION_STATE_ATTRACTION_FRACTION` 0.75 → 0.9 | `ProcessEconomicMigration`, 0.92 s a week | 0.72 s a week, a fifth less (it was two thirds less in the 1992 save); 2% of the week, for a change to who migrates where. Wall 11.1 s a week |

No vanilla define is overridden. The trade task and the modifier
recalculation (a flat 150 ms at every day start, shown in 1931 to follow the
number of countries and no script of the mod's) stay the engine's.

### 5. The investors' pass: most of its picks are single levels the batches turn away

The pass costs what its decisions cost, 11 to 17 ms each here. A variant of
the batching effect logged every pick of the Logothesion's investors with
its building, its state and the queue (`biprobe_q2`, `20261206T125845Z`, the
April 2043 copy, five weekly passes; `picks.py`):

| Pass | Queue at its start | Picks | Got a batch | Single: the building has its tenth queued | Single: the reserve | The task |
|---|---|---|---|---|---|---|
| 3 April | 389 | 226 | 5 | 121 | 100 | 2.9 s |
| 10 April | 244 | 247 | 10 | 137 | 100 | 3.5 s |
| 17 April | 319 | 243 | 5 | 137 | 101 | 2.7 s |
| 24 April | 233 | 216 | 10 | 105 | 101 | 4.3 s |
| 1 May | 352 | 354 | 5 | 248 | 101 | 3.8 s |

Six to seven hundred levels finish every week, so the pass refills that
many. A handful of picks do most of it (five to ten batches, 300 to 450
levels), and then two kinds of single level take the time:

- **A building that already has a tenth of its size queued.** The engine
  goes on choosing it, one level a decision: 121 picks in a row of the
  Construction Sector on 3 April (all 611 levels of that pass were
  Construction Sector), 247 of the Software Industry on 1 May. Of the 748
  picks turned away, 747 were of a building of 345 levels or more (41 of
  them Network Infrastructure, held to a fiftieth as a local good) and one
  of a building too small for a batch. The singles took such a building to
  14% of its size queued at the median, 26% at the most. The same thing
  was seen in the first run of batching (2026-11-27, the USA of 2050), when
  the cap was a hundred levels and 315 of 597 picks were singles; the cap
  became a tenth of the building then. The Logothesion's investors lean on
  one building harder than a tenth.
- **The reserve.** The last hundred slots are the engine's by design, and
  it fills them with more of the same: the 100 reserve picks of 3 April were
  all Construction Sector, those of 1 May all Software Industry. Its other
  job, leaving room for picks abroad, counts for little here: the
  Logothesion's investors placed 3 to 21 levels a month abroad.

In early 2044 the first pass after the load refills 700 levels, and in the
weeks after it the queue stays at or near the ceiling of 900 (871, 892 and
934 at the start of three passes), so nearly every pick is a reserve single:
172 of 174 in the weeks the country's monthly counters covered (`bi_44`;
they reset on its own pulse day, not the 1st).

**The reserve alone** (`te_bi_reserve` 100 → 40 and → 20, runs `res40_*`,
`res20_*`):

| | Unchanged | Reserve 40 | Reserve 20 |
|---|---|---|---|
| 2044, the five passes | 7.7 s | 4.1 s | 3.4 s |
| 2044, a week | 10.8 to 11.1 s | 10.4 s | 10.2 s |
| April 2043, the five passes | 16.8 s | 16.7 s | 17.1 s |
| April 2043, a week (2 to 29 April) | 12.3 to 12.5 s | 11.1 s | 11.1 s |

Over the four passes of 3 to 24 April 2043 the task took 13.4 s unchanged,
8.9 s at 40 and 8.7 s at 20. The fifth pass (1 May) took 7.8 and 8.4 s with
the smaller reserve against 3.8, which is finding 6 and not the reserve.
**Proposed as #2436** (reserve 40): it is the investors' room for single
levels abroad and for privatization, so the owner's call.

**A batch past the tenth** (variant `over1`: a pick of a building with its
tenth queued stands for a hundredth of the building, ten levels at most),
the same save and dates:

| Pass | Picks, unchanged | Picks, past-the-tenth batches | The task, unchanged | With them | With them and a reserve of 20 |
|---|---|---|---|---|---|
| 3 April | 226 | 121 | 2.9 s | 1.9 s | 1.3 s (44 picks) |
| 10 April | 247 | 148 | 3.5 s | 2.5 s | 1.5 s (50) |
| 17 April | 243 | 116 | 2.7 s | 1.7 s | 1.1 s (45) |
| 24 April | 216 | 113 | 4.3 s | 2.2 s | 3.6 s (62; finding 6) |
| A week, 2 to 29 April | | | 12.3 to 12.5 s | 11.2 s | 10.9 s |

The pass of 3 April placed 611 levels of the Construction Sector in all
three. On the 2044 copy the two together give 10.1 s a week against 10.8 to
11.1. **Proposed as #2435**: script queues past the tenth for the first
time, ten levels a pick, so the owner's call.

**Both together, from the two branches' own files** (reserve 40 and the
past-the-tenth batch; runs `both_q2`, `both_44`):

| | Unchanged | Both |
|---|---|---|
| April 2043, a week (2 to 29 April) | 12.3 to 12.5 s | 10.7 s |
| April 2043, tick tasks a week | 9.5 s | 7.8 s |
| April 2043, the investors' task over the four weeks | 14.2 s | 8.7 s |
| Early 2044, a week (25 January to 28 February) | 10.8 to 11.1 s | 9.8 s |
| Early 2044, tick tasks a week | 7.4 s | 6.7 s |
| Early 2044, the investors' task over the five weeks | 8.3 s | 4.8 s |

**Over a quarter: the batch past the tenth holds up, the smaller reserve
does not.** The windows above are quiet weeks. Both saves were then run
for 90 days with each change alone and with both (one run each; the 2043
batch-alone run ended on 5 June).

The 2044 copy, 13 weeks from 23 January (`base_44_90b`, `over1_44_90`,
`res40_44_90`, `both_44_90`):

| | Unchanged | Past-the-tenth batch | Reserve 40 | Both |
|---|---|---|---|---|
| Tick tasks a week | 8.0 s | 8.1 s | 9.4 s | 9.5 s |
| The investors' task a week | 2.4 s | 2.4 s | 3.8 s | 3.8 s |
| Tick tasks a week, the first 8 weeks (batching on) | 7.6 s | 7.7 s | 6.7 s | 6.6 s |
| The passes of days 61, 68 and 75 (batching off, finding 7) | 8.1, 3.8, 1.3 s | 7.8, 3.7, 1.3 s | 10.5, 11.7, 15.7 s | 10.5, 11.9, 15.8 s |
| Government levels bought | 206 | 221 | 321 | 321 |

The April 2043 copy, 2 April to 30 June (`base_90c`, `over1_90`,
`res40_90`, `both_90`):

| | Unchanged | Past-the-tenth batch | Reserve 40 | Both |
|---|---|---|---|---|
| Tick tasks a week | 10.5 s | not read | 10.1 s | 10.9 s |
| An ordinary weekly pass, mean | 2.8 s | | 2.5 s | 2.3 s |
| Passes over 5 s | 8.7, 15.3 | | 8.5, 6.0, 11.5 | 8.6, 11.8, 12.7 |
| A week of wall time, the first 9 weeks | 13.2 s | 11.9 s | 13.9 s | 13.0 s |
| Government levels bought | 2,839 | not read | 2,543 | 1,942 |

- **The smaller reserve makes the month without batching cost three times
  as much, and makes that month likelier.** In 2044 batching switched
  itself off on 13 March in all four runs (finding 7), and the three slow
  passes are the engine filling the queue a level at a time until it came
  back on. With the reserve at 40 they take 10 to 16 s where they took 8,
  4 and 1 s (1,666 single picks at home in the month against 995). The
  weeks with batching on are 0.9 s shorter (11%), and the quarter is 17%
  longer. A reserve of 200 (`res200_44_85`) gave 8.5, 2.1 and 2.7 s, like
  the 100; its weeks with batching on came out 0.6 s shorter than the
  unchanged run's, which is the size of what two single runs differ by for
  no reason. In 2043, where batching stayed on throughout, the reserve
  alone came out 4% ahead and both together 4% behind, with one more
  purchase pass each. **#2436 should not merge as it is.**
- **The batch past the tenth does no harm and helps where the queue falls
  under its ceiling.** In 2044, where it never does, the quarter is the
  same with it (8.1 s against 8.0, the month without batching alike). In 2043 it
  shortens the ordinary passes (the April table above) and its nine weeks
  took 11.9 s of wall time a week against 13.2. One run each: **#2435 is
  a modest gain, the owner's call for the gameplay it changes.**

The mod's own script in the pass is not a further lever: the `ai_value` of
a building the investors weigh is one or two reads (1.2 µs a call for the
Software Industry under the profiler, 3.6 µs for the Construction Sector),
and what costs is the number of calls, half a million to a million of each
in 40 days, which is the engine's.

### 6. A pass that buys government levels takes 8 to 9 s

About one weekly pass in five takes 8 to 9 s where its neighbors take 3 to
4: 8 May 2043 in each of the six runs that reached it with batching as it
is (8.3 to 8.9 s), 1 May in the runs with a smaller reserve. The owner's own weekly ticks of
the second half of 2043 show the same shape, mostly 5 to 8 s with a 9 to
11 s one about every fifth. It is the investors buying government-owned
levels (privatization), which the same engine task does. Over 90 days of
the unchanged build two passes in thirteen were such, 8.7 and 15.3 s
(finding 5's last table).

**What it is not.** Each was a run of the April 2043 copy to 10 May with
one thing changed or logged:

| Run | What it showed |
|---|---|
| `allprobe_q2`: every country's placements logged | In the slow tick other countries placed 20 levels. The Logothesion placed 16 in the first seconds, then nothing for about 4 s, then 160 in the last 2.5 s. |
| `refresh175_q2`: `AUTONOMOUS_INVESTMENT_NUM_FAILED_INVESTMENTS_FOR_REFRESH_PLAYER` 20 → 175 | Nothing: the slow pass took 8.57 s against 8.56 s, and the script call counts checked were the same. |
| `div10_q2`: `AUTONOMOUS_INVESTMENT_UPDATE_COUNT_DIVISOR` × 10 | The slow pass went, but the investors then fill the queue over several ticks of the week and the task took more in all (31.1 s against 28.9 s over 44 days). Not a gain. |

**What it is.** The Logothesion's investors take in 837 million a week, so
the engine gives them about 1,670 investment decisions a tick (one per
500,000). A decision to build that finds the queue full costs nothing,
which is why batching works; a decision to buy government levels does not
use the queue, so the full queue does not stop it.

- The Logothesion has Laissez-Faire, which puts every government-owned
  level up for sale. The government owned 36,166 levels in 685 buildings
  on 1 April 2043 (2.7% of the country's 1.35 million) and 35,815 in 677
  on 23 January 2044. Most are not production buildings (`govlist_44`: the
  Army and Naval Logistics Centers 20,649, Government Administration
  1,739, Universities 1,240). What investors could buy in January 2044 was
  about 10,000 levels: the Robotics Industry 2,997 (5,395 in April 2043),
  the Tourism Industry 2,500, Ports 1,468, the Construction Sector 1,004,
  and a few hundred each of Cultured Produce, Textile Mills and
  Glassworks. The Port and Construction Sector figures did not move in
  the nine months.
- Read between game days (`gov_q2`, `govdaily_q2`): 3 levels bought in
  April; 1,343 between 1 and 2 May, where the task ran for 0.9 s in all
  outside the weekly pass; 300 levels of the Robotics Industry in the pass
  of 8 May, the slow one. On the days between, the task took no time and
  nothing was bought.
- Sampled during the seconds with no placement (`stall2_q2`), the tick
  thread is in the engine's scoring of buildings (profit, value produced).
  The script profiler shows the `possible` and `ai_value` of seven
  building types read about 300,000 times each in the run with that pass,
  against 4,000 to 35,000 without it: the Construction Sector, Ports, the
  Robotics, Software, Radio and Appliance industries and the Advanced
  Material Fabricator.
- **With `BUILDING_PRIVATIZATION_CHANCE` at 0** (`priv0_q2`) nothing is
  bought, the pass of 8 May takes 3.5 s, the task's work outside the weekly
  pass disappears, and over 2 April to 8 May the task takes 19.9 s against
  27.6 to 28.5 s: **1.5 s a week, 14% of the tick's work** (53.0 s of tasks
  against 59.8 to 61.8 s).
- **At 10** (`priv10_q2`; vanilla is 50) nothing is bought either in those
  40 days, and the task takes 21.8 s.

So buying 1,646 government levels cost the Logothesion about 8 s over five
and a half weeks, and the cost does not follow the number bought (0.9 s
for 1,343 levels, about 5 s for 300). Why one purchase needs so many
re-scorings and another does not is inside the engine and was not found.

The script profiler is not part of it: the same 40 days with the profiler
off (`noprof_q2`) gave weekly ticks of 6.0, 7.3, 6.3, 7.0, 7.5 and 11.5 s
of wall time against 5.9, 6.7, 6.3, 7.3, 7.2 and 11.6 s with it on.

**No change is proposed.** The only lever found is the vanilla define, and
both values tried stopped the Logothesion's investors buying government
levels at all, which takes a rule of the game away. In five weeks of
January and February 2044 no pass was slow (`base2`: 0.9 to 2.5 s). The
runs are single ones of one save, so the 14% is this country in this
spring, not a general figure.

What is known, the two guesses at the cause and the tests that would tell
them apart are in #2437.

### 7. Batching switches itself off for a month while the queue is full

Found last, in the 90-day runs of the 2044 copy (finding 5), and it
corrects how this report first read their three slow passes: they are not
purchase passes.

In all five runs of the 2044 copy, the unchanged build included, the log
has the same two lines:

```
TE_BI off country=BYZ date=March 13, 2044 placed_home=288 maxq=1000 months_on=45 queue=1000
TE_BI on  country=BYZ date=April 12, 2044 placed_home=995 picks_home=995 picks_other=178 maxq=1000 queue=1000
```

Batching had been on for 45 months. It stops when the investors place
fewer than `te_bi_off_levels` (400) levels at home in a month, and in the
month to 13 March they placed 288 (241 with the reserve at 40, 202 at
200), though the queue stood at the engine's 1,000 the whole time. In the
month without it the engine placed 995 levels at home one decision each
(1,666 with the reserve at 40), the weekly passes of 25 March, 1 April and
8 April took 8.1, 3.8 and 1.3 s against 1 to 2.6 s in the weeks before
(10.5, 11.7 and 15.7 s with the reserve at 40), and on 12 April batching
came back on, since 995 is over `te_bi_on_levels` (800).

- **The cost** of that month, unchanged build: about 8 s more than a month
  with batching on. With the reserve at 40, about 35 s more.
- **It will recur** whenever a month's placements at home fall under 400,
  and each time costs a month of single picks before the 800 brings
  batching back. The runs here end on 22 April, so how often is not
  measured.
- **Why placements were low is not known.** The queue was full, so the
  investors were not short of money or decisions; fewer levels finished
  that month, so fewer slots came free. Whether batches themselves slow
  the queue's turnover (a hundred levels of one building finish slower
  than a hundred buildings' single levels) would be worth a look: the
  month without batching placed three times as many levels.
- **The reserve feeds the test.** The reserve's single picks count as
  levels placed at home, so a smaller reserve lowers the count (241
  against 288) and brings the switch-off nearer, which is part of why
  #2436 does worse.
- The 2043 runs have no such lines: batching stayed on throughout, and
  their slow passes are the purchase passes of finding 6.

**Not changed here; draft PR #2439 changes it.** The thresholds are the
owner's rule for when batching applies ("once we're building hundreds of
levels a week"), so the change is its own PR for their decision: a
batching country stops only when its queue no longer reaches the engine's
limit, which the rule already reads (`var:te_bi_maxq`), and no longer for
a month under 400 placements. One run of the 2044 copy with it
(`nooff_44_85`) against the unchanged `base_44_90b`:

| | Unchanged | #2439 |
|---|---|---|
| `TE_BI off` lines | 1 (13 March) | 0 |
| The passes of 25 March, 1 April, 8 April | 8.1, 3.8, 1.3 s | 2.5, 1.5, 1.8 s |
| Tick tasks a week, the first 8 weeks | 7.55 s | 7.35 s |
| Tick tasks a week, 11 weeks | 8.44 s | 7.64 s |
| The investors' task a week, 11 weeks | 2.80 s | 2.10 s |
| All building levels in the country, day 75 | 1,431,095 | 1,431,956 |

The two runs are the same game for the first eight weeks, so their 0.2 s
there is noise and the gain is the month that used to go without
batching: about 9% of the 11 weeks. Batching through the slow month did
not build less (861 more levels at day 75, every building counted). What
it gives up: the 400 test also stopped a country whose investors had moved
most of their building abroad; such a country now goes on batching while
its queue still fills. Issue: #2438.
