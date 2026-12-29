# Proxy and asymmetric warfare play-test checklist

`docs/systems/mod_systems/proxy_war.md`. Switched off for the next release (2026-12-25), so set it to `always = yes` on a scratch copy to test (`te_proxy_war_on`).
In-game checks do not gate a merge.

## Self-checks

Each logs once a game to `debug.log`.

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `px_pact_on_rebels` | a backer's first month arming a revolutionary or secessionist country | the arms pact still stands a month after it was made | (logged as `px_pact_stands`) | see the next row |
| `px_pact_stands` | a backer's first month finds its pact gone with the war still on | never logged OK | the engine refused or dropped the pact | keep the record alone and drop the pact, as `decol_iw_arming` does |
| `ins_province_read` | the first country with 95% of its land held by enemies | script reads who controls a state's provinces in a war | no state counts as occupied, so there is no Resistance at all | count every state as held by the share of the country that is (`enemy_occupation`), by the enemy with the largest army |

## To look at

1. **The settlement.** Arm a client for some months and let its war end: relations rise once, the capital state carries the
   leftover arms once, and the pact is gone. Two settlements would mean the pact's end and the monthly pulse both ran.
2. **What the AI does.** In an unattended run, count the arms pacts standing each decade. A few at a time is the aim. Many
   small backers, or none in fifty years, means the AI's tests need tuning.
3. **A client's revolution.** Arm a government in a civil war and let the rebels win: the backer's record ends, and the winner
   keeps no Foreign Arms after two months.
   **Rebels armed, then a civil war**: the backer's pact on the government is gone, the backer is asked `te_px.1` within two
   months, and arming the uprising keeps the months already paid. A rebellion that ends any other way leaves its arms once.
4. **Bitter Peace.** Take a state whose own Resistance is 40 or more. Within a month it should
   carry Bitter Peace. If it doesn't, the marks were lost when the state changed hands; the fallback is to mark the state region.
5. **After a civil war**, no state of the winner carries Bitter Peace.
6. **The switch, turned off mid-war**: both entries and all their modifiers are gone within a month.
7. **What the AI chooses.** Over a few occupations in an unattended run, count the postures. All of one kind means the
   tests need tuning.
8. **The map** (2026-12-25), once in a war with an occupation: Resistance draws the same on the occupied country's page, the
   occupier's and in the Map Room, and the amber stripes leave a country within a month of its last backer stopping.

**The client is asked** (2026-12-28). Seen the same day: Brazil refused (-10), the Riograndense Republic, facing a stronger army, agreed (+40) and had the pact within six days. Still to see, once: in a player's own civil war, `te_px.6` asks before any arms come.

**Resistance to Occupation, after the owner's look** (2026-12-28), once, as an occupier: the bar's hover lists the reasons and their sum is the change at the next month; the bar's fill matches the figure in the text within a week of the month's turn; the day after a peace the strain modifier is gone and the page says so, then closes within four days.

**Resistance by state** (2026-12-29), in one staged war with land on both sides of a front:

1. **Relief.** Seen 2026-12-29: Prussia's money reached the Netherlands, whose costs rose and whose occupied states' standard of living rose by about 0.3 in ten weeks.
   Still to see: the occupier billed from the first month.
2. **The peace.** A state taken from 60 carries Bitter Peace, asks for a garrison and has `te_ins_taken` within a month (`TE_INS taken` in `debug.log`). One taken at 0 asks for half the garrison.
3. **The military police** go home once taken states have garrisons, and none is left when the order is withdrawn.
4. **Rifles.** A country with Private Actors that keeps land where guerrillas were armed: crime rises, and an armed organization there gains strength, once.
5. **A world war**: the month's tick with several countries occupied isn't noticeably slower.
6. **What the AI picks** among the five postures, and whether it ever raises military police or arms guerrillas.

**Wars of independence, merged** (2026-12-29), once, as a great power that condemned colonialism, with the switch on:

1. "Send them arms" makes the Send Arms pact. The rebels hold Foreign Arms once (not twice), and the Colonial Empire page counts one backer.
2. Arm a colony's rebellion with Arm the Rebels, and let the colony declare: the old pact is gone, we are asked about the war, and the months carry over.
3. As the empire, retake a state of the rebels: its Resistance appears, and the rebels have no People's War modifier. After winning, the state
   carries Bitter Peace from 40, asks for a garrison, and doesn't rebel.
