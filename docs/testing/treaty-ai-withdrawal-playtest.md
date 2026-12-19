# AI withdrawal from costly treaty lines: play-test checklist

What only the game can show of the AI's yearly withdrawal from aid, swap and lender lines (Treaties 2, 2026-12-18;
`docs/systems/mod_systems/treaties.md` § "AI Withdrawal From Costly Lines"). Only checks that could fail without the
player or the log showing it are listed (CLAUDE.md, "Keep the lists short"). Read `debug.log`, not `error.log`.

## Self-checks

| Line | Expect | If BROKEN or never logged |
|---|---|---|
| `TE_SELF_CHECK OK treaty_ai_withdraw` | Once a game, `lines_after` below `lines_before`. | BROKEN: `withdraw` from an event left the treaty standing; read whether `te_peg.2`'s Break the Peg ends its treaty, and if not, switch both to a `non_fulfillment` the yearly pulse arms. Never logged in a game that ran past 1900: read the `TE_TREATY_AI withdraw` lines below. |

## What the AI does

| Check | Expect | If it fails |
|---|---|---|
| **How often.** Count `TE_TREATY_AI withdraw` lines in a game run to at least 1950, and with `scripts/analysis/save_world_report.py` or the § A7 scan, the oldest AI-held aid, swap and lender lines in a late save. | Some withdrawals each decade once aid spreads; no AI-only line held for more than a few decades past its need; not a wave of withdrawals in one year. | None: the score never reaches 50 (raise `te_tw_need_met_weight`). A wave, or aid ending within a few years of signing everywhere: raise `te_tw_withdraw_threshold`. |
| **Nothing it shouldn't.** For a few logged withdrawals, look at what the treaty held. | No alliance or defensive pact lost; the donor had no strong reason to stay (an ally, a bloc member still in need). | A treaty with articles the donor valued: raise `te_tw_received_keep_weight`'s magnitude. |
