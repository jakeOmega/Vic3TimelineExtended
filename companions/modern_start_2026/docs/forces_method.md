# How the armed forces were drawn up

`data/forces/` has a row for each army and navy, and `data/sources/` names the source behind each key in its `sources` column.
`tools/build_people.py` turns them into formations, barracks and naval bases. The nuclear side is script:
`common/scripted_effects/te_modern_start_forces.txt`.

## Armies

- **Size:** active personnel in thousands, sailors and airmen included, from Wikipedia's list, which follows The Military Balance
  of the IISS. Reserves and paramilitaries are left out. A country with fewer than about 2,500 has no army: 34 of 202.
- **Mix:** tanks in percent of the men, one for each tank per 1,000 men, at most 6. Artillery is 5 percent everywhere. Aircraft are
  2 percent for each combat aircraft per 1,000 men, at most 6, split between ordinary and stealth by the aircraft counted. Marines
  are set for the United States only. Tank and aircraft counts are GlobalFirepower's for 2026. Higher shares made armies cost far
  more than they do: the American one took 14 percent of the country's output.
- **Unit types** are the best the country's technology allows, except armored infantry and stealth marines, left out for cost.
  Where an army's own are older than that, `types` names them: North Korea's 1.28 million men are squad infantry, heavy tanks and siege artillery.
- **Where the men are raised** is a guess from population and known garrisons.
- **From memory:** El Salvador and Burkina Faso, whose listed figures are a slip or out of date, and the two governments of
  Yemen, for which no published count was found. The `note` column says so for each.
- **Cut on purpose:** Eritrea to half and Western Sahara to a quarter of the figure given, which counts conscripts or reserves
  their economies could not support in the game.

## The wars

- **Russia** has two armies: the 710,000 men Ukraine's commander in chief counted in and around Ukraine in December 2025, and the
  other 554,000 at home. **Ukraine** has 900,000; The Military Balance has 677,000.
- **Sudan's** army has 200,000 and the **RSF** 150,000, the middle of the 100,000 to 200,000 usually given.
- The four armies marked `front` start mobilized and at the front: Russia's and Ukraine's from the history files (`common/history/military_deployments/`, as vanilla starts
  Mexico's in Texas), Sudan's two on January 2 by a hidden event. Another on January 4 sends whoever isn't there, and one on January 6 checks.
- **Which front.** Sudan's war has two: the long one through Kordofan, and a pocket of one province that the army holds in Darfur.
  Until test game 36 each army went to a random one, and the AI may leave it there. In games 34 and 35 Sudan's stood on the long front and the
  war froze; in 36 all of it stood at the pocket, Kordofan was empty, and the RSF held 96% of Sudan on May 1. Each now goes to the longest front.
  Sudan's two are sent on January 2. In a one-month check (2027-01-01) both main armies stood on the long front on February 1 and the self-check
  said OK, but games 34, 35 and 37 opened so by chance, and that check's log printed every length as 0: `SCOPE.ScriptValue` reads root, not the front.
  Read `TE_SELF_CHECK modern_start_main_front SUD length=N` on January 6, and the two lengths above it: N is the larger.

- **Officer academies.** The game opens all barracks on no organized training, with 3% officers, and in the thirty-fifth test game the AI had moved only 192 of
  4,041 levels by December. Every country has the technology for officer academies, so its barracks open on them
  (`common/history/production_methods/te_modern_start_barracks.txt`): 30% officers, 59% more pay (about 2,600 a week for Ukraine, 4,900 for Russia), training at 26 a level
  instead of 8, and more weight for the armed forces in politics. There are enough people who qualify: 1.86 million for 48,600 posts in Ukraine, 6.5 million for 68,300 in Russia.
  Pakistan's barracks, moved by the AI in the thirty-fourth, stood at 85% staff in February and 100% in July. Not played yet: both sides replace their losses faster, so watch the
  front, Ukraine's staffing in January and February, and the lines `TE_MODERN_START barracks`. Conscription centers keep the first method.
- **Conscripts:** a battalion of these armies stands for 5,000 men, but the game drafts a thousand at a time. In the fifth test
  game Russia had 1,602 battalions of conscripts by September 2026 beside 253 of regulars, and Ukraine 459 beside 179. The armies
  above already count the men drafted for the war, so the four countries draft a fifth for five years
  (`te_modern_start_men_already_called`). For Russia and Ukraine the main mod's guided weapons, networks and drones do most of that,
  so they carry an eighth of the cut, and `te_mob_spent` keeps them from calling a General Mobilization on top. The first version cut too little, because the modifier adds to the technologies' bonus.
  Other countries at war later still draft on the game's scale.

### What ended them early, and what holds them now

In the fifth and sixth test games both wars were lost or nearly so within a year. In the sixth, Ukraine's men fell from 173,000 on April 1
to 13,400 on September 1, its war ended by October 1 with the rest of Taurida in Russian hands, and the RSF annexed Sudan's government in
August. None of what follows has been played.

- **Losses.** One battle takes in most of an army, and the game kills at least five men in each battalion every six hours. The battle for
  Taurida in January 2026 of the fifth game lasted 54 days, and none of the 133,000 Ukrainians in it was fit to fight at the end. Lethality is now a
  fifth of vanilla's, for every war in this start (`common/defines/`).
- **What Sudan's two can win.** Until January 2, 2027 each had the other's annexation as its goal, and a goal is handed over when the other side is
  worn out, wherever the front stands. In the second long game the capital's government ran out of war support in January 2030 and the RSF annexed
  all 35 million people without holding their land; the next day most of them seceded. Now the army wants the RSF's part of Kordofan (3.4 million
  people) and the RSF the army's (4.5 million). That is where the real front is: El Obeid and the road to Khartoum for the RSF, the oil fields and
  the way to Darfur for the army. Each says it wants the whole country, but neither is near that by force. The loser keeps its capital and its
  core, Khartoum or Darfur, and its claims for another war. Not played.
- **Goals that enforce themselves.** Vanilla hands over what a goal asks for after 20 weeks of holding half of it. In the sixth game the RSF
  was at 90 of 100 when Sudan's government signed a peace that ended it, and Russia at 20 on September 1. It now takes about two years, for
  every goal that names no pace of its own.
- **Fronts.** The four have half again as much defense: Russia and Ukraine from the main mod's Unmanned Aerial Vehicles, for good, and
  Sudan's two governments, which don't know that technology, for two years (`te_modern_start_static_front`).
- **Resolve.** Until 2028 an AI at war in these two gets 20 war support back each month it stands below 75. Ukraine had 42 on
  September 1 of the sixth game. The next save has no peace treaty for that war, only the land lost, so it most likely capitulated.
- **The main mod's Modern Wars, not played with this start yet.** Ukraine and the RSF, attacked at home, gain 1.5 war support a week by themselves. That
  fades, and turns into a loss once land is occupied, when the enemy is over three times as strong, up to ten times. By the units in the saves of test game 33,
  Russia was 1.6 times as strong as Ukraine in February, 3.1 in July and 3.4 in September, because it kept building divisions, and Sudan's government 1.4, 2.2 and 2.7 times
  as strong as the RSF. So the rule begins to tell in Ukraine in the summer, by about 5 percent in September. If Russia goes on growing, Ukraine leans on Resolve above,
  which ends in 2028. `TE_MODERN_START front` prints it for all four every month, and "helped" when Resolve steps in.
- **The check** in September (`modern_start_fronts`) now reads strength as well as battalions: an army under half of what it had on
  the first monthly pulse is reported.

### Wars that shouldn't start

- **Western Sahara:** Morocco took all of it in the sixth game, in a war from August 20 to September. The two now have a truce of ten years.
  The real ceasefire ended in 2020, but no land has changed hands since.
- **Zulia:** Colombia, which shares Venezuela's culture, got it by treaty in August of the same game, through the main mod's events
  on kin across a border. The AI now waits with those until 2046, as with its unions (`00_a_te_modern_start_irredentism_triggers.txt`).
- **South Yemen** disappears by design: [disputes_method.md](disputes_method.md) follows what happened there in January 2026.

## Navies

Ships are GlobalFirepower's counts for 2026. Carriers and assault ships are one for one; a game ship stands for four destroyers or
submarines, or six frigates and corvettes. A kind counts only from three escorts, two submarines or two destroyers. Russia's
Admiral Kuznetsov, out of service for years, is left out.

Supercarriers and nearly all submarines count as obsolete by the main mod's technologies, and the AI scraps obsolete ships after 100
days. In the fifth test game 374 ships in April were 232 in September, and all 11 American supercarriers were gone. `common/defines/` gives the AI five years instead of 100 days,
as in the 1946 start. The lasting answer is later technologies in the ships' `is_obsolete`, in the main mod. Not yet played: see
whether it also holds ships that are *very* obsolete, such as the conventional carriers and submarines of most countries.

## Supply ships

A fleet at sea and an army overseas live on supply ships, which wait in a pool of the country's. The game opens every country with none.
Its shipyards build them, slowly: on February 1 of the twenty-fifth test game China had 343, Britain 14 and the United States none, and
the American yards built none all year, because the AI had stopped the queue. In every December save of games 20 to 25 the
27 American ships stationed abroad had run out of supplies and organization, both at zero.

So each navy opens with enough for all its fleets to be at sea at once:

- **What a fleet uses** (`use` in `data/supply_ships.csv`) is the supply its ships used in port in a week, read from saves: January 8 of the
  ninth test game, December 1 of the twenty-fifth for Russia, whose fleets were moving in January. At sea it is five times that.
- **Ships** = use at sea x distance / 500, what one carries, up to the next ten and at least 20. China's 30 ships off Arabia, 3,118 away, had 1,652 where
  this gives 1,800, and nearer fleets often need less, because friendly ports on the way help.
- **Distance** (`reach`) is a judgment: 3,000, about what the American and Chinese fleets sailed in those games, for the 14 navies
  that send ships across oceans, and 1,000 for the others. The United States gets 4,100, China 2,660, Russia 1,830, Britain 450.
- **Armies need far more.** At what its army uses at home, an American battalion of 5,000 men 2,800 away takes about 270 supply ships, so
  4,100 carry about 75,000 men while the fleets stay in port. This is an estimate: no test game had an army overseas.

A pool costs money, 1.2 a ship a week, and ship construction, 0.0075 points a ship, or it shrinks by up to a twentieth a week. About 20 navies,
Australia's, Canada's and North Korea's among them, had no shipyard, so they could neither keep a pool nor repair a warship. Each opens with one
level at its naval base, which the economy model doesn't count. Run `tools/build_supply_ships.py` again after `build_economy.py`: it gives a yard only to
those that still have none. A yard with a stopped queue does keep up the pool: Ukraine's 23 were still there after five months.

Fleets and armies themselves open with full supplies. In game 30, the first with these stocks, the United States still had all 4,100 on September 1, and the
27 ships it kept 2,800 away from July on, with 1,534 of them, had full supplies and organization. The added yards cost little: in July Bahrain spent
5,700 of its 66,000 a week on ships, the largest share, and still ran a surplus. New yards open empty, so a few pools shrank in January and grew again. Only
North Korea's stayed smaller, 95 of 130: its yard has a fifth of its workers. That still carries its whole fleet 700 out, and the
stock stays at 130, since a smaller one would shrink too. North Korea was past its debt limit by July in game 25 as well, without a yard.

**In test game 33 two pools shrank all year**, North Korea's from 130 to 31 and Iran's from 110 to 29, because their yards stood nearly empty:

- **Iran** had opened with a full shipyard in Fars until the economy was worked out again for that game (PR 3401), which left it without one. So it
  got a yard at its fleet's base in Laristan, where everybody already has a job: 1% of its posts were filled. The `yard` column of
  `data/supply_ships.csv` now names Fars for Iran, for as long as the economy gives it none. The other new yards fill about half their posts, which is enough.
- **North Korea** lacks the goods a yard needs (three quarters of them in July) and is past its debt limit, so 13% of the posts are filled.
  That is the country as it is, and stays. 31 ships carry its whole fleet about 240 out. The check will go on naming it.

The check `modern_start_supply_ships` in April and September says whether the pools are kept up, and logs the idle ships of four countries. An AI that has over 1.5 times what it wants stops building, and over twice, scraps ten at a time.

## Nuclear weapons

- **Warheads** are SIPRI's military stockpiles for January 2026
  ([Yearbook 2026, chapter 8](https://www.sipri.org/sites/default/files/YB26%2008%20World%20Nuclear%20Forces.pdf)): United States
  3,700, Russia 4,400, United Kingdom 225, France 290, China 620, India 190, Pakistan 170, Israel 90, North Korea 60. Retired
  warheads waiting to be taken apart are left out.
- **One warhead in the game stands for about 30 real ones** (the owner's choice, December 2026), rounded: Russia 147, United States
  123, China 21, France 10, United Kingdom 8, India 6, Pakistan 6, Israel 3, North Korea 2. The main mod is built around a few dozen: one
  warhead on a city kills a tenth of its state, a strike is 25 at most, and its upkeep then stopped rising at 50. At the real counts North Korea
  could hit every American state and Britain paid as much for its number of warheads as the United States.
- **Intercontinental missiles:** United States, Russia, China, North Korea. **Missile submarines:** United States, Russia, China,
  United Kingdom, France, India. SIPRI counts India's Agni-V as intermediate, and Israel's submarine cruise missiles as a possibility.
- **Missile fields** hold ten missiles a level, at the same scale: about 400 American launchers, 324 Russian and 475 Chinese make one, one and
  two levels, each where the country has the most (Montana, tied with North Dakota; Tomsk for Novosibirsk and Barnaul; Dzungaria for
  Hami; Gansu for Yumen). China's hold nearly its whole arsenal, a larger share than in fact. Places are
  the Bulletin of the Atomic Scientists' ([Russia 2025](https://thebulletin.org/wp-content/uploads/2025/05/rbul_a_2494386_t0002-full.pdf),
  [China 2026](https://thebulletin.org/wp-content/uploads/2026/07/rbul_a_2691662_t0002.pdf)), moved to the game state that holds
  them or the nearest one its country owns. North Korea's single level is the least there is, and stands for an unknown number.
- **Judgments:** doctrine, readiness, hardening and reliability. China and India have no first use, as they declare. The five
  recognized nuclear powers are at routine readiness, the other four recessed.
- **Plutonium and hydrogen bombs:** each of the nine starts with one level of Plutonium Works, placed where its real works stand or stood,
  and that is enough to keep its arsenal. The United States (1952), Russia (1955), Britain (1957), China (1967) and France (1968) have
  the hydrogen bomb; India is a quarter of the way to one, on its disputed test of 1998, and
  North Korea three quarters. The dates are the first two-stage tests. Each opens with less plutonium in store than a warhead takes.
- **Former nuclear countries:** South Africa, Kazakhstan, Ukraine and Belarus count toward the nuclear taboo.

The main mod's AI wants a few dozen warheads and would dismantle the rest. Seven of its script values are therefore replaced: an AI
country never cuts below its start arsenal, signs no arms limit below it before 2036 (in the long game to 2031 France, with 10, signed a limit of 8 with Britain in early 2026, while the real France announced more), builds only what it wants, up to a twentieth of its start arsenal more a year and half as many again before 2036, the nine do not disarm before 2046, and other AI countries run no program before 2036.
Players are not held back.

**How rarely the AI strikes first** is the main mod's rule since December 31, 2026, the same for every country: about 1% a year that
anyone in the world uses one, averaged over decades (`nuclear_first_use_values.txt`, `scripts/analysis/nuclear_first_use_odds.py`).
The start's two holds, which ruled a first strike out until 2036, are gone. Three things stay: the AI keeps its doctrine of January
1 for two years, the limits on arsenals above, and the hold on threats below. The event that the holds shut
(`nuclear_incident.50`) still opens, but its strike now waits for the same rare decision, and its ultimatum asks `nd_ai_would_warn`,
so the hold on threats covers it.

Worked out with that script for Russia against Ukraine, at a taboo of 68 (test game 30), both in the Non-Proliferation Treaty and
Western arsenals against it: nothing while Russia isn't losing, else 0.2 to 0.4% a year (twice that under an aggressive ruler), and
1 to 2% while a crisis with Ukraine is Acute.

What to read in `debug.log` of a test game (not played yet):

| Line | Expected |
|---|---|
| `TE_SELF_CHECK modern_start_no_nuclear_use`, April | OK. By chance BROKEN in about one start in 400 |
| `TE_MODERN_START nuclear odds RUS enemy=UKR chance=N`, each month a nuclear AI may consider a strike | N in 100,000, about 15 to 65. The sum of a year's lines should stay under about 1,000, which is 1%. No line at all means nobody may consider one |
| `TE_NUCLEAR: ... action=first_use_decided` | None in a year's game |
| `TE_NUCLEAR: ... action=strategic_hit` or `strategic_miss` | None. With no `first_use_ordered` before it, a launch nobody meant or an answer |
| `TE_SELF_CHECK nd_first_use_rivals` | OK, in the first war between nuclear countries. The main mod's own |

One game says little about something this rare, so the sum of the odds is the evidence, not the absence of strikes.

**No nuclear threats by the AI over a war before 2036** either. In April of the same game Russia opened a nuclear crisis with Ukraine,
which yielded on June 1 and lost its war goal, the return of its land. Holding Russia to its opening doctrine doesn't stop
that, because Ukraine's goal is Russian land by the main mod's reading and any doctrine allows a threat over it. So
`00_a_te_modern_start_nuclear_triggers.txt` replaces the main mod's `nd_ai_would_warn`: the nine may still threaten whoever is out
to end them, attacks someone they guarantee or strikes them in peacetime.

Threats over a rival's bomb program aren't held. The main mod lets a great power make one while the nuclear taboo is at 50 or more
(#3381), and the 2026 start opens above that, so a rare one is possible from the first day.

## Known limits

- China's build-up is held to 31 warheads before 2036, about 930 real ones, and comes only as far as the main mod's AI wants it.
- Against the untuned economy of the first tests, military goods take a large share of output in North Korea, Eritrea, western
  Libya, Israel, Taiwan and the RSF's territory. That is for the economy tuning to settle.
- Aircraft are units in armies. The main mod's air wings come on top of them where its air war is on
  ([air_forces_method.md](air_forces_method.md)).
