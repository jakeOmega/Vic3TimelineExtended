# Luminaries play-test checklist

What only the game can show of the Luminaries system (2026-12-22, [`luminaries.md`](../systems/mod_systems/luminaries.md)).
None of it gates a merge. Read `debug.log`, and search it for `te_lum`.

## Self-checks

| Name | What it checks | If BROKEN |
|---|---|---|
| `te_lum_role_kept` | From 1841, a luminary created four years before is alive and holds a role of the mod's own | The engine culls them. Give them vanilla's `character_role_notable` beside ours, or in its place with the kind told by `te_lum_job` |
| `te_lum_1836` | At the first year's start, at least 20 of the 25 real luminaries are alive and five are 52 or older | Read the log for `character_templates_utils.cpp` and the template it names (`te_lum_templates.txt`); a mod's own role in a template may be refused, in which case pass `role` in `te_lum_real` |
| `te_lum_home` | At the second year's start, every luminary has a home state | `set_home_state` does not take on these characters at all. The card already leaves the state out; the game's own tooltip would go on showing NULL_STATE |
| `te_lum_move` | The first luminary to move lives in the new country and kept the role | `transfer_character` drops the role or fails. Add the role again after the transfer; if the transfer itself fails, create the character afresh in the new country and copy the `te_lum_*` variables |
| `te_lum_job` | The first star, aviator or astronaut born in the game has a job the month after | The finishing touches of `te_lum_star_make` and `te_lum_pioneer_make` don't run. `te_lum_job_check` still gives each a job and, for a pioneer, their fame within a month, but no feed message comes and an astronaut is taken for an aviator |

## To look at

1. An AI makes offers: after ten years of an observer or ordinary game, some feed messages or `te_lum_no` lists show
   AI offers answered. Nothing shows the player when it never happens.
2. The rule switched off mid-game: within a month the section is gone, both modifiers are off, and no scientist or
   artist is left in the character list.
3. A revolution's winner: its luminaries, bonuses and list are right a month after the war.
4. The window's rows: our appeal and the chance are figures, not blanks (a `GuiScope` with a character as
   `scope:te_lum_c`, proven before only for markets and script containers).
5. An athlete's retirement (ten years after they appear, so not before the 1900s): the feed message comes, the role is
   gone from the character, and the count in the section falls by one. A log line naming `te_lum_retire` or `te_lum_job`
   means it did not end cleanly.
6. An AI country with a star on tour (`te_lum_stand_tour`) loses the modifier within a month of the peace.
7. An AI's expedition that succeeds makes its leader an explorer within two months of the end (`te_lum_exp_c`; the
   AI's is a simulation of a year, with the leader stored on the character alone), and one that fails makes nobody.
8. An astronaut appears when an AI country completes Orbital Flight, and `te_lum_astronauts` is on it from the next
   month.
9. A public stand: `event te_lum_stand_events.4` can't run from the console without its scopes, so wait for one. An exiled
   author lives in the new country the same month, and the movement holds its modifier.
