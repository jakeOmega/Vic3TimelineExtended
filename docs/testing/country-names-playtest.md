# Country names play-test checklist

What the next play-test should look at in the dynamic names of vanilla countries the mod renames
(`common/dynamic_country_names/te_vanilla_country_names.txt`). In-game checks do not gate a merge (CLAUDE.md,
"In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and adds what only the game can
show here. Each PR adds its own section, newest last, and a fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Where to look.** The country's name in the top bar, the Countries list and the diplomacy panel.
- **Logs.** Read `debug.log`, not `error.log`. Search it for `Duplicated key USA` and `dyn_c_`.

## USA (2026-10-22)

The USA block is a `REPLACE:USA` over vanilla's whole block, the first time the mod has overridden a vanilla tag's
dynamic names. The parser reads the file and every `name` resolves in loc, but the mod state server does not load this
database, so whether the engine honors `REPLACE:` here is only visible in the game.

| Check | Expect | If it fails |
|---|---|---|
| **The override takes.** Start a game as any country and read the USA's name (Countries list). | "United States of America" (a presidential republic). `debug.log` has no `Duplicated key USA`. | A duplicate-key line, or a vanilla name ("United Sovereign Archduchy", "North American Technate") under another government, means `REPLACE:` is not honored for this database. Fall back to shipping a full copy of vanilla's `00_dynamic_country_names.txt` with the USA block edited, under the same file name (re-sync it on every vanilla bump). |
| **One name per government.** Give the USA each Governance Principles law in turn (a save from another run that holds the law is fastest): Parliamentary Republic, Council Republic, a monarchy, Theocracy, Corporate State, Neocameralism. | United States of America; Workers' Commonwealth of America; Imperial Union of America; New Canaan; National Estates of America; Associated Trusts of America. | A different name means two entries matched: both are priority 0, so the first in file order wins; check the law's group and variants. |
| **Technocracy splits only the republic.** Presidential or parliamentary republic plus Technocracy; then Council Republic plus Technocracy. | American Technate; Workers' Commonwealth of America. | The second reading "American Technate" means the technocracy entry matched a council republic. |
| **Unmatched laws.** Collective Governance. | "America" (the bare `USA` loc key), as under vanilla's block. | Any other name means a trigger matched more than it should. |
| **Territory.** Reduce the USA to the District of Columbia alone, then to the District and one state. Rare; only if a collapse run reaches it. | Federal District of Columbia; State and District of America. Both beat the government name. | The triggers are vanilla's (the second also requires the District), so a miss points at the second entry's added District condition. |

## Byzantium (2026-11-28)

Byzantium's names are an `INJECT:BYZ` beside vanilla's block, which keeps vanilla's one entry, Empire of the Hellenes
(the monarchy Russia creates in `tsarpoints_events.7`). The ruler titles are mod government types in
`common/government_types/00_te_byzantium_government_types.txt`, whose name sorts ahead of every vanilla government type
file but `00_chiefdoms.txt`. Both rest on facts not read in game: that this database honors `INJECT:` (the USA's is a
`REPLACE:`), and that the engine takes the first government type whose `possible` holds, in load order, as vanilla's
own ordering assumes (`scripting_best_practices.md` § "Government Types: No Modifiers, First Match Wins"). Names and
titles share the conditions in `common/scripted_triggers/te_byzantium_name_triggers.txt`. "The City" is Constantinople's
province (Eastern Thrace's city hub), not the whole state.

Forming Byzantium needs Greece's Byzantine path (`greece.2` option a), all twelve formation states, a monarchy and the game rule "plausible formable nations" off. The QA
harness (the `game-qa` skill) can run a `change_tag = BYZ` and the law changes below on a save copy faster than a game
can reach them.

| Check | Expect | If it fails |
|---|---|---|
| **The inject takes.** Byzantium as a Monarchy holding the City. | "Empire of the Romans", adjective "East Roman" (an "East Roman" army, an "East Roman–Ottoman War"). `debug.log` has no inject error naming `BYZ`. | "Byzantium" means the inject didn't apply. Switch to `REPLACE:BYZ`, restating vanilla's Hellenes entry first. |
| **Ruler titles take.** The same country's ruler and heir. | Basileus (Basilissa); the heir is Caesar (Caesarissa); the government is "Basileia". Under Social Monarchy the ruler is still Basileus, and the government reads as vanilla's Social Monarchy or Fascist State. | Vanilla's "Emperor" means the engine doesn't take the first match in load order. Rename the file `zz_te_…` and read again. |
| **Russia's Byzantium.** Fire `tsarpoints_events.7` option b or c as Russia. | Empire of the Hellenes, adjective "Hellene"; the ruler is Basileus. | Another name means a mod entry outranked vanilla's priority-1 entry; check the subject and faith triggers' exclusions. By design, place still outranks it: without the City and with its capital in a successor state's lands it takes that name, and independent with Rome it is the Roman Empire. |
| **One name per government.** Each Governance Principles law in turn, holding the City. | Presidential or Parliamentary Republic: Politeia of the Romans. With Technocracy: Logothesion of the Romans (ruler Grand Logothete). Council Republic: Commune of New Rome. Theocracy, Orthodox: Patriarchate of New Rome (ruler Ecumenical Patriarch). Corporate State: East Roman State. Neocameralism: Consortium of the Golden Horn. Collective Governance: Commonwealth of the Demes. | Two names matching at priority 0 means a law's variants overlap; check the trigger. |
| **Without the City.** Give Eastern Thrace's city province away (or split the state) and read each case. | Council Republic: Commune of the Romans. Neocameralism: East Roman Consortium. Theocracy: still Patriarchate of New Rome. A Monarchy by capital: Hudavendigar or Aydin, Empire of Nicaea; Trabzon, Empire of Trebizond; Macedonia, Empire of Thessalonica; Peloponnese, Despotate of the Morea; Thessalia or Albania, Despotate of Epirus (ruler Despot); Athens, Empire of the Romans. | A name that ignores the loss means `p:xF0A020.state.owner` didn't read the province's owner. A title that keeps Basileus while the name has changed (until the next law change) means the engine re-picks a government type only on a law change; the Despot title then lags the map, which is cosmetic. |
| **Despotates and rank.** A Great Power without the City, capital in the Peloponnese. | Empire of the Romans, ruler Basileus: the despotates are for countries below Great Power. | |
| **Subject.** Byzantium as another country's puppet, as a Monarchy. | Despotate of the Romans, ruler Despot. | |
| **Faith.** A Catholic, then a Muslim, state religion (a bloc leader's Force State Religion), as a Monarchy and as a Theocracy. | Monarchy: Latin Empire (ruler Emperor, vanilla's), Sultanate of Rum (ruler Sultan, under Social Monarchy too). Theocracy: Latin Patriarchate of Constantinople (ruler Latin Patriarch), Caliphate of Rum (ruler Caliph). A Protestant theocracy: "Byzantium". | |
| **Rome.** A Monarchy holding the City and Lazio's city province, not a subject. | Roman Empire, adjective "Roman". | |
