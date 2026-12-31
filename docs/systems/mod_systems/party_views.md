# Party Positions

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Party Positions (`gen_party_views.py`)

Vanilla's `join_weight` sorts interest groups mostly by what kind of group they are, and knows a leader only where a line names that leader's ideology. So a Petite Bourgeoisie under a Liberal leader still joined the Conservatives, and a Multiculturalist's Intelligentsia joined nobody. Since 2026-12-31 each party also has positions, and a group is drawn to the parties that agree with its leader and itself (item 6 of the general rules from the 2026 start; owner's rule: nothing names a country, a faith or a state).

- **Issues** (`ISSUES`): fifteen, from the franchise to automation, each a pair of ends named by one or two laws. A view runs from 2 to −2 and is read with `law_stance`, which works on a leader, an interest group and a movement alike, so a new ideology with stances needs no line here.
- **Positions** (`PLATFORMS`): what each of the fourteen parties stands for, 1 or −1 for an end, more where it is what the party is for.
- **The pull** (`te_party_fit_<party>` on the interest group): the leader's view of each issue × 3 plus the group's own × 1 (its ideologies with its leader's), times the party's position, summed, held to ±15. A Moderate leader has no views, so the group's own decide.
- **The issue of the day** (`te_party_issue_<issue>` on the country, for 365 days): the issue the country's movements care about most, support × strength of feeling, at least 0.05. On it the group's view counts × 3 more (`te_party_day`), and the affiliation tooltip names the issue. When the year is up the next is picked.
- **Reach** (`te_party_views_reach`): nothing under Landed Voting, a quarter under Wealth Voting, half under Census Voting, all of it otherwise. Parties of notables have no platform. It also keeps 1836 as it was.
- **Where it sits in `join_weight`**: ahead of the First Past the Post bonus and the size chain, so a full party stays full. `available_for_interest_group` is untouched, so a party closed to a kind of group or leader stays closed.
- **When**: `te_party_views_refresh` for every country with a voting franchise as a campaign opens and on its monthly pulse. The join weights read variables, because they are scored many times a month. A new leader counts from the next pulse.

**Files.** Generated: `common/script_values/te_party_views_values.txt`, `common/scripted_effects/te_party_views_effects.txt`, and the terms in every `join_weight` (`view_lines`, through `gen_party_join_weights.py`; by hand in the mod's green, populist and technocratic parties). Hand-written: the weights in `common/script_values/te_party_views_weights.txt`, which need no rerun, and `common/on_actions/te_party_views_on_actions.txt`. Tests: `test_party_views.py`. Play-test list: `docs/testing/party-views-playtest.md`.

**To change a position or an issue**: edit the tables in `scripts/generators/gen_party_views.py`, run it, then `gen_party_join_weights.py` (needs vanilla's party files), paste the changed terms into the mod's three parties, and run both starts' `tools/build_parties.py`, which copy the weights. A new party type needs a row in `PLATFORMS`.

### The offline model

`scripts/analysis/party_model.py` scores every group against every party from the script itself. `leaders` prints each group's party by its leader's ideology, before and after; `modern` holds the 2026 start's countries against the parties its table names; `explain TAG GROUP` prints every line of a score. It is a model: it doesn't know the engine's order of choosing, journal entries or modifiers.

What it gave on 2026-12-31, with random leaders and clout, 60 countries a row:

| Laws | Groups that change party | Groups in no party, before and after |
|---|---|---|
| Wealth Voting, monarchy (1836) | 6% | 55, 46 |
| Census Voting, republic (1836) | 7% | 44, 34 |
| Census Voting, monarchy (1870) | 8% | 42, 29 |
| Universal Suffrage (1910) | 16 to 18% | 39, 10 |

In the 2026 start's 21 democracies, without its tie, 72 of 147 groups land in their real party (61 before) and 13 in none (31 before). Of the 36 whose leader the start names, 28 do (23 before). The rest mostly have a Moderate for want of a leader: 108 of the 147 can be brought home by some leader's ideology.

### What a start at another date sets

Nothing is required: the views are read on the day the campaign opens. To put a group in the party it belongs to, give it a leader with the right ideology, and give a two-party country First Past the Post with its two majors marked. A start that also ties groups to parties (`te_modern_start_party_home`, `te_late_start_party_home`) keeps the tie at 80, above the most the views and vanilla's terms add up to.

### Open: a large group splitting

An interest group has one party in the engine, so a group can't split in two. Three ways to show it, none built (the owner's choice):

1. **A split vote** (recommended). Where a powerful group's own views and its leader's point to different parties, its dissenters give the other party momentum in each election campaign, more the further apart they are. Nothing moves permanently, and electing a leader who suits the members ends it.
2. **Dissenting seats** in the Legislature, which is switched off: part of the group's seats vote with the other party.
3. **A breakaway**: the group changes party after an election it lost while split. The strongest effect, and the most likely to annoy.
