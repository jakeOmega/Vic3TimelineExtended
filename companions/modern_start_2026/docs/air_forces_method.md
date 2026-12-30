# Air forces on January 1, 2026

The main mod's [Strategic Air War](../../../docs/systems/mod_systems/air_war.md) gives a country wings, one for each level of its Air
Bases. `data/air_forces.csv` says how many each country opens with and where, and `tools/build_air_forces.py` turns it into
`common/scripted_effects/te_modern_start_air_bases.txt`. The rest is in `te_modern_start_air.txt`. With the main mod's rule off none
of it happens: no bases, no modifier. So the bases are built as the campaign opens and not in `common/history/buildings`, where a game
rule can't be asked.

## How many wings

One wing for each 100 fighters and attack aircraft, rounded, so 50 is the least that gives a country one. The counts are
GlobalFirepower's for 2026, the source of the aircraft in the armies too. That gives 44 countries 133 wings: the United States 27, China 18,
Russia 16, India 6, and one or two for most others. Trainers, helicopters and drones aren't counted, and the source doesn't say where it puts
strategic bombers. About a third of the wings, 35 percent, open as bombers and the rest as interceptors, the main mod's own default.

Four numbers are not that rule, or rest on less:

- **Ukraine: 3, an estimate.** Its 118 aircraft give one. Two more stand for its ground air defense, which the main mod has no other
  place for and which does most of the work.
- **North Korea: 2, an estimate**, half of what its 455 aircraft give. Most are designs of the 1950s and 1960s.
- **The RSF: 1, an estimate.** It flies long-range drones, and no count of them was found.
- **Sudan: 1.** The aircraft listed. How many still fly isn't known.

Syria and Yemen get none, though the source lists more than 50 aircraft for each: Syria's were destroyed in December 2024, and few
if any of Yemen's are thought to fly, which is a judgment from memory.

The bases stand in the state regions of well-known fighter and bomber bases, chosen from memory. Which ones a country has matters little,
because its wings are one pool.

## What they need

`tools/build_air_forces.py report` prints it by country. A level employs 1,000 people. With stealth crews it uses 7 aeroplanes, 2
ammunition and 2 radios a week, and its wing 4 oil. Together that is 133,000 people, about 920 aeroplanes, 270 ammunition, 270 radios
and 530 oil a week. The economy model doesn't count them, because the bases aren't in the building files. A wing whose base lacks people or goods goes slowly, a
twenty-fourth a month. A wing that bombs uses 25 ammunition and 25 oil more.

## What this does to Ukraine

Left alone, the air war would end Ukraine's economy. That was worked out on paper with the main mod's own numbers, and no game has been
played with it. The share of Ukraine's manufacturing lost, on the average of the country:

| | after 6 months | after 12 months |
|---|---|---|
| Russia opens with 16 wings, Ukraine with 1 | 70% | 87% |
| Nobody opens with any, and Russia's AI builds two bases a month | 37% | 93% |
| As built: 16 against 3, and Contested Skies on Russia | 4 to 7% | 8 to 14% |

So the starting wings aren't the danger, and leaving them out doesn't avoid it. In reality Russia never put down Ukraine's air defenses. Its
aircraft stay behind the front, and it strikes with drones and missiles, which hurt power, transport and mining, while the economy as a whole
[grew by about 2 percent](https://www.kyivpost.com/amp/post/68582) in 2025. **Contested Skies** stands for that. It takes 2.2 from what each Russian
wing counts for, 2.5 with stealth, while Russia is at war with Ukraine, and it goes on the first of the month after the war ends or in 2031. After
two years the model has Ukraine at 10 to 31 percent lost, by how fast each side builds.

It holds for a player's Russia too. It counts against anyone Russia fights in those years, not only Ukraine, and for its defense as
well as its raids. A new technology's bonus works against it: with aerospace crews a Russian wing would count 1.3.

Sudan and the RSF, with a wing each and propeller crews, cost each other 1 to 7 percent in a year by the same model.

## Known limits

- The armies' own aircraft (`data/forces`) are still there. The wings come on top of them, so the same aircraft count twice, in
  two systems that don't meet.
- The AI builds and closes bases by its army and its budget, so the opening numbers don't last. The main mod's newer AI wants a base for each ten battalions in
  peace and for each four at war.
- A player who switches the rule on in the middle of a campaign gets Russia's modifier with the next month, but no bases.
- To watch in the first game with it: `TE_SELF_CHECK modern_start_air` in February, Ukraine's factories in July, and whether Russia
  and Ukraine, both deep in deficit in the last test game, build more bases.
