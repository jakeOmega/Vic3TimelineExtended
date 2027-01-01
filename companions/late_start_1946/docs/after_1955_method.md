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

## Cuba, 1956 to 1962

`te_thaw46.40` to `.55`, `events/te_thaw46_cuba_events.txt`. It goes on from the coup of 1952 (`te_amer46.23`): Batista has to rule an autocracy, and the Moncada
barracks have to have been attacked. From 1960 every event needs Castro in office, because the text is about him.

| Event | To | When | The AI's weights |
|---|---|---|---|
| Eighty-Two Men on a Boat for Twelve | Cuba | December 2, 1956 | bomb the mountains 18, ring them 3, a vote 2 |
| Rifles for Havana | United States | March 14, 1958 | stop the arms 18, send them 4, ask Batista to leave 2 |
| New Year's Eve at Camp Columbia | Cuba | December 31, 1958 | rebels strong: leave 20, generals 2, fight on 2. Rebels weak: 4, 2, 15. The generals get 8 more if America asked him to leave |
| Sugar for Oil | Cuba | June 28, 1960 | take the refineries 20, neither side 3, a loan 1 |
| The Brigade at Puerto Cabezas | United States | April 1961 | land 14, land with the marines 2, send them home 4 |
| Twelve Hundred Prisoners | Cuba | five days later, if they lost | trade them 14, ask Moscow for more 6, trials 2 |
| The Brigade in Havana | Cuba | a week later, if they won | the old owners return 12, the land stays shared 7 |
| Agricultural Specialists | Soviet Union | June 10, 1962 | rockets in secret 14 (19 if Cuba asked), in the open 1, tractors 4 |
| Forty Rockets for the Island | Cuba | six days later | take them 15, take them openly 3, refuse 2 |
| Two Photographs of a Field | United States | October 16, 1962 | quarantine 18, a private offer over Turkey 3, ultimatum 1, live with it 1 |
| The Ships in Mid-Ocean | Soviet Union | four or six days later | take them home 18, keep them 2, run the line 1 |
| Nobody Asked Havana | Cuba | four days later | five demands 14, a price for sugar 5, a letter to Washington 2 |

By these weights, in a game where Batista rules in 1956, Castro comes to power about seven times in ten, Cuba turns to Moscow six times in ten, and there are
rockets on the island in a little over a third. Each step is mostly the historical one, and there are six of them.

**The rebels' strength** is one number, `te_thaw46_sierra`: 50 or 30 after the landing, then 20 more, 15 fewer or 5 more by what America does. At 45 and over they
hold the middle of the island at the end of 1958. So bombs need American rifles too to keep them down, and a ring fails if America stops the arms.

**The rockets are the main mod's own treaty article**, `nuclear_basing`, with a defensive pact. So its alarm times, its false alarms and its crises all count them, and
an ultimatum is its own nuclear crisis, offered only where that system would allow one. The treaty binds for a year, and script withdraws from it without penalties.
Nothing is found in October if the treaty isn't there. Turkey's rockets are in the text and the offer only if Turkey is in America's bloc.

**The two laws** of 1960 pass at once. A law that changes the government can take the ruler with it, so `te_thaw46.51` puts Castro back three days later, and
`TE_SELF_CHECK late_start_cuba_turns` looks a month on. `late_start_cuba_rockets` looks whether the treaty is gone after the rockets are called home.

**What is a guess.** Every size and every chance: one in ten for the brigade and four in five with the marines, one in five and three in four for Batista, and even odds for
ships that run the line. The rockets are put in place by October whatever else happens.

Sources, read on January 1, 2027: [Cuban Revolution](https://en.wikipedia.org/wiki/Cuban_Revolution) (82 men on the Granma, at most 20 who got away, the embargo of March 14, 1958),
[Bay of Pigs Invasion](https://en.wikipedia.org/wiki/Bay_of_Pigs_Invasion) (over 1,400 men, April 17 to 20, 500 tractors asked for, 1,113 prisoners for $53 million),
[Cuban Missile Crisis](https://en.wikipedia.org/wiki/Cuban_Missile_Crisis) (the quarantine of October 22, 43,000 Soviet troops, the promise not to land, Turkey's rockets in secret) and
[Operation Anadyr](https://en.wikipedia.org/wiki/Operation_Anadyr) (ski boots, fleece parkas and farm experts as cover). From general knowledge, not looked up: the 1,950 rifles on the dock, the party at Camp
Columbia, the three million tons of sugar, and the walk by the sea in Bulgaria.
