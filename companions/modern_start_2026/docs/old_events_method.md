# Events and journal entries from before 2026

Victoria 3's own stories run from 1836 to 1936, and its script asks for a technology, a law or a language more often than for a year.
So a campaign that opens in 2026 meets many of them at once. This page says which are closed here, how, and which stay.

What fires was read from the saves of test games 10 (January 2 and February 2026) and 25 (December 2026): a save keeps a variable
`flag=<event id>` for each event a country may have only once, and lists each open journal entry with its date. The titles, texts and
triggers of about 990 vanilla events that could still fire were then read one by one. The main mod's own events are about our time and
stay.

## Four ways to close one

| Way | Where | When |
|---|---|---|
| Set the flag vanilla sets once the story is over | `common/history/extra_history.txt`, `te_modern_start_old_business` | The first choice, where there is a flag |
| Close a pool of dated events | `common/on_actions/zz_te_modern_start_on_actions.txt` | The whole pool is about the 19th century |
| Replace a journal entry with one that never opens | `common/journal_entries/te_modern_start_retired_entries.txt`, or `zz_te_modern_start_entries_read_last.txt` where the main mod replaces it too | It has no flag, or countries founded later would miss the flag |
| Replace an event with one that never fires | `events/00_te_modern_start_retired_events.txt` | Nothing else closes it. Each logs a "Duplicated event ID" line |

`add_journal_entry` ignores the conditions of a replaced entry, so an entry that an event adds is closed at the event.

A country founded or freed during play has no flags from history. `te_modern_start_new_country` gives it them in its first month, and investors as careful
as everyone's by then (`te_modern_start_thrift`).

## Lines in the load log

- **"Duplicated event ID"**, one for each replaced event. Expected.
- **"Event X is orphaned"**, for an event whose only senders are closed here (`crime_events.11`, `can_aus.5`). It means that nothing can send
  the event any more, which is the aim. Harmless. The main mod's `te_debug_*` events log it too.
- **"is missing an activation_description trigger"** and **"will make every country in the world involved"** mean that a replaced entry lacks
  `activation_description = { always = yes }`, or `should_be_involved = { always = no }` where its group belongs to no single country. They
  did nothing in play, since such an entry never opens. Every replaced entry has them now, so a new line is a new entry without them.
- **"Country X is not permitted to retain law Single-Party State"**, for 8 or 9 of the 36 one-party states (Eritrea in some games and not in
  others). The law asks for a party in government, and the line comes as the game loads, when some governing groups have no party yet;
  `te_modern_start_join_parties` gives them theirs as the campaign opens. That this is the reason is inferred from the law's conditions.
  Harmless: the February save of test game 42 has the law in force in all 36.

## What the setup itself set off

As a new game loads, giving a country its laws runs what each law does when it passes in play.

| On the first day | Countries | Now |
|---|---|---|
| The Dictatorship of the Proletariat, a Social Revolution and a movement against communism | China, Laos, Vietnam, North Korea, Cuba, Eritrea | A mark around the law holds the event back, and with it State and Revolution: theirs are over (below) |
| Stamp Out Monarchism | 142 republics | A mark around the law. A republic that throws out a king in play still gets it |
| Divided Monarchists (France), the search for a king (Spain) | 2 | Each country holds the law of monarchy for a moment as the game loads. The law now does this only after the first day (`common/laws/te_modern_start_monarchy.txt`) |
| What kind of language reform? | China, Laos, Vietnam | History says which |
| A ten-year campaign against religion | China, Vietnam, North Korea | State Atheism starts it. Taken away as the campaign opens |
| The caudillos' views and +50% strength for the army | 17 in Latin America | Taken away as the campaign opens, with the Tsarist views of Russia's army |

The marks are written by `tools/build_nations.py`. `modern_start_settled_revolutions` and `modern_start_no_old_kings` check them,
and `modern_start_no_new_kings` checks France and Spain. A France that brings back its monarchy in play still gets Divided Monarchists, and the
choice of dynasty where its ruler claims no throne.

## Closed besides those

Entries the 1946 start had already closed:

- The Metropolitan Police (112 countries on the first day), the Red Scare of 1919 (90 by December)
- The first Communist movements, romanticism, realism, the camera, film, liberalism and the Corn Laws. Most had only a flag before
- The Ukrainian and Belarusian revivals, Spain's anarchists of the 1870s, South American national identity

Closed for 2026 only, or found at the same time as in 1946:

- Winds of Change (182 countries)
- Settlers from a troubled Europe (Argentina, Brazil, Colombia, Mexico)
- Gran Colombia and the United Provinces of La Plata as living memories. Both countries can still be formed
- The Sagrada Família, begun from its first stone. It stands from the first day instead ([landmarks_method.md](landmarks_method.md))
- The Status of the Vernacular (France, Spain), One Peninsula (Cape Verde), the Manila earthquake of 1863
- Events: The Age of Caudillos (15 countries), The Great Train Robbery, Casey Jones, the Molasses Flood, The Devil's Railroad, the Congo's
  rubber terror, The Most Dangerous Game, The Beardless Hero, The Measure of a Skull, A Hysterical Claim, The Concert Interrupted, the brothel
  scandal of 1889, and the two about Utopian socialists

## Decisions

All 62 of vanilla's and the main mod's 26 were read against the countries of 2026.

| Closed | Who saw it | How |
|---|---|---|
| Survey a Skyscraper Site | In test games 21 countries had taken it by February and 60 by December | Replaced. Its two entries and the building can't be reached any other way |
| Revive the Olympic Games | Greece, greyed out | Replaced |
| Designate Buda as Capital | Hungary, greyed out | Flag |
| Build the Biljarda (1838) | Montenegro | Flag |
| The Treaty of Turin (Savoy, 1860) | France, if Savoy ever changed hands | Flag |
| Seek Sovereignty (from the Raj) | A subject of India, if there ever is one | Flag |

The expeditions, Manifest Destiny, Budapest, Elevate Buddhism and the canal surveys had their flags already. The main mod's decisions are
about our time and stay. Vanilla's others need a country, a law or a story that 2026 doesn't have, but for these, left open:

- **Lowlands Land Reclamation** (Netherlands). The last big polder dates from 1968, though the Dutch still build land in the sea.
- **Hold a Grand Exhibition** (a player only). World's fairs go on: Osaka in 2025, Riyadh in 2030.
- **Depose Ruling Dynasty** (Spain), a coup by officers.
- **Demand Return of the Koh-i-Noor** (India), opened here on purpose.
- **Pandemic Response**, and the bans on liquor and opium, which need a pandemic or a ban first.

The canal surveys stay closed because the canals stand: see `map_method.md`.

## The six whose revolutions are over

China, Cuba, Eritrea, Laos, North Korea and Vietnam open without State and Revolution. The entry is for a revolution that has just won. It
opens with both bars at 75 of 100 and puts the AI on a confrontation agenda, and a quarter of the bars' sum goes to the activism of
anti-communists (a civil war builds from 0.75). These governments have held for decades. In the long test game all six had it:

| | The entry | Activism of anti-communists | Civil war |
|---|---|---|---|
| Vietnam, Laos | never ended in peace | 1.00 by January 2028 and July 2027 | from September and July 2028 |
| North Korea | ended in spring 2028 | 1.00 from January to July 2028, 0.26 in January 2029 | 93% in July 2028, then gone |
| Eritrea | ended in 2030 | 1.00 in January 2028, 0.35 in July | none |
| Cuba | ended in the second half of 2027 | 0.72 in January 2027, 0.45 a year later | none |
| China | open to the end | no such movement | none |

What it changes on the first day, for these six only:

- **Gone:** state trade advantage -75%, loan interest +37%, other countries' hostility to their government and economy +75%, infamy
  -37%, laws passed 37% faster. All of it shrank as the bars fell (China's stood at 40 and 42 in January 2028).
- **Not given:** the peaceful ending's lasting bonus, half the hostility of other countries. They open as any other country.
- **A player** of the six has no button for a Five-Year Plan. The AI was kept off it until 2036 anyway. A council republic founded in play
  still gets the entry, with its button.
- **Unchanged:** laws, leaders, and the unions' approval, which the entry doesn't touch.

**The entry isn't the whole story in North Korea and Eritrea: both are bankrupt.** North Korea spends eight times its income from the first
day and went bankrupt in May 2026, Eritrea in 2026 and again in spring 2027. Two things follow, in every country that fails to pay:

- **All institutions fall to level 1** at a bankruptcy, Home Affairs and schools among them. In the long game this happened to 36 countries,
  and each time a bankruptcy falls in the same months. Each level of Home Affairs slows a civil war by 10%, and under Secret Police takes
  0.05 off activism.
- **A country in default adds 1.0 to the activism of its movements** (`in_default`, the main mod's; vanilla's has no such line), and activism
  moves by 0.01 a week. Eritrea's fell from 1.00 to 0.35 when it left default, with the entry still open.

So both can still see unrest while they can't pay.

## Entries that ended by themselves in January

Read from the journals in two test games' saves of January 2 and February 1, 2026 (the same list in both). No other entry
that was open on January 2 ended before July.

| Entry | Countries | Why it ended | Now |
|---|---|---|---|
| Mental Health Crisis, completed | 19: Australia, Belgium, Britain, Canada, Denmark, Estonia, Finland, France, Germany, Israel, Latvia, Lithuania, the Netherlands, New Zealand, Norway, Portugal, Slovakia, Slovenia, Sweden | They open with Rehabilitation-Focused Criminal Justice and Social Security at 4, which is all it asks | Doesn't open while those laws hold |
| Digital Rights, failed | 7: Bahrain, China, Iran, Russia, Saudi Arabia, Turkey, the United Arab Emirates | They open with Intrusive Surveillance and a Ministry of Intelligence, which is how it is lost | Doesn't open while those laws hold |
| State Collapse, opened and gone again | 20, from Afghanistan to Yemen | Living standards read far too low until the first wages are paid: Yemen 1.8 on January 1 | Held back for 60 days |
| Poverty Crisis, completed | East Congo | The same: 8.4 by January 26, and the entry asks for three points more than it opened with | Held back for 60 days |

The laws and institutions are right, so they stay. What goes is the news and its effects, for something nobody had done: ten years of
-3% mortality and +5% prestige, with loyalists, for the nineteen, and ten years of +150 authority with less prestige and innovation, or
radicals, for the seven. The main mod does this in every start, with Civil Rights, Human Augmentation and Morphological Freedom: an
entry stays closed while the laws it ends on hold, and can open if they change later. The other 23 and 58 countries with the two
debates open have them as before.

State Collapse and the Poverty Crisis are held back here, by `te_modern_start_hold_entries`.

## Left open

- **Five-Year Plans** for a player of the six.
- **The Dictatorship of the Proletariat, Stamp Out Monarchism and The New Monarchy** for a revolution or a coronation during play.
- **The Apparatus** (the rise of a nomenklatura), told as news in council republics.
- **Oil!, Rubber Rush and Gold Rush!** Fields and plantations at work for decades open with a rush in about 70, 63 and 2 states. It makes
  them produce more for years, so taking it away changes the economy and needs a test game of its own. The 1946 start does it with
  `te_late_start_old_finds`, a variable of 31 days set before each find.

## To check in a game

- `TE_SELF_CHECK modern_start_settled_entries` says OK as the campaign opens, and a save of February 1 has no open `je_state_collapse` or
  `je_sol_1`, and no `flag=sol_events.2`. In March, a country that opens State Collapse is truly under 4.
- `TE_SELF_CHECK` lines `modern_start_settled_revolutions`, `modern_start_no_old_kings` and `modern_start_no_new_kings` say OK as the campaign opens.
- By July 2027 the anti-communists of Vietnam, Laos and Cuba stand under 0.75, and no civil war builds there (the saves' political movements).
- China's trade, interest and budget through 2026, against a game before this change.
- China opens without The Dictatorship of the Proletariat, France without Divided Monarchists or a choice of dynasty.
- A save of February 2026 has no `flag=caudillo.1`, and no open `je_scotland_yard`, `je_urbanization_events_2` or `je_the_red_scare`.
- Latin American governments hold: their armies lose a third of the strength vanilla gave them.
