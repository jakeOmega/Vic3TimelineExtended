# Party Names

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Party Names (`gen_party_names.py`)

Vanilla names each party type by country (`name = { first_valid = { … } }` in `common/parties/<party>.txt`), and its names stop around 1935. A game that runs on kept the Tories, the Whigs and the Know Nothings for good. The mod adds the later names.

- **Files**: the table `scripts/generators/data/party_names.csv`; its generator `scripts/generators/gen_party_names.py`, which writes nine copies of vanilla's party files with the table's names ahead of vanilla's; `common/scripted_effects/te_party_names_effects.txt` and `common/on_actions/te_party_names_on_actions.txt` (America's trade of names); `test_party_names.py`.
- **A row** is a party type, a country, a loc key, a year and, where the year alone would be wrong, what must have happened: `unions` (the Trade Unions belong to it), `republic`, `not_single_party`, `votes_widened` (no Landed Voting), `slavery_banned` and so on (`CONDITIONS` in the generator). The first row that holds names the party, so later names stand higher. The generator refuses a row that could never show.
- **To add or change a name**: edit the table, add the key to the English loc and run `organize_loc.py`, then run the generator. It needs the game's party files.
- **Party types are not parties.** One type stands for different real parties at different times: America's Democrats are the `conservative_party` in 1836 and the `liberal_party` after the New Deal. So a name goes on the type whose interest groups would back that party in a game that went as history did, and only America's change moves a name from one type to another.
- **America**: `te_party_us_realigned`, a country variable set as an election campaign starts, from 1932 if the Trade Unions are in the liberal party and from 1964 whatever they do. It is never cleared, so the names don't change back.
- **What it leaves alone**: who joins which party (`join_weight`: `party_views.md`, and § First Past the Post in `amendments.md`), colors and icons, the mod's own three parties, and vanilla's names for the anarchist and military parties.
- **A start at another date** that sets its own names must put them ahead of these, or rely on them: they read the date and the country, not the start.
- **Sources**: the years were checked against English Wikipedia on December 24, 2026. They are the year a party took the name, not always the year it was founded: Britain's Social and Liberal Democrats of 1988 were the Liberal Democrats from 1989. Labour in New Zealand and South Africa goes by the unions from 1890 on, though the real parties date from 1916 and 1910. Sweden's Christian Democrats took that name in 1996 and have it here from their founding in 1964.
