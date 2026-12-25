# Coups and Recognition: play-test

The army's reasons for a coup, and refusing a new government (`docs/systems/mod_systems/coups_recognition.md`). Ships off: set
`te_coup_on` to `always = yes` in the test copy first. Nothing here has been seen in game.

An observed game of about twenty years covers the counts and the self-checks. To force either half from the console, as the country:
`effect te_coup_begin = yes` (needs a commander who could stage a coup) and `effect te_rec_open = yes`.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … te_coup_entry` | two days after the first army coup | the base game's entry runs with our commander | the entry didn't open, or lost its commander | open it a day later from a hidden event |
| `TE_SELF_CHECK … te_rec_points` | 40 days after the first refusal | the refused country carries the modifier | the pact isn't counted | keep the refusers in a list written by the action and count that |

## Look for

- **How often.** Count `TE_COUP:` and `TE_REC:` lines. More than about one army coup a year in the whole world is too many;
  `te_coup_chance` is the dial. Compare with the global `num_coups`.
- **No spiral.** The same country shouldn't have a second army coup within five years, nor three in twenty.
- **Who refuses.** Two to five countries for a typical new government. Nobody at all, or everybody, means `te_rec_wish` is off.
- **The obligation.** After an AI government asks and is accepted, the pact is gone the same day and the obligation shows. Asking
  opens a year after the refusal.
- **A country that splits while a coup runs.** The base game's entry isn't inherited. No commander of the loser's should be left
  with `golpista_var`.
- **A coup under a monarchy.** The monarch reigns on and nobody can refuse, unless the vote ended.
- **A coup that deposes a monarch.** A dynastic coup should write a `TE_REC:` line within a month or two. None means the old
  ruler's variable is lost (`te_rec_ruler_before`).
- **Who paid.** A country with a fully operational Regime Change there finds the refusal closed when the coup wins.
- **The switch off again.** Load a save after setting it back to `no`: the refusals are gone within days, the modifier in two
  months.
