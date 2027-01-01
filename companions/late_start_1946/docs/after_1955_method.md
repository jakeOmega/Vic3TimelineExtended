# After 1955

The events of the first ten years end with the Warsaw Treaty and [Suez](middle_east_africa_method.md). This set takes up the
largest of the questions that came next. Its namespace is `te_thaw46`, and `common/on_actions/zz_te_thaw46_on_actions.txt` sends each event
in the month of its date. Every option's first answer is what happened. The test is `test_late_start_thaw.py`.

## Hungary, 1956

`te_thaw46.1` to `.10`, `events/te_thaw46_hungary_events.txt`.

**Two Hungaries.** In the test games Hungary is as often a kingdom or a republic with parties as it is a Communist state, and it sits in
Moscow's bloc either way. So the rising is against the bloc, and the text has a version for each. Imre Nagy takes office only where the
Communists govern. If Hungary has left the bloc, is at war or has a revolution, nothing happens.

| Event | To | When | Checked | The AI's weights |
|---|---|---|---|---|
| The Closed Session | Soviet Union | February 25, 1956 | Stalin dead, Moscow Communist | read 18 (12 under Malenkov), half say it 5, burn it 3 |
| Sixteen Points | Hungary | October 23, 1956, if the speech was read. Otherwise 2% a month until the end of 1959 | in the bloc, at peace, the two powers not at war | new government 16, ask for tanks 4, nothing 3 |
| A Small Neutral Country | Hungary | nine days later | a new government, still in the bloc | neutral 12, reform inside the bloc 6, stop 2 |
| The Hungarian Question | Soviet Union | two or three days later | what Hungary chose | tanks 18 against 2. Against reform inside the bloc 7 to 13. Under Beria, who talked of giving up East Germany in 1953, 9 to 9 |
| Budapest Is Calling | United States | five days after the tanks | not at war with Moscow | visas 18, a promise 2, silence 3 |
| The Bridge at Andau | Austria | eight days after | free of Moscow's bloc | open 18, a quota 4, closed 1 |
| Whoever Isn't Against Us | Hungary | two weeks after | put down | trials 12, amnesty 5, councils 2 |
| The Last Train East | Hungary | if Moscow lets it be | let go or reform | councils 10, elections 8, quiet trade 5 |

**What the tanks do.** A one-party state at once, and three days later a planned economy, János Kádár in office and Hungary back in the
bloc. The gap is needed: a ruler put in office while the laws change loses it again, and a bloc can't be joined on the day that the bar on
joining goes. A kingdom becomes a council republic and its king goes abroad. `TE_SELF_CHECK late_start_hungary_1956` looks a month on.

**What is a guess.** Every size: infamy 8, cohesion up 8 for the tanks and down 12 for letting go, devastation 15, the modifiers. Hungary's own
choice comes out as it did a little under half of the time by the weights, and the tanks roll in about two of three risings.

**Refugees.** About 200,000 people left, most of them for Austria, and many went on from there. 150,000 Hungarians move from Budapest's state to
Vienna's if the bridge stays open. The later move to other countries is left to the game's own migration.

Sources, read on January 1, 2027: [Hungarian Revolution of 1956](https://en.wikipedia.org/wiki/Hungarian_Revolution_of_1956) (the sixteen points,
five Soviet divisions in the country and seventeen in the end, about 200,000 refugees, 229 executed). From general knowledge, not looked up again:
the closed session of February 25, the bridge at Andau, Kádár's words of 1961 about those who aren't against us.

## Berlin, 1958 to 1961

`te_thaw46.20` to `.26`, `events/te_thaw46_berlin_events.txt`. All of it waits for two camps in Germany: a Communist East in Moscow's camp, a West Germany
outside it, no neutral Germany by agreement, and the western powers still in Berlin after the blockade.

| Event | To | When | The AI's weights |
|---|---|---|---|
| Six Months for Berlin | Soviet Union | November 27, 1958 | the ultimatum 16, letters to Bonn 4, goods for East Germany 3 |
| The Note About Berlin | United States | twelve days later | talks at Camp David 16, a bigger garrison 7, a free city 1 |
| One Fare to the West | East Germany | August 8, 1961 | ask to close the city 18, full shops 3, arrests 2 |
| Wire First | Soviet Union | three days later | close it 18, send goods 4, close it and sign a peace 1 |
| Sunday at the Wire | West Germany | two days later | stand at the wire 14, stop the trade 4, go on with the campaign 3 |
| The Sector Line | United States | five days after the wire | the vice president and a battle group 16, a note 5, bulldozers 1 |
| The Gate | East Germany | when it is no longer Communist, or no longer Moscow's | open 14, passes 6, shut 2. Shut is asked again after five years |

By these weights the wall goes up in about two games of three in which the question comes. It stands for as long as what it rested on: `te_thaw46_behind_the_wall`
has no end date, and `te_thaw46_berlin_month` looks each month, past 1965 too. An East Germany that is gone takes its wall with it.

**What the wall does.** 101 migration restrictiveness, as much as Closed Borders, because nobody gets out. It gives 5% construction for the workers who stay,
against 5 legitimacy and 15% influence. The sizes are guesses. So is one chance in four for the bulldozers: the American garrison did plan to
pull the wire down with them, and its commander was overruled. There was a stand-off of tanks that October, which the event leaves out.

Sources, read on January 1, 2027: [Berlin Crisis of 1961](https://en.wikipedia.org/wiki/Berlin_Crisis_of_1961) and
[Berlin Wall](https://en.wikipedia.org/wiki/Berlin_Wall) (the six months, August 13, 3.5 million gone or 20% of the people, Ulbricht on June 15, the vice president and General Clay
on August 19, the battle group of 1,500, the bulldozers). From general knowledge, not looked up: the numbers of posts and tons of wire, the visit of 1959,
and how many people crossed to work.
