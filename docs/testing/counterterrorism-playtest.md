# Counterterrorism play-test checklist

What only the game can show of political violence and counterterrorism ([`counterterrorism.md`](../systems/mod_systems/counterterrorism.md)). Switched off for the next release (2026-12-25), so set it to `always = yes` on a scratch copy to test (`te_ct_on`). Seen on 2026-12-24: the panel with three causes ([notes](probes/new_features_2026_12_24/README.md)), then an attack, a foiled plot, the card, the Help page, and the system off and on through a stand-in for the rule ([notes](probes/political_violence_2026_12_24/README.md)). None of it gates a merge. Search `debug.log` for `TE_CT`.

## Self-checks

| Name | What it checks | If BROKEN |
|---|---|---|
| `te_ct_entry_return` | The entry came back a month after the net added it | The entry's `possible` and `te_ct_entry_due` disagree: compare the two |

## To look at

1. The standing modifiers follow their meters: a month after Effort goes up, the weekly expenses carry the doctrine's bill at the figure its button names, and it is gone a year after Effort returns to 0.
2. AI countries use it: after ten years, `TE_CT strike` and `TE_CT foiled` lines name several countries, and an AI country short of bureaucracy or authority runs one level less Effort than its Threat calls for.
3. A revolution's winner: the meters carry on, and the doctrine is the one the old government held.
4. The system turned off (`te_ct_on`, or its game rule once that is back) in a save that had it on: within a month the entry, its modifiers and its `te_ct_*` variables are gone. Turned on again, the entry is back within two months where a group hides or is armed (`te_ct_entry_return`).
5. An event's timed answer ends: a year after Hunt the Cell (`te_ct.1`, third option) the weekly expenses and the authority held are back to the doctrine's own.
6. Networks abroad: with several countries holding Armed groups of one cause, the Threat hover's Networks abroad line is above 0 for a country with a Militant group of that cause, and signing Security Cooperation lowers it the next month. AI countries sign it with one another.
7. The panel, once, in an early game and a late one: every figure draws (no blank or raw key), no text ends in "...", and `gui.log` and `debug.log` name no `te_ct` widget. Pressing each doctrine and both Effort steps changes the readings at once.
8. The map (2026-12-25), once: a struck state's blue or teal stripes stand out on both the palest and the deepest Threat color, and the journal entry's page and the Map Room paint the same.
