# Infantry draft: play-test

Drafted men serve as infantry only from Guided Missiles on (`docs/systems/mod_systems/war.md`, "Infantry Draft"). The pull request stays open until this has been seen.

## The check

The 2026 start, as an observer, from January 1 to February 1, 2026, then a save. Ukraine and Russia are at war and have Guided Missiles.

1. In the save, count the battalions in conscription centers by type, for Ukraine and Russia. Right: dozens of Armored Infantry each (99 and 121 battalions of every kind without the rule), and no other arm. The first game with the rule had 1 and 7, because the AI kept asking for artillery; its weights now ask for infantry only at war.
2. Count their regular battalions by group. They should still be about 169 infantry, 9 artillery and 2 tanks for Ukraine and 225, 13 and 10 (with 5 aircraft) for Russia. Fewer guns, tanks or aircraft means the AI disbands what its weights no longer ask for.
3. Sudan and the RSF lack Guided Missiles, so they draft every arm as before.
4. Countries at peace with Guided Missiles draft far fewer battalions than without the rule. That is expected. One that enters a war should draft within about a month.

Then load an older save of a country that has Guided Missiles and drafted tanks or artillery. See whether those battalions stay, change type or go. Nobody has read what the engine does with them.
