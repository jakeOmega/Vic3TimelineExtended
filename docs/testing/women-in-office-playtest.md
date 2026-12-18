# Protected Class and women in office: play-test list

`common/character_interactions/te_vanilla_women_in_office.txt` restates vanilla's Grant Leadership and both Grant
Command interactions with `REPLACE:` so that Protected Class, like Women's Suffrage, lets a woman lead an interest
group or take command. The copies were rebuilt from the committed `vanilla_parsed/` snapshot (1.15.2), not from the
installed game, and passed the offline gate only (`test_women_in_office_interactions.py`, the audits). In-game checks
don't gate a merge (CLAUDE.md, "In-game checks"); work through these the next time the game is up.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main` once merged).
- **A save** with a country under Protected Class that has a female agitator, and a female ruler if one is at hand.
- **Logs.** Read `debug.log` first, then `error.log`. Search both for `te_vanilla_women_in_office.txt`.
