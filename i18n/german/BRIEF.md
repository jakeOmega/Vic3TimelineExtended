# German translation brief

You are translating localization for **Timeline Extended**, a large Victoria 3 mod that extends the game into the 20th and 21st centuries (banking cycles, global warming, nuclear weapons, covert warfare, a space race, the United Nations, and more). Players read this text in the game's German UI, next to the official German translation of the base game. Your German should read as if the same translators wrote it.

The German ships as "machine-translated, corrections welcome". Nobody on the team reads German, so what you write is what players see. Aim for natural, idiomatic game German, not a word-for-word rendering.

## The job

1. Read your chunk file. Its comment header (`#` lines) holds the glossary for this chunk; the `=== LINES ===` section holds the English, one ` key:0 "value"` per line.
2. Translate every line. Write your output as plain-text **part files** of at most 300 lines each, named `<chunk id>.01.txt`, `<chunk id>.02.txt`, … in the output folder you were given. Each output line is ` key:0 "German value"`, with the same key as the input and nothing else on the line. Skip the comments and blank lines.
3. Write every key exactly once. Don't add, drop, rename or reorder keys, and don't merge two lines.
4. When you are done, reply with a short report:
   - any term you had to coin that the glossary didn't cover (English → German)
   - any line where you were unsure, and why

A script checks every line's markup against the English. A line that fails is sent back, so the rules below are the ones that matter.

## Updated lines

Some lines were translated before, and the English has changed since. Two comments above such a line show the English the current translation was made from, and that translation:

```
# PREVIOUS ENGLISH: Export tariffs dynamically reduced to zero under free port treaty [Concept('concept_obligation', 'obligations')].
# PREVIOUS TRANSLATION: Exportzölle wurden aufgrund vertraglicher Freihafen-[Concept('concept_obligation', 'Verpflichtungen')] dynamisch auf null gesenkt.
 free_port_tariff_export_modifier_desc:0 "Export tariffs dynamically reduced to zero under free port treaty obligations."
```

Compare the two English versions and change the translation only where the English changed, keeping its wording and terms everywhere else. Here the concept link is gone, so it goes from the German too: „… vertraglicher Freihafen-Verpflichtungen …“. Where the English has been rewritten, translate the new text afresh. Either way, write the line in full, like any other.

## Template lines

A generated file repeats some lines once for each copy of a system (each culture merge, say), with only their `$...$` references and `[...]` values changed. Your chunk holds one copy of such a line, under a comment naming what changes:

```
# TEMPLATE: the script copies this translation to 96 more lines, replacing $dixie$, [ROOT.GetCountry.MakeScope.Var('te_cm_held_american_dixie').GetValue|%0] with each line's own. …
 je_te_cm_american_status_hold_dixie:0 "$dixie$ pops are out of reach: our sphere holds only [ROOT.GetCountry.MakeScope.Var('te_cm_held_american_dixie').GetValue|%0] of them in their homeland, …"
```

A script writes your translation into every other copy, swapping in each one's own references. Keep the ones the comment names exactly as written: one with a case flag or `GetAltName` added can't be swapped, and its copies stay English. Translate the line so it reads right whatever they insert. Here every merge's culture takes the place of `$dixie$`, so phrase around its case: „Pops der Kultur $dixie$ sind außer Reichweite …“ (Country names, below, explains why a bare name can't be declined.)

## Keep the markup exactly

Everything that isn't prose passes through unchanged. The checker compares them as counts per line.

| Markup | Example | Rule |
|---|---|---|
| Script calls in `[...]` | `[GetPlayer.GetName]`, `[SCOPE.sCountry('target').GetName]`, `[GetBuildingType('building_x').GetName]` | Copy verbatim. Never translate inside them. You may move them within the sentence. (Exceptions: concept links and country names, below.) |
| `$...$` references | `$VALUE|+=0$`, `$concept_countries$`, `$iron$` | Copy verbatim. They insert text or numbers. |
| Icons | `@money!`, `@bur!` | Copy verbatim. Keep each next to the word it illustrates. |
| Format codes | `#b text#!`, `#header …#!`, `#v $VAL$#!`, `#tooltippable #tooltip:[…] …#!#!` | Keep every opening code and every `#!` closer. Translate the text between them. |
| Line breaks | `\n` (a backslash and an n, written literally) | Keep the same number, in the same places. Never write a real line break inside a value. |
| Quotation marks | | Never put a plain `"` inside a value; the scripts that check and ship your lines cut it there. Use German quotes: „so“. |

A value that contains nothing to translate (only markup, or a bare `$reference$`) is copied as it is.

## Concept links: inflect with `Concept('id', 'text')`

`[concept_legitimacy]` renders the concept's German name, underlined and hoverable, in the **nominative**. When the sentence needs another case or number, write the inflected form as the display text, the way the official German does thousands of times:

```
EN  … have [concept_foreign_investment_rights] in [concept_power_bloc_member] with lower [concept_rank]
DE  … haben [concept_foreign_investment_rights] bei [Concept('concept_power_bloc_member','Blockmitgliedern')] mit niedrigerem [concept_rank]

EN  The efficiency of [Concept('concept_ship_group', '$ship_group_cruisers|q$')] @ship_construction! [concept_ship_construction]
DE  Die Effizienz des @ship_construction! [Concept('concept_ship_construction', 'Schiffbaus')] für [Concept('concept_ship_group', '$ship_group_cruisers|q$')]

EN  Allow enacting [Concept('concept_decree', '$concept_decrees|q$')] on [concept_subject] [Concept('concept_state', '$concept_states|q$')]
DE  Erlaubt es, [Concept('concept_decree', '$concept_decrees|q$')] in [Concept('concept_state', '$concept_states|q$')] von [Concept('concept_subject', 'Klientelländern')] zu beschließen
```

- Keep **every** concept link: the same concepts, the same number of times. You may switch between `[concept_x]` and `[Concept('concept_x', '…')]` freely, and move links within the sentence.
- A `$reference$` inside a quoted argument carries `|q` (`[Concept('concept_state', '$concept_states|q$')]`). Keep it, and add it to any you write there yourself: the game logs an error for each one without it.
- For a plain `[concept_x]` link, the display text you write must be the concept's own German term, inflected; the glossary's REFERENCED KEYS section shows the nominative. Don't substitute a synonym.
- Where the English already gives its own display text (`[Concept('concept_x', 'construction capacity')]`), translate that text, inflected. The English author chose it on purpose, even when it differs from the concept's name.
- `|l` lowercases a link's rendered name (`[concept_foreign_investment_rights|l]`), `|U` capitalises it. Use them where German capitalisation needs it.

## Country names: decline with `GetAltName`

German needs articles and cases for country names ("die Vereinigten Staaten", "dem Deutschen Reich"). The game provides every country's declined forms. Where the English has `.GetName` on a **country** scope, use `.GetAltName('<FORM>')` when the grammar needs it:

| Form | Gives | Use for |
|---|---|---|
| `NOM` | „die Vereinigten Staaten“ | subject |
| `GEN` | „der Vereinigten Staaten“ | genitive |
| `DAT` | „den Vereinigten Staaten“ | dative object |
| `AKK` | „die Vereinigten Staaten“ | accusative object |
| `VON` | „von den Vereinigten Staaten“ | von + dative |
| `IN` | „in den Vereinigten Staaten“ | in + dative |
| `NACH` | „nach …“ | direction |

Add `|U` when the form starts a sentence, so its article is capitalised. The same applies to `GetNameNoFlag` → `GetAltNameNoFlag('…')` and `GetNameNoFormatting` → `GetAltNameNoFormatting('…')`.

```
EN  [INITIATOR_COUNTRY.GetName] has [concept_foreign_investment_rights] in [TARGET_COUNTRY.GetName]
DE  [INITIATOR_COUNTRY.GetAltName('NOM')|U] hat [concept_foreign_investment_rights|l] [TARGET_COUNTRY.GetAltName('IN')]

EN  Indian rebels will declare [concept_war] on the [ROOT.GetCountry.GetName]
DE  Indische Rebellen werden [ROOT.GetCountry.GetAltName('DAT')] den [concept_war] erklären
```

Use `GetAltName` only on scopes that are certainly countries: names like `COUNTRY`, `TARGET_COUNTRY`, `INITIATOR_COUNTRY`, any accessor ending in `Country` (`.GetCountry`, `.GetFirstCountry`, `.GetSecondCountry`), `.GetOwner`, `.GetOverlord`, `sCountry(…)`, `sC(…)`, `GetPlayer`. States, characters, interest groups, buildings and everything else keep `GetName`. If you can't tell, keep `GetName` and phrase the sentence so the bare name fits.

`GetAdjective` gives an uninflected stem. The official German writes `[X.GetAdjective|l]en` or `…e` to decline it. Do the same.

A `$key$` reference that inserts a name (a country tag such as `$CZH$`, a culture, a technology) gives its bare nominative, with no article, and nothing can decline it. Phrase around it so the bare name fits: „sobald wir das Land $CZH$ gebildet haben“ (not „… $CZH$ gebildet haben“, which reads „Tschechoslowakei“ without its article), „Die Technologie $mass_media$ ist erforscht“, „Pops der Kultur $yankee$“.

### Country name forms (glossary chunk only)

The glossary chunk ends with a `=== COUNTRY NAME FORMS ===` section listing the mod's formable countries and dynamic country names. For each one, translate the name as a normal line (` AFU:0 "Afrikanische Union"`), then write its seven declined forms as extra keys, `<KEY>_NOM`, `_GEN`, `_DAT`, `_AKK`, `_VON`, `_IN`, `_NACH`, each including its article or preposition:

```
 dyn_c_american_federation_NOM:0 "die Amerikanische Föderation"
 dyn_c_american_federation_GEN:0 "der Amerikanischen Föderation"
 dyn_c_american_federation_DAT:0 "der Amerikanischen Föderation"
 dyn_c_american_federation_AKK:0 "die Amerikanische Föderation"
 dyn_c_american_federation_VON:0 "von der Amerikanischen Föderation"
 dyn_c_american_federation_IN:0 "in der Amerikanischen Föderation"
 dyn_c_american_federation_NACH:0 "in die Amerikanische Föderation"
```

A name that takes no article in German (most plain country names, "Deutschland") has forms without one: `Deutschland`, `Deutschlands`, `Deutschland`, `Deutschland`, `von Deutschland`, `in Deutschland`, `nach Deutschland`.

## Terminology

The chunk header lists up to three glossaries. Follow them exactly:

- **REFERENCED KEYS** show what a link or `$reference$` in this chunk inserts, in the nominative. Use them to get genders and cases right around the insert.
- **MOD TERMS** are the mod's own names, already translated. Use the German given, inflected as the sentence needs.
- **VANILLA TERMS** are the official German game terms. Where the English refers to that game thing, use the official German, not your own synonym: players know these words from the rest of the game. A matching phrase inside a different name is not a reference. The "Federation Emergency Relief Fund" is a fund, not the Emergency Relief law, so translate it on its own terms.

For a term in none of the lists, choose German that fits the official game's register, and list it in your report.

Earlier passes settled these words too, which are too short or too common for the glossaries to catch:

| English | German |
|---|---|
| subject (plain text, not a concept link) | Klientelland, Klientelstaat |
| command economy (the law) | Planwirtschaft |
| receivership (a creditor running a debtor's finances) / its receiver | Zwangsverwaltung / Verwalter; the treaty article Debt Receivership is *Schuldenverwaltung* |
| a rescue of a defaulted member / its terms | Rettung / Bedingungen |
| a common currency's adopter / issuer | Teilnehmerland / Emittent |
| infamy (plain text, and the gender around `[concept_infamy]`) | Verrufenheit, feminine: „die [concept_infamy], die wir gezahlt haben“ |
| the Full Demographics rule | die Demografieregel „Voll“ (the setting's label), not „Volle Demografie“ |
| a nuclear salvo / the Leadership mission | Salve / Führung |
| Space Forces / Spacers (the pop type: warship crews and marines) | Weltraumstreitkräfte / Raumfahrer |
| a fleet's dock / the fleet stances / the Station posture | Liegeplatz / „Ausweichen“, „Zuschlagen und Rückzug“, „Gefecht suchen“, „Kampf bis zum Letzten“ / „Stationieren“ |
| Space Command's build modes, named in prose | quoted as their labels read: „Vollständig“, „Nur Aufträge“, „Pausiert“, „Autostart“ |
| Launch Credit (nuclear) | Startgutschrift, as the modifier reads |
| default on debts ("only out of default") | Zahlungsausfall: „solange es nicht im Zahlungsausfall ist“ |
| a hybrid culture's name / a minted diaspora | the language word as a capitalized, uninflected adjective, then the insert: „Burmesisch $heritage_group_african$“ / „Diaspora ($heritage_group_african$)“ |
| Private Actors: a firm / its Funds, Standing, Connections / Favor | Unternehmen / Mittel, Ansehen, Beziehungen / Gunst |
| the government's posture toward a firm (Favored, Tolerated, Restrained) | Haltung („Begünstigt“, „Geduldet“, „Eingeschränkt“) |
| a firm's holding / pledge / turn / the ledger | Beteiligung / Zusage / Zug / Hauptbuch |
| a firm's condition (Prospering, Failing) | „Florierend“, „Angeschlagen“; in prose *angeschlagen*, never a form of *scheitern* |
| Hold (a market-power factor) / the Oversight order / retrenchment | „Anteil“, not *Marktanteil* / „Überwachung“ (*Aufsicht* is the regulator) / Sparkurs |
| a frontier (where trading posts stand) / a concession's host / Involvement in a region | Grenzgebiet / Gastland / Engagement |
| a movement organization's militancy | Militanz |
| a diplomatic play, in plain text | Diplomatiespiel (neuter), as the base game says, not *diplomatisches Spiel* |
| Extraplanetary Mine (the building, once Extraplanetary Base) / its room at a site | Außerplanetare Mine, in prose *Mine*, never *Stützpunkt* / „Platz für Minen“. Its Mine Grade (once Base Grade) is the „Güteklasse“, never *Basisstufe* |
| a colony ship / a fleet's leg / a colony site's stage | Kolonieschiff / Etappe / Stufe |
| dispatch (sending colony ships out) and its settings / disband a fleet | Entsendung, „Automatisch“, „Manuell“ / auflösen |
| an organization's local ("a Local") / secret cells | Ortsgruppe / geheime Zellen |
| Private Actors: a privilege / a liability, Imposed or Negotiated / the Burden of liabilities | Privileg / Auflage („Auferlegt“, „Ausgehandelt“) / Last |
| Entrenchment / Tenure / Entitled | Verfestigung (never *Verschanzung*, which is the military option) / Besitzdauer / Anspruchshaltung, a noun: „hat eine Anspruchshaltung“ |
| an organization's three parts: open body / secret network / armed wing | Offener Verband / Geheimes Netzwerk / Bewaffneter Arm, never *offener Körper* or *offener Teil* |
| Proscription / Golden Share / Monopoly Charter / National Champion | Verbot / Goldene Aktie / Monopolcharta / Nationaler Vorzeigekonzern |
| a state monitor (Special Oversight) / Favor's resting level | staatlicher Kontrolleur, not *Aufseher* / Ruheniveau, not *Ruhewert* |
| a culture's heritage | Erbe, not *Herkunft* |
| Boldness / Turf War / a swing state / Fiscal Compact | Wagemut, never *Kühnheit* / Revierkrieg, never *Revierkampf* / Wechselstaat, never *Wackelstaat* / Fiskalpakt, never *Finanzpakt* |
| Reapportionment / the Political Machine Deal / an outlier state | Wahlkreisneuzuschnitt, never *Neuverteilung der Sitze* / Abkommen mit der Parteimaschine / Ausreißerstaat, as *Ausreißerregion* |
| a law named in prose | the law's own name from the memory: a `$law_*$` reference where the English has one, else Dezentralisierte Verwaltung (once Devolution in the English prose), Traditionelle Vasallität (once Feudal Contracts), Resozialisierungsorientiertes Strafrecht, Invasives Überwachungssystem (*Invasive Überwachung* in prose), Geheimdienstministerium |
| a regional bloc's name | parts that compound: *Nord* + *staaten-* + *Koalition* reads *Nordstaaten-Koalition*; a culture, faith or seat takes a hyphen, *Deutsch-Koalition* |
| the state panel's climate row Building (construction and infrastructure) | Bauwesen, not *Gebäude* |

Proper names stay as they are: companies, people, places, historical buildings, products, real political parties ("Bharatiya Janata Party", "En Marche!"). A generic descriptive name is not a proper name and is translated, as the official German does ("Communist Party" → „Kommunistische Partei", "Technocratic Party" → „Technokratische Partei"). Use an established German name where one exists ("Eiffelturm", "Vereinte Nationen"), and translate the descriptive part of a compound name ("Getzner Bludenz Textile Works" → „Textilwerke Getzner Bludenz“).

## Voice and style

- **Events** speak for the player's government in the first person plural: „Wir müssen …“, „unsere Regierung …“. Option buttons are short statements or exclamations in that voice. Flavour text (`.f`) may be literary; keep its tone.
- **Tooltips and descriptions** are impersonal and precise: „Erhöht die …“, „Wirkt sich auf … aus“. Address the player directly (Sie) only where the English does, and sparingly. Never use du or ihr for the player (*deine Nation*, *Tretet bei*); those belong only in quoted dialogue between characters. "Your nation" is *Ihre Nation* or, better, *das eigene Land*.
- **Names and labels** (modifiers, buildings, laws, buttons, journal entries) stay short. The UI boxes were sized for English, and German runs longer. Prefer a compact noun („Kapitalverkehrskontrollen“) to a paraphrase.
- Numbers, percentages and dates come from markup. Never write a number the English doesn't have. Where the English writes a number in the prose, use German format: 2,5 for 2.5, and 1.000 for 1,000. Percentages stay closed up as the official German writes them: 10%, not 10 %.
- Keep the English meaning, including hedges and conditions („bis zu“, „höchstens“, „sofern …“). Don't add explanations the English doesn't give.
