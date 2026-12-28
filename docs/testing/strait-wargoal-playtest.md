# Seize Strait war goal play-test checklist

What the next play-test should look at in the Seize Strait war goal (`te_seize_strait`, 2026-11-07). In-game checks do
not gate a merge (CLAUDE.md, "In-game checks: self-checks and the play-test list"): a PR lands on the offline gate and
adds what only the game can show here. Each PR adds its own section, newest last, and a fixed item is struck through
with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **A quick case.** Start in 1836 as Spain (Britain holds Gibraltar as a one-province state) or as Siam or Johore
  (Britain holds Singapore as a three-province state in Malaya); Siak holds the Sumatran shore of Malacca as part of
  North Sumatra. Open a play against the owner and look for Seize Strait among the goals.
- **Logs.** Read `debug.log`, not `error.log`. Each enforcement writes one `TE_SELF_CHECK OK|BROKEN te_seize_strait`
  line with `shores=before->after` (the shore provinces the holder owns in the strait's state region),
  `holder_pop=before->after target_pop=before->after` for that region and `ai=0|1`. A goal whose state changed hands
  first (an annexation ran before it) writes `TE_SEIZE_STRAIT skipped` instead.

## Self-checks

| Line | OK means | If BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN te_seize_strait` | The holder owns more of the strait's shore than before the transfer. Owning land in the region isn't enough: Spain at Gibraltar and Johore or Siam at Singapore already do. | If the map shows the shore moved, `set_owner_of_provinces` takes effect after the effect block: move the after-reading to a day later. If nothing moved, `debug.log` has a script error on `te_seize_strait_shores`, or a `this = p:xHEX.state` test is false for a province the state holds. |

## First release (2026-11-07)

| Check | Expect | If it fails |
|---|---|---|
| **AI.** In an observer run, grep `TE_SELF_CHECK OK te_seize_strait` for `ai=1`. | Whether the AI ever uses it. It has no weight of its own. | Never by 2000 is acceptable; record it. |

## Enforcement by occupation (2026-12-25)

| Check | Expect | If it fails |
|---|---|---|
| **Holding the state enforces the goal mid-war.** Occupy at least half of the target state in a war with a Seize Strait goal. | The goal's enforcement bar fills (20 weeks), then `TE_SELF_CHECK OK te_seize_strait` in `debug.log` while the war goes on, and the shore changes hands once. No base-game goal is both `custom` and `no_mirror`, so nobody has seen the engine do it. | The bar never shows: the engine doesn't enforce a `custom` goal by occupation. Try `method = territorial`, and correct the player guide's "Seizing a strait". |

## Readings

**2026-11-09: the first enforcement read OK.** A 1.15 game, August 1872 (launch of 17:34, `debug.log`):

```
TE_SELF_CHECK OK te_seize_strait holder=Singapore ai=0 shores=0->1 holder_pop=0->59588 target_pop=596306->536274 date=August 25, 1872
```

- **Self-check and Transfer.** One shore province changed hands (`shores=0->1`) and the rest of the state stayed with its owner, who kept 536,274 people in the region: `set_owner_of_provinces` takes effect inside the effect block, so the after-reading needs no delay.
- **People.** 59,588 of the region's 596,306 went with the one province, 10.0%; the two sides sum to 444 fewer than before (0.07%). The holder had nobody in the region before, so the engine does split a state's pops when provinces leave it. Which strait and state region this was the line doesn't say, so the share can't yet be set against the region's province count; the next reading should note the state from the map or a save, and the buildings.
- **AI.** `ai=0` is right: the owner was playing Singapore (owner, 2026-11-09), so `is_ai` reads correctly in the line. The AI row is still open.
