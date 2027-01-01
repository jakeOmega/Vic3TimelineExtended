# Shared Intelligence

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What It Is

An international organization ([organizations.md](organizations.md)) whose members pool what their agencies know: purpose 9, with no other
beside it, for any circle a founder picks. It uses the same container, window, rules, votes and AI. `te_io_is_intel = yes` asks an organization,
`te_io_si_member = yes` a country, `te_io_si_fellow = { C = x }` whether two share a pool.

It replaces the treaty article `intelligence_sharing_pact` (the owner's idea, 2026-12-30). While both rules are on the article's `possible`
refuses a new one (`te_io_si_no_pact`); a pact in force runs until its treaty ends. With organizations off the article is as it was.

A seat asks for the Ministry of Intelligence and Security (`te_io_may_sit`), and is lost with it. With the Covert Warfare rule off none can be
founded, and any there is closes the next month. Every figure is a first proposal, and none of it has been seen in game (2026-12-31).

**Not built:** Interpol against criminal networks.

**Files:** `te_io_intel_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `scripted_guis`), `te_io_mod_int`, the hooks in
`covert_warfare_effects.txt` (`covert_op_refresh_detection`, `covert_op_burn`), and `test_te_io_intel.py`.

## What a Seat Gives

- `te_io_mod_int` holds what the article gave at most: +12 capacity, +20% ministry effect, +20% ministry cost. Its multiplier is
  `te_io_si_gain`: the others' agencies (`te_ta_intelligence_share`, each against the world's best) times what each shares, x / (x + 1), times
  the rules' strength and what the member shares itself. In steps of 0.05, so that it isn't put on afresh each month.
- **Sharing** is all or half (`te_io_si_guard`, one setting for all its pools). The AI shares all.
- The capacity it gives is kept in `te_io_si_ic` and taken off again by `te_ta_intelligence_own`, or members would raise each other
  every month.
- The yearly shield counts members that both share everything as pact partners (`intel_shield_candidate`).
- The article's two yearly events come to members too.

## Networks

`te_io_si_lend`, from `covert_op_refresh_detection`, both ways round: the operator's network in the target, which hides an operation, and the
target's in the operator, which exposes it. Each is at least half of

- a fellow member's network there, times what both share, and
- its own network in one of the other side's fellow members, times what that side shares.

So a network in the weakest member reads them all. Nothing is lent between two members of one pool. The lent strength counts for detection
alone, not for a head start or a report.

## The Watch

- An operation caught in a member (`te_io_si_burned`, from `covert_op_burn`) puts its operator on the watch list of each pool that member sits in (`te_io_si_al`, on the organization) for two years: +4 raw points
  (`te_io_si_watch_points`) in every member, a line of its own in the operation's breakdown (`iw_det_watch`).
- Acting against a country (motion 5) does the same while it lasts.
- An operator that shares the pool loses its seat (`te_io_part`), and the launch preview and the exposure event say so.

## Leaks

`te_io_si_hunt`, monthly: the strongest network of an outsider in a member, at strength 50 or more, is found with a chance of 5% + a tenth of its strength. It loses
50, its owner is on watch, and `te_io_si_lk` names the member for two years. An unfound one is never shown.

## The AI

- An AI country with an agency at least a fifth as good as the world's best may found one (`te_io_si_ai_would`).
- The stance (`te_io_why_intel`) is +10 and up to 30 more by what the others know; a shared rival and a rival among the members count as for defense.
- An applicant is judged by its agency too, from -10 to +20 (`te_io_op_need`). The leaky member has +40 against it in a vote on expelling it, and members move
  one (`te_io_si_ai_cut`).
- It runs no operation against a fellow member unless they are rivals (`te_io_si_spares`).

## Tuning

The head of `te_io_intel_values.txt`; `test_te_io_intel.py` holds the texts to it. `debug.log` has `TE_ORGANIZATIONS network_found` and `spy_expelled`.
