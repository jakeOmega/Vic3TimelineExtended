# Grand Monuments: archaeology, play-test checklist

What the next play-test should look at for the buried sites and the dig (spec
`docs/superpowers/archive/specs/2026-10-14-grand-monument-archaeology-design.md`, issue #939, and the rework
`docs/superpowers/archive/specs/2026-10-16-grand-monument-archaeology-rework-design.md`: innovation the only cost, sized digs, the sites' events,
foreign digs by treaty). In-game checks do not gate a merge
(CLAUDE.md, "In-game checks: self-checks and the play-test list"): the PR landed on the offline gate and this is what only the
game can show. A fixed item is struck through with the commit that fixed it.

## How to run

- **Deploy** per CLAUDE.md, "Play-testing unmerged work" (or from `main`).
- **Start a game in 1836** with the Grand Monuments rule on. The sites are seeded by the first monthly pulse, so wait one month
  (or press option a of `event te_debug_monuments.7`).
- **Logs.** Read `debug.log`, not `error.log`; grep `TE_MONUMENTS` and `TE_SELF_CHECK`.
- **Console.** `event te_debug_monuments.7` is the archaeology harness: a seeds the sites and turns up every one still buried; b
  digs the grandest site we may dig by the best method we have; c takes our digs to 99% and runs the pass (they finish); d runs the
  pass and logs the sites that have moved on. Vic3 has no `effect` command.

## Self-checks

Logged once at the start of a game, after the seeding. Nothing logged means the premise was absent (the system is off, or the
site did not seed).

| Line | Means | If BROKEN, take the fallback |
|---|---|---|
| `TE_SELF_CHECK OK/BROKEN archaeology_site_region` **OK 2026-12-14** (the QA harness, fixture 42805681379f_sda90a2cd, run 20261215T023949Z: a site's stored state region finds its states; OK in all 10 runs that read it, 6 fixtures since 2026-12-11) | A site's stored state region (`gm_tr_origin_region`, saved from `s:STATE_X` and stored from the saved scope) still finds its states, so a site can be listed, found and dug. | Store the region from a state in it, as the trophies do: `s:X = { random_scope_state = { save_scope_as = … } }` and `value = scope:….state_region` (`gm_state_tr_make_trophy`). |

## The dig

| Check | Expect | If it fails |
|---|---|---|
| **Lose the ground.** Cede or lose the state mid-dig. | The dig suspends; the new owner with the technology sees the site open, with the progress kept. | |
## Digging abroad

| Check | Expect | If it fails |
|---|---|---|
| **Concession.** As Britain with Romanticism, draft an Excavation Concession with the Ottomans. | Only Ottoman states with a site open to Britain can be picked (Mosul for Nineveh). Britain pays 75 influence. A day after it is signed, Nineveh is in Britain's Archaeological Expeditions with "Abroad, by an Excavation Concession" and launch buttons, and *The Scholars Know Where to Look* fires for Britain. | No state to pick: `gm_arch_state_offers_site`. Not listed: `gm_arch_state_conceded_to` (the treaty read). |
| **Partage.** Dig it, debug c. | Half the levels (5 of 10) stand in Mosul as the Ottomans' monument; a 5-level piece stands in London as Britain's trophy, counting for 3. Britain gets *Our Expedition Returns*; an Ottoman player *A Foreign Expedition Finishes*. The Ottomans may claim the piece with Return Cultural Property. | No trophy: `gm_arch_partage`. The piece not named for its part: `gm_tr_share`. |
| **Change of heart.** Withdraw from the treaty mid-dig. | The dig suspends with its progress; the Ottomans can take it up. | |

## The AI

| Check | Expect | If it fails |
|---|---|---|
| **An AI that digs.** Observe a great power for twenty years. | It opens a dig now and then (not at war, not in default), never more than two at a time, and a finished one stands as a monument. | An AI with five digs: the cap. An AI that never digs: `gm_arch_ai_may_dig` or the list. |

## Known limits

- A split state is dug by any of its owners, or anyone holding an article on a part of it; the first to launch holds it. An open site's row does not name its state (several countries may hold parts of it).
- No console harness signs a treaty: test digging abroad through the treaty screen.

## Harness run, 2026-11-11 (1.15.1)

Run through `python3 -m game_qa` on a fresh 1836 game; figures and run folders in `docs/testing/game-qa-results-2026-11-11.md`.

`archaeology_site_region` OK on the first monthly pass.

## Historical Only, the third Grand Monuments setting (2026-12-08)

The owner, 2026-12-08: "Historical only grand monument rule (can't build more, archeology still happens)". The
setting keeps the system on (`gm_system_enabled`) and stops new ones (`gm_new_monuments_allowed`): the site's
`possible`, and `gm_com_can_offer`, which every opportunity reads.

| Check | Expect | Fail if |
|---|---|---|
| **No offers.** Play twenty years through a war's end and a ruler's death. | No opportunity event offers a monument (war memorial, mausoleum, jubilee or historical one). | Any offer fires. |
| **Switched mid-game.** From Enabled with a site half built, switch to Historical Only. | The site stays and can be dedicated, but can't be expanded or a new one placed. | The site vanishes, or keeps growing. |
