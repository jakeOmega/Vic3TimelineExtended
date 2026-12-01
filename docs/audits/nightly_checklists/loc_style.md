# Nightly audit — loc-style review

The `## Loc-style review` section of a run's prompt lists items from `scripts/analysis/loc_style_queue.py`. Each one is a habit in existing in-game text that the style lint or the corpus report found. The prompt gives each item's action and the steps; this checklist is what to read and how to tell a real problem from a false one. Design: `docs/superpowers/specs/2026-12-01-loc-ai-tells-design.md` § Layer 3.

## Read first

`docs/guides/loc_style_guide.md`, at least these sections:

- **No kicker**: the closing line that restates, sums up or turns into an aphorism.
- **Sentences**: three-item lists, "not X but Y", the tagline after a colon or a dash.
- **Punctuation and formatting**: colons, semicolons and dashes.
- **Flavor text: vary the form**: what a chain should vary, and the space program's attributed quote.

## Real or not

- **Real:** the pattern is a habit across these texts, and rewriting them would make them better by the guide. A phrase that recurs across unrelated chains, a frame every letter opens with, a closing line that sums up, a lint hit that reads as machine writing. Repetition in text the owner approved still counts (owner, 2026-12-01: the November rewrite's motifs are "mostly bad repetition").
- **Not real:**
  - The repetition is the subject's own vocabulary: a building, a law or a mechanic named the same way each time.
  - It is a form chosen on purpose: the space program's attributed quotes, kept at about half its texts (guide § Flavor text: vary the form).
  - It is vanilla's own register, used the way vanilla uses it.
  - It is a lint hit whose words mean what they say: "at the end of the day" meaning the evening, or a real quotation.
- **Not sure:** file the issue and say what you're unsure of. The owner closing it as not planned is a ruling the queue then records.

## Don't

- Rewrite the text. An issue suggests a direction, and the rewrite is a separate task (the `event-text` skill).
- Open one issue per text. An item is one issue, however many texts it lists.
- Allowlist or mark REVIEWED something you judged real so that it leaves the queue.
- Write a bare `(loc_style)` REVIEWED comment. Name the item's rule, `(loc_style: <rule>)`, so the line's other findings still count.
