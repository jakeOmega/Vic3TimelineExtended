# Joint Projects

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What It Is

An international organization ([organizations.md](organizations.md)) whose members pay for one great work together and share what it
gives: purpose 8, with no other beside it, for anyone (basis 5), and one for each work in the world (`te_io_jp_open`). It uses the same
container, window, rules, votes and AI. `te_io_is_joint = yes` asks an organization; `te_io_jp` on it says which work.

A name built from parts takes the work as its place at first ("Suez Canal Council", the owner's idea, 2027-01-02): `te_io_nl` is then 11 to 16,
ten and `te_io_jp`. The form "Council of ... States" is hidden beside it.

The founder may build alone: the two-willing minimum and the end of one-member organizations don't apply (owner, 2026-12-30). While the
organizations rule is on, the four wonders can be built no other way (`te_io_jp_alone` in their `possible`, the owner's idea too).

**Not built:** the polar year, a vaccine campaign, a launch program, planetary defense, megaprojects, buying another's share, theft of
the plans, ties to luminaries or the World Prize, closing a canal to an enemy. Every figure is a first
proposal, and none of it has been seen in game (2026-12-31).

**Files:** `te_io_joint_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `scripted_guis`), the modifiers at the
end of `te_io_modifiers.txt`, `te_io_events.12` and `.18`, and `test_te_io_joint.py`.

## The Works

| `te_io_jp` | Work | Technology | Where | Points | Reward, with +2% prestige |
|---|---|---|---|---|---|
| 1 | Suez Canal | Colonization | Sinai | 5,000 | +10% trade capacity |
| 2 | Panama Canal | Civilizing Mission | Panama | 5,000 | +10% trade capacity |
| 3 | Channel Tunnel | Globalization | Home Counties | 5,000 | +10% trade advantage |
| 4 | International Space Station | Satellite Communications | founder's capital | 10,000 | +0.3 Space Race progress a month |
| 5 | Large Hadron Collider | World Wide Web, or what leads to it | host's best university state | 10,000 | +10% innovation |
| 6 | ITER | Fusion Power, or what leads to it | host's best nuclear state | 10,000 | +5% innovation |

A work that stands already is off the list while it stands: `te_io_jp_scan` sets and clears `te_io_jpw_<p>` once a year and whenever a
country picks one. The mark is apart from the one that keeps a standing wonder off countries' own build lists. When a finished work is
destroyed its organization closes the next month (`te_io_jp_stand`, `project_gone` in `debug.log`), and any other may build it again. The canals keep vanilla's decisions beside this. Whichever comes first wins, and an organization that is beaten to it closes
(`te_io_jp_over`).

## Begun Early

The owner's choice, 2027-01-01. The collider and the reactor are research, so they may begin one step before their technology is known; the
other four are construction and may not. `te_io_jp_research` asks for one of the two.

- **Who.** Whoever has every technology that leads to the work's own (`te_io_jp_leads_<p>`), to found it and to host it. A major-power AI founds one at
  half the weight of an ordinary project (`te_io_jp_ai_early`).
- **Research on the way** (`te_io_jp_teach`). At each quarter of the bill, each member that lacks the technology and has what leads to it gains 2.5% of its
  cost for a full share, by how well it has paid its part so far, up to 1.5 times that. It comes in steps of 0.25%, as `add_technology_progress`
  takes a literal. `te_io_jpe_<p>` counts a country's steps for good: 60 (15%) from any number of projects for that work.
- **Opening.** Paid in full, it waits for its host to have the technology (`te_io_jp_waits`): no bill, no reward and no end to the waiting.

**The host is voted on** until a quarter of the bill is paid (`te_io_jp_site_open`): motion 11 with the code 17, about the member that asks, once for each
(`te_io_jpv`). A vote begun in time counts, though the quarter is passed by its end. The founder hosts until then. The host pays double its share and can't choose otherwise, a player too. An AI asks if it is at
peace, can pay its full share and has half the host's economy or more. It votes by half its relations with the one that asks, less 10 (`te_io_jp_view`).

**What a start has to set** for one under way, after `te_io_draft` with `te_io_pk` = 8, `te_io_pb` = 5 and the founder's `te_io_jp_k`: `te_io_jps`, the state (its owner,
a member, is the host; it stays as set while that one sits); `te_io_jpb` and `te_io_jpd`, the bill and what is paid of it, in pounds; `te_io_y0`; and on each
member `te_io_jpy_<p>`, its payments, all adding up to `te_io_jpd`. The research of the quarters already paid counts as given (`te_io_jpe_<p>` on each member, its steps so far, keeps the 15% limit right). The building mustn't stand.
The 2026 start's ITER is one.

**Embargoes** between members of these two, or with one that applies, count for nothing (`te_io_heeds_embargoes`).

## The Bill

- `te_io_jp_bill`: the points at the host's `te_construction_market_price`, fixed the month the first host sits down.
- **A share** (`te_io_jp_rate`) is in thousandths of GDP a year: the bill over four years (`te_io_jp_span`; a start may give a work under way more, `te_io_jpn`, as the 2026 start gives ITER 20), divided among the payers' economies, at most 5.
  So a few small members take longer, and when one stops the rest pay more, up to that cap.
- **What a member pays** (`te_io_jpl_<p>`): nothing, its share, or double. An AI pays its share (a research host, double) while it is in
  surplus or owes less than half its credit limit, then less by degrees, and nothing at the limit or in default. The rule is the space
  agencies' (`te_io_sa_means`), and gold doesn't count: most members of a 2026 project have none. A subject its overlord brought pays nothing. The charge is `te_io_mod_jpd`, one for all its works, in the budget's International Organizations row.
- What a member pays is fixed for the month (`te_io_jpk_<p>`, set by `te_io_jp_ask`): it is charged that, and credited with the same a month later (`te_io_jp_collect`).
  A choice made on the way counts from the next month, or paying double for a day would count as a month of it.

## The Host

Whoever holds the state in `te_io_jps`, if it has a seat with a vote (`te_io_jp_hosted`). Works 1 to 3 look for a country that holds the whole
region or, as vanilla's canals allow, a treaty port there. Works 4 to 6 go to the founder, or the member with the largest economy that can
host once the host is gone: to its capital, or for 5 and 6 to its state with the most university or nuclear plant levels (`te_io_jp_site_worth`). Without a host the rate is 0 and what is paid is kept; after 120 months the members give up.
An AI country that holds the site asks for a seat by itself (`te_io_jp_welcome`). A player that holds a canal's land is asked, whatever the
door rule says, once for each owner and each set of terms (`te_io_jpa`, `te_io_jpao`).

## A Canal's Owner: Its Terms and the Tolls

Rules 17 and 18, the owner's choice of 2027-01-02; every figure is a proposal. Only the two canals have them (`te_io_jp_terms`), a new one with
the second choice of each. A canal begun before them keeps the first, as it always was.

| `te_io_u_17` | The owner gets | Worth to an AI owner |
|---|---|---|
| 1 | nothing extra | -30 |
| 2 | its land as its share: it pays nothing, and has all of the reward or more (`te_io_jp_spared`, `te_io_jp_won`) | -10 |
| 3 | that, and 15% of the bill as it is built | +10 |
| 4 | that, and 2% of the bill a year while the canal serves its members | +10 |

| `te_io_u_18` | Tolls | Worth |
|---|---|---|
| 1 | its own | 0 |
| 2 | none from members | -10 |
| 3 | none from anyone | -20 |

- **Who pays.** The others share the whole bill (`te_io_jp_wealth` leaves the owner out unless it has paid). The payment and the rent go through the budget
  like the bill: `te_io_jpo_<p>` from each member on `te_io_mod_jpd`, `te_io_jpi_<p>` to the owner on `te_io_mod_jpg`, set each month by `te_io_jp_terms_month`. A
  share with the payment on it, or the rent alone, is at most 0.5% of GDP a year. Rent falls on the members with a reward, by GDP. An owner
  with no other voting member pays like any founder.
- **A new owner** of a finished canal's land has the same terms from the month it joins; the old one keeps what it paid for (`te_io_jp_watch`).
- **Tolls**, once a month by `te_io_jp_tolls`. *Members pass free*: a treaty that script signs and ends with each member (`te_io_canal_passage`, `137_canal_tolls.txt`). The base game exempts a country
  from a country, not from one strait, so it covers every strait the host controls. That our article works by the base game's `is_toll_exemption` flag is unproven: the self-check
  `canal_tolls` asks, a month after the first is signed. Fallback: sign the base game's own `toll_exemption`, which asks that the host control a strait.
  *Nobody pays*: the host may have no Naval Fortification in its states at the canal (`te_io_mod_canal_open`, as the demilitarized zone does it), and one that stands is removed, with a notice to a player (`te_io_jp_forts`).
  The base game has no tolls and no closing of a strait without one (the owner's idea, 2027-01-02). Its other straits keep theirs. Another country that holds a shore there is not bound.
- **Changing them.** Votes like the other rules, but while the owner is a member only it may ask (`te_io_rule_sgui`). While it isn't, AI members raise the offer if that would
  win it over, or once a player has let a year go by (`te_io_jp_should_offer`): first the payment, then tolls of its own. An AI founder starts there if the owner
  likes it less than 10 (the payment) or -30 (tolls too).

## Finishing and Rewards

- `te_io_jp_finish` weighs each member's part (`te_io_jp_effort`: paid / bill x the members' wealth / its own GDP, 0 to 1.5), teaches the
  host the technology if it lacks it, since `create_building` builds nothing without it, and raises the building. The self-check
  `te_io_joint_built` reads the result two days later.
- The part is fixed then (`te_io_jpq_<p>`). A later member has none.
- **Telling the members.** A player has an event, `te_io_events.18`, with its own words and picture for each work and its part of the reward. Under Popups it can be a
  notification or nothing (`te_pop_io_works`, [popup_settings.md](popup_settings.md)). A new work needs its lines there.
- The rewards run while the host has a seat (`te_io_jp_runs`). A host that walks out has -50 relations with every member and +10
  infamy; one that lost the land, was expelled or lost its seat as a subject has neither (`te_io_jp_watch`; `te_io_leave` marks the first, `te_io_jpz`). When the land's holder joins, the rewards are back.

## The AI

A country at peace that could pay its full share (`te_io_sa_means` at 1), and is a major power or holds all of Sinai or Panama, may start one it has the technology for
(`te_io_jp_ai_any`). The stance (`te_io_why_joint`) is +25, +40 more for whoever holds the site, down to -40 as its debt grows, and far below
zero for an outsider once the work is finished. The owner of a canal's land has the worth of its terms in place of the +40 until it has a seat, and debt doesn't
count for one that pays nothing. With the usual fit it joins at relations with the members of:

| | Own tolls | Members free | No tolls |
|---|---|---|---|
| Nothing extra | +30 | +50 | +70 |
| Land as its share | -10 | +10 | +30 |
| Payment or rent | -50 | -30 | -10 |

## Tuning

The head of `te_io_joint_values.txt`, and the unit figures in `te_io_modifiers.txt`; `test_te_io_joint.py` holds the page's words to them.
`debug.log` has `TE_ORGANIZATIONS project_begun`, `project_done`, `project_lost`, `project_owner_asked` and `canal_tolls`.
