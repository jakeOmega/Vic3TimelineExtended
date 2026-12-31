# Vanilla's narrative content in 1946

`data/vanilla_content/journal_entries_and_decisions.csv` lists vanilla 1.15.3's 449 journal entries and 62 decisions,
and the political movements, formable countries, scripts and characters with a historical theme. Each row says whether it
can happen in the 1946 setup and what to do about it. Vanilla's events have an inventory of their own.

Everything marked `disable`, `adjust` or `rework` has since been closed or fixed as its row says (`status` is from before),
except `je_dreyfus_affair`, `je_amazonas` and the positivists, which are closed at their events. Newfoundland's vote on
joining Canada (`te_late_start.18`) does what `je_canada` was kept for. The royalist movements are closed by `monarchy_stamped_out_var` on France
and Portugal rather than by replacing them, and Nightingale is left alone. A game with every entry logged (December 30, 2026) corrected
the rows of the caudillos, the Boxers, Central America, Portugal's Regeneration and five decisions.

## Columns

- `status`: `already closed` by this folder, `opens at or soon after the start`, `can open later`,
  `shows as inactive, cannot open` (clutter in the player's journal), `suits the period`, or `never appears`.
- `what_starts_it`: the condition that is true, or missing, with our countries, laws and technologies.
- `recommendation`: `disable`, `rework` (it has a use in 1946, with a change), `keep`, `optional` (a matter of taste),
  `adjust` (already closed, but the way it is closed has a side effect) or `none`.
- `cheapest_way_to_close_or_fix`: a flag its trigger already reads, set in `common/history/extra_history.txt`, or a
  `REPLACE:` in `common/journal_entries/te_late_start_retired_entries.txt`. An entry the main mod replaces too goes in
  `zz_te_late_start_entries_read_last.txt` beside it.

## What decides whether an entry opens

- An entry opens by itself only when both `is_shown_when_inactive` and `possible` are true. A missing
  `is_shown_when_inactive` counts as no, so such an entry needs a script to add it.
- `add_journal_entry` ignores both. An entry that an event adds is closed at the event, not with a `REPLACE:`.
- An entry whose `is_shown_when_inactive` is true and whose `possible` is false still shows in the journal's inactive list.
  A flag that only `possible` reads leaves it there.
- Entries that only vanilla's `common/history` adds never appear, because the companion's `replace_paths` drops it.

## Limits

This comes from reading the scripts against `data/` and `common/history/`, not from watching a game. Country ranks,
interest group strength, radicals and fervor depend on the running game, so rows that need them say `can open later`.
