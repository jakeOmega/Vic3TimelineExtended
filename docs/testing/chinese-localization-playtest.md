# Simplified Chinese localization play-test checklist

What the next play-test in Simplified Chinese should look at. The Chinese is machine-translated (`i18n/simp_chinese/`, built into the game's `localization/simp_chinese/` at deploy time), and nobody on the team reads Chinese, so these checks look for what breaks, not for style. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`). The deploy prints how many Chinese keys it shipped translated.
- **Language.** Set the game to 简体中文 in the launcher's settings.
- **Logs.** Read `debug.log`, not `error.log`. Compare against an English session of the same length: search for `Failed parsing localized text`, `Missing loc` and `localization`.

## The first full translation (2026-12-13)

The run read the base game's Chinese loc (1.15.3, from the `jakeOmega/vic3` repository), so the base-game terms in `i18n/simp_chinese/terms.json` and the brief come from vanilla. The mod's own terms were coined by the agents and settled by script; a Chinese reader should look them over when one is available.

| Check | Expect | If it fails |
|---|---|---|
| **No raw keys.** Open the mod's journal entries (Strategic Reserve, Banking, United Nations, Space Race, Private Actors), the Nation tab, the budget panel and a few mod events; hover their modifiers. | Chinese everywhere, with English only for a line added since the last pass. | A raw key: the English key itself is missing, or the deploy didn't build `localization/simp_chinese/`. English on a line the TM has: its English changed since; `translate_loc.py --language simp_chinese status` counts those. |
| **Characters render.** The mod's own panels, especially those that set a font (the Banking dashboard, `docs/testing/banking-font-playtest.md`), and any line with rarer characters (transliterated company names, the custom religions). | Every character drawn, no boxes or blanks. | A font without CJK glyphs: the panel needs vanilla's default font for this language. A single missing character: report the key and replace the character in the TM. |
| **Generated names read in Chinese order.** A company's holdings (a company town, a foundation, a laboratory), a company building's throughput modifier, a movement's actor name, a regional bloc's name. | 公司名 followed by the holding (`$company$$te_pa_holding_town$`), with no space; a bloc name that reads naturally. | The `te_pa_generated` entry is missing (a new firm since the pass): run the script in `i18n/README.md` § the Simplified Chinese run. A bloc name in odd order: the assembling lines need reordering, as German, Spanish and Russian did. |
| **Panels fit.** The Private Actors screen, the Banking dashboard, the UN panel and the Strategic Reserve rows. | Labels fit their boxes. Chinese runs much shorter than English, so overflow is unlikely; a label may look sparse. | Shorten or lengthen the label's `"zh"` in `i18n/simp_chinese/tm/<file>.json`, keeping its `"en"`. |
| **Quotes and numbers.** An event that quotes someone, and a tooltip with a figure. | “…” quotation marks, with ‘…’ inside; a measure word after a number (5个月, 10点). | A stray `"` cuts the line short: find it in the TM and replace it with “ or ”. |
| **Concept links.** Hover the underlined terms in a mod tooltip. | Each opens its concept, and its display text is Chinese. | English display text: report the key; `i18n/README.md` has the scan that finds them. |
| **debug.log.** After a year of play. | No loc errors the English session doesn't have. | Fix the line in the TM. |

## Labels that shipped English (2026-12-14)

Run with no game install. The pass translated the 104 dashboard and panel labels made of one concept link with its own display text (`[Concept('concept_x','Funding')]`), which the translation script had skipped, and the possessive monument names, the anchored exchange rate and the decade labels, which it had also skipped.

| Check | Expect | If it fails |
|---|---|---|
| **Labels read.** The Banking dashboard's Monetary page (汇率, 世界利率差), the Nuclear and UN overview captions, the Private Actors chips and rows (力度, 最强, 自负盈亏). | Each label in Chinese. | Fix the label's `"zh"` in `i18n/simp_chinese/tm/<file>.json`, keeping its `"en"`. |
| **Monument named for a ruler.** Name a Grand Monument after the ruler in its naming event. | The first name, then the form, with no space (穆罕默德大清真寺). | Report the key (`gm_name_ruler_row`, `gm_name_ruler_evt`, `gm_tr_name_ruler`, `monument_events.25.ruler`). |
| **Corrected terms.** The Space Race's mine-room tooltips and modifiers, colony modules, and the covert operations concept. | 外星矿场空间 for Extraplanetary Mine Room, 模块 for module (殖民模块), and 训练有素 for the Seasoned tradecraft that Regime Change and Nuclear Program Sabotage need. | Report the key. |
