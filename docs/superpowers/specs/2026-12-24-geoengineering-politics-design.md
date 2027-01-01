# Geoengineering: who holds the thermostat

Status: design, 2026-12-24. Requested by Jake ("Geoengineering?", 2026-12-24); the choices below were made
overnight without him and are listed in § 8 so that he can change any of them.

## 1. What exists, and what is missing

The mod already has Stratospheric Aerosol Injection (`docs/systems/mod_systems/global_warming.md`
§ Geoengineering): an era-12 technology, a climate policy at 1% of GDP a year, one world mask of at most 2 °C,
Weakened Monsoon, termination shock through Climate Dislocation, and objectors who lose relations with a deployer.

Four things are missing.

1. **No decision after Adopt.** Every deployer masks as much as its economy allows. Nobody chooses *how warm the
   world should be*, which is the question geoengineering raises.
2. **The bill ignores the work.** A country pays 1% of GDP when others already hold the mask at its ceiling.
3. **Objection has no outlet.** An objector loses relations and can do nothing else: no demand, no war goal, no
   consent to sell.
4. **Nothing happens.** No event tells of a deployment, a failed monsoon under somebody else's haze, or a white sky.

This design adds the politics. It adds no technology, no new mask, and no date.

## 2. The switch

`te_geoengineering_politics_on` (scripted trigger, `global_warming_triggers.txt`), `always = no` for now. With it off
every value, cost, objection, AI choice and panel row is what it was; the articles are hidden and those in force do
nothing; no event fires. Turned on in a running save, each deployer without a goal is given the one at or below the
temperature its haze is settling the world at, so nothing thins at once (except a haze holding the world under 0.5 °C).

## 3. The goal: a temperature to hold (PR 1)

A country running Aerosol Injection flies to hold a chosen warming: **0.5, 1.0, 1.5, 2.0, 2.5 or 3.0 °C**
(`gw_aerosol_goal` = 1..6, in half degrees). Adopting picks the warmest goal below today's warming beneath the haze.

**Who flies.** A country flies only while the world is warmer than its goal. The country with the lowest goal and the
capacity to reach it sets the world's temperature; those content with a warmer world fly nothing (the "free driver").

**The target.** Capacity is unchanged: share of world GDP × 5 °C (since 2026-12-31 a fleet's goods, not its share: `global_warming.md`). With `K_i` the summed capacity of countries whose
goal is class i or lower, `g_i` the class's goal and `T` the warming beneath the haze less any nuclear dust in it:

    target = min(2.0, max over i of min(K_i, T − g_i)), at least 0
    settled S = T − target

It doesn't depend on the mask, so it can't oscillate. The mask still moves 8% of the gap a month.

**The bill** is 1% of GDP × *effort*, the share of its capacity the class flies:

- goal below S: `min(1, target ÷ summed capacity of every class whose goal is below S)`, so the cap is shared;
- goal at S: `(target − the capacity of the lower classes) ÷ own capacity`, 0 to 1;
- goal above S: 0. The country is **standing by**, pays nothing, and flies again by itself if the others stop.

The six class efforts are worked out once a month beside the mask and stored; every reader (cost, panel, objections)
uses the stored figures, so the bill can't jump between steps.

**Wind Down.** Ending the policy at once lets the masked warming back in about three years. Wind Down flies a
twentieth less of today's effort each year and ends the policy after twenty. It doesn't make the change cheaper in
total: Climate Dislocation charges by the gap, and the gap closes at a fixed rate. It lowers the peak, keeps the
termination shock away, and buys twenty years for carbon removal, while the bill goes on. Choosing a goal cancels it.

**What a country prefers** (`gw_aerosol_pref`, refreshed each January; the AI's goal, and everyone's ground for
objecting). Read from the raw climate record, never from today's masked climate:

| Capital's record | Prefers |
|---|---|
| heat index 30 or more (Cairo, Rio, Beijing) | 1.0 °C |
| heat index 27.5 to 30 (Paris, Washington, Rome, Buenos Aires) | 1.5 °C |
| cooler (London, Berlin, Stockholm) | 2.0 °C |
| cooler, coldest month −5 °C or less (Moscow, St Petersburg) | 2.5 °C |
| in a monsoon region (Delhi, Hanoi, Batavia) | half a degree more, for the rains a haze costs it |

**The AI** adopts on its present will and threshold, but only while the settled world is over 0.1 °C warmer than it
prefers *and* the haze is under its 2 °C cap. It winds down instead of stopping, except in default.

**Who objects.** With the switch on this replaces both of today's grounds. A country objects to each country that is
flying while the *felt* climate (dust left out) is at least 0.5 °C colder than the one it prefers. It may stand by
under the policy itself and still object. Each January it loses 6 relations per degree of that gap with each flier,
times the share of the year that country flew. The felt climate moves slowly and the flying is counted monthly, so
switching goals in December dodges nothing. No loss lands on adoption. A nuisance haze offends nobody; a deep one
offends the cold countries first, then the temperate ones.

**Panel.** Under the policy's row while it is in force: six goal buttons, Wind Down, and one line: the temperature the
world will settle at, and our effort, or "Standing by", or the years of the wind-down left. A goal's hover gives the
temperature the world would settle at with it, so goals beyond our capacity show that they change nothing.

## 4. Objection with an outlet (PR 2)

- **End Aerosol Injection** (`end_aerosol_injection`, directed, can be enforced, so a war goal): the source winds its
  haze down over five years and can neither adopt the policy nor pick a goal while the article stands. The monthly
  step enforces it, so a revolution's winner who flies is put back on the wind-down. The AI asks it only of a country
  it objects to that is flying, and less while ending the haze would shock the AI itself.
- **Consent to Aerosol Injection** (`consent_aerosol_injection`, directed, never enforced): the source stops objecting
  to the target's haze and can't demand its end or compensation. The target buys it with vanilla's money transfer in
  the same treaty; if that stops, the consenting side can withdraw as from any treaty.

Both read the live treaty (`any_scope_treaty` / `any_scope_article`) and both readers test the switch and the rule.

## 5. Events (PR 3): one chain

Each is raised by the state of the world, at most once in ten years for a country.

1. **The Haze Overhead**: a country begins to object. Protest (10 relations with the largest flier now) / ask it to
   pay (event 3) / accept the haze (no objection for ten years; the Environmental Movement stirs).
2. **The Rains Fail**: a monsoon country under at least 0.5 °C of somebody else's haze, 15% each January. Ask for
   compensation (event 3) / blame the fliers in public (relations, fewer radicals) / pay for relief ourselves.
3. **The Bill**: the largest flier, at most one in five years, for 5% of a year's income of whichever country earns less. Pay (one payment; the claimant accepts the haze for ten years) / refuse (relations).

A country standing by is told when it starts to fly again.

## 6. Held back: a UN moratorium

A nineteenth convention banning Aerosol Injection for its parties. Not built: how many countries object, and so whether
it would always or never pass, needs a played game first, and it touches about sixty hand-kept places.

## 7. Not built

- **Marine cloud brightening and other regional methods.** A second policy row changes every policy table, for an
  effect close to Climate Adaptation's.
- **A sunshade in orbit.** It belongs with the space programme, and is the best later addition: a way out of
  termination shock.
- **Per-state monsoon damage, releasing warming agents.**

## 8. Choices made for Jake

1. The player picks a temperature, not an effort level, and the bill follows the effort.
2. Preferences come from the capital's climate, not from politics; "would never run it" no longer makes an objector.
3. Relations follow the climate a country feels, not the click.
4. Consent is bought with vanilla's money transfer.
5. A lost war means a five-year wind-down, not an instant stop.
6. No UN convention yet.
7. Everything waits behind `te_geoengineering_politics_on`.

## 9. What the reviews changed

Two independent reviews, 2026-12-24. Both found: the ladder too low for the warming at which the AI adopts; "raise the
goal to ramp down" was no exit; relations dodged by toggling; an old save's haze thinning at once; standing by as a
way out of objecting, or into it. One each: the bill wrong at the cap (the identity failed in 667 of 3,032 cases), a
live temperature read against a stored target, dust ignored, monsoon countries objecting to a haze they want, nearly
every AI objecting, and three of the six events with no real choice (dropped).

**2027-01-01, a hunt for edge cases.** The goods are bought for the effort of the last monthly step, whatever goal was picked
since; a country objects to at most what the haze itself hides; the delayed events test their conditions again. Details:
`global_warming.md`.

## 10. Tests and checks

`test_gw_aerosol_goal.py` runs the script's target and effort against a Python model over a grid: efforts × capacities
sum to the target, the target never passes the cap or the capacity, and the settled temperature never goes below the
lowest goal. In game: `docs/testing/geoengineering-playtest.md`.
