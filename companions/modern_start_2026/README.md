# 2026 start (companion mod): phase 0

A separate mod, switched on in the playset **after** Vic3TimelineExtended. It will open the campaign on January 1, 2026. So
far it is a test on the 1836 map, not a start to play:

- `common/defines/zz_te_modern_start_defines.txt` moves the date.
- `common/history/power_blocs` and `treaties` stand in for the EU and NATO: France leads a trade league with one currency
  over Belgium, the Netherlands and Sardinia, and the United States and Britain have defense treaties with its members.
- `common/on_actions/zz_te_modern_start_on_actions.txt` gives the bloc fiat money, has the members adopt the currency in
  February, and writes `TE_SELF_CHECK` lines named `modern_start_*` to `debug.log`: three as the campaign opens, one in
  February and three in April 2026.

`tools/` holds copies of the 1946 start's tools with their paths changed. Their dates, limits and tables are still those of
1946, and most need `data/`, which phase 1 starts. [docs/economy_trial.md](docs/economy_trial.md) has the first results
of the economy model.
