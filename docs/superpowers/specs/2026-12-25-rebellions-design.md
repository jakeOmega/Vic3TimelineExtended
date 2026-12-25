# Rebellions inside a country: design

Status: built, switched off. The rules and figures as built are in `docs/systems/mod_systems/rebellions.md`; this file holds why.

## The gap

Vanilla has two states: peace with turmoil, or a revolution or secession that starts at once as a war between two armies. Most risings since 1836 were neither. They lasted years in part of a country, and what mattered was how the government answered. The 1946 companion found this four times over and stood in for it each time with events and a counter: Greece, Malaya, Kenya and Kashmir. Two finds from the same list fold in: a country's patience with a far-off campaign, and rebels with camps across a border.

## Decisions

- **One record on a state, not on a country.** A country can have several at once, and a state can change owner while it burns.
- **Conditions only.** Turmoil, acceptance, poverty, legitimacy, ground and leftover arms. No dates and no list of places.
- **The army is not moved.** The Army's Reach is read from its size. A player's armies stay free for wars, and the bill pays for the campaign.
- **Four answers with one trade.** Force works now and feeds the rising later (Bitterness). Reform works slowly and removes the reason. None is best everywhere: the Army's Reach decides what force is worth.
- **No lock on changing the answer.** Guarded Villages take ten months to build and as long to empty, and Bitterness moves by the month, so switching back and forth gains nothing.
- **Talks are a chance, always shown,** and not a threshold.
- **An open war reuses the mod's war of independence**, which already solved how rebels open a war (`te_colonial_war_play.txt`). Colonies go straight to it.
- **A rebel victory is not a game over.** The player plays on as the new government.
- **The text names a cause and never a people**, as Political Violence's does.
- **Beside Political Violence:** that system is about small groups in a country at peace, this one about ground held by armed men. Neither reads the other. Both read the arms a war leaves behind.

## The 1946 scripts

They stay as they are for now. Greece, Malaya and Kenya could each start with `te_reb_start` and an answer, keep their own events and read `te_reb_strength` in place of their counters. American help to Greece is Help the Government, and Yugoslavia's closing of the border is its camps ending. Algeria ends in its own settlement of French politics, and Kashmir is a war between two states, so both are harder.

## Left out

- A leader character for the rebels, and armies assigned to a rebellion.
- War Weariness for a helper's own soldiers abroad.
- Rebels who hold ground on both sides of a border as one rebellion.

## Player guide text, for the day the switch goes on

For `docs/player_guide/06-politics.md`, after political violence, with a line in `17-reference.md` for each figure it lists.

> ### Rebellions
>
> A rebellion is an armed rising in part of your country that is not yet a war. It starts where people have the most against you: turmoil, poverty, poor acceptance and a government with low legitimacy. The capital is safe from it. Each rebellion has a cause (self-rule, land or power) and a Strength from 0 to 100, shown in the Rebellion journal entry.
>
> You answer each one separately. **Garrison** is free and does little. **Sweeps** work fast where your army is large for the people it has to watch, and leave Bitterness that feeds the rebellion later. **Guarded Villages** are the strongest answer, cost twice as much and take ten months to build. **Reform** is slow, costs authority, and turns Bitterness into goodwill. You can offer talks at any time. They are likelier to succeed while Strength and Bitterness are low.
>
> Watch War Weariness as well. Force raises it, faster when the fighting is overseas, and it costs legitimacy. Rivals can back the rebels and hostile neighbors can shelter their camps, so sealing the border may be worth its price. A friend can help you in the same way.
>
> At 40 Strength a rebellion spreads to a neighboring state. At 80 for three months the rebels hold the countryside, and you must give in, fight an open war or make one last effort. If you lose a war against rebels who want self-rule, they become independent. If you lose to rebels who want land or power, they become your government and you play on.
