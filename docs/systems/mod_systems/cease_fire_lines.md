# Cease-Fire Lines and Divided Countries

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

**The switch.** `te_cease_fire_on` (`common/scripted_triggers/te_cease_fire_triggers.txt`) turns the whole system on, and is
`always = no`: merged ahead of the release that will carry it (owner, 2026-12-25), not yet played. There is no game rule.
With it off nobody can offer an armistice and no country has a line. Loaded with it off, a save's lines end at the next
monthly pulse. Every number is a first proposal, in `common/script_values/te_cease_fire_values.txt`. Play-test list:
`docs/testing/cease-fire-playtest.md`.

**What it adds to what exists.** A vanilla war ends by capitulation, by a peace deal, or by the stalemate (both leaders at
no war support for six months: controlled war goals are enforced, the rest dropped). All three, and a war goal that enforces
itself in mid-war, move only land that a war goal names, so an army that holds a province nobody asked for gives it back. This adds the ending where each side keeps what it
holds of the other and nobody says whose it is, and what follows from it. It doesn't add a second reunification: that is
[Irredentism and Reunification](irredentism.md), which reads the claims and the primary cultures this leaves behind. The UN's
cease-fire order and peacekeepers (`docs/systems/un_redesign_design.md`) feed it.

## The armistice

**Offer an Armistice** (`te_cfl_armistice_action`, `common/diplomatic_actions/te_cease_fire_actions.txt`): an action with
approval and no pact, between the two countries that began a war, after 6 months, where one occupies a state of the other
that is not its capital. Never in a rising (`te_cfl_is_rising`: civil wars, vanilla's Russian factions and Balkan League war,
secessions, wars of independence, colonial wars), nor between an overlord and its subject, nor for a country whose own script draws its line (`te_cfl_own_script`, a hook for
the 1946 companion).

- **Not in a world war** (`te_cfl_is_world_war`; owner, 2026-12-25): a war in which the World War system's two sides fight each
  other, whoever began it, one of them perhaps no longer a great power. Its peace has winners and terms, and an armistice would leave it with neither.
- **Nor while the two fight each other in a second war** (`te_cfl_two_wars`): an armistice ends one war, and land can't change hands
  between countries still at war.
- **Allies that must agree** (`te_cfl_must_agree`): on either side, never a subject of the country that signs for it, nor one whose own overlord fights there too. Its overlord; an ally with the
  larger army; and one of at least its rank that has a war goal of its own in the war or occupies land of the enemy. The owner's rule of 2026-12-25 was the rank and the
  war goal alone. The rest was added on 2027-01-01 (not yet confirmed by the owner): the ally that did most of the fighting for a small country could
  be sent home with nothing, unasked, and a puppet could end its overlord's war. The offer lists them, and
  what an AI one would say today. It also names every ally that would hand land back. Once the other signer has accepted, each gets `te_cfl.13` (`te_cfl_ask_side`) with a month to
  answer, and silence is a refusal. One refusal ends it, and the two can't offer each other an armistice for six months
  (`te_cfl_vetoed`). `te_cfl.90` looks every three days whether anyone is still waited for, so an ally that made its own peace, lost
  its war goal or is gone holds nothing up, and one that has only now come to qualify is asked.
  `TE_CFL ally` in debug.log names each ally as the offer is taken, and whether it has a say.
- **The land is what the two agreed on**: marked as the offer is taken (`te_cfl_begin_signing`), so nothing taken while an ally thinks
  it over is in it, and a state lost again by the day of signing is dropped (`te_cfl_keep_marks`).
- **Nobody is asked under a UN cease-fire order** between the two signers (`te_cfl_un_orders_it`), and an earlier refusal no longer
  counts, or an ally could keep the order from being obeyed.
- **An AI ally** (`te_cfl_ally_wish`) starts at -20 and agrees at 0: +20 for a war goal that is stalled once the war is a
  year old (`te_cfl_goal_months`; the engine calls a goal stalled from the first month if nobody has marched on it), war support of 25 or less, being 30%
  occupied, or a signer of its own side 40% occupied, +15 in default, +10 for an anti-war movement, -60 while the other signer is 40%
  occupied. +20 if it has no war goal of its own (it fights for the signer, which has agreed), and -1 for each percent of the enemy's people it holds and
  would hand back. The length of the war is no reason by itself. An AI country makes no offer that an AI ally on either side would refuse.
- **Signing takes four days**, in three hidden events, because the occupation goes with the war and a state can merge as it changes
  hands: `te_cfl_sign` runs `end_play`, `.91` hands the
  states over, `.92` draws the line.
- **Only the two signers trade land.** What an ally lost or holds goes back, its war goals lapse, and
  it gets a five-year truce with every enemy (`te_cfl_truce_for_all`).
- **The offer lists what it trades**, state by state, with the infamy each side takes on (`te_cfl_show_trade`). One trigger,
  `te_cfl_state_would_go`, decides what is shown, what the AI weighs and what moves. In a region where each holds the other's
  part, both parts go back.
- **Land a third country is fighting for stays** (`te_cfl_wanted_by_third`): a state on which a country has a war goal in another war with its owner, one the
  taker isn't in. Moving it would void that goal, since a goal for a state needs its owner to be the target. The offer says so.
- **The loser keeps a claim** on each state. **The taker pays the full infamy** of a conquest (`state_infamy_value`), except for what a war goal of its own
  (on the state, or to annex the country) has paid for already (`te_cfl_goal_paid_for`, noted as `te_cfl_paid` just before the war ends). States come
  unincorporated, as after any conquest.
- **Under a UN cease-fire order**, the country the order names gives back what it holds of the victim, or of a
  country that defends beside it in the same war (`te_cfl_ordered_out_of`), so
  signing is a way to comply: the UN then sends its peacekeepers as for any kept order. If nothing is left to divide, there is
  peace and no line.
- **The AI** offers (`te_cfl_ai_wish`) and answers (`accept_score`) from the same weights: -30, +20 when the war is not moving
  (the stalemate countdown, a war goal of its own that is stalled, or `te_cfl_war_still`: six months in which neither side's occupied share has moved by two points, counted by
  `te_cfl_watch_front` each month), +20 at war support of 25 or less, +10 for an anti-war
  movement, +15 for each year up to four, +25 when a UN order tells it to stop attacking this enemy, +15 in default, +20 at 30%
  occupied, -60 when it holds 40% of the enemy, -30 when the enemy's war support is that low and its own isn't, -20 when its side has twice the army
  (`te_mw_odds_for`), -1 for each percent of its people behind the line and -3 for each past ten, +1 for each two percent of the enemy's people it gains (at
  most 20), -1 for each percent its allies would hand back, and -1 for each point of the land's infamy that would put it past 50.
  So a war that only stands still is worth ending to both sides after a year where hardly any land is held, and after two where about a tenth of a country's people is.
  Until 2027-01-02 it was -40 and two years, and the stalled war goal alone: the side that holds the land it came for has an occupied goal, not a
  stalled one, so it never wished for an end before the third year. Each of the two has to agree, and the game wears both down from the twelfth month, so few wars got there.
  The commoner reason that no armistice comes is that neither holds a state of the other outside its capital (`docs/testing/cease-fire-playtest.md`).
- **The log.** `TE_CFL wish` in debug.log, every three months and for each of the two that began a war: the wish, `block=` (what stops the offer, a sum the
  header of `common/scripted_effects/te_cease_fire_log_effects.txt` spells out) and what the wish is made of.
- **An AI offers an AI only what it would accept** (`te_cfl_ai_would_offer` weighs the same wish from both chairs). `NAI` has
  `DIPLO_PROPOSAL_LIKELY_NON_ACCEPTED_COOLDOWN_MONTHS = 120`, which by its comment keeps an AI from repeating for ten years an offer it expected to be
  refused. A player is asked whatever the answer may be.

## The line

**One number for both countries, 0 to 100** (`te_cfl_tension`), written on both together (`te_cfl_mirror_tension`), stepped by
one of the two (`te_cfl_lead`) in its monthly pulse, at most 3 a month toward `te_cfl_target`. It starts at 50.

| Term | Points |
|---|---|
| Base | 40 |
| Relations | relations / -4, from -25 to +25 |
| Rivalry | +15 |
| Opposed governments | +10 |
| Divided people | +10 |
| Fortifications | +10 for each side |
| UN peacekeepers in either country | -20 |
| Years | -2 a year, to -20 |

So two rivals at -60 stand at 70 in the first year and 50 in the tenth, and two indifferent neighbors at 40 and 20.

- **The truce is an ordinary one, five years**, and doesn't renew itself. In its last year, or after it, either side can offer to extend it (`te_cfl.7`): the
  side that holds land wants the time, and the AI side that means to take it back refuses.
- **Incidents** (`te_cfl_incident`): a chance of Tension / 8 percent a month, at least 240 days apart, on each side in turn.
  Shots Across the Line (`te_cfl.3`), and for a divided people Families on Both Sides (`te_cfl.5`).
- **At 60 or more, and from 24 months, an incident is a pretext** (`te_cfl.3.c`): the truce ends at no price and a play for a
  claimed state opens, at the play's own infamy. This is the only way the AI breaks a truce (`te_cfl_ai_would_break`: 1.5
  times the army of the other side and its protector together, no truce with that protector, solvent). Only who vanilla lets
  open the play can use it or the button (`te_cfl_can_demand`), so a puppet can't, nor can
  a country in a truce with the other side's protector.
- **Breaking a line frees the victim's allies** (Jake, 2026-12-25). `te_cfl_break` also ends every truce between the breaker and the
  members of the victim's organization for defense, before the play opens, since an organization asks no member that has one with the
  attacker (`te_io_callable`) and the armistice gave one to all who fought. A truce such a member had from another war ends with it.
  The AI counts half of those members' armies before it breaks a line (`te_cfl_ai_army_needed`), as they may stay out, and half of any country's that has
  an alliance, a defensive pact or a guarantee with the victim.
- **An armistice that cost a side more people than it brought** counts as half a defeat for a one-party leader (`te_ops_land_given_up`).
- **At 20 or less for 60 months in all**, the line is an ordinary border.
- **`je_te_cease_fire_line`** shows it and holds the buttons, which the AI presses too: Offer to Extend the Truce, Fortify the
  Line / Stand Down, Offer to Recognize the Line, Ask for the Other Half, and Break the Cease-Fire (players only, from 24
  months, while a truce stands). One offer a year for the pair.
- **Land taken** (`te_cfl_held` on the state) pays 20% less tax and feels turmoil 20% more while the line lasts. That is what
  recognition buys off. A state that merged with land the taker had before (`te_cfl_mixed`) is spared.
- **One line a country.** A new one shelves the old: the border and the claims stay, the entry goes, and the other side is told. The offer warns of it. But a
  line that divides a people stays when the new one wouldn't (`te_cfl_keeps_older_line`): that armistice brings the land, the claims and the truce, and no line
  (`te_cfl_sign_without_line`).
- **Land given to a subject** still counts as held (`te_cfl_subject_holds_land`), for the line and for the settlement, though it pays full tax.
- **Fortify covers all our own land**, since the engine gives an army defense by country and not by state.
  It needs somebody to dig in against: an army across the line, its protector's with it, of a quarter of ours or more (`te_cfl_worth_fortifying`).

## Two governments, one people

`te_cfl_divided` is true where the two share a primary culture.

- **A rival government** (`te_cfl.2`, `te_cfl_set_up_government`): the side that took more land can make a puppet of the part that is the
  loser's people's homeland, if 250,000 live there, vanilla lets it have a puppet (a minor power or higher, not unrecognized, nobody's subject)
  and it isn't of that people itself. It keeps the
  rest, and gets back half the infamy of the land it hands over (`te_cfl_government_infamy`, by its share of the people taken). The line moves to run between the two halves. The old country keeps its claims, and the new one
  claims the old one's capital.
- **The protector stays in it.** While a half made this way (`te_cfl_set_up`) is a subject, the free half can ask its protector to give it up
  (`te_cfl.12`): the halves join and the protector is owed an obligation. The protector also hears when the truce is broken. The AI agrees at amicable relations, to be rid of a
  restless subject (liberty desire 50), or in default.
- **Every other half** is reunited the way any nation is, through Voluntary Union or Reunify the Nation, with their limits.

## How it ends

| Ending | What happens |
|---|---|
| Recognized (`te_cfl.10`) | claims across the line go, the side that took more people pays 0.5% of its GDP (at most 2% of the other's), ten years' truce |
| The halves join | one country, by `te_cfl.12` or through Irredentism |
| Five quiet years in all, or nothing held and nobody divided | an ordinary border |
| War between the two, by any route | the line ends, and both are told (`te_cfl_war_notice`) |

A revolution's winner inherits the variables. `te_cfl_repair_after_civil_war` (`te_civil_war_on_won`) points the other side's record at
it and removes the timed locks, and its own pulse brings the entry back.

## For another script

`te_cfl_open_line = { A = <country> B = <country> }` opens a line between two countries at peace, with the entry, the bar and the
truce. It moves no land and no claims. Setting `te_cfl_set_up` on a puppet half lets the other half ask its protector for it. The 1946 companion's own lines (China, Korea, Palestine, Kashmir, Vietnam) stay as
they are for now: each could keep its events up to the armistice, call this once, and drop its own truce upkeep. Those are
where most divided countries of the Cold War come from, since a civil war or a war of independence can't end by the action.

A demilitarized zone that can be violated is left out (owner, December 18).

## What the adversarial reviews changed (2026-12-25)

Three reviewers in turn, each new to the design. What held up:

- **Land trades between the two signers only**, at the full infamy instead of a cheaper one, and never against a UN order. The
  first draft was a cheap way to take land, allies' included.
- **Tension comes from relations, rivalry, fortifications and time.** The first draft ran on its own events. Several of those,
  and a truce that renewed itself for ever, are gone.
- **A way back to war that isn't free**: 24 months at least, and the play's own infamy.
- **Reunification stays with Irredentism.** Only a half that a protector set up can be asked for here.
- **The offer shows** each state and the infamy, the AI weighs both, and the protector's army too. Allies get a truce.
- **A rival government** takes only the loser's homelands, and only a country that vanilla lets have a puppet can set one up.
- **Every late answer is checked again**, since a popup can stand for three months.

What was rejected:

- *Use vanilla's stalemate ending as the start of a line.* It enforces the war goals and hands back the rest, so nothing is left
  to divide.
- *`end_play` and a state's `controller` are unproven.* Vanilla uses both (the Texan war, the Russian Civil War). Each has a
  self-check.
- *Drop Fortify, or limit it to the line.* It is the one cost and choice between crises, and the engine has no army defense by state.
- *Let every ally ratify.* A veto for each would mean no armistice in a large war. They get their land and a truce. (The owner has
  since given a say to allies of the signer's rank or higher that have war goals of their own.)

## What the search for edge cases changed (2027-01-01)

By reading the script and the base game's files, at the owner's request. Fixed: allies and overlords without a say, an AI that ignored who was winning, a third country's
war goal voided by someone else's armistice, a divided people's line lost to a small border war, infamy paid twice, and five smaller ones. Left as they are:

- *Two wars at once, each ended by its own armistice*: the order in which they are signed decides which line stands. Rare, and the offer says it.
- *A play against a puppet* names its overlord as the target (seen in game), so the overlord signs. Only the signers trade land, so an armistice leaves the
  puppet's own states with it.
- *The 1946 companion's own lines* keep their own rules.

## Before switching it on

1. Play through `docs/testing/cease-fire-playtest.md`.
2. Run `scripts/run_audits.py` with the switch at `always = yes`: the text audits skip what sits behind `always = no`.
3. Write the player guide's part: the war chapter gets "Ending a war with an armistice" (the offer, what each side keeps, the
   infamy, the truce and its extension, Tension 60 and 20, the endings, the rival government), and the reference its
   diplomatic action.
4. Translate what has changed since #3122 (`i18n/README.md`).
5. Give the journal entry an icon of its own; it borrows vanilla's `event_map.dds`.
