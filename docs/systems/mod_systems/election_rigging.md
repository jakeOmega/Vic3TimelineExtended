# Election Rigging

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

The mod changes one thing about vanilla's rigged elections: when the AI chooses to rig one. The override is `events/00_te_election_rigging_overrides.txt`, held to its rules by `test_election_rigging_override.py`.

## How a result is counted

A party's votes are its support times its momentum, as a share of all parties' (read from saves of a 2026 game, 2027-01-02: it gives 72 finished elections to about 3 points). Momentum was 1 for the votes the 2026 start holds on its first day, and each campaign sets it afresh:

- **The draw:** `INITIAL_MOMENTUM_MIN` to `_MAX`, vanilla's 0.5 to 1.5, and the party leader's popularity x 0.005.
- **Campaign events:** 0.1 to 0.3 each (`momentum_small` to `_large`), and the split vote of [Party Positions](party_views.md), up to 0.2. Small: after a campaign's first two weeks results moved about 4 points.
- **Rigging:** +1.5 for one party and -0.5 for every other. Vanilla's `caciquismo.2` ("The Right Result") asks every country without a Tradition of Free Elections as its campaign opens; `caciquismo.1` is the same question under the Electoral Clientelism amendment. It costs 15% Electoral Confidence and mutes the other campaign events for a year (`mute_election_events`).

## The AI's choice

Vanilla's AI weighs each party at 5 and an honest vote at 12 to 20, whatever its laws and whoever the party. Of 52 campaigns in four saves it had rigged 31, 17 of them for a party out of government: Canada, the United States, France, New Zealand. Rigged, the vote stood about 35 points from support and 17 of 31 leaders changed; honest, 8 points and 3 of 21.

The override multiplies each party's weight:

| Where | Weight |
|---|---|
| The party has no group in government | 0 |
| Right of Assembly | x 0.3 |
| Protected Speech | x 0.1 |
| Censorship or Outlawed Dissent | vanilla's |

Worked out for the same 52 campaigns, that is about 4 rigged instead of 31. An honest vote adds a step toward Tradition of Free Elections (five, vanilla's count), so free countries reach it in about twenty years and can't be rigged after.

A player's options, their cost and their size are vanilla's. So is `caciquismo.1`, where the bosses pick the winner. The draw is vanilla's too: 8 points is an ordinary upset, and narrowing it would make campaigns matter less.

## Checking a game

A country holding the variable `mute_election_events` rigged its last election within the year. A save's `election_manager` holds each party's `momentum`, `raw_votes` (support) and `last_votes`. A launch should log `Duplicated event ID 'caciquismo.2'` with the mod's file as the New Location. The override has not been seen in a game yet.
