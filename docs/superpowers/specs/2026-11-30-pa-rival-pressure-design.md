# Private Actors: pressure on a rival's holding

Issue #2160. Branch `pa4-rivals`.

## Why

The owner, 2026-11-28, on the second pass: "actors can take an Action to attack a rival's holding under some circumstances. The last could be deferred for later depending on size", and on deferring it, "it would be good to record it as a future todo". On 2026-11-30, with the third pass merged, the owner asked for it: "2160 and other private actors feature additions would be nice as well".

It is the third of the three things that keep a holding's strength from sitting at 100. The second pass built the other two (points bought at a steeply rising price with rising upkeep, and a ceiling set by conditions) and left a slot for this one: every holding's ceiling subtracts `te_pa_ceiling_rivals`, which is 0 today (§ Strength, § Later Work).

The owner's condition for deferring was size ("a verb, its AI weights and its lines for each of up to seven kinds of holding"). This design answers it with **one mechanism and four verbs**, and names what is left out.

## What exists and must not be doubled (check each against the files)

- A press raises its rivals' exposure chance (§ Politics at Home, "The press").
- Two concessions in one state or region take strength from each other each quarter (§ Abroad, rivalry).
- Espionage robs a rival country's research (§ Technology).
- A buyer pays to expose a secret cartel and petitions for a suit (§ The Trust, "Buyers").

None of these lowers a ceiling. This design adds only that.

## The mechanism

**Pressure** is a number on one holding of one firm, 0 to `te_pa_rv_cap` (30), kept on the target firm for each kind of holding that can be pressed (`te_pa_rv_<h>`), with the firm that last pressed it (`te_pa_rv_<h>_by`) for the surfaces.

- **It lowers the ceiling.** `te_pa_ceiling_rivals` for that holding reads it, so the holding's ceiling falls by the pressure and the holding wears down to it at the rate every over-ceiling holding does (5 a year, § Strength). Nothing else in the strength rules changes. A holding is never ended by pressure: the cap keeps a floor under every ceiling, and what ends a holding stays what it is today.
- **It fades.** At the target's turn, pressure on each of its holdings falls by `te_pa_rv_fade` (5) a year, to 0, so an attack must be kept up to hold a rival down.
- **It is added by a verb**, `te_pa_rv_step` (10) at a time, never past the cap.
- One writer for pressure, as Connections and Favor have, tallied for the row.

All numbers are first guesses and named values in a new `te_pa_rivals_values.txt`.

## Who is a rival

A firm may press only a firm of **its own country** (cross-border rivalry is the concessions', which already have it), and only one of these:

1. **A competitor**: another firm of the same sector (the same main building type, `te_pa_g_main`, as `te_pa_favored_rival_quarter` reads it).
2. **Its supplier's cartel**: a firm whose cartel, known to the state or not, makes one of its inputs (the buyers' test, `te_pa_cartel_suable_by_buyer`'s reading of who sells to whom, without the "suable" part).
3. **The other side**: a firm on the other side of the law being enacted, or of the petition before the government (the sides the Politics section already counts).

## The four verbs

Each is a firm's own verb in its goal's list (`te_pa_can_<verb>` / `te_pa_do_<verb>`, after the goal's existing verbs, so a firm presses a rival only when its ordinary moves are done), once a year a firm (one attack a year whatever the kind), paid through `te_pa_spend_funds` with a new `USE` (`rival`). The price is a year's accrual, at least £1,000 (the founding cost's shape), unless a row says otherwise. A firm attacks only at Boldness `te_pa_rv_bold_min` (0) or more: a cautious executive does not start a fight. A retrenching firm attacks no one.

| Verb | Who uses it | Target | Open or secret | Needs |
|---|---|---|---|---|
| **Undercut the Cartel** | Cheaper Inputs against its supplier's cartel; Dominance or A Protected Market against a competitor's | the target's cartel | open against a cartel the state knows; against a secret cartel the line is `KNOWN 0` and names neither firm, as the buyers' exposure spending is | the target holds a cartel; the attacker holds none in that good (a cartel member does not undercut itself) |
| **Press War** | A Friendly Law, and any firm with a stance of weight 2, against the other side | the target's press | open | both hold a press; not while the attacker's press is discredited |
| **Hire Away Its Researchers** | A Technical Lead against a competitor | the target's laboratory | open | the target holds a laboratory; the attacker holds one too (it has somewhere to put them) |
| **Stir Up Its Town** | Dominance or A Protected Market against a competitor, only at Boldness `te_pa_rv_town_bold` (25) or more | the target's company town | secret, with the system's exposure roll each year while its pressure stands; exposed: the line gets its author, the attacker loses 15 Standing and 10 Connections, and the target gains a Grievance-free 10 Connections (the state's sympathy) | the target holds a harsh town (a mild one gives agitators nothing to work with) |

Left out, each with its reason, and recorded in § Later Work: the **captured regulator** (the state's Audit is its counter, and a private counter would need Connections warfare of its own), the **foundation** (a charity under attack reads badly, and nothing in the system is served by it), and the **concession** (it has rivalry already).

## What the government sees and can do

- **The holding's card** on the firm's page: a line under the ceiling, "Under pressure from <firm>: ceiling −N", with the trend #2181 added now reflecting it; for a secret attack, "Under pressure (author unknown)". The ceiling's hover lists the rivals term with the others.
- **The ledger**: one line an attack (rewriting the attacker's newest line of the same verb and target, as campaign money's lines do), and one when pressure on a holding has faded to nothing. Reserved codes 230 to 244.
- **The Watch line** (#2181): a holding within 5 of being pushed over its ceiling by pressure.
- **Favor**: one new request on the Favors card, **Leave Them Be**: for five years the firm presses no rival (base 10, +1 while its goal is Dominance), so a government can protect a firm it favors without coercion. Built with Favor's own request pattern.
- **An AI government** does nothing new: the attacks are the firms'. Its firms use the verbs by the same lists. Each attack's ledger line carries its reason (the goal and the kind of rival).

## The rule, and exploits to close

- Everything goes quiet with the `te_private_actors` rule off, and pressure neither fades nor grows while it is off (the months shift as § The Rule's resume does).
- Check, and say in the report what you closed: two firms pressing each other in a loop that eats both treasuries (one attack a year, the Boldness gate and the reserve rule should bound it: a firm keeps a year's upkeep of everything it holds, § Strength); a firm pressing a holding that is already at its floor (no spend when the pressure is at the cap); pressure outliving its target holding (cleared with the holding) or its attacker (the `_by` reference to a dissolved firm); a secret attack revealed by a card, a hover or a price.
- Closed after the independent review (2026-11-30):
  - **An attack that wears nothing.** A press is paid for only where the ceiling it would leave stands below the holding's strength (`te_pa_rv_pressable`), so every paid attack bites: no spend at the cap, at the floor, or on a weak holding (a new press at 5 under a ceiling of 40) that would sit under its lowered ceiling untouched.
  - **Hoarding for an attack.** The four verbs mark no shortage of Funds, so a firm presses with money it has no better use for and never stops rolling its Funds into points to save up for a press.
  - **Secret lines linked.** A secret press (231, 234) writes a line of its own instead of rewriting its last one, which told the state that the same unknown firm struck again.
  - **A dissolved attacker on a card.** Its name leaves the target's row at once, and the card and the ledger test the company is valid.
  - **Accepted:** a secret stirring's author can often be guessed from the competitors' goals, which every row shows (play-test item 357).

## Tests, self-check, docs

- A new `test_private_actors_rivals.py`: the one writer; the cap, the step and the fade worked from the parsed values; every ceiling reads its own holding's pressure and nothing else's; who counts as a rival, each of the three; each verb's conditions, price, secrecy and once-a-year rule; the exposure of Stir Up Its Town; Leave Them Be; the rule off and on; no `is_ai` in a rule.
- No new engine fact is relied on, so no self-check, unless you find one: then the usual pattern, prefix `rivals_`.
- System doc: a new `## Rivals` section with its index row, § Strength's ceiling table (the rivals term is no longer 0), § Later Work. Play-test items 350 to 364. Player guide `03-economy.md`: a short paragraph and a four-row table where holdings and their ceilings are described.

## Left to the builder

Where pressure's state lives and how a dissolved attacker is handled; the exact order in each goal's list; how the buyers' "who sells to whom" reading is reused; the card's layout within the 480 columns; the loc.
