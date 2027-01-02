# Shared Space Agencies

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What It Is

An international organization ([organizations.md](organizations.md)) whose members run one Space Program together, up to Mars: purpose 10, with no
other beside it, for any circle a founder picks. It uses the same container, window, rules, votes and AI. `te_io_is_agency = yes` asks an
organization, `te_io_sa_hosts = yes` and `te_io_sa_sits = yes` a country. The owner's idea (2027-01-01), whose rulings are marked below; every
figure is a first proposal. Seen in a game of eight months from 1957 (2027-01-01, `docs/testing/probes/space_agency_2027_01_01/README.md`): founding, the bill, a
shared milestone and the host leaving.

Several can exist, and a country sits in one. Founding takes Guided Missiles, a recognized country and the Space Race rule; with that rule off
any agency closes the next month. A seat takes no influence.

**Not built:** shared colonies and the interstellar probe (the owner: "at first, or maybe forever").

**Files:** `te_io_agency_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, whose header lists every variable,
`scripted_guis`), `te_io_mod_sa*` and `te_io_mod_sr_*`, `te_io_events.14` (rewards) and `.15` (a member's notice), the hooks in
`space_race_effects.txt`, and `test_te_io_agency.py`.

## The Host

One member, `te_io_sah`, has the building and runs it as its own: approach, funding, events, setbacks. First the founder, whose program and
progress become the agency's (`te_io_sa_open`); the founder gets a program if it has none.

- **If it leaves, falls or can't host** (`te_io_sa_can_host`: recognized, Guided Missiles, a capital, no program pulled down for want of money in
  five years), the member with the largest economy takes over at once (the owner): a Space Program, the same mission, the agency's progress, and the
  milestones later missions build on. The old host keeps its building and, of each unfinished milestone, the part it paid for (`te_io_sa_keep`).
- **The members can vote to move it** (the owner, motion 11). The old host stays a member, and all the progress moves.
- **With no possible host** nobody pays, and progress waits ten years (`te_io_sa_patience`).
- The agency keeps a copy of the progress (`te_io_sap_<m>`), and `te_io_sae_<m>` says the host has still to be given it: its journal entries open
  some time after its program does, and close with it. An agency that ends first, as one of two does the month after its host leaves, writes that
  progress on the host (`te_io_sao_<m>`, for a year), which gets it once the entry is open (`te_io_sa_collect`).
- A host can't close its program by decision. It gives up its seat first.

## Missions

`te_io_sam` is the dearest mission agreed to, 1 Earth Orbit to 3 Mars. The rule is picked at the founding and changed by vote (the owner): a vote
for each dearer mission, or always the most advanced (`te_io_saa`). `te_io_sa_aim` sets the host's program to it each month, never down. With the
second rule an AI weighs the dearest mission open to the host before it joins.

Motion 11 has a code in `te_io_ms`: 12 the Moon Mission, 13 the Mars Mission, 14 another host, 15 a vote each time, 16 always the most advanced; 17 is a joint project's (joint_projects.md).

## The Bill

`te_io_sa_split`, monthly. What a player chooses to pay counts from the next one, so a member is credited with what it was billed. The bill is real: units x throughput x staffing x the host's market price for
Launch Capacity. The members repay the host their part by the size of their economies, so the total is what one country would pay. The host
pays the building's wages itself.

- A player's member pays nothing, its share or double; an AI its share while it is in surplus or owes less than half its credit limit, then
  less by degrees, and nothing at the limit or in default (`te_io_sa_means`). Gold doesn't count: most members of a 2026 agency have none.
- The others cover a shortfall up to twice what their share would be if all paid (`te_io_sa_rate`), and the host the rest.
- The bill stops at the mission agreed to, and at Mars. A host flying further pays the difference.
- **Innovation** for funding and approaches is split the same way.
- Payments are in the budget's Space Race row (`te_io_mod_sam`), and repayments in a row of their own (`te_io_mod_sah`).

## Rewards

By what each has **paid** (the owner), not by size.

- **The running program:** its prestige, innovation and innovation cap, by this month's parts (`te_io_sas`). The building gives the host all of it,
  so the host has a negative modifier for the rest. Its Launch Capacity output bonus stays the host's.
- **A milestone:** each account (`te_io_say_<m>`) gathers the progress a member paid for, and `te_io_sa_done` turns it into a part of the reward
  (`te_io_saq_<m>`, the reward's own modifier with that multiplier). Research speed is a percentage, so it comes in full to one that paid
  its share, and by degrees below it (`te_io_sax_<m>`, `te_io_mod_sr_<m>`). The milestone itself (`sr_completed_<m>`) goes to a member that paid at
  least half its share, and to the host.
- **World first** is won once, by the agency, and its larger reward is shared the same way.
- A member that had the milestone already keeps its own reward and gets no second one. A country that has a part and later does it alone gets the
  whole instead (`te_io_sa_shed`).
- The parts are variables, so they outlive the seat, and a revolution's winner has them put on again by `.14`.

## Who Has a Program of Its Own

A member has none (the owner), and closes the one it has as it sits down; where that was further along, the agency takes over the progress. The
Found a Space Program decision and the building ask `te_io_sa_may_run`. Past Mars a **player** may run its own beside the agency's, and then has no part of
what the agency's running program gives (`te_io_sa_counts`). The AI never runs both: one that can pay for Solar Colonization leaves first.

A member that attacks another loses its seat that month.

## The AI

- **Founds** where its next mission costs more than it would spend alone (`te_io_sa_ai_would`); picks the most advanced rule in 1 case of 4.
- **Joins** by `te_io_why_agency`: +15, +20 if it couldn't pay for the next mission alone (for a member the one after the agency's, `te_io_sa_next_room_with`); -50 for a great power that could, down to -40 as its debt grows, -40 or
  -100 if its share is over 10% or 20% of fixed income, -100 for an outsider that has been to Mars. Rivals among the members count as for defense.
- **Votes** by `te_io_sa_view`: for a dearer mission only if its part is within 10% of fixed income.
- **As host**, its mission budget counts only its own part of the bill (`te_io_sa_own_part`) and flies what was agreed to ([ai.md](ai.md) § Space Program Mission Budget).

## What a Start Has to Set

For a start date with an agency already running, in the companion's own script; no rule of the main mod may name a country.

1. **Draft and name.** Draw the organization up as the other organizations of a start are ([organizations.md](organizations.md)): the founder's `te_io_pk` = 10 and
   `te_io_pb`, `te_io_draft`, then its name (a code of its own, or `te_io_nm` = 1201 for the European Space Agency), `te_io_em` = 1002, founding year `te_io_y0`.
2. **Host.** `te_io_sah` on the draft is the founder; set it to another member that is in the draft already. It needs Guided Missiles. `te_io_sa_open`, in
   `te_io_activate`, takes its progress and completed milestones, so give it those first. It builds the program if there is none.
3. **Mission.** `te_io_sam`, 1 to 3. The host's technologies and completed milestones must allow it.
4. **Missions rule.** `te_io_saa` = 1 for always the most advanced; no variable for a vote each time. An AI founder's draft draws it at random, so set or remove it.
5. **Members and joining years.** Seat each with `te_io_join` while no member has a program it should keep: joining closes it. `te_io_members_refresh` at the end.
6. **Milestones reached together** (safe on the first day, when many countries' GDP still reads 0: such a member's size is its people at the others' GDP a head, `te_io_sa_start_part`). Once the members sit, `te_io_sa_start_milestone = { M = probe }` on the agency (saved as `te_io_o`), for each. It gives every member
   without it the milestone and a part of the ordinary reward by the size of its economy. To set a member's part by hand, set `te_io_saq_<m>` (0 to 1) on it
   first. A milestone the host completed before the start keeps the host's whole reward unless the host is left without it until this call.
7. **Progress under way.** `sr_progress_<m>` on the host before `te_io_activate`; it counts as the host's own payment. For the members' parts, set `te_io_say_<m>` on them
   afterwards, all of them adding up to the progress.

## Tuning

`te_io_sa_patience`; the numbers of `te_io_why_agency` and `te_io_sa_view`; the 104 (twice 52 weeks) of `te_io_sa_rate_most`; the 0.5 of `te_io_sa_award`.
