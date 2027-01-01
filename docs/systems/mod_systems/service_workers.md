# Service Workers

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Service Workers (`ig_te_service_workers`)

A ninth interest group, for people who work in services and small firms and belong to no union. **Off by default**, behind `te_service_workers_rule`: a first step to learn whether the game lets a ninth group vote and shows it in the politics panel (owner, 2027-01-01). Not seen in a game yet.

**Why.** The engine gives each group one party, and every laborer leans to the Trade Unions, so in the 2026 start 64% of Germany's laborers back the unions' party while 14% of its employees are in a union. By the 2026 project's offline estimate a group for the rest brings the average miss in vote shares from 38 points to 29, with the right party first in 10 of 20 countries.

- **Files.** `common/interest_groups/zz_te_service_workers.txt` (the group), `te_service_workers_values.txt` (its pull), `te_service_workers_triggers.txt` (the switch), `te_service_workers_on_actions.txt` (log lines only), `te_service_workers_modifier_types.txt`, and a text icon in `gui/zzz_te_service_workers_texticons.gui`.
- **Two locks keep it out of a game without the rule.** The engine asks `enable` once a month, and a group it refuses isn't in the country, so iterators and the panel shouldn't meet it. `pop_potential` admits nobody either, as the Better Politics Mod keeps its dormant groups, in case the first lock doesn't hold. The rule is written against its enabled setting, so a save from before it reads off. `TE_SELF_CHECK service_workers_absent` tests the first lock in every game.
- **Who.** Laborers, machinists and clerks off the farms. 150 in services (`bg_service`, `bg_urban_facilities` with the arts, tourism and company offices, `bg_trade`) and 40 anywhere else, so it grows as services do. Times 0.9 under Right to Associate, 0.7 under State-Controlled Unions, 0.6 under Sectoral Bargaining and 0.5 under Factory Councils, so it shrinks as unions organize. The Trade Unions' own pull is unchanged. All first guesses.
- **Borrowed.** The Trade Unions' ideologies without Proletarian, three vanilla traits, the Trade Unions' revolution map layer, and the picture of the politically unaligned. It has no commanders, executives, magnates or monarchs.
- **Parties.** None of its own: it joins whichever existing party suits it. By the offline model (`scripts/analysis/party_model.py`, 21 democracies of 2026, 15% clout), under a Moderate leader it joins the Socialists in 11, the Liberals in 3 and nobody in 7; under a Reformer or a Radical, mostly the Liberals.
- **What a whole version needs.** Ideologies, traits, leaders and a picture of its own; a party for it in each country (`companions/modern_start_2026/data/parties.csv` and its tools' `INTEREST_GROUPS`); and a pass over the script that names the Trade Unions, 177 files by the 2026 project's count. Laws, events, Private Actors and the tax code don't know it, so its approval moves only through its ideologies. The Private Actors generator leaves it out by name (`IGS_LEFT_OUT`, `private_actors_config.py`): saves hold a group's number there, so it must be added after the other eight.
