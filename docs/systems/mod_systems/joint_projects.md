# Joint Projects

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What It Is

An international organization ([organizations.md](organizations.md)) whose members pay for one great work together and share what it
gives: purpose 8, with no other beside it, for anyone (basis 5), and one for each work in the world (`te_io_jp_open`). It uses the same
container, window, rules, votes and AI. `te_io_is_joint = yes` asks an organization; `te_io_jp` on it says which work.

The founder may build alone: the two-willing minimum and the end of one-member organizations don't apply (owner, 2026-12-30). While the
organizations rule is on, the four wonders can be built no other way (`te_io_jp_alone` in their `possible`, the owner's idea too).

**Not built:** the polar year, a vaccine campaign, a launch program, planetary defense, megaprojects, buying another's share, theft of
the plans, ties to luminaries or the World Prize, a vote on the host city, closing a canal to an enemy. Every figure is a first
proposal, and none of it has been seen in game (2026-12-31).

**Files:** `te_io_joint_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `scripted_guis`), the modifiers at the
end of `te_io_modifiers.txt`, `te_io_events.12` and `test_te_io_joint.py`.

## The Works

| `te_io_jp` | Work | Technology | Where | Points | Reward, with +2% prestige |
|---|---|---|---|---|---|
| 1 | Suez Canal | Colonization | Sinai | 5,000 | +10% trade capacity |
| 2 | Panama Canal | Civilizing Mission | Panama | 5,000 | +10% trade capacity |
| 3 | Channel Tunnel | Globalization | Home Counties | 5,000 | +10% trade advantage |
| 4 | International Space Station | Satellite Communications | founder's capital | 10,000 | +0.3 Space Race progress a month |
| 5 | Large Hadron Collider | World Wide Web | founder's capital | 10,000 | +10% innovation |
| 6 | ITER | Fusion Power | founder's capital | 10,000 | +5% innovation |

A work that stands already is off the list while it stands: `te_io_jp_scan` sets and clears `te_io_jpw_<p>` once a year and whenever a
country picks one. The mark is apart from the one that keeps a standing wonder off countries' own build lists. When a finished work is
destroyed its organization closes the next month (`te_io_jp_stand`, `project_gone` in `debug.log`), and any other may build it again. The canals keep vanilla's decisions beside this. Whichever comes first wins, and an organization that is beaten to it closes
(`te_io_jp_over`).

## The Bill

- `te_io_jp_bill`: the points at the host's `te_construction_market_price`, fixed the month the first host sits down.
- **A share** (`te_io_jp_rate`) is in thousandths of GDP a year: the bill over four years, divided among the payers' economies, at most 5.
  So a few small members take longer, and when one stops the rest pay more, up to that cap.
- **What a member pays** (`te_io_jpl_<p>`): nothing, its share, or double. An AI pays its share while it has gold reserves. A subject its
  overlord brought pays nothing. The charge is `te_io_mod_jpd`, one for all its works, in the budget's Cultural Hegemony row.
- The month's money is counted a month later at the rate that was asked (`te_io_jp_collect`), before the new rate is set.

## The Host

Whoever holds the state in `te_io_jps`, if it has a seat with a vote (`te_io_jp_hosted`). Works 1 to 3 look for a country that holds the whole
region or, as vanilla's canals allow, a treaty port there. Works 4 to 6 take the founder's capital, or the member with the largest economy and
the technology once the founder is gone. Without a host the rate is 0 and what is paid is kept; after 120 months the members give up.
An AI country that holds the site asks for a seat by itself (`te_io_jp_welcome`).

## Finishing and Rewards

- `te_io_jp_finish` weighs each member's part (`te_io_jp_effort`: paid / bill x the members' wealth / its own GDP, 0 to 1.5), teaches the
  host the technology if it lacks it, since `create_building` builds nothing without it, and raises the building. The self-check
  `te_io_joint_built` reads the result two days later.
- The part is fixed then (`te_io_jpq_<p>`). A later member has none.
- The rewards run while the host has a seat (`te_io_jp_runs`). A host that walks out has -50 relations with every member and +10
  infamy; one that lost the land has neither (`te_io_jp_watch`). When the land's holder joins, the rewards are back.

## The AI

A country at peace with money, which is a major power or holds all of Sinai or Panama, may start one it has the technology for
(`te_io_jp_ai_any`). The stance (`te_io_why_joint`) is +25, +40 more for whoever holds the site, -40 with no gold reserves, and far below
zero for an outsider once the work is finished.

## Tuning

The head of `te_io_joint_values.txt`, and the unit figures in `te_io_modifiers.txt`; `test_te_io_joint.py` holds the page's words to them.
`debug.log` has `TE_ORGANIZATIONS project_begun`, `project_done` and `project_lost`.
