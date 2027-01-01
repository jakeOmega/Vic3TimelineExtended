# Systems ready on the first day

The main mod shows most of its systems' figures in the first ten days of any start, this one included:
[first_days.md](../../../docs/systems/mod_systems/first_days.md) lists what happens on which day and what waits on purpose. This start adds one
thing: who opens with something in Grand Monuments. The monuments are placed once the game rules are known, after the game's first look at
the journal, so history marks their owners (`gm_opens_with_monuments`) and the entry opens at once. `tools/build_landmarks.py` writes the
list, 54 countries: the same as had the entry on February 1 in the thirty-fifth test game. Without it 52 of them waited until January 2 to 15.

## What this start leaves for later

| System | Starts | Why it waits |
|---|---|---|
| First-year emissions | February 1, again March 1 and April 1 | GDP is still far too low in January ([systems_method.md](systems_method.md)) |
| Rebellions | January 11 and 12 | After the governments have been seated, or the change of government would count against them ([rebellions_method.md](rebellions_method.md)) |
| The memory of 1945 | February 1 | The nuclear taboo counts its years without use from the first device, and has to do so before the bomb counts as used |

## In the first game with it

- `TE_SELF_CHECK first_days_monuments`, `first_days_nuclear` and `first_days_census`, the main mod's, all within eleven days.
- `TE_TABOO` on January 3 should read about 68, as February 1 did before.
