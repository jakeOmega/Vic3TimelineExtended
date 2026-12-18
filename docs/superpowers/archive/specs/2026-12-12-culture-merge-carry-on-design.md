# Culture merges: carrying on a complete merge

Owner's request, 2026-12-12. A short design: what the owner decided, then the calls the builder made.

## Why

In the owner's 1934 save, Persia started the Persian merge, Luri (the last core culture) switched, and Persia was
annexed by Dar al-Islam while Tajik and Mazanderani were still converting. The merge counted as complete (state 2), so the
census let go of both cultures and nobody could ever take them up again: `is_candidate` excludes a complete merge, and a
complete merge only took late cultures from its starter. The system doc listed this as a known limitation.

## What the owner decided

- **Running merges: no change.** A running merge whose starter is annexed still goes idle with its progress kept, and a
  country that passes the full start conditions starts it again from where it stood.
- **A complete merge belongs to no one.** Once the core has switched, *any* country that qualifies can bring in a culture
  that is still outstanding, the starter included. It qualifies when it has the merge's result or a core culture as a
  primary culture and the merge's technology (the start tier's), and the culture passes its usual join conditions in that
  country: 60% of its homeland people in the country's sphere, Full Acceptance (very high for tier 1b), the
  living-standards gap and its own technology. It joins at the yearly census, as late cultures join today.
- **The journal entry stays on offer.** After completion the merge's entry is shown to every country that could carry the
  merge on, with the rows that already say where each optional culture stands, and no button: joining is automatic.

## Approaches considered

1. **An heir** (the first proposal): when a complete merge's starter dies, hand the merge to one country, the candidate
   with the most people in the result's homelands. Dropped: the owner wants anyone who qualifies, not one heir.
2. **Open late joins to everyone, each culture with its own sponsor** (chosen). A culture joined after completion is
   converted in the sphere of the country that brought it in; if that country dies, the culture is let go and anyone
   who qualifies can take it up again.
3. Open late joins and convert a culture in the sphere of whichever eligible country holds it this year. Rejected: a
   joined culture could stall for good with no one to let it go, which blocks a higher merge from taking the result (R33).

## Design

- **Eligibility** `te_cmg_<m>_can_carry_on` (country): the rule, the result exists (a new culture), a core culture or the
  result is primary, the start tier's technology, the merge complete, its result not switched into a wider merge (R36),
  and Brazil's content check. `is_candidate` with the state test turned round; `core_left` and the milestone gate are
  left out, since both are about starting.
- **Outstanding** `te_cmg_<m>_outstanding` (any scope): a slot culture (not an absorb merge's own result) that has neither
  joined nor switched, is free of other merges and still has people in the world.
- **The sponsor.** `te_cm_join_part`, when the merge is complete, records the joining country: the global `te_cm_by_<c>`
  and the country variable `te_cm_brought_<m>_<c>`, which a civil war's winner inherits (the starter's pattern,
  `te_cm_starter_<m>` and `te_cm_started_<m>`). A culture joined while the merge ran has no sponsor and stays the
  starter's, as today, so saves in progress change nothing for them.
- **The driver** of a joined culture in a complete merge is its sponsor, or the starter where it has none.
  `te_cmg_<m>_<c>_drives` (country) and `te_cmg_<m>_drives_any`. The yearly conversion of a complete merge saves the
  driver per culture and converts in its sphere, its gates read on the driver.
- **Carries on** `te_cmg_<m>_carries_on` (country): the merge is complete, and the country drives a joined culture, or can
  carry on while a culture is outstanding.
- **The census** of a complete merge measures every country that carries on (no longer the starter alone), and each such
  country that can carry on runs the join (`join_ready`) at the end of its census. The first to pass a culture's
  conditions takes it. `census_wanted` no longer needs a living starter for a complete merge.
- **Letting go.** Each census, before the counts: a joined, unswitched culture whose sponsor is dead goes to a living
  holder of `te_cm_brought_<m>_<c>` (a revolution's winner), else is let go (`te_cm_unjoin_part`, which also clears the
  sponsor). A culture with no sponsor is let go when the starter is gone with no heir, as today.
- **The switch** of a sponsored culture sends `te_culture_merge.1` to the sponsor in place of the starter, and the tell's
  `.3` skips the culture's driver rather than the starter.
- **Dominance** for a complete merge runs whatever the starter's state: every culture still joined has a living driver
  once the census's letting-go has run.
- **The entry.** Shown and possible for a country that carries on, beside the candidates and the starter. The starter's
  gold outcome fires once (`te_cm_done_<m>`, set by the outcome, which a winner inherits), when every joined culture has
  switched, as today. After it, the entry comes back through the census's net while the country carries on, and ends
  silently once it no longer does. A starter with no record of a complete merge is marked done before the net adds the
  entry, so a save from before this change doesn't see the gold outcome twice. A country that carries on but isn't the
  starter is never invalidated for "another country runs this merge". New status rows: a complete merge the country is
  converting cultures in, and a complete merge it can carry on. The optional rows gain "joined under another country",
  and their "joins at the next census" row reads eligibility rather than starter.

## The builder's calls (not the owner's)

- The gold outcome stays at today's moment, and the entry returns as an offer afterwards, rather than holding the gold
  outcome back until nothing is outstanding (which for many merges would be never).
- A culture joined while the merge ran stays the starter's; only cultures joined after completion get a sponsor.
- No notice when a culture joins under a country: the entry activating in its journal is the signal.
- No new self-check: every engine behavior used is already relied on elsewhere (`add_journal_entry` of a finished type
  read OK on 2026-11-12). The play-test list gets a section for the owner's Persian case.
- A country that forms a new tag while sponsoring a culture gets the result back at its next conversion rather than at
  once (the formation hook keeps reading the starter).
