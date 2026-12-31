# Air forces on January 1, 2026

The main mod's [Strategic Air War](../../../docs/systems/mod_systems/air_war.md) gives a country wings, one for each level of its Air
Bases. `data/air_forces.csv` says how many each country opens with and where, and `tools/build_air_forces.py` turns it into
`common/scripted_effects/te_modern_start_air_bases.txt`. The rest is in `te_modern_start_air.txt`. With the main mod's rule off none
of it happens: no bases of either kind, no modifier. So the bases are built as the campaign opens and not in `common/history/buildings`, where a game
rule can't be asked.

## How many wings

One wing for each 100 fighters and attack aircraft, rounded, so 50 is the least that gives a country one. The counts are
GlobalFirepower's for 2026, the source of the aircraft in the armies too. That gives 44 countries 131 wings: the United States 27, China 18,
Russia 16, India 6, and one or two for most others. Trainers, helicopters and drones aren't counted, and the source doesn't say where it puts
strategic bombers. About a third of the wings, 35 percent, open as bombers and the rest as interceptors, the main mod's own default.

Three numbers are not that rule, or rest on less:

- **North Korea: 2, an estimate**, half of what its 455 aircraft give. Most are designs of the 1950s and 1960s.
- **The RSF: 1, an estimate.** It flies long-range drones, and no count of them was found.
- **Sudan: 1.** The aircraft listed. How many still fly isn't known.

Syria and Yemen get none, though the source lists more than 50 aircraft for each: Syria's were destroyed in December 2024, and few
if any of Yemen's are thought to fly, which is a judgment from memory.

The bases stand in the state regions of well-known fighter and bomber bases, chosen from memory. Which ones a country has matters little,
because its wings are one pool.

## What they need

`tools/build_air_forces.py report` prints it by country. A level employs 1,000 people. With stealth crews it uses 7 aeroplanes, 2
ammunition and 2 radios a week, and its wing 4 oil. Together that is 131,000 people, about 905 aeroplanes, 260 ammunition, 260 radios
and 520 oil a week. The economy model doesn't count them, because the bases aren't in the building files, and the same goes for Ukraine's Military Bases. A wing whose base lacks people or goods goes slowly, a
twenty-fourth a month. A wing that bombs uses 25 ammunition and 25 oil more.

## Ukraine's air defense

The main mod has one place for ground air defense, its Military Bases. Each level gives 0.4 of a
point, up to 12 points for 30 levels in the whole country, and a missile battery 0.4 more for each of its base's levels, up to 24. Stealth technology multiplies that by 2.5 and radar by
1.25. Levels count with or without workers. A missile battery on a base also halves what raids can do to that state.

Ukraine opens with those 30 levels, each with a missile battery: 5 in Kyiv, 4 each in Kherson and Kharkiv, and 1 to 3 in every other state it holds
part of. **The number is an estimate**, set at the most the rule counted then, because Ukraine's defenses did stop the Russian air force. How they are spread is a judgment.

They need 9,750 people, and 150 small arms, 150 ammunition, 150 electronic components and 240 explosives a week, about £40,000 at base
prices. That is under 2 percent of all Ukraine spent a week in July of the twenty-fifth test game, though its debt was near the limit by December. They bring infrastructure too, and fortifications that help
whoever defends the state, on top of the start's own bonus for the front.

## What the raids do to it

This was worked out on paper with the main mod's own numbers, and no game has been played with it. The share of Ukraine's manufacturing lost,
on the average of the country, where Russia opens with 16 wings and its AI adds none, one or two bases a month (and Ukraine's half of one in the last case):

| | after 6 months | after 12 months | after 24 months |
|---|---|---|---|
| One wing and nothing else | 70 to 87% | 87 to 94% | 85 to 95% |
| 30 levels of Military Bases | 21 to 45% | 20 to 54% | 14 to 60% |
| The same with missile batteries | 11 to 23% | 10 to 27% | 8 to 30% |
| That and Contested Skies, as first built | 5 to 10% | 5 to 16% | 3 to 23% |
| **As built: batteries count for the whole country too** | 11% | 11% | 11% |

Leaving out Russia's wings doesn't avoid it: its AI builds its own.

In reality Russia never put down Ukraine's air defenses. Its aircraft stay behind the front, and it strikes with drones and missiles, which hurt power,
transport and mining, while the economy as a whole [grew by about 2 percent](https://www.kyivpost.com/amp/post/68582) in 2025. At first
the bases did most of that work but not all of it, and **Contested Skies** took 1 from what each Russian wing counted for. Since December 31,
2026 the main mod counts missile batteries for the whole country, which stops as much for any defender who has them, so it is gone. The last
row is from the main mod's model (`test_air_war.py`) with Russia's 16 opening wings and no more; the rows above also try an AI that builds.

## Whether the AI keeps the bases

- **Military Bases:** nothing in the main mod's script closes them for want of money. What the game's own AI does with them isn't known, because no test game has had one. In the
  twenty-fifth, with Ukraine's debt near its limit in December, its government offices fell from 81 levels to 76 since February and its
  universities kept all 44.
- **Air Bases:** the main mod has an AI country close all the bases of one state after three months in default, or with three quarters of its credit used and still
  borrowing. The second doesn't apply while an enemy is in reach, so Ukraine loses its one base only in default.

Sudan and the RSF, with a wing each and propeller crews, cost each other 1 to 7 percent in a year by the same model.

## Known limits

- The armies' own aircraft (`data/forces`) are still there. The wings come on top of them, so the same aircraft count twice, in
  two systems that don't meet.
- The AI builds and closes bases by its army and its budget, so the opening numbers don't last. The main mod's newer AI wants a base for each ten battalions in
  peace and for each four at war.
- A player who switches the rule on in the middle of a campaign gets Russia's modifier with the next month, but no bases of either kind.
- To watch in the first game with it: `TE_SELF_CHECK modern_start_air` in February, how many of the 30 Military Base levels and their batteries are left in July and December, Ukraine's factories in July, and whether Russia
  and Ukraine, both deep in deficit in the last test game, build more bases.
