# Doubled production methods: the guard, and a repair

**Run on 2026-12-25** (laptop, one launch, Great Britain 1836, read from the 1 April autosave; committed memory peaked
at 51.5 of 55.3 GB):

| State | Pig iron | Crude tools | Verdict |
|---|---|---|---|
| Home Counties | 2 | 0 | The bare effect doubles; about 120 tools a staffed level against 60 |
| Yorkshire | 1 | 0 | The guard works on a method already running |
| Lancashire | 0 | 1 | A switch clears both copies |
| Midlands | 1 | 0 | Switching away and back repairs a doubled building |
| Lowlands, West Country | 1 | 0 | No verdict on rebuilds: Lowlands came out single without the guard |

Both `rebuilt` lines said NO. Lowlands did not double, so its rebuilt workshop did not start on pig iron, though most
of the country's workshops ran it. The rebuild question was answered the same
day by the 1946 start's own game: a trigger right after `create_building` saw the new building with its method 12 times
out of 12 (its `TE_LATE_START new_building` log line), so the guard covers rebuilds and nothing more is to do. The commands below are as run, except that the save is read with
`save_world_report.py`, since `save_country_probe.py --buildings` couldn't read a plain-text save then (it can since #3341).

One launch on the laptop, about 15 minutes. Nothing is deployed. It answers:

1. Does the guard in `te_activate_production_method` work on a building rebuilt in the same effect?
2. Does switching a doubled building to another method, and back, clear both copies?

**Before:** the coordinator's word that the laptop is yours, no game open, nobody using it, the wall charger in, Steam
signed in. Read `.claude/skills/game-qa/SKILL.md` first. `C:\vic3te-data\laptop_free.txt` must be there: delete it before
the launch, write it again after `stop`. A `held` or a refusal that the reply's `next` does not settle: stop and report.

## Run

In the QA checkout, clean, on this branch (it must hold PR 3141's guard):

    P=docs/testing/probes/doubled_methods_2026_12_25
    .venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/dm_build
    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 \
      --as GBR --add-mod 'C:\vic3te-data\variants\dm_build' --save te_qa_copy_laptoptrial_20261223 \
      --setup dm_1=$P/dm_1.txt --setup dm_2=$P/dm_2.txt --setup dm_3=$P/dm_3.txt \
      --setup dm_4=$P/dm_4.txt --setup dm_5=$P/dm_5.txt
    python3 -m game_qa enter-game
    for n in 1 2 3 4 5; do python3 -m game_qa run-setup dm_$n; python3 -m game_qa advance 2; done
    python3 -m game_qa advance <days to 3 April 1836>        # the last reply gives the date

The save is Great Britain, February 1836. The game writes its quarterly autosave on 1 April. **Copy it out before
`stop`**, which puts the old autosaves back:

    cp "<save games>/autosave.v3" /mnt/c/vic3te-data/dm_after.v3    # the newest autosave*.v3
    python3 -m game_qa stop
    python3 scripts/analysis/save_world_report.py buildings /mnt/c/vic3te-data/dm_after.v3 --offline

If a step runs late and 1 April has passed before `dm_5`, advance to 3 July instead.

## Read

The report names only the doubled buildings. For the six states, count `pm_pig_iron` and `pm_crude_tools` in each
workshop's `production_methods` in the save's text.

| State | What was done | Meaning |
|---|---|---|
| Home Counties | Doubled, left alone | Pig iron twice: the test works. Once: the bare effect does not double here, and nothing below says anything |
| Yorkshire | The wrapper, on a method already running | Once: the guard works |
| Lowlands | Rebuilt, method put back by the bare effect | Twice: the fault as it was. Once: a rebuild never doubled |
| West Country | Rebuilt, method put back by the wrapper | Once: the guard covers rebuilds. Twice, with Lowlands twice: it can't see the new building, so the restore must wait a day |
| Lancashire | Doubled, then switched to crude tools | Crude tools once and no pig iron: a switch clears both copies. Anything else: it does not |
| Midlands | Doubled, switched away and back | Pig iron once and no crude tools: this repairs an old save |

`TE_QA_DM` lines in `debug.log`: `rebuilt ... YES` means triggers see the rebuilt building and its method at once;
`switched ... YES` means a copy of the old method stayed after the switch.

Not tested: a player's click in the building panel, which may not act as the effect does.
