# Party Positions

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Party Positions (`gen_party_views.py`)

Vanilla's `join_weight` sorts interest groups mostly by what kind of group they are, and knows a leader only where a line names that leader's ideology. So a Petite Bourgeoisie under a Liberal leader still joined the Conservatives, and a Multiculturalist's Intelligentsia joined nobody. Since 2026-12-31 each party also has positions, and a group is drawn to the parties that agree with its leader and itself (item 6 of the general rules from the 2026 start; owner's rule: nothing names a country, a faith or a state).

- **Issues** (`ISSUES`): fifteen, from the franchise to automation, each a pair of ends named by one or two laws. A view runs from 2 to −2 and is read with `law_stance`, which works on a leader, an interest group and a movement alike, so a new ideology with stances needs no line here.
- **Positions** (`PLATFORMS`): what each of the fourteen parties stands for, 1 or −1 for an end, more where it is what the party is for.
- **The pull** (`te_party_fit_<party>` on the interest group): the leader's view of each issue × 3 plus the group's own × 1 (its ideologies with its leader's), times the party's position, summed, held to ±15. A Moderate leader has no views, so the group's own decide.
- **The issue of the day** (`te_party_issue_<issue>` on the country, for 365 days): the issue the country's movements care about most, support × strength of feeling, at least 0.05. On it the group's view counts × 3 more (`te_party_day`), and the affiliation tooltip names the issue. When the year is up the next is picked, and so it is after a civil war, whose winner can inherit the other side's too.
- **Reach** (`te_party_views_reach`): nothing under Landed Voting, a quarter under Wealth Voting, half under Census Voting, all of it otherwise. Parties of notables have no platform. It also keeps 1836 as it was.
- **Where it sits in `join_weight`**: ahead of the First Past the Post bonus and the size chain, so a full party stays full. `available_for_interest_group` is untouched, so a party closed to a kind of group or leader stays closed.
- **When**: `te_party_views_refresh` for every country with a voting franchise as the game starts and on its monthly pulse. The join weights read variables, because they are scored many times a month. A new leader counts from the next pulse.

**Files.** Generated: `common/script_values/te_party_views_values.txt`, `common/scripted_effects/te_party_views_effects.txt`, and the terms in every `join_weight` (`view_lines`, through `gen_party_join_weights.py`; by hand in the mod's green, populist and technocratic parties). Hand-written: the weights in `common/script_values/te_party_views_weights.txt`, which need no rerun, and `common/on_actions/te_party_views_on_actions.txt`. Tests: `test_party_views.py`. Play-test list: `docs/testing/party-views-playtest.md`.

**To change a position or an issue**: edit the tables in `scripts/generators/gen_party_views.py`, run it, then `gen_party_join_weights.py` (needs vanilla's party files), paste the changed terms into the mod's three parties, and run both starts' `tools/build_parties.py`, which copy the weights. A new party type needs a row in `PLATFORMS`.

### The split vote (`te_party_split_group`)

An interest group has one party in the engine, so a group can't split in two. Its members can still disagree with where their leader took it, and in each election campaign they lend momentum to the party they like better (the owner's choice, 2026-12-31, over dissenting seats in the Legislature and a group that breaks away).

- **When**: once a campaign, at the country's first monthly pulse in it, after every group has picked its party. `te_party_split_done` on the country marks it and goes at the first pulse after the campaign.
- **Who**: a group in a party, with a leader and at least 10% clout.
- **What the members think**: on each issue the group's view less its leader's, or the leader's where they have none of their own, times 4, so it weighs as much as group and leader do in a fit.
- **Which party**: of the active parties, the one whose positions suit the members best, if it suits them better than their own party and the group with its leader likes it no better than its own. A group kept from a party it likes better *with* its leader isn't quarreling with the leader, so it lends nothing. A Moderate has no views, so never splits a group.
- **How much** (`te_party_split_momentum`): the difference in fit × clout × 0.05, at most 0.2, so 10 points and 20% clout make 0.1, a small election event. Under 0.02 nothing happens. It counts once and nothing is taken from the group's own party. Reach is in the fits, so Landed Voting has none and Wealth Voting little.
- **What the player sees**: a feed notice naming the group, its leader and the party. A leader closer to the members ends it.

By the offline model with random leaders, about one large group in four is split, one a country, mostly by a leader far from the group's habits. In the 2026 start three are: the Liberal-led Petite Bourgeoisie of France, South Korea and Taiwan, whose members lean Conservative (`party_model.py splits`).

### The offline model

`scripts/analysis/party_model.py` scores every group against every party from the script itself. `leaders` prints each group's party by its leader's ideology, before and after; `modern` holds the 2026 start's countries against the parties its table names; `splits` lists the 2026 groups whose members would lend another party momentum; `ties` shows how far the 2026 start's own weight holds each group in its party; `explain TAG GROUP` prints every line of a score. It is a model: it doesn't know the engine's order of choosing, journal entries or modifiers.

What it gave on 2026-12-31, with random leaders and clout, 60 countries a row:

| Laws | Groups that change party | Groups in no party, before and after |
|---|---|---|
| Wealth Voting, monarchy (1836) | 6% | 55, 46 |
| Census Voting, republic (1836) | 7% | 44, 34 |
| Census Voting, monarchy (1870) | 8% | 42, 29 |
| Universal Suffrage (1910) | 16 to 18% | 39, 10 |

In the 2026 start's 21 democracies, without its tie, 72 of 147 groups land in their real party (61 before) and 13 in none (31 before). Of the 36 whose leader the start names, 28 do (23 before). The rest mostly have a Moderate for want of a leader: 108 of the 147 can be brought home by some leader's ideology.

### What a start at another date sets

Nothing is required: the views are read as the game starts. To put a group in the party it belongs to, give it a leader with the right ideology, and give a two-party country First Past the Post with its two majors marked. A start that also ties groups to parties (`te_modern_start_party_home`, `te_late_start_party_home`) keeps the tie at 80, above the most the views and vanilla's terms add up to.
