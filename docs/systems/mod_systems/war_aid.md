# War Aid

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Friends of a country attacked for its own land pay part of what the war costs it, more as its credit runs out. The system is general: no
country, faith or date is named in it. The case behind it is Ukraine in the 2026 start, which ran out of money within a year of game time on
the aid its treaties brought. Every number is a first proposal; they are in `common/script_values/te_wa_values.txt`.

| Part | Where |
|---|---|
| Articles `te_war_aid` (a player's pledge), `te_war_aid_payment` (the mark) | `common/treaty_articles/136_war_aid.txt` |
| The month | `common/scripted_effects/te_wa_effects.txt`, `common/on_actions/te_wa_on_actions.txt` |
| Who may receive and give | `common/scripted_triggers/te_wa_triggers.txt` |
| Events `te_wa.1`, `te_wa.2` | `events/te_wa_events.txt` |

## How much

The defender is a country that `te_mw_defends_home` holds for: an enemy claims an incorporated state of it in a war neither it nor its side
started. Civil wars and wars of independence are out, and so is a country that claims its enemy's
capital: two governments that each mean to annex the other, as in Sudan in the 2026 start, fight a civil war as an ordinary play.

- **The gap** is what it would borrow a week without War Aid: `net_fixed_income` with the payments taken out, less what Send Arms pays it by the
  month. An organization's fund is in its budget already (`te_wa_relief_now`, which only the cap below counts). Construction isn't in it, so friends don't pay for buildings.
- **Time left** is unused credit plus gold over the gap. The credit limit is `te_credit_limit`, since `credit` wraps in a rich country.
- **The share** of the gap that is covered rises from nothing at 104 weeks to all of it at 26.
- **The cap**: all foreign money together, older treaties included, is at most 2/3 of its military spending.
- **Hope** multiplies the result: nothing at ten times its side's army strength (`te_mw_overwhelmed`) or half the country lost
  (`enemy_occupation`), all of it up to five times and a quarter. An overwhelming attack still ends quickly.

It doesn't begin for less than 5% of its military spending.

## Who pays

An AI giver's limit is 4% of its `fixed_income`, times three factors:

- **Closeness**, 0 to 100 points (`te_wa_points`):

| Tie | Points |
|---|---|
| Relations with the defender | 1 for every 2, up to 40, and -1 for every 2 below 0 |
| Alliance, defensive pact, guarantee or stationed forces, or one power bloc | 30, once |
| None of those, and a border or a shared sea coast with the attacker | up to 30, whole at relations of -30 with it and none at 0 |
| None of the first, and its defense organization fears the attacker | 15 at least |
| Relations with the attacker below 0 | 1 for every 5, up to 20 |
| It sits in an organization with the defender | 10 |
| Relations with the attacker above 0 | -1 for every 2 |

Up to 10 points (`te_wa_ties`) count for nothing and 20 or more count whole, so that slightly warm relations in many rich countries don't add up to aid.

- **Its own means**: all with a surplus or five years of credit left, nothing at two.
- **Its will**: down 10% for each year it has paid, and never under half.

Money it already sends that defender by treaty or Send Arms, and War Aid to anyone else, comes off the limit. Standing treaties are never cut.
It may not be at war with the defender, its rival, in default, or the attacker's subject, ally or bloc partner. An AI subject gives only to its
overlord. The need is shared in proportion to what each has left to give.

## The payments

Each is a treaty made by script from the base game's Money Transfer, so the AI's budget counts it, and the mark `te_war_aid_payment`, which
can't be drafted. The mark hands the defender back the 25 influence a Money Transfer costs, gives the payer 150 leverage generation over it, and
scores high enough that an AI payer doesn't leave. `te_wa_month` runs in the defender's monthly pulse and replaces a payment only when the
right sum is over 1.25 times it or under 0.8.

## Players

- **The defender** is asked once (`te_wa.1`). A yes lasts for the war, and the sums then move by themselves. A no lasts a year, and so does
  canceling a payment. A month before a friend stops, it is told.
- **The friend** is asked (`te_wa.2`) when the defender has under 52 weeks left and the player's share would be 5% of its military spending. A yes
  signs `te_war_aid`, whose sum is the most that goes out in a week. The article can be signed by hand at any size. A player never pays
  without it.
- **The attacker** is told when the aid begins and each time it has grown by half.
- The article's source is always the player's country: an AI pays what it will without one, so a draft asking it is refused.

## What it leaves behind

While it pays, a giver's relations with the attacker fall by 1 to 6 a month by its share of the whole, down to -40. When the war on the
defender's land ends, relations with each payer rise by 10 and one more for each month, up to 40, and the defender owes an obligation to each
that paid a tenth or more of the total for six months, even if it had stopped. A giver keeps one record at a time (`te_wa_for`), so paying two
defenders at once earns gratitude from the first only.

## Reading it in the log

`TE_WAR_AID month` prints once a month for each defender, aid or not: weeks left, what it borrows without the aid, what
it gets, income, spending, military spending, debt and cash. **Saved or spent:** if `borrows_without_it` stays level as `gets` grows, the AI saves the
aid. If it grows by as much, the AI spends it. `signed`, `ended`, `stopped`, `refused`, `pledged` and `over` lines name the giver or the country.
Self-check `war_aid`. Play-test list:
`docs/testing/war-aid-playtest.md`.

## Seen in game

The first 2026 game (run 36, January to December, before the fixes below) made the treaties and moved the money. Ukraine's aid began in April at 450,504 a
week and reached 1.2 million in November, from 25 countries, and its credit still fell from 102 weeks in March to 22 in November: the aid delays the
end and doesn't prevent it, as the 2/3 cap means it to. That cap set the
sum from May to October, and the friends' limits in November. Its other spending and its own income stayed level, and military spending rose from 1.2
to 2.8 million: the money went to the war. Two faults showed and are fixed: Sudan's RSF got aid in what is a civil war,
and countries with ties of a fraction of a point paid. A payment also warmed
relations while it ran, which made the payer give more; it no longer does. China paid Ukraine only for its border with Russia, its friend.

The second (run 37, all of 2026, with the fixes) made all 51 of its payments to Ukraine, from 17 countries whose ties were 23 points or more, and none to
either side in Sudan or from China. From June the givers' limits set the sum, about 950,000 a week. Ukraine's credit still ran down, from 620 weeks in
January to 6 in December: its military spending rose sevenfold while its battalions grew by a third.
