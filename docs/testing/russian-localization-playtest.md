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
| **Concept links.** Hover the underlined terms in a mod tooltip; most carry an inflected display text (`Concept('concept_x', 'легитимности')`) or `|l`. | Each opens its concept, and its word reads in the right case. | A plain-text term: the line lost its link, which merge should have rejected; report the key. |
| **Country names.** An event or tooltip that names another country (a diplomatic play, a power bloc invitation, a war). | The name in the nominative after a noun that carries the case («стране Франция», «правительство страны Франция»), never a raw `GetAltName`. | Report the key. Merge rejects `GetAltName` for Russian; a later pass with the game files can take up vanilla's declined forms (`GetAltName('RU_CL_RP')` and the rest, issue #566), after checking which forms vanilla defines for every tag and for the mod's formables. |
| **Panels fit.** The Banking dashboard, the Demographics tab, the budget panel's tabs, the UN panel and the Strategic Reserve rows. | Labels fit their boxes. Russian runs about a fifth longer than English. | Shorten the label's `"ru"` in `i18n/russian/tm/<file>.json`, keeping its `"en"`. |
| **Quotes and numbers.** An event that quotes someone, and a tooltip with a figure over 999 in its prose. | «…» quotation marks, with „…“ inside; 1 000 with no line break inside it, decimals with a comma (2,5). | A stray `"` cuts the line short: find it in the TM and replace it with « or ». |
| **Cyrillic in custom fonts.** The mod's own panels that set a font (the Banking dashboard, `docs/testing/banking-font-playtest.md`). | Cyrillic renders, no boxes or blanks. | A font without Cyrillic glyphs: the panel needs vanilla's default font for this language. |
| **debug.log.** After a year of play. | No loc errors the English session doesn't have. | Fix the line in the TM. |

## The eleventh update pass (2026-11-26)

Run with no game install, so the hybrid cultures' language words and the space race's new words were not checked against vanilla's Russian.

| Check | Expect | If it fails |
|---|---|---|
| **Hybrid culture names.** Under the Assimilation Across Heritages rule's Hybrid Cultures setting, a pop that takes up another heritage's language: hover its culture. The mod writes some names itself («Бирманская $heritage_group_african$», «Банту Великих озёр …»), and the rest insert vanilla's own language and heritage-group names (`$language_akan$ $heritage_group_central_asian$`). | Both kinds read alike: the language word, then the heritage group, in the same case and gender. | Change the mod-written names in `i18n/russian/tm/te_hybrid_cultures_generated.json` to vanilla's form. Each language word repeats in all nine of its heritage-group names (`hc_<language>_<group>`), so swap it in every one, by a script-written correction chunk merged like any other (`i18n/README.md` § Running a translation pass, step 6). |
| ~~**A world's "room".**~~ (settled in the thirteenth update pass, 2026-12-06: the bases, now Extraplanetary Mines, have «Место для шахт», like the resorts' «Место для курортных колоний») The Space Race tab's Extraplanetary Bases tooltips and the colony pages. | One word for the room a world has for base levels and for Resort Colony levels. | The memory calls the bases' room «зал» (hall) in 12 lines and the resorts' «Место для курортных колоний»; settle one and correct the other lines with a correction chunk. |

## The twelfth update pass (2026-12-03)

Run with no game install, so Private Actors' words weren't compared with vanilla's Russian.

| Check | Expect | If it fails |
|---|---|---|
| **Holding names.** A firm's page in the Private Actors tab and the overview's holdings: a company town, a laboratory, a concession. Also the throughput modifier on a company's own building. | The company, a colon, then the holding: «Крупп: Посёлок компании»; the building, a colon, then the throughput concept. | The order comes from memory entries for keys `prepare` skips, because they hold no words (`i18n/README.md`, the twelfth pass). Change the pattern in every key of that shape in `i18n/russian/tm/te_pa_generated.json`, by script. |
| **Three company names.** The generated holding names of three vanilla companies spell out the company's name, and the Russian translates it: «Патентованная оружейная мануфактура Кольта», «Компания шахт Анзена», «Оружейная мануфактура Сент-Этьена» (`te_pa_*_company_colt_firearms`, `_mines_anzin`, `_saint_etienne`). Compare them with vanilla's names on the Companies panel. | The same name. | Swap vanilla's name into each company's nine lines in `i18n/russian/tm/te_pa_generated.json`. |
| **Concept display texts.** Private Actors tooltips link three vanilla concepts with an inflected text the agent chose without vanilla's term: market area «рыночной области», decentralized nation «децентрализованной нации», investment pool «инвестиционного фонда». | Vanilla's concept name, inflected. | Correct the display texts across the memory (`grep -h "concept_market_area" i18n/russian/tm/*.json` shows the forms in use) by a correction chunk. |
| **Panels fit.** The Private Actors tab: the overview, a firm's page with its ledger, and a movement organization's page. | Labels fit their boxes. | Shorten the label's `"ru"` in `i18n/russian/tm/<file>.json`, keeping its `"en"`. |
| **UN mission notifications.** A UN aid, peacekeeping or stabilization mission that succeeds. | The notice opens with «Миссия помощи ООН», «Миротворческая миссия ООН» or «Стабилизационная миссия ООН», with no English. | Fixed in this pass; report the key if English shows. |

## The thirteenth update pass (2026-12-06)

Run with no game install. The pass renamed the Extraplanetary Base to the Extraplanetary Mine («Внепланетная шахта») and translated the colony ships, Private Actors' Locals and standing orders, and the Separated from the Capital rule.

| Check | Expect | If it fails |
|---|---|---|
| **Panels fit: colony ships.** The Space Race tab: the overview's fleet rows, a fleet's page with its colony ships and dispatch controls, and the disband confirmation. The longest labels are «Запущено до появления колониальных кораблей» (Launched before colony ships), «будет задействован первым при нашем следующем пуске» and «Подтвердить расформирование». | Labels fit their boxes. | Shorten the label's `"ru"` in `i18n/russian/tm/te_journal_entries.json`, keeping its `"en"`. |
| **Panels fit: Private Actors' organizations.** A movement organization's page: its Locals («Местное отделение»), standing orders («Постоянные распоряжения») and the Follow Orders button («Следовать распоряжениям»). | Labels fit their boxes. | Shorten the label's `"ru"` in `i18n/russian/tm/<file>.json`, keeping its `"en"`. |
| **No "base" left for the mines.** The Space Race tab's mine tooltips and a world's page. | «шахта» for the building, «Место для шахт» for its room and «Класс шахт» for its Mine Grade concept. | Report the key; a line that says «база» where its English says "mine" needs a correction chunk. |

## The fourteenth update pass (2026-12-08)

Run with no game install, before the release. The pass translated about 640 Private Actors keys (privileges, liabilities, burdens, the ledger and its verbs), the Cultural Friction concept and readouts (17 keys), 14 space race keys and the Colonies People tooltip's colors.

| Check | Expect | If it fails |
|---|---|---|
| **Cultural Friction.** The country modifier «Культурное трение» where a country has it (hover it in the country's modifier list), and the concept its tooltip links. | The concept's page opens from the link; no line shows `concept_` or `te_fric_`, and the sentences on radicals and loyalists name each group once. | Correct the display text in `i18n/russian/tm/te_concepts.json` (`te_fric_radical_mood_desc` and its neighbors), keeping its `"en"`. |
| **Concept links read as words.** Private Actors tooltips that link a concept inside a longer line («Тайная сеть», «Монопольная хартия», «Золотая акция»). | The link's text is Russian, and a click opens the concept; no line shows `concept_` or an English display text. | Rewrite the `[Concept('id','text')]` display text in the key's `"ru"`; `merge` cannot see the display text, so it is checked here. |
| **Ledger lines.** A firm's page in the Private Actors tab, once it has a ledger: the rows for a grant, a levy, a seizure and a payment. | Each row reads as a short sentence about the firm, with no English left in the row. | Report the key; correct the key's `"ru"` in its `i18n/russian/tm/` file. |
| **Panels fit: privileges and burdens.** A firm's page: the privilege, liability and burden rows, and the Open Body and Secret Network labels on an organization's page. | Labels fit their boxes. | Shorten the label's `"ru"` in `i18n/russian/tm/<file>.json`, keeping its `"en"`. |
| **Colonies People tooltip.** Hover the people figure on a colony in the Space Race tab. | The text ends with the three colors: «Зелёный», «Белый», «Жёлтый», the first and last in their colors, and says a «жилой модуль» adds room. | Correct `je_space_race_widget_settlers_people_tt` in `i18n/russian/tm/te_journal_entries.json`. |

## The fifteenth update pass (2026-12-13)

Run with no game install, before the release. The pass translated about 4,000 keys, most of them Private Actors and Regional Blocs, and rebuilt the regional blocs' names in Russian word order.

| Check | Expect | If it fails |
|---|---|---|
| **Regional bloc names.** A country with several regional blocs (the United States after 1900, Germany after unification): the Private Actors tab's bloc pages, and the Regional Blocs map mode's hover on a member state, where the name stands in «». A bloc is named for a trait or a compass point, for a faith or a people, or for its seat. | The body first, then the genitive plurals: «Лига аграрных штатов», «Блок северных провинций». A faith or people name after a colon («Лига: Немецкая»), a seat after a space («Лига Бавария»). No doubled or missing space. | The order is `te_pa_ca_name_2` and the `te_jmap_tt_rb_nm*` lines; the pieces are `te_rb_nm_d_*`, `te_rb_nm_u_*` and `te_rb_nm_b_*` in `i18n/russian/tm/te_miscellaneous.json`, each with its leading space. If the seat form reads badly, give `te_rb_nm_d_seat_line` the colon form too. |
| **State-power laws by name.** The Regional Commissioner directive's effects and the Bureaucracy Given Back line in a bloc's tooltip. | The three laws in «», exactly as in the laws panel («Федеративная система», «Делегированное управление», «Традиционный вассалитет»). | Report the key; the line prints them with `$law_*$` references. |

## Labels that shipped English (2026-12-14)

Run with no game install. The pass translated the 104 dashboard and panel labels made of one concept link with its own display text (`[Concept('concept_x','Funding')]`), which the translation script had skipped, and the possessive monument names, the anchored exchange rate and the decade labels, which it had also skipped.

| Check | Expect | If it fails |
|---|---|---|
| **Labels fit.** The Banking dashboard's Monetary page (Обменный курс, Разрыв мировой ставки), the Nuclear and UN overview captions, the tax overview's Принятый законопроект, the Private Actors chips and rows (Сила, Сильнейшая, Самоокупается). | Each label fits its box, in Russian. | Shorten the label's `"ru"` in `i18n/russian/tm/<file>.json`, keeping its `"en"`. |
| **Monument named for a ruler.** Name a Grand Monument after the ruler in its naming event. | «Великая мечеть: Мехмед»: the form, a colon and the first name, which can't be declined. | Report the key (`gm_name_ruler_row`, `gm_name_ruler_evt`, `gm_tr_name_ruler`, `monument_events.25.ruler`). |
| **Anchored exchange rate and decades.** A country whose currency is anchored to another's: the Banking dashboard's exchange-rate row; and the Space Race timeline's era labels. | The index, then «— индекс страны» and the anchor's name; eras as «1930-е». | Report the key (`banking_dash_mon_fx_state_anchored`, `te_sp_tt_e_*`). |
