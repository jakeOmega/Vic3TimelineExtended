# Legislature: play-test

The elected chamber (`docs/systems/mod_systems/legislature.md`). Switched off for the next release (2026-12-25), so set it to `always = yes` on a scratch copy to test (`te_leg_on`). The card was seen in game that day; nothing on this list was.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … legislature_seats` | the first chamber counted, in the first month | the groups' seats add up to within 8 of the target | the weights or the cube root don't compute | read the two numbers on the line; store the size before the groups' seats |
| `TE_SELF_CHECK … legislature_early_election` | a fortnight after the feature first calls an election | the call opened a campaign | `call_election = { months = 6 }` doesn't start one | call it with fewer months |

No second line means nobody called an early election: dissolve a chamber to see it.

## Look for

- **A staked bill that passes.** The country should gain Confidence Upheld and keep its government. Confidence Lost, or an election six months later, means the end hook ran before the pass hook.
- **One division at a time.** Whip, strike a deal and stake confidence on one paused day: the country's modifiers should list Division in the Chamber once.
- **A civil war's winner.** Its chamber should have seats on the groups within a month.
- **The card.** National Politics tab, on a country with a chamber and a law under debate: the longest group names fit, a greyed button gives its reason on hover, and a bench's hover adds up to its lean. Open National Info on another country with elections: no benches and no buttons.
- **Handing over the government.** Fire `event te_legislature_events.2` on a government without 40% of the seats and take the second option: the largest opposition party should govern alone, with no interest group left over from the old government.
- **The switch off again.** Load a save with a chamber after setting `te_leg_on` back to `no`: a month later no `te_leg_` modifier is left.
