# The Nobel Prize, the Games, and other things the world already has

Some of the main mod's systems found an institution, or mark a first in history, during play. This page says which of those are
settled before January 1, 2026. The script is `common/scripted_effects/te_modern_start_world_events.txt`; `tools/build_luminaries.py`
writes its lists from `data/world_events.csv` and `data/luminaries.csv`.

| Would have come up | Now |
|---|---|
| A tycoon dies and founds the World Prize | The Nobel Prize stands founded in Stockholm since 1895. The next award is Science in December 2026 |
| The World's Fair, called in July 2026 | Riyadh holds it in October 2030 |
| The Olympic Games, called in July 2027 | Los Angeles holds them in July 2028 |
| The World Cup, called in January 2028 | The United States hosts it in June 2026 |
| The International Court of Justice, founded by the first country that accepts a ruling | Stands from the start |
| "The first nuclear weapon used in war", at the next strike | Remembered from 1945. The count of years without one still runs from then |

## The prize

- **Past winners.** Every luminary with a `laureate` year has a line in the World Events window. Two more come from
  `world_events.csv`: Abiy Ahmed, the last to win the prize for Peace while governing, and the prize for literature of 2025, whose
  winner isn't among the luminaries. The mod has one prize for science, so one year can have several.
- **Nobody wins twice.** Laureates are passed over, and so are three who govern: Abiy Ahmed (Peace 2019), Muhammad Yunus (2006) and
  José Ramos-Horta (1996).
- **The others can win.** The first awards are Science in December 2026 and the Arts in December 2028, both by the main mod's
  points. A living person wins and nothing more: `te_wp_plain` keeps them out of the event in which a winner speaks against the
  government and may be refused leave, and the event they do get has a text without a word or deed of theirs. Peace, in December
  2030, goes to a ruler by what the country did in play.
- **Prestige.** The countries of the winners of 2025 in the list have the main mod's 5% for the 47 months left of it, and Sweden its
  2% for the seat.

## Hosts

- The last twenty years are listed, because having hosted weighs on a bid for that long. All count as a triumph: how each was
  received is not judged here.
- The mod knows one host. The Cup of 2026 goes to the United States, which has 78 of the 104 matches; Canada and Mexico are left out.
- Nobody pays the mod's building bill, since the hosts were chosen before the start.
- Later ones are bid for in play, although the Cup of 2030 and the Games of 2032 have real hosts already.

## Looked at and left

- **The lingua franca.** English starts from nothing and rises only while an English-speaking country leads in culture. The 1946 start
  gives it 12 of 30 points. It changes who leads, so it needs a test game.
- **Specialties.** No country opens known for its films or its food; the AI chooses at the first census. The 1946 start has a table.
- **The Great Depression** can still come, once.
- **New conventions of the UN** (anti-satellite tests, the deep seabed, settling space) don't exist yet, so proposing them is right.
- **The first base on the Moon** and all beyond it are still ahead.

## To check in a game

`TE_SELF_CHECK` lines `modern_start_nobel` and `modern_start_world_events`, in February 2026. In June 2026 the World Cup is held.
