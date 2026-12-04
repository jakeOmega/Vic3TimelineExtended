# Irredentism: an overlord's say over its subject, in-game checks

**Added 2026-12-04** with the fix for the play-test note on Oregon ("it was Oregon being annexed by the North American Union"): a demand on another country's subject now goes to its overlord (`irredentism.14`), and an irredentist's play against such a subject asks the overlord whether to stand by it (`irredentism.15`). The offline gate (`test_irredentism_overlord_say.py`, the audits) holds the wiring; the system is in `docs/systems/mod_systems/irredentism.md`. These checks don't gate a merge (CLAUDE.md § "In-game checks"); the play-test before a release works through them.

Both events read scopes their senders save, so reach them through the real path, not the console: as an overlord with a dominion or protectorate that holds a homeland state of a neighbor's culture, claimed by that neighbor, after the neighbor has `decolonization`. A quick setup: a 1970s save of the owner's Byzantium game (`logothesion of the romans_1976_11_16.v3`, copied first as `te_qa_copy_*`), where Byzantium's dominion Oregon holds Washington and part of Idaho beside the North American Union.

## Checks

| Check | How to reach it | Expected | If not |
|---|---|---|---|
| **A Demand on [Subject]** reaches the overlord (`irredentism.14`, popup) | Have the neighbor take The Diaspora Calls' option C against our subject (or fire `irredentism.1` as the neighbor with the console and take C). | Five days later the window opens on our country, with the picture, and names the neighbor, our subject and the state. The neighbor's option C tooltip named us as the one who answers. Our subject gets no `irredentism.2`. | No window: the trigger failed; read `scope:target_country`'s overlord and whether either side joined a play in the five days. A window on the subject: `.2`'s trigger lost `irr_demand_goes_to_overlord`. |
| Allowing cedes the state | Take option A. | The subject cedes the state (a state transfer treaty, or directly for its capital or last state); relations with the neighbor +10; the subject and the neighbor each get Cession Allowed. When it is the subject's last state, option A said the subject would cease to exist, and it does. | |
| Forbidding has its price and brings the play | Take option B. | Relations with the neighbor −20; the subject shows Cession to Kin Forbidden (more liberty desire, decaying over five years); the neighbor opens a Return State play against the subject; both get Cession Forbidden. A day later [Neighbor] Moves Against [Subject] arrives (`irredentism.15`, below) for a dominion or protectorate. | No play: `create_diplomatic_play` from the neighbor's scope failed against a subject; try `target_country` = us for a subject without its own foreign policy. |
| Answering late lapses cleanly | Leave the window open, and in those three months have the subject freed or the state change hands. | Either option shows "The demand has lapsed" and does nothing. | |
| **[Neighbor] Moves Against [Subject]** (`irredentism.15`, popup) | Let the neighbor open any play against our dominion or protectorate (or forbid a cession, above, which opens one). | A day after the play opens, the window opens on our country naming both. Nothing arrives for a puppet or colony, whose play vanilla hands to us. | No window: the hook's trigger failed; check that the neighbor has `decolonization` and claims a homeland of its culture in the subject. |
| Standing by joins the play | Take option A. | We appear on the subject's side of the play, and the play's panel lists us; if it ends in war we are in it. `debug.log` has the self-check line below. | |
| Staying out leaves the play as it was | Take option B, or let the window time out. | We stay out; relations with the neighbor +10. | |

## Self-checks

| Line in `debug.log` | What it reads | If BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN irr_overlord_backs_subject` (once a game, a day after an overlord stood by its subject in `irredentism.15`, while the play still runs) | Whether `add_target_backers` put the overlord in its subject's play. Vanilla uses the effect on a player in the Roman Republic events; nobody has seen it take a country with no interest in the play's region. | Make option A tell the player to join from the play's panel, and drop the effect. |
