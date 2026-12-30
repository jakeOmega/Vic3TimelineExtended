# Rebellions on January 1, 2026

The main mod's [Rebellions](../../../docs/systems/mod_systems/rebellions.md) lets a political movement hold ground in a state. The start
opens nine that were being fought on that day. They are in `common/scripted_effects/te_modern_start_rebellions.txt`, begin on January 11
and need the main mod's Rebellions to be on (`te_reb_on`).

## Which ones

The rule: more than 1,000 people killed in 2025 on Wikipedia's
[list of ongoing armed conflicts](https://en.wikipedia.org/wiki/List_of_ongoing_armed_conflicts), rebels who aren't a country in this
start, and a movement and a state region that fit them.

| Country | Rebels | Movement | Seat | Ground Held |
|---|---|---|---|---|
| Myanmar | Karen National Union and allies | Karen minority | Tenasserim | 45 |
| Myanmar | armed groups of Shan State | Shan minority | Shan States | 45 |
| Pakistan | Pakistani Taliban | Sunni | Pashtunistan | 30 |
| Somalia | al-Shabaab | Sunni | Somaliland | 50 |
| Mali | JNIM | Sunni | Eastern Mali | 45 |
| Burkina Faso | JNIM | Sunni | Volta | 50 |
| Nigeria | Boko Haram and the Islamic State's West Africa Province | Sunni | Bornu | 30 |
| Ethiopia | Fano | cultural majority | Gonder | 40 |
| Colombia | ELN and FARC dissidents | socialist | Cauca | 30 |

**Ground Held is an estimate for every row**: roughly 50 where the rebels hold or besiege much of the countryside, 45 where they hold large parts, 30
where they strike and withdraw. Pakistan is on the edge of the rule: the list puts it among the conflicts above 1,000, with 985 for 2025.

The movements are the game's kinds, the nearest that may fight, and they say more than they should. A Sunni
movement stands for everyone who wants religious law, not for those who take up arms, and its name shows the faith and not the group.

## Left out

- **A country already:** the RSF, M23, the Houthis, the Kurds of Syria, Arakan, the Wa, Somaliland and Libya's rival government.
- **The game can't carry them:** the Kachin are a tenth of their state and about 2 percent of Myanmar, so their movement would disband. Baloch, Oromo
  and Nuer are primary cultures of their countries here, so no minority's movement can stand for them. Niger's war is in its capital's state, where no
  rebellion may start. Cameroon's Anglophones have no culture of their own.
- **Under 1,000 killed:** Mozambique (824), Papua, the Philippines, India and Thailand.
- **No political movement:** the gangs of Haiti, Ecuador and Mexico.

## How they are kept going

Political movements begin this start without activism, which moves by at most a hundredth a week: in the July 2026 save of the twenty-fourth test game one of 685
had reached 0.6. The main mod sends a rebellion home when its movement has been under 0.4 for six months, so all nine would be over by July.

- Each opens with 32 hundredths of activism pushed by the rebellion itself (`te_reb_act_event`), which fades by 3 a year.
- Until 2028 the months of calm don't add up, so none of them ends for lack of anger. That goes for a player's country as well, so Relief can't
  end one before 2028. **Beating one stays possible**, after a year: Ground Held of 10 or less for three months.
- From 2028 the main mod's rules hold alone.

The main mod's own rebellions wait for the same activism, so few others should start in 2026.

## To watch in the first game

`TE_SELF_CHECK modern_start_rebellions` in February. By December: how many of the nine still stand, whether Ground Held moves far from the table,
and what the AI pays for its answers in Somalia, Mali and Burkina Faso, whose budgets are small.
