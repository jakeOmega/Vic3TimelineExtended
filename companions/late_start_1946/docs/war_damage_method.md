# War damage, 1946: the method

`data/war_damage.csv` says how devastated each state region is on January 1, 1946. `tools/build_war_damage.py` checks it and
writes `common/scripted_effects/te_late_start_war_damage.txt`, which `common/history/extra_history.txt` runs. A state
region not in the table has none. Its `report` command shows what the damage takes from every state.

## The table

`state,points,sources,note`. Sources are in `data/sources/war_damage.csv`. A row without one says "from memory" in its note.

- **Points, 5 to 100**, are about the share of the state's homes, works and transport out of use, over the whole state and
  not its largest town. 100 is what a nuclear strike leaves. The worst is Okinawa at 60, then the land around Vitebsk, Smolensk, Minsk and
  Hamburg near 50, the Ruhr at 42, Tokyo's and Osaka's states at 38 and London's at 10.
- Homes lost are the anchor, since they are what was counted. Transport and works raise it: western Germany lost 18.5% of its
  homes outright, but in the first winter most of its railways, bridges and power stood still too.
- Damage from early in the war, as in China in 1937 or Rotterdam, counts only for what was still in ruins.
- Under 5 points a state is left out. A state region has one figure, whoever holds its parts.
- Town figures have sources; spreading them over a state is a judgment, and so is every figure for a region of a country
  whose losses are only known as a whole.

## What it does

From vanilla 1.15.3's `state_region_devastation` modifier (`common/static_modifiers/00_code_static_modifiers.txt`), which the
game scales by the devastation. A wholly devastated state loses 25% throughput, 75% infrastructure and 50% construction, has
twice the mortality and pushes people to leave. The main mod only tags the deaths as war deaths. At 42 points the Ruhr loses
10% of its output and a third of its infrastructure.

It fades by 0.04 points a day (`DEVASTATION_DECAY_RATE` in vanilla's `00_defines.txt`), up to four times as fast where it is
heavy (`state_devastation_decay_mult` in the same modifier). Alone, 50 points are gone in 2.1 years, 40 in 1.8, 20 in 1.1 and
10 in 0.6. The mod's reconstruction bonuses shorten that.

## Not twice

The incomes in `data/economy/` are those of 1946, so they already include the damage. `build_economy.py` reads
`devastation()` and gives a damaged country more buildings for the same output (`Territory.throughput`). As the damage fades, output rises above the 1946 figure, as it did.

## Hiroshima and Nagasaki

`te_late_start_atomic_aftermath` gives their states, `CHUGOKU` and `KYUSHU`, the main mod's `nuclear_strike_aftermath`, at three
tenths of its strength and for the 766 days left of its two and a half years. In full it would halve the output of all western
Honshu or of all Kyushu, 16 million people, for one city in each. The US Strategic Bombing Survey found the works that made 74% of
Hiroshima's goods almost untouched. The ruins count in the table and the dead are already missing from the population. The
bombs' fallout on neighboring states is left out: both burst high in the air.

The United States covers Japan as its overlord, and a strike on a covered country lifts a country's own law against nuclear
strikes. So the two states name the United States as the striker, and the main mod's `nd_covered_country_struck` passes over a
country's own strikes.

`common/history/extra_history.txt` marks the two as the first use of a nuclear weapon in war (`world_first_nuclear_weapon_used`) and
1945 as the year of the last. Without the marks the next strike would be told as the first in history.
