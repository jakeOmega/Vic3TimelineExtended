# Test: soldiers and officers in social classes of their own (#627, parts 2 and 3)

Service and Proprietary Citizenship set acceptance by social class. This test asks the game three things
before either is written. Nothing here is in the mod: it is a variant folder loaded beside it.

**Needs Jake's OK for the launch, and the PC free.** Never load one of his saves directly; copy it as
`te_qa_copy_<name>`. Use the game-qa skill. Run it with nothing else changed in the deployed mod.

1. Do acceptance minimums and maximums work for the ordinary classes (vanilla uses them only for castes and Edo)?
2. Do soldiers and officers work as classes of their own, also for Hindu pops in India?
3. Does a save made without those classes load, and move its soldiers and officers over?

## Steps

Copy `variant/` to a folder outside the game's user-data folder, e.g. `D:\vic3te-data\cit-class-variant`,
and `setups/` somewhere readable. Copy the files; no links.

**Run A, old save (question 3 first, since a pop without a class can crash the game).** `--save` with a copy of the
1900 overnight save, which was made without the variant.

    python3 -m game_qa start --permission "<his words>" --as AUS --save te_qa_copy_<name> \
      --add-mod 'D:\vic3te-data\cit-class-variant' \
      --setup classes=cit_classes.txt --setup s_on=cit_service_on.txt --setup s_read=cit_service_read.txt \
      --setup p_on=cit_proprietary_on.txt --setup p_read=cit_proprietary_read.txt

1. `run-setup classes`, then `enter-game`, `advance 35`, `run-setup classes` again.

**Run B, fresh 1836 game.** The same without `--save` (the harness then makes a fresh save with the variant).

1. `run-setup classes`; `enter-game`.
2. `run-setup s_read` (before), `run-setup s_on`, `advance 35`, `run-setup s_read` (after).
3. `run-setup p_read` (before), `run-setup p_on`, `advance 35`, `run-setup p_read` (after).
4. `run-setup classes`; `stop`.

## Reading it (`grep -a TE_QA_CIT` in debug.log)

| Line | Works | Does not |
|---|---|---|
| `classes` | `unclassed=0`, `fighters_in_old_class=0`, `fighters_in_new_class` above 0 | Run A, first read only, above 0: the save keeps old classes until something updates them. Still above 0 after 35 days: old saves break |
| `service` / `proprietary` after | `below_min` and `above_max` are 0 for every class | A class that was above 0 before and stays so: its limit is ignored |

- A class at 0 both before and after proves nothing. AUS is there for the default classes, BIC for the caste ones.
- Compare the ordinary classes with the caste ones: `brahmins` and `shudras` limits are vanilla's own, so if those fail
  too, suspect the test (a limit may need longer than 35 days) before the mechanism.
- Check `error.log` for `te_cit_`, `social_class` and `_acceptance_`.

## What each answer means

- All three work: build Service, then Proprietary, with the caste laws' own lines copied to the split classes.
- Ordinary classes work, the split does not: Proprietary can be built without its soldier and officer lines; Service cannot.
- Limits ignored for ordinary classes: neither can be built this way. Go back to Jake.

