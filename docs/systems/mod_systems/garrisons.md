# Garrisons

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Holding land whose people don't want us is a lasting cost, not one victory (owner, 2026-12-28). A state that rebelled, or that was taken in a war, needs a **garrison**: a building with soldiers, wages and supplies. Too small a garrison makes a [rebellion](rebellions.md) likelier. It goes on with Rebellions (`te_gar_on` reads `te_reb_on`) and ran twice in test games on 2026-12-28. Files: `te_garrison_*` in triggers, values and effects, `building_garrison` and its method. The panel is a section of the Rebellions entry, which stays open while a state needs one. Tests: `test_garrisons.py`. Every number is a first proposal.

## The Building

`building_garrison`, a government building: 950 soldiers and 50 officers a level, 12 grain and 5 clothes, and the equipment of the newest infantry its owner knows. The state's own people fill it. No technology, and any state can have one, so a player can build ahead of trouble from the construction list.

**Equipment follows technology** (owner, 2026-12-28). `pm_garrison` has food and clothes alone. Each of the seven methods after it adds what one unit of an infantry type uses unmobilized, from line infantry (£60) to robotic soldiers (£5,950). `test_garrisons.py` holds the goods to the units'. Nobody picks one: each month `te_gar_equip` moves every garrison to the newest its owner knows. Each method unlocks only itself, so the panel shows the one in use. Until 2026-12-29 the eight were chained through `replacement_if_valid`, which left garrisons on the first and every second one on offer. Self-check: `gar_arms_hold`.

**Better weapons hold more people** (owner, 2026-12-29). `te_gar_arms`, by the newest infantry a country knows:

| None | Line | Skirmish | Trench | Squad | Mechanized | Armored | Robotic |
|---|---|---|---|---|---|---|---|
| 1 | 1.1 | 1.2 | 1.35 | 1.5 | 1.75 | 2 | 4 |

The people are harder to hold at the same rate, so what counts is theirs over ours (`te_gar_arms_ratio`): 1 between equals at any date, 0.28 for robotic soldiers in a state taken from a country with line infantry, 3.6 the other way round. Theirs (`te_gar_theirs`) is the old owner's figure in the last month of the war it lost the state in, and stays: the people don't rearm because we modernize, so an old conquest gets cheaper to hold. A state that rebelled and wasn't taken in a war has ours, renewed each month it is in rebellion. A state that already asked before weapons counted is taken as our equal.

**The standing order** (`te_gar_order_off` switches it off; the AI's is always on) adds what is missing, three levels a month in a state, and pays each level's price from the treasury: its 7 construction points at the market's price of a point (`te_gar_level_price`). It needs reserves of four times that, about two years of supplies, or a surplus and a debt under a quarter of the limit. It takes down only what it built (`te_gar_built`): all of it when nothing asks any longer, or the spare levels when they are a quarter of the garrison, two at least.

**Most of the cost is upkeep** (owner, 2026-12-28). A level's supplies are £390 a week at base prices, £20,000 a year, before any equipment, and £450 with line infantry's; its wages come on top. Raising it takes 7 points, £9,000 to £12,000 at 1836's prices, about half a year of supplies. Until the second test game it was the other way round: 100 points, £126,000 to £172,000, and £180 a week.

**It does not use the construction queue.** It did until the first test game (2026-12-28), where 34 states asked for soldiers for half a year and none had any: a level there waits for construction the government may not be buying. `create_building` with an `add_ownership` block sets the owner's count of levels, up or down, and the staff stay (`scripting_best_practices.md`, "Building Lifecycle Effect Gotchas"). The self-checks `gar_order_builds` and `gar_order_cuts` read the levels a month later.

**The AI keeps what it needs.** To save money the AI takes down government buildings it sees no use for. In the second test game (2026-12-28) Britain, once the computer ran it, lost all seven levels twice in two months while the order kept buying them back. `can_downsize` now lets an AI drop a garrison only where nothing asks for one, or at half its debt limit or in default (`te_gar_cannot_afford`). The order buys on credit only under a quarter, so nothing is dropped and bought in turn. The player may always take one down. Self-check: `gar_ai_keeps`.

## What a State Needs

unwilling people × 1% × the largest of its reasons × their weapons / ours, in levels of 1,000, rounded up

Where Proxy Warfare is on, land taken in a war counts by how hard its people resisted: half at Resistance 0, all of it at 100, and up to a quarter more for rifles left there (`te_gar_war_share`, [`proxy_war.md`](proxy_war.md) § What a Peace Leaves).

- **Unwilling people** (`te_gar_unwilling`): everyone under 60 acceptance, by how far under. A state that rebelled counts its radicals instead where they are more, until its twenty years are up. Under 10,000 the need ends. Until 2026-12-29 radicals counted for good and for conquests too, and a large state always has 10,000 of them, so the need went on after everyone was accepted.
- **Kept reasons** (`te_gar_r_*`, 0 to 1): **war**, land taken from a country in a war between nations, and **rose**, a state in rebellion. Each falls from 1 to 0.2 over twenty years and stays there while its people are unwilling: holding them is a lasting cost (owner, 2026-12-28). With Proxy Warfare on, a conquest ends at 0.1 to 0.2, by how hard it resisted (`te_gar_shown_war_end`).
- **Live reasons** (`te_gar_live_share`): a share another system works out as the month runs. None yet.

**How a conquest is seen.** The hook for a change of owner doesn't say who had the state before. So each month of a war between nations writes the owner on its states (`te_gar_was`, 90 days), and its enemies look for that name on their own land for 120 days (`te_gar_watch`), before they write their own. A purchase, a release or a civil war asks for nothing. A taken piece that merges into a state the winner already had loses the name with it.

## What It Does

`te_gar_risk` is 1 with none of the garrison needed, 0 with half and -1 with all of it. What is missing counts for less as the reason fades. In a state nobody asked about, soldiers still guard: -1 at two for every 1,000 people. Here and in the Army's Reach a garrison counts by its worth, its soldiers over the ratio (`te_gar_worth`), so that the smaller garrison a better-armed country needs does as much.

| Where | At 1 | At -1 |
|---|---|---|
| The chance a rebellion starts there (`te_reb_start_chance`) | x 1.6 | x 0.3 |
| The activism a people's or faith's movement needs without an organization (`te_reb_bar`), by its worst state | 35% | 70% |
| The ground it starts with (`te_reb_start_held`; 25 without us) | 40 | 15 |
| The Army's Reach | nothing | the soldiers in rising states count whole, twice what the army's do, and in a war too |

**Military police.** What a garrison has beyond its state's need serves in occupied land during a war ([`proxy_war.md`](proxy_war.md) § Military Police), and stands in for missing garrisons after it (`te_gar_lent` on `te_gar_cover`).

## Adding a Reason

For another system's own reason (a colony to guard, an organization to watch):

- **It fades by itself:** call `te_gar_ask = { WHY = <name> SHARE = 0.5 }` on the state, and give `te_gar_r_<name>` its line in `te_gar_asked`, `te_gar_share`, `te_gar_fade_all`, `te_gar_drop`, a `te_gar_shown_<name>` value and the row's tooltip. `test_garrisons.py` names the line that is missing once the reason is in its list.
- **It lasts as long as something is so:** add its share (0 to 1) to `te_gar_live_share`. The need comes and goes with it.
- **It only gains from soldiers and asks for none:** read `te_gar_soldiers` or `te_gar_risk`, which work in any state.

## On the Map

The Map Room's Garrisons (118) shows how much of each garrison stands, opened from the section's heading ([`journal_map_modes.md`](journal_map_modes.md) § The Systems' Maps).
