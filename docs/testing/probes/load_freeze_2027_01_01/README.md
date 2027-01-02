# Does PR 3580 end the load freeze? New 1836 games with and without it

On 2026-12-31 two builds (#3447, #3449) froze in four of four harness fresh-save launches. #3580 takes out the effect that
led back to itself. This compares one of those builds, `14aed67de` (#3447's head), with the same build plus #3580's one file.
On the owner's laptop, nothing deployed, about 10 to 15 minutes a try.

**Result (2027-01-01):** without the fix it froze in 2 of 2 tries, with it it loaded in 3 of 3 (417 to 442 s to the fresh save). Both
dumps show the known fault in one thread, at the same place in the exe (+0x357c154, 1.15.3) as the 1946 start's stuck process.
Three or four cores stayed busy. The two scripts were mended during the run; the copies here have been mended the same way since, and
have not been run again. Not tested: current `main`, #3449's build, a start from the launcher.

**Before:** the coordinator's word; no game open, nobody using it, wall charger, Steam signed in; 6 GB of RAM free or more and
under about 15 GB committed. Read `.claude/skills/game-qa/SKILL.md` first. A `held`, or a refusal its `next` does not settle: stop
and report. Leave alone Modern Day's folders `main_mod` and `main_mod_2026Start`, its April 1 and October 1 saves, and every
file this check did not make.

## 1. Build (no game)

In the QA checkout, if it is clean (`K` is this folder, copied out first so a checkout can't take it away):

    W=/mnt/c/vic3te-data/load-freeze ; mkdir -p $W ; cp -r docs/testing/probes/load_freeze_2027_01_01 $W/kit
    git fetch origin pull/3447/head && git checkout --detach 14aed67de
    .venv/bin/python scripts/analysis/qa_build_variant.py $W/build
    python3 $W/kit/make_pair.py $W/build "<installed mod folder>" $W/pair 3
    git checkout --detach origin/main ; python3 -m game_qa doctor

## 2. One try

The watcher first, in Windows, in the background (`NAME` is plain_1, fixed_1, ...):

    powershell.exe -ExecutionPolicy Bypass -File 'C:\vic3te-data\load-freeze\kit\dump_when_hung.ps1' -Out 'C:\vic3te-data\load-freeze\NAME.dmp'

then

    python3 -m game_qa start --permission "<the standing yes>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --as GBR \
      --add-mod 'C:\vic3te-data\load-freeze\build' --add-mod 'C:\vic3te-data\load-freeze\pair\NAME'

`start` makes a fresh save first, and that launch is the test. Keep the wsl call that ran it open until `stop`.

- **Frozen:** the reply is `load_hung` and the watcher said HUNG with about four busy threads. Silent logs with no busy thread,
  almost no free RAM or a dwm.exe event are a stall for lack of memory: no result, repeat the try.
- **Loaded:** the fresh save was made. What happens to the second load is worth a line in the report, not a verdict.

Then `python3 -m game_qa stop`, every time, and read its reply for a hold before the next try.

## 3. Order

plain_1, fixed_1, plain_2, fixed_2, fixed_3. If plain_1 and plain_2 both load, stop: the machine does not show the freeze, and the
fixed loads prove nothing. If a fixed one freezes, stop and keep its dump.

For each dump: `python3 $W/kit/read_dump.py <the checkout> <dump>`. The known fault is one thread that lists `sr_bt_each_unit`, then
`sr_bt_engaged` or `sr_bt_loss`, then `sr_bt_each_unit` again.

## 4. After

The last `stop` restored with no hold, the installed mod is unchanged (this check never writes it), no game is running, and the
checkout is back where it was. Keep the dumps and the run folders; `build` and `pair` may go, since this check made them.
