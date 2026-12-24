# Proxy and asymmetric warfare play-test checklist

`docs/systems/mod_systems/proxy_war.md`. Nothing here can be seen until `te_proxy_war_on` is set to `always = yes`
(`common/scripted_triggers/te_proxy_war_triggers.txt`), so this list waits for that. In-game checks do not gate a merge.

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
