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
| **Concept links.** Hover the underlined terms in a mod tooltip, most of which the Spanish lowercases with `|l`. | Each opens its concept. | A plain-text term: the line lost its link, which merge should have rejected; report the key. |
| **Panels fit.** The Banking dashboard, the Demographics tab, the budget panel's tabs, the UN panel and the Strategic Reserve rows. | Labels fit their boxes. Spanish runs about a quarter longer than English. | Shorten the label's `"es"` in `i18n/spanish/tm/<file>.json`, keeping its `"en"`. |
| **Quotes and numbers.** An event that quotes someone, and a tooltip with a figure over 999 in its prose. | «…» quotation marks; 1 000 with no line break inside it, decimals with a comma (2,5). | A stray `"` cuts the line short: find it in the TM and replace it with « or ». |
| **Country names.** An event or tooltip that names another country. | The bare name, with *de* or *a* before it («Protege a Francia»), never a raw `GetAltName`. | Report the key; merge rejects `GetAltName` for Spanish, so it would have come in by hand. |
| **debug.log.** After a year of play. | No loc errors the English session doesn't have. | Fix the line in the TM. |

## The eleventh update pass (2026-11-26)

| Check | Expect | If it fails |
|---|---|---|
| **Hybrid culture names.** Under the Assimilation Across Heritages rule's Hybrid Cultures setting, a pop that takes up another heritage's language: hover its culture. The mod writes some names itself («Birmano $heritage_group_african$», «Bantú de los Grandes Lagos …»), and the rest insert vanilla's own language and heritage-group names (`$language_akan$ $heritage_group_central_asian$`). | Both kinds read alike: the language word, then the heritage group, agreeing as vanilla's names do. | Change the mod-written names in `i18n/spanish/tm/te_hybrid_cultures_generated.json` to vanilla's form. Each language word repeats in all nine of its heritage-group names (`hc_<language>_<group>`), so swap it in every one, by a script-written correction chunk merged like any other (`i18n/README.md` § Running a translation pass, step 6). |

## The twelfth update pass (2026-12-03)

Run with no game install, so Private Actors' words weren't compared with vanilla's Spanish.

| Check | Expect | If it fails |
|---|---|---|
| **Holding names.** A firm's page in the Private Actors tab and the overview's holdings: a company town, a laboratory, a concession. Also the throughput modifier on a company's own building. | The holding first, then the company: «Poblado de empresa de Krupp»; the throughput concept, then «de» and the building. | The order comes from memory entries for keys `prepare` skips, because they hold no words (`i18n/README.md`, the twelfth pass). Change the pattern in every key of that shape in `i18n/spanish/tm/te_pa_generated.json`, by script. |
| **Panels fit.** The Private Actors tab: the overview, a firm's page with its ledger, and a movement organization's page. | Labels fit their boxes. | Shorten the label's `"es"` in `i18n/spanish/tm/<file>.json`, keeping its `"en"`. |

## The thirteenth update pass (2026-12-06)

Run with no game install. The pass renamed the Extraplanetary Base to the Extraplanetary Mine («Mina extraplanetaria») and translated the colony ships, Private Actors' Locals and standing orders, and the Separated from the Capital rule.

| Check | Expect | If it fails |
|---|---|---|
| **Panels fit: colony ships.** The Space Race tab: the overview's fleet rows, a fleet's page with its colony ships and dispatch controls, and the disband confirmation. The longest labels are «se usará primero en nuestro próximo lanzamiento», «Infantes de marina necesarios» and «Deuda por contratiempos». | Labels fit their boxes. | Shorten the label's `"es"` in `i18n/spanish/tm/te_journal_entries.json`, keeping its `"en"`. |
| **Panels fit: Private Actors' organizations.** A movement organization's page: its Locals («Sección local»), standing orders and the Follow Orders button («Seguir las órdenes»). | Labels fit their boxes. | Shorten the label's `"es"` in `i18n/spanish/tm/<file>.json`, keeping its `"en"`. |

## The fourteenth update pass (2026-12-08)

Run with no game install, before the release. The pass translated about 640 Private Actors keys (privileges, liabilities, burdens, the ledger and its verbs), the Cultural Friction concept and readouts (17 keys), 14 space race keys and the Colonies People tooltip's colors.

| Check | Expect | If it fails |
|---|---|---|
| **Cultural Friction.** The country modifier «Fricción cultural» where a country has it (hover it in the country's modifier list), and the concept its tooltip links. | The concept's page opens from the link; no line shows `concept_` or `te_fric_`, and the sentences on radicals and loyalists name each group once. | Correct the display text in `i18n/spanish/tm/te_concepts.json` (`te_fric_radical_mood_desc` and its neighbors), keeping its `"en"`. |
| **Concept links read as words.** Private Actors tooltips that link a concept inside a longer line («Red secreta», «Carta de monopolio», «Acción de oro»). | The link's text is Spanish, and a click opens the concept; no line shows `concept_` or an English display text. | Rewrite the `[Concept('id','text')]` display text in the key's `"es"`; `merge` cannot see the display text, so it is checked here. |
| **Ledger lines.** A firm's page in the Private Actors tab, once it has a ledger: the rows for a grant, a levy, a seizure and a payment. | Each row reads as a short sentence about the firm, with no English left in the row. | Report the key; correct the key's `"es"` in its `i18n/spanish/tm/` file. |
| **Panels fit: privileges and burdens.** A firm's page: the privilege, liability and burden rows, and the Open Body («Cuerpo abierto») and Secret Network labels on an organization's page. | Labels fit their boxes. | Shorten the label's `"es"` in `i18n/spanish/tm/<file>.json`, keeping its `"en"`. |
| **Colonies People tooltip.** Hover the people figure on a colony in the Space Race tab. | The text ends with the three colors: «Verde», «Blanco», «Amarillo», the first and last in their colors, and says a «hábitat» adds room. | Correct `je_space_race_widget_settlers_people_tt` in `i18n/spanish/tm/te_journal_entries.json`. |

## The fifteenth update pass (2026-12-13)

Run with no game install, before the release. The pass translated about 4,000 keys, most of them Private Actors and Regional Blocs, and rebuilt the regional blocs' names in Spanish word order.

| Check | Expect | If it fails |
|---|---|---|
| **Regional bloc names.** A country with several regional blocs (the United States after 1900, Germany after unification): the Private Actors tab's bloc pages, and the Regional Blocs map mode's hover on a member state. A bloc is named for a trait or a compass point, for a faith or a people, or for its seat. | The body first: «Liga de estados agrícolas», «Bloque de provincias del norte», «Liga de Baviera». A faith or people name follows the body as vanilla spells it. No «The», no doubled or missing space. | The order is `te_pa_ca_name_2` and the `te_jmap_tt_rb_nm*` lines; the pieces are `te_rb_nm_d_*`, `te_rb_nm_u_*` and `te_rb_nm_b_*` in `i18n/spanish/tm/te_miscellaneous.json`, each with its leading space. A faith or people word whose gender doesn't match the body («Liga católico»): vanilla's word can't agree, so switch `te_rb_nm_d_faith_line` and `te_rb_nm_d_people_line` to the colon form the Russian uses («Liga: Católico»). |
| **State-power laws by name.** The Regional Commissioner directive's effects and the Bureaucracy Given Back line in a bloc's tooltip. | The three laws read exactly as in the laws panel (Sistema federal, Administración descentralizada, Vasallaje tradicional). | Report the key; the line prints them with `$law_*$` references. |

## Labels that shipped English (2026-12-14)

Run with no game install. The pass translated the 104 dashboard and panel labels made of one concept link with its own display text (`[Concept('concept_x','Funding')]`), which the translation script had skipped, and the possessive monument names, the anchored exchange rate and the decade labels, which it had also skipped.

| Check | Expect | If it fails |
|---|---|---|
| **Labels fit.** The Banking dashboard's Monetary page (Tipo de cambio, Brecha del tipo mundial), the Nuclear and UN overview captions, the tax overview's Proyecto aprobado, the Private Actors chips and rows (Fuerza, Más fuerte, Se autofinancia). | Each label fits its box, in Spanish. | Shorten the label's `"es"` in `i18n/spanish/tm/<file>.json`, keeping its `"en"`. |
| **Monument named for a ruler.** Name a Grand Monument after the ruler in its naming event. | «Gran mezquita de Mehmed»: the form, then «de» and the first name. | Report the key (`gm_name_ruler_row`, `gm_name_ruler_evt`, `gm_tr_name_ruler`, `monument_events.25.ruler`). |
| **Anchored exchange rate.** A country whose currency is anchored to another's: the Banking dashboard's exchange-rate row. | The index, then «— de» and the anchor's name. | Report the key (`banking_dash_mon_fx_state_anchored`). |
