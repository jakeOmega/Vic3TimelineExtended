# Spanish localization play-test checklist

What the next play-test in Spanish should look at. The Spanish is machine-translated (`i18n/spanish/`, built into the game's `localization/spanish/` at deploy time), and nobody on the team reads Spanish, so these checks look for what breaks, not for style. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`). The deploy prints how many Spanish keys it shipped translated.
- **Language.** Set the game to Español in the launcher's settings.
- **Logs.** Read `debug.log`, not `error.log`. Compare against an English session of the same length: search for `Failed parsing localized text`, `Missing loc` and `localization`.

## The first full translation (2026-10-23)

| Check | Expect | If it fails |
|---|---|---|
| **No raw keys.** Open the mod's journal entries (Strategic Reserve, Banking, United Nations, Space Race), the Nation tab, the budget panel and a few mod events; hover their modifiers. | Spanish everywhere, with English only for a line added since the last pass. | A raw key: the English key itself is missing, or the deploy didn't build `localization/spanish/`. English on a line the TM has: its English changed since; `translate_loc.py --language spanish status` counts those. |
| **Panels fit.** The Banking dashboard, the Demographics tab, the budget panel's tabs, the UN panel and the Strategic Reserve rows. | Labels fit their boxes. Spanish runs about a quarter longer than English. | Shorten the label's `"es"` in `i18n/spanish/tm/<file>.json`, keeping its `"en"`. |

## The fourteenth update pass (2026-12-08)

Run with no game install, before the release. The pass translated about 640 Private Actors keys (privileges, liabilities, burdens, the ledger and its verbs), the Cultural Friction concept and readouts (17 keys), 14 space race keys and the Colonies People tooltip's colors.

| Check | Expect | If it fails |
|---|---|---|
| **Concept links read as words.** Private Actors tooltips that link a concept inside a longer line («Red secreta», «Carta de monopolio», «Acción de oro»). | The link's text is Spanish, and a click opens the concept; no line shows `concept_` or an English display text. | Rewrite the `[Concept('id','text')]` display text in the key's `"es"`; `merge` cannot see the display text, so it is checked here. |

## The fifteenth update pass (2026-12-13)

Run with no game install, before the release. The pass translated about 4,000 keys, most of them Private Actors and Regional Blocs, and rebuilt the regional blocs' names in Spanish word order.

| Check | Expect | If it fails |
|---|---|---|
| **Regional bloc names.** A country with several regional blocs (the United States after 1900, Germany after unification): the Private Actors tab's bloc pages, and the Regional Blocs map mode's hover on a member state. A bloc is named for a trait or a compass point, for a faith or a people, or for its seat. | The body first: «Liga de estados agrícolas», «Bloque de provincias del norte», «Liga de Baviera». A faith or people name follows the body as vanilla spells it. No «The», no doubled or missing space. | The order is `te_pa_ca_name_2` and the `te_jmap_tt_rb_nm*` lines; the pieces are `te_rb_nm_d_*`, `te_rb_nm_u_*` and `te_rb_nm_b_*` in `i18n/spanish/tm/te_miscellaneous.json`, each with its leading space. A faith or people word whose gender doesn't match the body («Liga católico»): vanilla's word can't agree, so switch `te_rb_nm_d_faith_line` and `te_rb_nm_d_people_line` to the colon form the Russian uses («Liga: Católico»). |
