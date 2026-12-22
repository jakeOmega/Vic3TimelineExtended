# Korean localization play-test checklist

What the next play-test in Korean should look at. The Korean is machine-translated (`i18n/korean/`, built into the game's `localization/korean/` at deploy time), so these checks look for what breaks, not for style. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`). The deploy prints how many Korean keys it shipped translated.
- **Language.** Set the game to 한국어 in the launcher's settings.
- **Logs.** Read `debug.log`, not `error.log`. Compare against an English session of the same length: search for `Failed parsing localized text`, `Missing loc` and `localization`.

## The first full translation (2026-12-22)

The run read the base game's Korean loc (from the `jakeOmega/vic3` repository), so the base-game terms in `i18n/korean/terms.json` and the brief come from vanilla. The mod's own terms were coined by the agents and settled by script; a Korean reader should look them over when one is available.

| Check | Expect | If it fails |
|---|---|---|
| **No raw keys.** Open the mod's journal entries (Strategic Reserve, Banking, United Nations, Space Race, Private Actors), the Nation tab, the budget panel and a few mod events; hover their modifiers. | Korean everywhere, with English only for a line added since the last pass. | A raw key: the English key itself is missing, or the deploy didn't build `localization/korean/`. English on a line the TM has: its English changed since; `translate_loc.py --language korean status` counts those. |
| **Characters render.** The mod's own panels, especially those that set a font (the Banking dashboard, `docs/testing/banking-font-playtest.md`), and lines with rarer syllables (company names, the custom religions). | Every character drawn, no boxes or blanks. | A font without Hangul glyphs: the panel needs vanilla's default font for this language. A single missing character: report the key and reword it in the TM. |
| **Regional bloc names.** Open the Regional Blocs list in Private Actors. | One name in natural order, such as 북부 주 연합, with spaces between the parts. | Reorder the calls in `te_pa_ca_name_2` and its siblings in the TM, or fix the parts (`te_rb_nm_*`). |
