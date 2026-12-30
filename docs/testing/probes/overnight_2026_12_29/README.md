# Overnight AI run on pickle, night of 2026-12-29

Start only when Jake is done for the night (the coordinator says so) and Modern Day's 15-minute game, if any, is over.
Build: `main` from 9891187b (PR 3281: organizations on by default) or later, with the air war (PR 3274), Rebellions and Proxy Warfare on by default. Check all three on the checkout first:
`te_air_war_rule` default enabled, `te_reb_on` and `te_proxy_war_on` read `NOT = { has_game_rule = te_rebellions_disabled }` (PR 3275), so older saves run them too, `te_occ_on` still `always = no`.

Jake's last lobby rules (read 23:55Z 12-29) already have organizations, the air war and Nationalization on, custom religions allowed,
assimilation hybrid. His newest save, `holy roman see_1974_02_07`, has the same. So organizations are in both runs.

## Order (about 9 hours; if there is less, shorten step 5 first)

| | What | Time |
|---|---|---|
| 1 | Update the checkout, `doctor`, save copies, deploy `main` (`--checksum`) | 15 min |
| 2 | Short 1836 check: `fixture --until 1836.3.20`. Load errors, DLC, self-checks | 10 min |
| 3 | A 1.8.0 save, three months (`--days 30 --max-days 95`), the eight checks in `docs/testing/release-1.8.0-saves-playtest.md` | 30 min |
| 4 | Late run: a copy of the 1974 save, AI only, 3.5 h, about 10 to 15 years. Bombers, organizations, warming, late speed | 3.5 h |
| 5 | 1836 run, unattended, to the year the time left allows (1900 takes 4.9 h by the harness's estimate) | rest |

The late run goes before the 1836 one because it answers most of the questions (nobody has a bomber in 1836 to 1935).

## Commands (WSL, repo checkout; O=/mnt/d/vic3te-data/overnight-2026-12-29)

Copy `/mnt/project-files/overnight-2026-12-29/{tools,variant}` to the PC; the variant goes to `D:\vic3te-data\variants\te_overnight_log`.
Late save: copy to `save games/te_qa_copy_late1974_20261229.v3` and `cmp`; never load the original.

    tools/keep_saves.sh "<save games>" $O/late/saves 1 &
    python3 tools/late_run.py --save te_qa_copy_late1974_20261229 --as TNG --hours 3.5 --days 100 --probe --out $O/late --permission "<Jake's words>" \
        -- --unresponsive-s 120 --slow-load 3 --add-mod 'D:\vic3te-data\variants\te_overnight_log'
    python3 -m game_qa fixture --until 1900 --dry-run
    python3 -m game_qa fixture --until 1900 --max-hours H --permission "<Jake's words>"      # with keep_saves.sh ... 5 beside it

Played country: Tonga (TNG, one state); if it is a subject or at war, NEP, URU or MLD.
After the first month of step 4: `TE_ONL W`, `AW`, `AO` and `ORG` lines must be in the run folder's `debug.log`, else stop and mend the variant.

## Trust a run only if

- `debug.log` has no "Could not find item in store backend" (a game without DLC).
- No test, audit or render runs beside the game. Pantheon isn't using the graphics card.
- `stop` answers `restored` and `doctor` is clean. A `held` answer goes to Jake, and nothing more is started.

## Reading it

- `tools/read_onl.py <debug.log>`: warming, armies, defaults, Air Bases and their cost against the budget, raids, organizations, rebellions, garrisons, arms, DLC, broken self-checks.
- `scripts/analysis/ai_probe_report.py check` and `report`: economies, armies, debt, staffing (20 largest first).
- `scripts/analysis/log_triage.py`: script errors. `profile summary`, `timing` in the fixture's reply: speed.
- 1836 run: air war and organizations are read from the saves kept; `TE_REB` lines are in the log.

| Question | Worrying |
|---|---|
| Armies | battalions in the world falling year on year; many countries with none at war |
| Air Bases | cost over the budget for years, supply under half, owners in default more often than others, every AI mission 0 in every war |
| Raids | a raided country's GDP down by over a third |
| Rebellions | many more than a handful at a time; nearly all beaten within two years; most becoming civil wars |
| Organizations | more than about 25, or countries in more than four (12 on the 1974 save, the largest with 79 members) |
| Warming | 1.12 degrees in the 1974 save. Compare the yearly rise with about 0.02 degrees a year in the real world |
| Speed | over 2 s a game day in the 1970s and 1980s, or a jump in a big war |
