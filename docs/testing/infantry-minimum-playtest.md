# Infantry minimum: play-test

Heavy Tanks as default units, and the infantry minimum from Combined Arms on (`docs/systems/mod_systems/war.md`, "Infantry Minimum"). Nothing here was run in game before merging.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … tanks_default_units` | once a game, from Combined Arms on, at the first army that is under half infantry and marines but at half or more with Heavy Tanks | its organization target is full, so the engine counts Heavy Tanks as default units | 20 such readings and none was full: the engine ignores `default_group` on the mod's group, or something else limits every army read | put the tank unit types into `combat_unit_group_infantry`, or drop the panel's first line back to infantry and marines |

No line means no country held such an army.

## Look for

- **What new barracks and raised conscripts are made of after Mobile Armor.** They should still be infantry by default. If they come up as Heavy Tanks, `default_group` also picks the default type, and the flag has to go.
- **AI armies under the minimum.** Count generals with Too Little Infantry (`te_infantry_short_modifier`) in a save after Combined Arms. The AI's weights aim at about 53% infantry and marines, but it raises conscripts in each formation's default types. If more than a few hold it, raise the AI's infantry weight.
