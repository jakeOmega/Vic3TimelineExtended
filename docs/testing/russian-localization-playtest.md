# Russian localization play-test checklist

What the next play-test in Russian should look at. The Russian is machine-translated (`i18n/russian/`, built into the game's `localization/russian/` at deploy time), and nobody on the team reads Russian, so these checks look for what breaks, not for style. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`). The deploy prints how many Russian keys it shipped translated.
- **Language.** Set the game to Русский in the launcher's settings.
- **Logs.** Read `debug.log`, not `error.log`. Compare against an English session of the same length: search for `Failed parsing localized text`, `Missing loc` and `localization`.

## The first full translation (2026-11-15)

The run had no game install, so the base game's Russian terms were not looked up: the brief's table (`i18n/russian/BRIEF.md` § Terminology) and `terms.json` hold the renderings the agents used for the base game's own terms (pop types, interest groups, power bloc, authority, infamy …). The first checks compare those with what vanilla's own Russian says.

| Check | Expect | If it fails |
|---|---|---|
| **No raw keys.** Open the mod's journal entries (Strategic Reserve, Banking, United Nations, Space Race), the Nation tab, the budget panel and a few mod events; hover their modifiers. | Russian everywhere, with English only for a line added since the last pass. | A raw key: the English key itself is missing, or the deploy didn't build `localization/russian/`. English on a line the TM has: its English changed since; `translate_loc.py --language russian status` counts those. |
| **Base-game terms.** Compare the mod's words for pops, interest groups and their pop types, power blocs, authority, infamy, subjects, states and journal entries with vanilla's own Russian on the same screen (the Politics panel, the power bloc panel, a vanilla tooltip). | The same word in both. | Where vanilla says otherwise, change the entry in `i18n/russian/terms.json` and the brief's table, then run `translate_loc.py --language russian check-terms` and `prepare-fixes` (`i18n/README.md` § Running a translation pass) to bring the lines into line. |
| **Panels fit.** The Banking dashboard, the Demographics tab, the budget panel's tabs, the UN panel and the Strategic Reserve rows. | Labels fit their boxes. Russian runs about a fifth longer than English. | Shorten the label's `"ru"` in `i18n/russian/tm/<file>.json`, keeping its `"en"`. |
| **Cyrillic in custom fonts.** The mod's own panels that set a font (the Banking dashboard, `docs/testing/banking-font-playtest.md`). | Cyrillic renders, no boxes or blanks. | A font without Cyrillic glyphs: the panel needs vanilla's default font for this language. |

## The fifteenth update pass (2026-12-13)

Run with no game install, before the release. The pass translated about 4,000 keys, most of them Private Actors and Regional Blocs, and rebuilt the regional blocs' names in Russian word order.

| Check | Expect | If it fails |
|---|---|---|
| **Regional bloc names.** A country with several regional blocs (the United States after 1900, Germany after unification): the Private Actors tab's bloc pages, and the Regional Blocs map mode's hover on a member state, where the name stands in «». A bloc is named for a trait or a compass point, for a faith or a people, or for its seat. | The body first, then the genitive plurals: «Лига аграрных штатов», «Блок северных провинций». A faith or people name after a colon («Лига: Немецкая»), a seat after a space («Лига Бавария»). No doubled or missing space. | The order is `te_pa_ca_name_2` and the `te_jmap_tt_rb_nm*` lines; the pieces are `te_rb_nm_d_*`, `te_rb_nm_u_*` and `te_rb_nm_b_*` in `i18n/russian/tm/te_miscellaneous.json`, each with its leading space. If the seat form reads badly, give `te_rb_nm_d_seat_line` the colon form too. |
