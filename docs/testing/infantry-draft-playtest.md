# Infantry draft: play-test

Drafted men serve as infantry only from Guided Missiles on (`docs/systems/mod_systems/war.md`, "Infantry Draft"). The pull request stays open until this has been seen.

## The check

The 2026 start, as an observer, from January 1 to February 1, 2026, then a save. Ukraine and Russia are at war and have Guided Missiles.

1. In the save, count the battalions of each type that stand in conscription centers, for Ukraine and Russia. Right: Armored Infantry, and perhaps Combined Arms Marines. In run 37, without the rule, Ukraine's 99 on that date held 23 artillery, 15 reconnaissance and 16 tank battalions.
2. Squad Infantry instead of Armored Infantry means the engine doesn't go by `conscript_peasant_levies` alone.
3. No drafted battalions at all means the AI asks for types it can't have: take the technology's line out.
4. Tanks or artillery that the start's own setup drafted may stay. Only new ones count.

Then load an older save of a country that has Guided Missiles and drafted tanks or artillery. See whether those battalions stay, change type or go. Nobody has read what the engine does with them.
