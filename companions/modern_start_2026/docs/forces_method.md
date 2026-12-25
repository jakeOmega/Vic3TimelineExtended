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
- **Where the men are raised** is a guess from population and known garrisons.
- **From memory:** El Salvador and Burkina Faso, whose listed figures are a slip or out of date, and the two governments of
  Yemen, for which no published count was found. The `note` column says so for each.
- **Cut on purpose:** Eritrea to half and Western Sahara to a quarter of the figure given, which counts conscripts or reserves
  their economies could not support in the game.

## The wars

- **Russia** has two armies: the 710,000 men Ukraine's commander in chief counted in and around Ukraine in December 2025, and the
  other 554,000 at home. **Ukraine** has 900,000; The Military Balance has 677,000.
- **Sudan's** army has 200,000 and the **RSF** 150,000, the middle of the 100,000 to 200,000 usually given.
- The four armies marked `front` start mobilized and at the front (`common/history/military_deployments/`, as vanilla starts
  Mexico's in Texas). A hidden event tries again on January 2 and 4 and checks on January 6. Not yet seen in the game.

- **Conscripts:** a battalion of these armies stands for 5,000 men, but the game drafts a thousand at a time. In the fifth test
  game Russia had 1,602 battalions of conscripts by September 2026 beside 253 of regulars, and Ukraine 459 beside 179. Ukraine was down
  to 48,000 men and the RSF to 6,600. The armies above already count the men drafted for the war, so the four countries
  draft a fifth of what their law allows for five years (`te_modern_start_men_already_called`). Other countries at war later still
  draft on the game's scale. Not yet seen in the game: `modern_start_fronts` checks in September.

## Navies

Ships are GlobalFirepower's counts for 2026. Carriers and assault ships are one for one; a game ship stands for four destroyers or
submarines, or six frigates and corvettes. A kind counts only from three escorts, two submarines or two destroyers. Russia's
Admiral Kuznetsov, out of service for years, is left out.

Supercarriers and nearly all submarines count as obsolete by the main mod's technologies, and the AI scraps obsolete ships after 100
days. In the fifth test game 374 ships in April were 232 in September, and all 11 American supercarriers were gone. `common/defines/` gives the AI five years instead of 100 days,
as in the 1946 start. The lasting answer is later technologies in the ships' `is_obsolete`, in the main mod. Not yet played: see
whether it also holds ships that are *very* obsolete, such as the conventional carriers and submarines of most countries.

## Nuclear weapons

- **Warheads** are SIPRI's military stockpiles for January 2026
  ([Yearbook 2026, chapter 8](https://www.sipri.org/sites/default/files/YB26%2008%20World%20Nuclear%20Forces.pdf)): United States
  3,700, Russia 4,400, United Kingdom 225, France 290, China 620, India 190, Pakistan 170, Israel 90, North Korea 60. Retired
  warheads waiting to be taken apart are left out.
- **Intercontinental missiles:** United States, Russia, China, North Korea. **Missile submarines:** United States, Russia, China,
  United Kingdom, France, India. SIPRI counts India's Agni-V as intermediate, and Israel's submarine cruise missiles as a possibility.
- **Missile fields** hold ten launchers a level: 400 American, 330 Russian (324 counted) and 470 Chinese (475 counted). Places are
  the Bulletin of the Atomic Scientists' ([Russia 2025](https://thebulletin.org/wp-content/uploads/2025/05/rbul_a_2494386_t0002-full.pdf),
  [China 2026](https://thebulletin.org/wp-content/uploads/2026/07/rbul_a_2691662_t0002.pdf)), moved to the game state that holds
  them or the nearest one its country owns. How F. E. Warren's silos divide among Wyoming, Nebraska and Colorado is a guess, and
  North Korea's single level stands for an unknown number.
- **Judgments:** doctrine, readiness, hardening and reliability. China and India have no first use, as they declare. The five
  recognized nuclear powers are at routine readiness, the other four recessed.
- **Former nuclear countries:** South Africa, Kazakhstan, Ukraine and Belarus count toward the nuclear taboo.

The main mod's AI wants a few dozen warheads and would dismantle the rest. Five of its script values are therefore replaced: an AI
country never cuts below its start arsenal, the nine do not disarm before 2046, and other AI countries build nothing before 2036.
Players are not held back.

**No first strike by the AI before 2036.** In the fifth test game Russia fired a warhead on February 1, 2026. The main mod lets an AI
draw a new doctrine in the first month, and at war with a country that can't answer, the two boldest doctrines open an event
(`nuclear_incident.50`, 8 percent a month) in which the AI may strike. The opening script sets the main mod's own waiting times for
that event and for first use to ten years, and has the AI keep its doctrine of January 1 for two. The AI may still answer a strike,
and a launch by mistake in a crisis stays possible. A country a player starts with has none of these limits. Each month until 2035
the script puts the two waiting times back to a year where one is shorter or missing: the main mod cuts the second to six months
after any use, and a country that a player leaves to the AI had neither.

**No nuclear threats by the AI over a war before 2036** either. In April of the same game Russia opened a nuclear crisis with Ukraine,
which yielded on June 1 and lost its war goal, the return of its land. Holding Russia to its opening doctrine doesn't stop
that, because Ukraine's goal is Russian land by the main mod's reading and any doctrine allows a threat over it. So
`00_a_te_modern_start_nuclear_triggers.txt` replaces the main mod's `nd_ai_would_warn`: the nine may still threaten whoever is out
to end them, attacks someone they guarantee or strikes them in peacetime.

## Known limits

- China's build-up will not happen by itself, because AI arsenals above the main mod's cap do not grow.
- Against the untuned economy of the first tests, military goods take a large share of output in North Korea, Eritrea, western
  Libya, Israel, Taiwan and the RSF's territory. That is for the economy tuning to settle.
- The game has no air forces of its own: aircraft are units in armies.
