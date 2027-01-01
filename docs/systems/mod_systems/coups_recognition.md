# Coups and Recognition

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

**The switch.** `te_coup_on` (`common/scripted_triggers/te_coups_triggers.txt`) turns the whole system on, and is `always = no`:
merged off on 2026-12-25. With it off nothing starts, neither action shows, and
no country gets a variable. A save that ran with it on loses its refusals within days (their `requirement_to_maintain`) and
the modifier within two months. The numbers are in `common/script_values/te_coups_values.txt`. Play-test list:
`docs/testing/coups-recognition-playtest.md`.

**What it adds to what exists.** Two things: reasons for the base game's own coup to begin, and what other countries make of a
government that came by force.

| Question | Who answers it | What this adds |
|---|---|---|
| Who can seize power, how the attempt goes, who rules after | the base game: loyalty under 25, Coup Strength against Coup Resistance, `je_ip4_coup` and its events. The leader of the commander's group takes office in a republic; under most monarchies the group takes the government and the monarch stays | nothing |
| Why a commander moves | the base game's `character_has_valid_reason_for_coup`: a law being enacted that the commander dislikes, a failed petition, a failed negotiation, two characters' traits | the army's own reasons |
| A coup paid from abroad | the base game's Orchestrate Coup; the mod's Regime Change, which only pushed a coup already under way | a fully operational Regime Change is a reason |
| A rival with troops in a one-party state | [One-Party Leadership](one_party_leadership.md) starts the base game's coup | nothing; its open plot holds ours off (`coup_event_active`) |
| A movement strong enough to fight | the base game's civil war; [Rebellions](rebellions.md) below it | both are reasons for the army to act first. A movement never gets a second way to rise |
| Whether other countries accept the new rulers | nobody | the refusal |
| Two governments of one people | [Cease-Fire Lines](cease_fire_lines.md): the line, the claims, reunification | third countries can refuse either half |

## The army's reasons

`te_coup_monthly` rolls `te_coup_chance`, 5% a month for each reason and 15% at most, in a country where a commander passes the base
game's own tests (`te_coup_commander`, from `ip4_coup.1`) and the base game's waits have passed (`te_coup_may_start`: five years
after a coup, no election pending, no coup open).

| Reason | Read from |
|---|---|
| A lost war, for five years, unless a new government has followed. A war that the new government loses itself counts | the base game's `recently_lost_war`, set only on a country that lost a war goal; `te_coup_war_old` marks one that was an earlier government's |
| A revolution halfway to breaking out, not of the commander's own group | `any_civil_war`, `civil_war_progress` |
| Two years of campaigning by force against a rebellion that still goes on, not counting an earlier government's | Rebellions' `te_reb_campaign_months`, `te_reb_uses_force`; `te_coup_campaign_old` |
| Default | `in_default` |
| Foreign money | `te_coup_paid`, renewed monthly by a fully operational Regime Change (`covert_warfare_effects.txt`) |

`te_coup_begin` hands the strongest such commander to the base game's `create_coup_from_character`, as One-Party Leadership does,
and `te_coup.1` stands for the base game's opening event: it names the reason and gives the same two answers. Everything after that
is the base game's.

- **A government isn't blamed for what it inherits.** `te_rec_open` marks the last lost war as an earlier government's until the next
  one (`te_coup_lost_war`, on `on_lost_war`), and rests the campaign for two years. A Regime Change calls it for the government it
  brings in (`te_occ_note_regime_change`): the war that installed it isn't its own.
- **A revolution's winner starts afresh** (`te_civil_war_on_won`): the old government's coup variables go, the base game's five-year
  wait included, since nothing shows that an inherited timed variable runs out. `recently_lost_war` stays, because the base game's
  journal entries read it.
- **Low legitimacy and low pay are not reasons.** Legitimacy is already most of Coup Resistance, so it would count twice. A wage
  slider would let a player order a coup, which gives a free law and 50 legitimacy.
- **The entry may give another reason.** `je_ip4_coup` says "personal ambitions", or names a law being enacted that the commander
  also dislikes, since its text knows only the base game's reasons. `te_coup.1` names ours.
- **The rebellion does count twice**, a little: A Long Campaign already costs up to 12 legitimacy. It is kept because an army that
  turns on its government over a war it is losing (May 1958) is where this candidate came from.

## Refusing a new government

**Silence accepts.** Nobody has to do anything when a government falls somewhere.

- **Refuse the New Government** (`te_rec_refuse_action`): a one-sided pact, 25 influence before the rank's factor. Open against a government in question (`te_rec_in_question`): new within five years (`te_rec_new`), or one half of a people
  divided by a cease-fire line. A subject can't refuse, nor an overlord its own subject, and a refusal ends when
  either comes about. Nor can a country that the target already owes an obligation. Refusing wears relations down to -19 and no further:
  poor relations (-20) are a cause of their own, for the AI's refusal and for its answer.
- **What makes a government new** (`te_rec_open`): the base game's coup (known by its modifier, so events that stage one count), a
  won revolution, a won secession, a Regime Change won in war (owner, 2027-01-01; whoever installed it can't refuse it, nobody else is
  bound). A coup that leaves the same ruler in office counts only if it ended the vote, whatever
  the laws: the base game seats a new one only in some republics, a corporate state, a colonial administration or a regency. The ruler
  before and after tells (`te_rec_ruler_before`); for a coup over within a month, those laws do. A second coup while the first one's
  modifier still runs counts too, except within a year of the first.
- **What it costs the refused government**: legitimacy, once a month from one place (`te_rec_refresh`, `te_rec_points`). 3 for a
  great power, 2 for a major power, 1 for anyone else and 3 for all of those together, 10 at most. A half whose government isn't
  new loses 5 at most, since a division can last for decades. Coup Resistance follows legitimacy by itself, 1 for every 10.
- **Ask to Be Accepted** (`te_rec_ask_action`): after a year the refused government can ask, once a year for each country, and owes
  an obligation if it is accepted. That is what refusing pays. Washington accepted Obregón in 1923 on such terms.
- **It ends** when the refuser lifts it, when the government is five years old, when the line goes, when the refused country owes
  the refuser an obligation by any road, or when the refuser becomes a subject or the refused its subject. Every ending is final for that government or that cease-fire line (`te_rec_settled`, cleared once neither is in question), so nobody collects twice and
  nobody toggles. The pact has no forced first year, because a forced pact ignores its requirements. Whoever paid for the coup, by
  Regime Change or Orchestrate Coup, can't refuse its government either (`te_rec_sponsors`, noted while the coup runs).
- **An election ends nothing by itself.** The base game calls one three months after a coup wherever people still vote. What counts
  is a vote that is gone (`te_rec_vote_gone`) and comes back.

**The AI** refuses above 0 on `te_rec_wish` and lifts below -12: base -35, a hostile attitude or poor relations +20, a council republic against anything
else +25, it came by force and nobody votes there while we vote (a single-party state doesn't count) +20, it holds our investors' property unpaid +25, we stand by the other half +45,
cordial relations -40, same power bloc -30. It wants 100 influence in hand, and one below a major power refuses only where it is on bad terms. So any two causes
are enough and one isn't. An AI government under 50 legitimacy asks a great or major power that it isn't hostile to. An AI that is
asked agrees with two causes against it and refuses with three, or when it stands by the other half.

**Not to be confused with** the base game's recognized and unrecognized countries (a rank), Spain's refusal to recognize its former
colonies (`modifier_not_recognized_by_spain`), the UN's `un_unrecognized_government` (a companion mod's mark that bars membership), or the
Cease-Fire Lines' Offer to Recognize the Line. The texts say "refuse" and "accept" for that reason.

## For another script

`te_rec_open = yes`, in the scope of a country whose government a script has just replaced, opens it to refusal for five years and
clears who settled with the last one. The 1946 companion's nine takeovers would each call it, and its "Recognizing the Junta"
(`te_amer46.25`) could then go. The four divided peoples need Cease-Fire Lines' own hook first.

## Left out

- Recognizing rebels in the middle of a war, governments in exile, UN seats, a halt to trade: each belongs to a system that exists.
- A reward for accepting first: every coup would be a race to click.
- A civil war from a failed coup (Spain, 1936): script can't start a civil war where no movement is organizing one.

## Before switching it on

1. **The army half does next to nothing yet**: one coup in twenty game years over two test games. A country with a reason seldom has a
   commander who may act, so `te_coup_chance` isn't what holds it back; see `docs/testing/coups-recognition-playtest.md`, Seen so far.
2. Play through `docs/testing/coups-recognition-playtest.md`.
3. Two causes read systems with switches of their own: the rebellion (`te_reb_on`) and the divided people (`te_cease_fire_on`). If
   either stays off, take its line out of `concept_te_army_coup_desc` or `concept_te_new_government_desc`.
4. Run `scripts/run_audits.py` with the switch at `always = yes`: the text audits skip what sits behind `always = no`.
5. The player guide: a paragraph in the politics chapter (the army's reasons), one in the diplomacy chapter (refusing a government,
   what it costs, the obligation), and the two actions in the reference.
6. Translate what has changed since #3122 (`i18n/README.md`).
7. Icons of their own for the two actions, which borrow two of the mod's.
8. Take `shown_in_encyclopedia = no` off the two concepts (`test_hidden_while_off.py`).
