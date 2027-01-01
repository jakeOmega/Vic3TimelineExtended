# The Frontier AI Race: play-test

The race for a controllable superintelligence (`docs/systems/mod_systems/frontier_ai.md`). Switched off for the next release (2026-12-25), so set it to `always = yes` on a scratch copy to test (`te_fai_on`). Test it in a save with AI Agents or a game moved there by console. Ordinary play covers the rest.

## Look for

| # | Check | How | Wrong if |
|---|---|---|---|
| 1 | The entry appears and its modifiers apply | Hold AI Agents and wait two months | No entry, or Frontier Systems missing from the country's modifiers though capability is above 0 |
| 2 | The world's figures fall as well as rise | Annex or lower the leader, then wait a month | Followers go on reading the old leader's capability |
| 3 | Computer countries end their crises | Observe ten years with several at capability 70 or more; `effect set_variable = { name = te_fai_spread value = 60 }` on one | Any `te_fai_spread` older than three years |
| 4 | Computer countries sign accords, and not all of them | The same run: count treaties with an AI Safety Accord | None in ten years, or nearly every pair |
| 5 | Leaving an accord keeps Race closed | Sign one, withdraw, press Race in the next six months | Race can be pressed, or stays closed after seven |
| 6 | A revolution's winner keeps the figures | Let one win in a country with a program | Capability, control or a superintelligence's use is reset |
| 7 | Switching off cleans up | Load a running game with `te_fai_on` off (or its rule disabled, once that is back) | The entry or a `te_fai_*` variable is left after a month |
| 8 | Espionage counts | Run Industrial Espionage to its second phase against a leader | `te_fai_spy_lead` is missing on us, or stays after the operation ends |
| 9 | An activation left open closes by itself | At capability 100 open the decision from the button twice and activate in one window; open it again in another save and lower `te_fai_cap` to 94 | A second window stays and its choice does nothing |
| 10 | An Advantage ends with its holder | `te_fai_use` at 2 and `te_fai_w_advantage_months` at 180, then annex the holder and wait a month | `te_fai_w_advantage_months` is still set |

## Numbers to judge

First proposals, from a Python twin of the count and never from a game: years from AI Agents to capability 100 (about 14 racing, 19 balanced, 25 safe, for the leader), how many computer countries lose control in a century, and what the 25% research speed of A National Advantage does to the last era.
