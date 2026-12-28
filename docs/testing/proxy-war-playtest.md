# Proxy and asymmetric warfare play-test checklist

`docs/systems/mod_systems/proxy_war.md`. Switched off for the next release (2026-12-25), so set it to `always = yes` on a scratch copy to test (`te_proxy_war_on`).
In-game checks do not gate a merge.

## Self-checks

Each logs once a game to `debug.log`.

| Self-check | When it logs | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `px_pact_on_rebels` | a backer's first month arming a revolutionary or secessionist country | the arms pact still stands a month after it was made | (logged as `px_pact_stands`) | see the next row |
| `px_pact_stands` | a backer's first month finds its pact gone with the war still on | never logged OK | the engine refused or dropped the pact | keep the record alone and drop the pact, as `decol_iw_arming` does |

## To look at

1. **The settlement.** Arm a client for some months and let its war end: relations rise once, the capital state carries the
   leftover arms once, and the pact is gone. Two settlements would mean the pact's end and the monthly pulse both ran.
2. **What the AI does.** In an unattended run, count the arms pacts standing each decade. A few at a time is the aim. Many
   small backers, or none in fifty years, means the AI's tests need tuning.
3. **A client's revolution.** Arm a government in a civil war and let the rebels win: the backer's record ends, and the winner
   keeps no Foreign Arms after two months.
   **Rebels armed, then a civil war**: the backer's pact on the government is gone, the backer is asked `te_px.1` within two
   months, and arming the uprising keeps the months already paid. A rebellion that ends any other way leaves its arms once.
4. **Bitter Peace.** As an occupier facing Resistance of 40 or more, take a state in the peace. Within a month it should
   carry Bitter Peace. If it doesn't, the marks were lost when the state changed hands; the fallback is to mark the state region.
5. **After a civil war**, no state of the winner carries Bitter Peace.
6. **The switch, turned off mid-war**: both entries and all their modifiers are gone within a month.
7. **What the AI chooses.** Over a few occupations in an unattended run, count the postures. All of one kind means the
   tests need tuning.
8. **The map** (2026-12-25), once in a war with an occupation: Resistance draws the same on the occupied country's page, the
   occupier's and in the Map Room, and the amber stripes leave a country within a month of its last backer stopping.

**The client is asked** (2026-12-28). Seen the same day: Brazil refused (-10), the Riograndense Republic, facing a stronger army, agreed (+40) and had the pact within six days. Still to see, once: in a player's own civil war, `te_px.6` asks before any arms come.

**Resistance to Occupation, after the owner's look** (2026-12-28), once, as an occupier: the bar's hover lists the reasons and their sum is the change at the next month; the bar's fill matches the figure in the text within a week of the month's turn; the day after a peace the strain modifier is gone and the page says so, then closes within four days.
