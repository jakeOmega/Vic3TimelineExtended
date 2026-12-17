# Japanese localization play-test checklist

What the next play-test in Japanese should look at. The Japanese is machine-translated (`i18n/japanese/`, built into the game's `localization/japanese/` at deploy time), so these checks look for what breaks, not for style. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`). The deploy prints how many Japanese keys it shipped translated.
- **Language.** Set the game to 日本語 in the launcher's settings.
- **Logs.** Read `debug.log`, not `error.log`. Compare against an English session of the same length: search for `Failed parsing localized text`, `Missing loc` and `localization`.

## The first full translation (2026-12-17)

The run read the base game's Japanese loc (from the `jakeOmega/vic3` repository), so the base-game terms in `i18n/japanese/terms.json` and the brief come from vanilla. The mod's own terms were coined by the agents and settled by script; a Japanese reader should look them over when one is available.

| Check | Expect | If it fails |
|---|---|---|
| **No raw keys.** Open the mod's journal entries (Strategic Reserve, Banking, United Nations, Space Race, Private Actors), the Nation tab, the budget panel and a few mod events; hover their modifiers. | Japanese everywhere, with English only for a line added since the last pass. | A raw key: the English key itself is missing, or the deploy didn't build `localization/japanese/`. English on a line the TM has: its English changed since; `translate_loc.py --language japanese status` counts those. |
| **Characters render.** The mod's own panels, especially those that set a font (the Banking dashboard, `docs/testing/banking-font-playtest.md`), and lines with rarer kanji (company names, the custom religions). | Every character drawn, no boxes or blanks. | A font without CJK glyphs: the panel needs vanilla's default font for this language. A single missing character: report the key and replace the character in the TM. |
| **Generated names read in Japanese order.** A company's holdings (a company town, a foundation, a laboratory), a company building's throughput modifier, a movement's actor name, a regional bloc's name. | The company, の, then the holding (`$company$の$te_pa_holding_town$`); a bloc name that reads naturally. | The `te_pa_generated` entry is missing (a new firm since the pass): give it one in the order in `i18n/README.md` § the Japanese run. A bloc name in odd order: the assembling lines need reordering. |
| **Panels fit.** The Private Actors screen, the Banking dashboard, the UN panel and the Strategic Reserve rows. | Labels fit their boxes. Japanese runs shorter than English, so overflow is unlikely. | Shorten the label's `"ja"` in `i18n/japanese/tm/<file>.json`, keeping its `"en"`. |
| **Quotes and numbers.** An event that quotes someone, and a tooltip with a figure. | 「…」 quotation marks, with 『…』 inside; 10% closed up. | A stray `"` cuts the line short: find it in the TM and replace it with 「 or 」. |
| **Concept links.** Hover the underlined terms in a mod tooltip. | Each opens its concept, and its display text is Japanese. | English display text: report the key. |
| **debug.log.** After a year of play. | No loc errors the English session doesn't have. | Fix the line in the TM. |
