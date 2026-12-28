# New map deposits: old saves and the hint in the state panel

One check on the owner's laptop, one launch, about 15 minutes. Nothing is deployed. It answers:

1. Does a save made before the new deposits load, and does it get them?
2. In 1836, does the state panel show its Discoverable Resources tile before the technology is known?

The tile and its tooltip never name the resource ("There are undiscovered resource deposits in this state"). One
player reports that the base game shows it from the start of a game.

**Before:** the coordinator's word that the laptop is yours, no game open, nobody using it, the wall charger in, Steam
signed in. Read `.claude/skills/game-qa/SKILL.md` first. `C:\vic3te-data\laptop_free.txt` must be there: delete it before
the launch, write it again after `stop`. A `held` or a refusal that the reply's `next` does not settle: stop and report.

## Run

In the QA checkout, clean, on this branch:

    P=docs/testing/probes/map_deposits_2026_12_25
    .venv/bin/python scripts/analysis/qa_build_variant.py /mnt/c/vic3te-data/variants/dep_build
    cp $P/te_qa_deposits.gui gui/
    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 \
      --as GBR --add-mod 'C:\vic3te-data\variants\dep_build' --save te_qa_copy_laptoptrial_20261223 \
      --setup dep_read=$P/dep_read.txt
    python3 -m game_qa run-setup dep_read
    python3 -m game_qa gui-show te_qa_deposits --context player
    python3 -m game_qa stop
    rm gui/te_qa_deposits.gui

The save is Great Britain, February 1836, made on 2026-12-23, before the deposits.

## Read

| `TE_QA_DEP` lines in `debug.log` | Meaning |
|---|---|
| `old` YES twice and `none` NO | The check works. Anything else: the two `new` lines say nothing |
| `new` NO, twice | The save loads and lacks the new deposits: a new game is needed for them |
| `new` YES, twice | The save picks them up: the release note must not say a new game is needed |

| `gui-show` crop | Meaning |
|---|---|
| `TILE SHOWN` under Shanxi and Guizhou | The tile is on before any country has the technology, for the deposits the map already had. The new ones will do the same in a new game |
| Four names, no `TILE SHOWN` under those two | The tile waits for something, so the new deposits give nothing away either |
| `crop: null` or an empty name | The probe failed: open Shanxi's panel on the map and look for the tile |
