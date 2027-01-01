# Coups and Recognition: play-test

The army's reasons for a coup, and refusing a new government (`docs/systems/mod_systems/coups_recognition.md`). Ships off: set
`te_coup_on` to `always = yes` in the test copy first. Two games
have run with it (below).

An observed game of about twenty years covers the counts and the self-checks. To force either half from the console, as the country:
`effect te_coup_begin = yes` (needs a commander who could stage a coup) and `effect te_rec_open = yes`.

## Seen so far

- **2026-12-25, a 1946 game to January 1956, eleven new systems on** (`d95d9c4f`). One army coup came by itself, in
  France in December 1951 over a lost war. It did not bring a new government. Both self-checks were OK. Up to 9 countries had a
  reason and up to 11 a commander, but one country at most had both, about every fourth half-year. Of 11 new governments one was
  refused, Turkey's by the Soviet Union. Since then: 5% a month for each reason instead of 1%, poor relations count as a hostile
  attitude does, a new government without a vote counts whether or not its coup ended one, and the AI refuses with 100 influence
  free instead of 200.
- **2026-12-25, a second 1946 game to January 1956, with those numbers.** No army coup was tried. Up to nine countries had a reason and up
  to five a commander in the same half-year, but not the same countries: Luxembourg (July 1951) and Iceland (July 1952) could have
  started one. Bolivia, Syria, Afghanistan, Chile and France had a reason for years and no commander. So the commander's test holds
  coups back, not the chance: a loyalty under 25, and Coup Strength near the country's Coup Resistance. **To try next:** let a reason
  wear on loyalty (a few points a month on the commanders of a country that has one), so that the two meet. Raising
  `te_coup_chance` again won't help.
  Refusals worked: 6 of 12 new governments were refused, each by one or two countries. The Soviet Union refused North Korea's for three
  years, probably because it counted as a voter; a single-party state no longer does. That fix is unplayed.
- Count commanders from an event of the country, never from a world pulse: `te_coup_commander` reads ROOT.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … te_coup_entry` | two days after the first army coup | the base game's entry runs with our commander | the entry didn't open, or lost its commander | open it a day later from a hidden event |
| `TE_SELF_CHECK … te_rec_points` | 40 days after the first refusal | the refused country carries the modifier | the pact isn't counted | keep the refusers in a list written by the action and count that |

## Look for

- **How often.** Count `TE_COUP:` and `TE_REC:` lines. More than about one army coup a year in the whole world is too many, and fewer than two in ten years too few;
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
- **After a Regime Change.** In the first five years, the new government has no army coup over the war that installed it
  (`te_coup_war_old` stays set after the peace), but has that reason again once it loses a war of its own.
- **Who paid.** A country with a fully operational Regime Change there finds the refusal closed when the coup wins.
- **The switch off again.** Load a save after setting it back to `no`: the refusals are gone within days, the modifier in two
  months.
