# 1946 start (companion mod)

A separate mod, switched on in the playset **after** Vic3TimelineExtended. `scripts/deploy.sh --apply` writes both
mods, this one to `Vic3TimelineExtended_1946Start` beside the main mod's folder: the two have to come from the same commit.
`python3 companions/late_start_1946/tools/build_mod.py OUT` writes this one alone to the mod folder `OUT`.

How to play it: [docs/player_guide.md](docs/player_guide.md). A new dated event, journal entry or AI limit gets its row there in the
same change, except for the events from little-known laws (`te_annals`), which the guide only mentions.
The draft of its Workshop page, and what to do before the first upload: [docs/workshop_description.md](docs/workshop_description.md).

The repository holds the English text only, as for the main mod. The game shows raw keys for text the player's language
lacks, so the build copies the English into the ten other languages every time. Don't copy this folder by hand, and never
commit another language's folder. Translations into six of them are in `i18n/`.

The 1946 map, governments, laws, technology, people, buildings, leaders, armies, navies and treaties are in, and so are
events for the settlements that were still open and for NATO. More than thirty-five test games (December 23 to 27, 2026), nearly
all played by the AI, ran without a crash, eleven of them to January 1956.

- The date is `NGame.START_DATE`. The last define loaded wins, so the file keeps its `zz_` prefix.
- `replace_paths` in `.metadata/metadata.json` drops vanilla's files from the history folders this mod rewrites. The
  Workshop mod Cold War Era (1950) works this way on game 1.15.3.
- `common/history/extra_history.txt` replaces the main mod's file of that name, which gives every country its 1836 laws.
  What a new system in the main mod adds there has to be added here too.
- `debug.log` carries `TE_SELF_CHECK` lines whose names start with `late_start_`: some as the campaign opens, most after a
  month, a few in March or April 1946, `late_start_punjab` two months after India is divided,
  `late_start_india_asked` when Britain is asked about that, and `late_start_transfers` in December 1946. The playtest list says what each means. `TE_LATE_START` lines say which rulers or laws did not hold. If `late_start_punjab` says BROKEN
  with Lahore or Amritsar in the wrong country, take the `if` on `xCEAF5E` out of `te_late_start_partition_india`: Pakistan then keeps
  the state whole.

## The political map

`data/` says who owned and claimed each state on January 1, 1946, which countries are new and who was whose subject.
[docs/map_method.md](docs/map_method.md) has the rules and the format. After an edit, run
`python3 companions/late_start_1946/tools/build_map.py` to rewrite the game files, then `test_late_start_1946.py`.

## Countries

`data/nations/` gives each country's laws, technology and government, starting from a profile in `data/law_profiles.csv`.
`data/economy/` gives each territory's people and work. [docs/nations_method.md](docs/nations_method.md) has the rules.
`tools/build_nations.py` checks both and writes the laws and technology.

`data/capitals.csv` gives every country's capital, because many definitions have none or the one of 1836.

The paragraph about each country on the selection screen is `<TAG>_FLAVOR_TEXT`, in
`localization/english/replace/te_late_start_country_intros_l_english.yml`, true on January 1, 1946. A country new to the map
needs one. `common/dynamic_country_names/te_late_start_vanilla_country_names.txt` mends the names vanilla gets wrong for that
year: that screen names countries before ranks are worked out, so a name that waits for a rank isn't there yet.

`gui/00_te_late_start_selection_screen.gui` takes the "Unique Journal Entries" list off that screen: vanilla fills it by country tag,
whatever the year, and offered the Soviet Union the Russian Revolution. It is a copy of vanilla's template without the list.

## Nations to form

`common/country_formation/` decides what the Nation Formation tab offers. `zz_te_late_start_formations.txt` holds the AI back from unions
until 1966. `zz_te_late_start_hidden_formations.txt` takes out what made no sense in 1946: a country's own name under another tag, a
neighbor's nation, states of the distant past. A country new to the map may share a culture with a nation it has no claim to, as
Malaya does with India by its Tamils, and then needs a line there. `test_late_start_formations.py` checks it.

## People and buildings

`tools/build_economy.py` turns `data/economy/` into populations and buildings.
[docs/economy_method.md](docs/economy_method.md) says how, and what is still rough. Run it after any edit to `data/`.
`tools/estimate_economy.py` then works out prices, GDP and each building's profit from the files, without the game.

`data/unemployment.csv` says how many of a country's workers were without work, and the farmland is sized by it.
[docs/unemployment_method.md](docs/unemployment_method.md) has the sources, the land technology brings to states
shared by two countries, and what holds America's workforce near its size of 1946.

## Public services, debt and gold

`data/services.csv` gives each country's schools, hospitals, police, pensions and ministries, and its debt or gold.
`tools/build_services.py` writes them, and `build_services.py report` prints the bureaucracy they use and the offices a
country needs for them. [docs/services_method.md](docs/services_method.md) has the rules. Run it after `build_nations.py`,
since laws decide which services a country has, and after a change to literacy or income in `data/economy/`.

## Inflation, interest rates and currency areas

`data/money.csv` gives each country's inflation, its bank's rate, whose money it follows and when price controls end.
`tools/build_money.py` writes them. [docs/money_method.md](docs/money_method.md) has the rules. Run it after
`build_nations.py`, since a country needs paper money to have a row.

## Companies

`data/companies.csv` scores the companies of each country and says which ones it starts with.
`tools/build_companies.py` hands them buildings out of what `build_economy.py` made and founds them, as that tool's last step.
[docs/companies_method.md](docs/companies_method.md) has the score, the rules and what the companies do to the economy.

## Ages

The main mod's census keeps each state's people by age and sex. `data/ages/` has the UN's figures for 1946 and says which
country's ages each territory takes, so the Soviet Union opens with two men to three women of working age.
[docs/ages_method.md](docs/ages_method.md) has the rules. `tools/build_ages.py` writes
`common/scripted_effects/te_demog_start_ring.txt`, which replaces the main mod's file of that name. Run it after an edit
to `data/ages/` or to the map; `build_ages.py report` shows what the ages do to each country's workforce.

## Merged cultures

Americans, Germans, Italians and the French start as one culture each, with the main mod's four culture merges complete.
`data/merged_cultures.csv` says which cultures went into which, and why the optional ones stayed out. The other tables may
go on naming the old cultures: `build_map.py`, `build_people.py` and `build_economy.py` write the merged one, and keep the
old culture's religion where it differs. A new row also needs its line in `common/history/extra_history.txt`. The merges
have no starter, so no country gets the notice or reward for finishing one. Country definitions still list the old
cultures, which formation goes by. The main mod's monthly upkeep swaps them, so with its Culture Merges rule off, a
country released later keeps an old culture that nobody has.

## War damage

`data/war_damage.csv` says how devastated each state starts, and `tools/build_war_damage.py` writes it.
[docs/war_damage_method.md](docs/war_damage_method.md) has the scale, what it costs a state and how fast it fades. The aftermath of
the atomic bombs in Japan is written by hand, in `common/scripted_effects/te_late_start_effects.txt`.

## Relations and guarantees

`data/ties/` holds how countries stand to each other, by camp and one by one, and which great power stands behind whom.
`tools/build_ties.py` writes them. [docs/ties_method.md](docs/ties_method.md) has the rules and what was left out.

## Leaders and forces

`data/leaders/` and `data/forces/` hold who led each country and what it had under arms, and `tools/build_people.py`
writes the characters, formations and naval bases (battalions bring their own barracks). `data/ship_names.csv` names the
big ships and flagships, and `data/ship_designs.csv` holds the design each type of ship starts with.
[docs/people_method.md](docs/people_method.md) has the rules. Run `build_economy.py` after a change to `data/forces/`, because arms factories are sized to the armies.
`data/air_wings.csv` holds the Air Bases and their wings, which the same tool writes
([docs/systems_method.md](docs/systems_method.md), "Air wings").
`tools/read_fleets.py` lists each country's ships and designs in a save, to see what the AI did with them.

## Parties

`data/parties.csv` names the parties of 1946 and the interest groups in each, and `tools/build_parties.py` writes them.
[docs/parties_method.md](docs/parties_method.md) has the rules. Run it again when the main mod's
`common/parties/zz_te_party_join_weights.txt` changes, because ours replaces it.

## Culture and famous people

`data/culture/` holds the luminaries, past world events, specialties, monuments and trophies, and `tools/build_culture.py`
turns them into script. [docs/culture_method.md](docs/culture_method.md) has the rules.

## Written by hand

- `common/history/extra_history.txt`, and the truces, rivalries, treaties and power blocs in `common/history/`.
- `events/te_late_start_china_events.txt`: China's truce, the talks, and the civil war if it breaks, with two journal
  entries. [docs/china_method.md](docs/china_method.md) has the rules; the test is `test_late_start_china.py`.
- `events/te_late_start_events.txt`: Iran, Tabriz, Trieste, India, Palestine, Germany, Indonesia and Newfoundland.
  The monthly pulse in `common/on_actions/zz_te_late_start_on_actions.txt` sends each on about its real date. The first
  option is what happened, and the AI nearly always takes it. The effects are in
  `common/scripted_effects/te_late_start_settlements.txt`.
- `events/te_vietnam_events.txt` and the other `te_vietnam_*` files: the talks between France and Hanoi from March 1946, the
  war if they fail, and two journal entries. [docs/vietnam_method.md](docs/vietnam_method.md) has the course, the numbers and
  the sources.
- The transfers of Germans out of Czechoslovakia, Poland and Hungary, events 21 to 25 of the same file, with the trains in
  `common/scripted_effects/te_late_start_transfers.txt`. [docs/transfers_method.md](docs/transfers_method.md) has the
  numbers, the routes and their sources.
- Money, events 26 to 30 of the same file: the American loan to Britain, the convertible pound of 1947 and the parities of
  the Monetary Fund. The effects are in `common/scripted_effects/te_late_start_money.txt`.
- NATO, events 10 to 17 of the same file, from April 1949 while the USSR leads a bloc. The United States gives up its own
  bloc to found it, each founding member is asked, and Britain chooses between NATO and its own bloc. Needs the DLC that
  brings power blocs.
- The early Cold War, in the files whose names start with `te_ecw_`: the war in Greece and the Truman Doctrine, the
  Marshall Plan, the Berlin blockade, the Turkish Straits, Prague and the Italian vote of 1948, Tito's break with Stalin,
  the two Koreas and their war, the Soviet bomb, coal and steel, Iran's oil, Stalin's death, 1955, and the tension between the two powers that NATO and one Germany depend on. Seven journal
  entries, in a section of their own (`je_group_te_late_start`) that any other chain may use.
  [docs/cold_war_method.md](docs/cold_war_method.md) has the checks, the figures and the sources.
- The `te_pact46` files: the treaties of Dunkirk, Rio, Brussels, ANZUS and the Balkans, 1947 to 1955, and the question that
  comes when a country that signed one is attacked. [docs/pacts_method.md](docs/pacts_method.md) says who is bound to what,
  and has the sources.
- The United Nations, founded in the first months with its real founding members and the International Court of
  Justice, through the main mod's own effects.
- `common/character_templates/zz_te_late_start_executives.txt`: the heads of Misr and A. P. Møller, whose last years vanilla
  has swapped.
- The colonial empires, spy networks, rocket research, expected living standards and rebellions of 1946, in
  `common/scripted_effects/te_late_start_systems.txt`. [docs/systems_method.md](docs/systems_method.md) has the figures
  and their sources. `common/script_values/te_late_start_expectations.txt` follows `data/prewar_incomes.csv`: change both.
- `common/scripted_triggers/te_start_date_triggers.txt` replaces the main mod's file of that name, so that its rules about
  "after the start date" mean 1946. It also names the subjects the AI's monthly colonial review leaves alone until a dated
  event has asked about them (`te_awaits_scripted_settlement`): India, Trieste, the Dutch East Indies, Newfoundland, French
  Indochina and the four of `te_ls_indep`. And
  it keeps the AI from uniting India, Indonesia, China or Germany and from taking in a country of its own nation (Austria,
  say) before 1966 (`te_ai_may_found_unions`), and from freeing all its colonies at once before 1956 (`te_ai_may_free_whole_empire`). The main mod's AI founds a regional union, such as the
  Atlantic, only with partners of ten years in its bloc. Those years count from 1956 (`te_ai_may_count_bloc_years`), since
  the blocs of the first day carry the years of their real founding. And it keeps the main mod\'s real companies for their
  home countries until 1966, or until the year each was founded if that is later (`te_start_keeps_companies_home`).
- `common/scripted_effects/te_late_start_conquest.txt`: until 1956 the AI drops its plans to conquer a neighbor once a month,
  except where a war was on its way in fact (`te_late_start_may_fight`). In the eighteenth test game the Soviet Union had
  annexed Persia and Brazil Uruguay by 1948.
- `common/journal_entries/te_late_start_retired_entries.txt` (with `zz_te_late_start_entries_read_last.txt` for those the main mod
  replaces too), `common/decisions/te_late_start_retired_decisions.txt` and the flags at the end of `extra_history.txt` close
  vanilla's journal entries about events that were over by 1946. [docs/vanilla_content.md](docs/vanilla_content.md)
  explains the inventory they follow.
- `common/scripted_effects/te_late_start_culture.txt`, `common/scripted_triggers/te_late_start_culture.txt` and
  `common/on_actions/zz_te_late_start_culture_on_actions.txt`: how
  the culture tables are laid down, the Nobel Prize, the Games of 1948 and the Cup of 1950.
- `common/history/buildings/te_late_start_landmarks.txt`: the canals and landmarks standing in 1946.
- `events/te_ls_indep_events.txt` and the other `te_ls_indep` files ask Britain and the United States about Transjordan, the
  Philippines, Burma and Ceylon on their real dates, with other answers than history's.
  [docs/independence_method.md](docs/independence_method.md) has the dates, the answers and what follows.
  The `te_ls_canada` files do the same for Canada in December 1949, and sell what it can't use to the United States.
- The `te_ls_terms`, `te_ls_india` and `te_ls_indonesia` files ask those others decided about before the decision: France and Britain about their zones in
  1949, West Germany about its industry, British India about partition, and Indonesia about its treaties with the Dutch. [docs/cold_war_method.md](docs/cold_war_method.md) and
  [docs/asia_method.md](docs/asia_method.md) have the answers and the AI's weights.
- The `te_meaf46` files: the Middle East and Africa to 1962, with the war of 1948, Egypt's officers and the canal base,
  Libya, apartheid, the Gold Coast, Kenya, Tunisia, Morocco and the war in Algeria.
  [docs/middle_east_africa_method.md](docs/middle_east_africa_method.md) has the events, the AI's weights and the sources.
- The `te_asia46` files (`events/te_asia46_*_events.txt` and beside them): the occupation of Japan and its peace, Kashmir and
  Hyderabad, and the Malayan Emergency. `MLY`, the free Malaya, is a country of its own there.
  [docs/asia_method.md](docs/asia_method.md) has the dates, the AI's weights, the sources and what is a guess.
- The `te_annals46` files: one-off events from little-known laws and acts, 1946 to 1959, for players alone. They share the main
  mod's limit of two a campaign (`docs/systems/mod_systems/annals.md`). `FAR`, the Faroe Islands, is a country of its own there.
  [docs/annals_method.md](docs/annals_method.md) has the dates, the AI's weights and the sources.
- The `te_thaw46` files: the large questions after 1955, Hungary's rising of 1956, the Berlin Wall, and Cuba from Castro's landing to the rockets.
  [docs/after_1955_method.md](docs/after_1955_method.md) has the checks, the AI's weights and the sources.
- `events/00_te_late_start_retired_events.txt`, the closed pools at the end of the on_actions file and more flags do
  the same for 116 of vanilla's 2,407 events, from [docs/vanilla_events_inventory.md](docs/vanilla_events_inventory.md).

The main mod's audits don't read this folder. To run them, copy `common/`, `events/` and `localization/` over a scratch
copy of the repository and run `scripts/run_audits.py` there.
