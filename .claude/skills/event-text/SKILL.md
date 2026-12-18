---
description: Write or rewrite in-game text for the Vic3TimelineExtended mod to the house style - event titles, descriptions, flavor and options, and also tooltips, modifier and law descriptions and concepts. Use whenever the user asks to write, rewrite, polish, vary or review event text or any localization prose, mentions flavor text, "the style guide", a rewrite batch (#1539 and its sub-issues), text that "reads as AI", or asks why a loc style lint failed. Not for adding keys' plumbing (see add-event) or for translation (see i18n/README.md).
---

# Writing in-game text

The house style is `docs/guides/loc_style_guide.md`. Read it in full before writing; this skill is the order of work around it, not a summary of it. For tooltips, concepts, button descriptions, modifier descriptions, journal entry text and "Label: value" lines, also read `docs/guides/tooltip_style_guide.md` (owner, 2026-12-04), which wins over the general guide on rules text: one idea a sentence, the subject named first, conditions as "When/While/If …", plain figures, short noun-phrase labels, a recurring qualification moved into a concept, transition words. Event text is written by the strongest model available (owner, 2026-11-09): if you are a smaller model asked to write more than a few events, say so and offer to delegate.

## The order of work

1. **Read the guide**, and `docs/guides/event_creation_guide.md` § "Event Localization Style Guide" for the per-key conventions. Where they differ on voice, the style guide wins.
2. **Read the script before the text.** For each event: its `trigger`, what fires it (an on_action, another event's `trigger_event`, a button), and what each option does. `grep -n "<namespace>\.<n> = {" events/*.txt` finds it. For a modifier or law description, find what adds or defines it under `common/` and `events/`.
3. **Write down what the triggers guarantee** before writing a sentence. `python3 scripts/analysis/event_guarantees.py <event id or namespace>` prints, for each event, its own trigger (required technologies, what follows from them, the rest of its lines) and then the gates outside it. Read it from the bottom:
   - **`in all`** is the technology the text may assume: the event's own trigger plus `from outside`.
   - **`if enacted in play`**, where it appears under `in all`, is NOT guaranteed. It is the technology of a law in force (`has_law`, or a law that unlocks the one being enacted), and a country can hold a law it never enacted: Serbia and Greece begin 1836 with State-Led Language Reform, which unlocks in era 6. Write the text so that it stands without that technology, or gate the variant on the technology itself.
   - **`from outside`** is what *every* route under `fired by` gives. It is nothing as soon as one route reads `not followed` (a decision, a button, a scripted effect nothing calls) or nothing fires the event at all; then only the event's own trigger counts, until you have read that route yourself.
   - **`fired by`** has one entry per route: `journal entry Y requires` (its `possible` and `is_shown_when_inactive`, true when it activated), `pool weight tests` (a draw of base weight 0 needs one of its `modifier` adds), `tests at the dispatch` (the `if` limits around the `trigger_event`), `sent by` (another event; none of the sender's technology carries over), each with what that route `gives`.
   - **`law X unlocks at`** and **`scripted trigger X tests`** open a law being enacted or in force and a scripted trigger, in the trigger or on a route. Only a law being enacted counts toward `in all`, and not one whose enactment an effect can start (`start_enactment`: nothing says the effect checks the technology, so that law's technology goes under `if enacted in play` too). Of a law with several unlocking technologies only what each of them gives counts: whether the engine needs all or any one is unverified. **`only for <key>`** is a description's or an option's own test, for that text alone.
   - Only technology is totalled. A law, a phase or a variable on a route is a test to read, not a promise: it held when the entry activated or the event was sent.
   - **`! weight added outside that gate`** is a pool weight that skips a technology its neighbors test: a script bug to report.

   Work out which technology, law, system, scope or state of the world must hold for this text to be shown. Read the chain's row in `docs/guides/event_text_guarantees.md` (the general rows are in the guide, § "What a chain's triggers already guarantee", with the gates the tool still does not follow), and add or correct it; `event_guarantees.py --check-doc` lists the rows that name a technology the tool cannot find for any of the row's events, or finds only `if enacted in play`. This is a deliverable, not a note to self.
4. **For flavor, look at the chain's mix:** `python3 scripts/analysis/flavor_forms.py <namespace>` (add `--list` for each key's form). Choose a form the chain is short of, and look at the `We ask` column: how many of the chain's documents already close on their request. No form takes more than a third of a chain, except the space program's attributed quote (the guide, § "Flavor text: vary the form").
5. **Write.** The three tests from the guide, on every sentence: could it be about anything else, could a game make it false, is it trying to be admired.
6. **Fix other text only where it breaks the guide** when the task is a rewrite: a stock metaphor, a claim the script does not back, an option whose wording misstates what it does, a report label for a title. Leave text that is plain and correct. In the pilot chain that still meant every description; budget for it.
7. **Check each text against the script again**, option wording included, then run the checklist at the end of the guide.

## What goes wrong most

- **The closing line built to land.** Cover the last sentence; if the text is complete without it, delete it. This is banned, not rationed.
- **Every flavor text becoming a two-voice exchange**, or, after reading this, every one becoming a memo. Spread the forms.
- **A detail a game can contradict:** an elapsed time, a quantity the game tracks, a technology, a faith, a named country, weather, a cabinet post. Read it from scope, gate it, or write it one level more general.
- **Hedging what is guaranteed.** If the trigger requires an election campaign, there are parties and voters; say so plainly.
- **Restating a modifier's effects** as its description. Name what was done.
- **A form growing its own formula:** every several-voices text ending on the pointed voice, every list ending on its sharpest item.
- **Under-explaining.** The reader arrives cold. Say who is speaking and to whom in words that can mean one thing, and give each instruction in a list its reason.
- **Rules text packed into one sentence.** A tooltip or concept that joins three facts with "and", ";" and "which", leans on "it", opens on a bare condition ("Militant, it …"), states a figure through another ("half again", "as much lower") or spells a fraction ("a quarter of": write 25%). A concept opens on what the thing is, with a verb, never a fragment and a colon, and lays a long rule out as formula, list of effects and threshold (§ 11). Split it and name the subject (`tooltip_style_guide.md`).
- **Jokes on every option.** Options may be light, in the base game's manner; lean flat before quippy, and grave events get grave options.

## Mechanics

- **A renamed title is quoted elsewhere.** `grep -rnF "<old title>" docs/ localization/english/` before renaming, and change the player guide and system docs in the same change.
- **No square bracket in the prose itself** (an editorial `[...]` in a quotation, a bracketed aside): the engine reads every `[` as the start of a data call. The only brackets in a text are its data calls, such as `[SCOPE.sCountry('x').GetName]`.
- **Keep every key and every scope reference** in a rewrite. A new gated variant (`first_valid`, a triggered `desc`) needs its script change and its loc key in the same change.
- **Loc syntax:** `.claude/rules/localization.md`. One BOM, `\"` for a quote inside a value, `#b text#!` for bold, no text ending in `\n`.
- **After editing loc:** `python3 organize_loc.py`, and commit everything it rewrote.
- **The lints:** `python3 scripts/analysis/check_loc_style.py --check` (its "worth a look" lines include the tooltip guide's report-only rules: long sentences, semicolons, conjunction and pronoun pileups) and `python3 scripts/analysis/flavor_forms.py --check`. After rewriting old text both will report stale baseline entries: run each with `--update` and commit the smaller baseline. A word the lint flags that is meant takes `# REVIEWED YYYY-MM-DD (loc_style): why` trailing on the loc line.
- **The corpus check:** `python3 scripts/analysis/loc_corpus_tells.py --keys <the keys you wrote>` (about 10 s) lists the habits your text shares with the rest of the mod's text: a phrase, opening or closing that recurs across chains, or a chain leaning on kickers, three-item lists or taglines. Read each finding and vary the text where it is yours; it never fails anything. Preflight's `loc-style` line also shows "worth a look" notes from the report-only rules.
- **Do not translate.** A rewritten key's German and Spanish go stale and ship English until the next translation pass; that is expected.
- **Script bugs found while reading** (an option that does not do what its name says, a trigger that does not guarantee what the text needs) are reported as their own issues, not written around.
- **What only the game shows** (how a list or document renders, a new gated description, a live figure) goes in `docs/testing/event-text-playtest.md`, a few rows per batch.
- **Before pushing:** `timeout 1500 .venv/bin/python scripts/preflight.py`.

## For a rewrite batch (#1539)

One PR per batch, or two for a batch over about 60 texts. The PR body shows `flavor_forms.py <namespace>` before and after for each chain, five events before and after, the count of keys changed by kind, the script bugs filed, and what the guide got wrong or left out for these chains. Player guide line: "no player-facing change" unless a chapter quotes the text.
