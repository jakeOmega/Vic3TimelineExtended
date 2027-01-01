# The politics of geoengineering: play-test

Behind `te_geoengineering_politics_on` (`common/scripted_triggers/global_warming_triggers.txt`) (switched off for the next release, 2026-12-25: set it to `always = yes` on a scratch copy to test). How it works: `docs/systems/mod_systems/global_warming.md` § Geoengineering. Nothing here was run in game before merging.

Set-up: the Geoengineering technology and 3 °C of warming (`event te_debug_gw.1`), then adopt Aerosol Injection.

## Look for

- **An older save's haze.** Load a save from before 2026-12-24 in which countries already fly: after two monthly steps the mask should be within a few hundredths of what it was, unless it held the world under 0.5 °C.
- **The bill against the haze.** The entry's Expenses line should be the weekly figure in the effort line's hover, and near 0 while the line says "standing by".
- **No free month.** Fly at full effort, then pick 3.0° between the 1st and our own monthly pulse, and the old goal again before the next 1st: the Seat of Government should go on buying the goods.
- **How many AI countries object, and to whom.** Ten years into a deep haze, count the countries losing relations with a flier each January. A handful to a third of the world is the aim; nearly all, or none, means the preferences need moving (`gw_aerosol_pref_*`).
- **AI fliers' goals.** They should differ. If the settled temperature sits at the 2 °C cap in every game, the goals decide nothing and the ladder needs to go higher.
- **A revolution in a flying country.** The winner should keep the policy and the goal.
- **A ban, enforced.** Win a war with Enforce Aerosol Injection Ban against a flying country: within a month its goal row should show a wind-down of five years, and an AI under it should not call the wind-down off.
- **Consent.** A country that signed Aerosol Injection Consent should lose no relations with the flier in January while others do.
- **The AI and both treaties.** Whether AI countries ask for bans at all, and whether they go to war for one more often than looks right.
- **The money of The Bill.** The claimant's treasury should rise by the sum the flier's option names (`event te_geoengineering.1` as a country under a haze, second option, an AI flier).
- **Accepting the haze.** After Accept or a paid bill, no relations fall in January for ten years, and they fall again after.
