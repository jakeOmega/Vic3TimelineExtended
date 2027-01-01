# Wars and alliances in the first year

What eight test games (30 to 37) did with the world's diplomacy, read from 36 saves in January 2027. Games 30, 33 and 34 ran to September, 31
and 32 to July, 35 and 36 to December, and 37 to January 2027. `tools/read_diplomacy.py` prints the same from any plain-text save.

## What happens every time

- **No new wars.** Ukraine and Sudan were the only wars in every save, beside Yemen's march on the south in January, which is the start's own
  event ([disputes_method.md](disputes_method.md)). South Yemen was gone by February to July in six games and stood in 35 and 36.
- **No country changed its type of government** between February and the last save, and no land changed hands but South Yemen's and Sudan's: the RSF took
  the last of Sudan between July and September in game 36.
- **The alliances of day one hold.** No treaty the start makes was lost. The EU kept its 27 in every game but 33 (Austria, since fixed).
- **All 14 embargoes of day one stand.** Ukraine adds its own on Russia in six games.
- **New treaties look right for the most part:** Germany with Britain, France, Poland, Italy or Spain, Japan with South Korea, Australia
  with Indonesia, Turkey with Pakistan. The odd one that repeats is a defensive pact of Japan with Ukraine, in the middle of its war (games 33,
  36 and 37); Japan was not in the war in any save.
- **Rivalries:** Germany and Russia (six games) and Japan and Russia (seven) look right. Myanmar and Malaysia, and Pakistan and Iran, were rivals in
  all eight, and Chile and Argentina, the Emirates and Iraq, and Jordan and Syria in seven. That is the AI's choice of a strongest neighbor, not history.

## What looks wrong, and its cause

- **Plans against friends**, in every game: [ties_method.md](ties_method.md), "No plans without a quarrel".
- **Everyone embargoes North Korea, its allies too.** None beyond day one's three did in games 30 to 33, then 10 to 23 more in each of games 34 to 37: China
  in 35 and 36 (relations 51 and 53, with a defensive pact), Russia in 37 (71, with a pact), Cuba and Vietnam in 36. Since the main mod
  counts a bomb held in breach of the treaty as a cause (#3410), its embargo action waives relations and relevance for North
  Korea. The AI's own rule for proposing one, vanilla's, asks for neither: it relied on the action, and a council republic is reason enough for
  it. The main mod's yearly choice leaves friends out, so it can't be what China and Russia went by. The fix is the main mod's.
- **Part of the United States preparing to secede**, once (game 36): the feminist movement, over Pro-Natalist Subsidies, which the government
  began to enact on June 1. 11 states and territories from New York to Puerto Rico were ready to go, at 59% on December 1. In vanilla a movement that
  no interest group backs secedes instead of starting a revolution. The fix is the main mod's.
- **Revolutions under way**, one each: Laos (game 33), Vietnam (36), Tanzania (37). None had broken out by the last save. Two of the three followed
  the enactment of a harsh law.

## How to read it in a save

- `diplomatic_plays` keeps a play as long as its war lasts. An ended one leaves no trace, so wars between two saves can be missed.
- `civil_war` holds a movement's uprising while it is still growing: `uprisen_country=4294967295` means that it hasn't broken out.
- `ai` has an entry for each pair of countries: `secret_goal`, `attitude`, and the reasons with their scores. `AI_REASON_WANTS_TERRITORY` comes from culture,
  `AI_REASON_NATURAL_ENEMY` most often goes with `AI_REASON_THREATENING_NEIGHBOR`.
- A mutual treaty article names its treaty, not its two countries.
