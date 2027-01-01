# Systems ready on the first day

Many of the main mod's systems set themselves up over the first weeks: a country's month comes on a day between January 1 and 30, the
world's first month is February 1, and the game takes up to three weeks to open a journal entry whose conditions came true after the
campaign opened. This page lists what the 2026 start brings forward, what it leaves, and why. The dates come from the saves of the
thirty-fifth test game (January 2, February 1, April 1). **Nothing here has run in a game yet.**

## Brought forward

| System | Before | Now | How |
|---|---|---|---|
| Grand Monuments entry, 54 countries | 52 of them January 2 to 15 | January 1 | The monuments are placed once the game rules are known, after the game's first look at the journal. Their owners carry the mark of a commission on offer (`gm_com_offered`) from history until then. `tools/build_landmarks.py` writes the list |
| Nuclear Program entry, every country | February 2 to 15, apart from 19 | January 1 | It opens once the nuclear taboo exists. History founds the taboo, and February 1 founds it again, so its score is what it was |
| Strategic Air War page, the player's country | its first month | January 1 | Same orders as the first month gives (25 industry, 10 rail). A country at war gets its war entry too. No wings form, no raid flies and nothing is bought before the month |
| Private Actors, the player's companies | its first month | January 1 | Each gets its record. Turns, and so their aims, start with the month as before |
| Cultural Hegemony figures and ranks, the player's country | its first month | January 3 | Living standards read 0 on January 1 |

The last three are for players only. An AI country does nothing with a page, and its first month is as it was, so AI games stay comparable.

On January 11 the player's companies get their starting Funds: a year of their part of the investment pool's income, which reads 0 as the
campaign opens.

## Left as they are

| System | Starts | Why it waits |
|---|---|---|
| First-year emissions | February 1, again March 1 and April 1 | GDP is still far too low in January ([systems_method.md](systems_method.md)) |
| Expected living standards | February | Living standards settle during January |
| Rebellions | January 11 and 12 | After the governments have been seated, or the change of government would count against them ([rebellions_method.md](rebellions_method.md)) |
| What companies aim for | each company's first yearly turn | The turn reads a year's profit, and there is none yet: every company would fear for its survival |
| Strategic Reserve, Space Programs | when a country builds or founds one | A decision for the player |
| The power grid's world step | February 1 | It would change prices in the opening weeks, which the economy's tables are fitted to |
| Judicial independence | the country's first month | The laws' effects on it can read 0 on January 1 |
| Climate comfort, tourism, the construction market, history charts | the first months | They count what happened in a month |

## Self-checks

Both on January 3, in `debug.log`:

- `TE_SELF_CHECK modern_start_day_one_world`: Grand Monuments open in the United States, France and Britain, Nuclear Program in Brazil and Japan.
  If BROKEN, the game looked at the journal before history ran, and the two entries open as late as before. Nothing else is lost.
- `TE_SELF_CHECK modern_start_day_one_player`, for each player: the air war page, the companies' records, the cultural figures. A game
  nobody plays has no such line.

Also worth a look in the first game: `TE_TABOO` on February 1 should still read about 68, and a company's Funds shouldn't be 0 after January 11.
