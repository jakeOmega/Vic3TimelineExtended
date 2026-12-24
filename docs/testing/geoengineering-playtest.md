# The politics of geoengineering: play-test

Behind `te_geoengineering_politics_on` (`common/scripted_triggers/global_warming_triggers.txt`), off for now: set it to `always = yes` for this list. How it works: `docs/systems/mod_systems/global_warming.md` § Geoengineering. Nothing here was run in game before merging.

Set-up: the Geoengineering technology and 3 °C of warming (`event te_debug_gw.1`), then adopt Aerosol Injection.

## Look for

- **An older save's haze.** Turn the switch on in a save where countries already fly: after two monthly steps the mask should be within a few hundredths of what it was, unless it held the world under 0.5 °C.
- **The bill against the haze.** The entry's Expenses line should be the weekly figure in the effort line's hover, and near 0 while the line says "standing by".
- **How many AI countries object, and to whom.** Ten years into a deep haze, count the countries losing relations with a flier each January. A handful to a third of the world is the aim; nearly all, or none, means the preferences need moving (`gw_aerosol_pref_*`).
- **AI fliers' goals.** They should differ. If the settled temperature sits at the 2 °C cap in every game, the goals decide nothing and the ladder needs to go higher.
- **A revolution in a flying country.** The winner should keep the policy and the goal.
