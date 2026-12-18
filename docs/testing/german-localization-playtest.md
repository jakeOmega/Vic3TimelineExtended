# German localization play-test checklist

What the next play-test in German should look at. The German is machine-translated (`i18n/german/`, built into the game's `localization/german/` at deploy time), so these checks look for what breaks, not for style. In-game checks do not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`). The deploy prints how many German keys it shipped translated.
- **Language.** Set the game to Deutsch in the launcher's settings.
- **Logs.** Read `debug.log`, not `error.log`. Compare against an English session of the same length: search for `Failed parsing localized text`, `Missing loc` and `localization`.

## The fifteenth update pass (2026-12-13)

Run with no game install, before the release. The pass translated about 4,000 keys, most of them Private Actors and Regional Blocs, and rebuilt the regional blocs' names as German compounds.

| Check | Expect | If it fails |
|---|---|---|
| **Regional bloc names.** A country with several regional blocs (the United States after 1900, Germany after unification): the Private Actors tab's bloc pages, and the Regional Blocs map mode's hover on a member state. A bloc is named for a trait or a compass point, for a faith or a people, or for its seat. | One compound, no spaces: «Agrarstaaten-Bund», «Nordprovinzen-Block»; a faith, people or seat name joined by a hyphen («Bayern-Bund»). | The order is `te_pa_ca_name_2` and the `te_jmap_tt_rb_nm*` lines; the pieces are `te_rb_nm_d_*`, `te_rb_nm_u_*` and `te_rb_nm_b_*` in `i18n/german/tm/te_miscellaneous.json`. A space inside the name: a piece carries one it shouldn't. |
| **State-power laws by name.** The Regional Commissioner directive's effects and the Bureaucracy Given Back line in a bloc's tooltip. | The three laws read exactly as in the laws panel (Föderales System, Dezentralisierte Verwaltung, Traditionelle Vasallität). | Report the key; the line prints them with `$law_*$` references. |

## Labels that shipped English (2026-12-14)

Run with no game install. The pass translated the 104 dashboard and panel labels made of one concept link with its own display text (`[Concept('concept_x','Funding')]`), which the translation script had skipped, and the possessive monument names, the anchored exchange rate and the decade labels, which it had also skipped.

| Check | Expect | If it fails |
|---|---|---|
| **Labels fit.** The Banking dashboard's Monetary page (Wechselkurs, Abstand zum Weltzins, Defizit monetisieren), the Nuclear and UN overview captions, the tax overview's Verabschiedete Vorlage, the Private Actors chips and rows (Stärke, Stärkste, Trägt sich selbst). | Each label fits its box, in German. | Shorten the label's `"de"` in `i18n/german/tm/<file>.json`, keeping its `"en"`. |
| **Monument named for a ruler.** Name a Grand Monument after the ruler in its naming event. | „Große Moschee von Mehmed“: the form, then „von“ and the first name. | Report the key (`gm_name_ruler_row`, `gm_name_ruler_evt`, `gm_tr_name_ruler`, `monument_events.25.ruler`). |
| **Anchored exchange rate.** A country whose currency is anchored to another's: the Banking dashboard's exchange-rate row. | The index, then „— von den Vereinigten Staaten“ (the VON form). | Report the key (`banking_dash_mon_fx_state_anchored`). |
