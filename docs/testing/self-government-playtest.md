# The road to self-government: what a game must show

The system is off (`te_sg_on`, `common/scripted_triggers/te_self_government_triggers.txt`). Set it to `always = yes` in a test copy. Design: `docs/superpowers/specs/2026-12-25-self-government-design.md`.

**The game wanted:** a 1946 start to January 1970, or an 1836 game past the Decolonization technology by thirty years, with the AI playing every empire. `grep TE_SG debug.log` gives each promise, each independence and each broken word, with dates.

| Read | Good | If not |
|---|---|---|
| How many territories each empire promised, and when | the liberal empires have promised nearly all within ten years | `te_sg_ai_pressed`, `te_sg_ai_interval` |
| When they left | mostly 10 years after the promise; no empire gone within two years | `te_sg_ai_month`'s lengths |
| Britain's and France's stability bar | falls or holds, with no wave of declarations while promises run | the exemption in `colonial_state_acceptance_weighs` |
| Illiberal empires | no `TE_SG` line; wars and collapses as before | `te_sg_ai_takes_road` |
| `TE_SG broken` | rare | the AI's weights in `te_self_government.2` |
| Rebellions, with `te_reb_on` too | fewer in promised lands, not none | `te_sg_calm_step` and `te_sg_promised_modifier`, one figure in two places |

**To stage** (2027-01-01's fixes, none seen in a game): give away the state that holds a promise over several states, and the rest keep their date; free a promised subject early, take it back, and no old date returns.

**Played twice** from 1946 to January 1956 (2026-12-25), no crash. The first game showed Britain promising nothing for six years and France freeing twelve colonies by 1955; both rules were changed. In the second, with the changes, 62 promises (Britain 36, France 16), no gap over eight months until May 1953, and no colony free before 1956. By September 1955 Britain had 10 of 49 colonies left without a date and France 7 of 34. Outposts got dates too (the Canal Zone, Gibraltar, Hong Kong, a base in Tokyo), which the AI no longer gives: unplayed. No game has yet reached the days the promises fall due on ten-year roads.

**At the screen, as Britain, fifteen minutes:** promise one territory and one subject, look at the row's hover, put one day off, refuse another, and load the save with the switch off.

**Only the game can say:** whether `add_progress` moves the stability bar from an option; whether the renewed movement and subject modifiers stay single (their tooltips must show one line); whether a revolution's winner keeps the promises.

## Text for the player guide, when the switch goes on

> **Promising a date.** The Release decision on a territory or a colonial subject can also promise it independence in 5, 10 or 15 years. While the promise stands, the territory doesn't declare independence and its people are calmer. In the last five years it governs itself and no longer drags on our stability. A longer road gives the new country a better start. On the day we can put it off once, or refuse. A broken promise costs 10 stability, and nobody believes another for five years. A member of the United Nations can also place a territory under trusteeship for ten years, which can't be undone.
