# Irredentism: an overlord's say over its subject, in-game checks

**Added 2026-12-04** with the fix for the play-test note on Oregon ("it was Oregon being annexed by the North American Union"), and reworked the same day after the review of PR #2354. A subject still answers a demand for its state (`irredentism.2`), and a cession it agrees to goes to its overlord for consent (`irredentism.14`). An irredentist's play against another country's subject asks the overlord whether to stand by it (`irredentism.15`). The offline gate (`test_irredentism_overlord_say.py`, the audits) holds the wiring; the system is in `docs/systems/mod_systems/irredentism.md`. These checks don't gate a merge (CLAUDE.md § "In-game checks"); the play-test before a release works through them.

The events read scopes their senders save, so reach them through the real path, not the console: as an overlord with a dominion or protectorate that holds a homeland state of a neighbor's culture, claimed by that neighbor, after the neighbor has `decolonization`. A quick setup: a 1970s save of the owner's Byzantium game (`logothesion of the romans_1976_11_16.v3`, copied first as `te_qa_copy_*`), where Byzantium's dominion Oregon holds Washington and part of Idaho beside the North American Union. To read `.2` as the subject, switch to playing Oregon on a copy (the console's `play` command, if this version has it).

## Checks

| Check | How to reach it | Expected | If not |
|---|---|---|---|
| A play against a puppet opens at all | Have the subject be a puppet or colony, then refuse (`.2.a`) or forbid (`.14.b`). | Either a Return State play exists against the puppet (or against us in its place), or nothing opens. Record which. | Nothing opens: `create_diplomatic_play` with a puppet as `target_country` is refused (the old `.2.a` too); try `target_country` = the overlord, and change the tooltips that promise a play. |
| **A demand on our own subject** comes back to us (`irredentism.17`, #2358, added 2026-12-18; rare in play, and its premise is unseen in game) | As an overlord with a subject that holds a claimed, populated homeland state of ours, take The Diaspora Calls' option C against it and have the subject refuse. | A day later [Subject] Refuses to Cede [State] opens on our country, and no diplomatic play opens. | No window: read `irr_demand_from_own_overlord` on the subject. If a play can in fact be opened against one's own subject by hand, the premise of #2358 (vanilla opens none between an overlord and its subject) is wrong; the new path still works, and the owner decides whether to keep it. |
| An Opportunity for Union offers only what the action allows (#2358; a wrong pick shows nothing in the log) | When `irredentism.3` fires, read whom it names. | Never another country's subject, nor a country of our rank or above. | It names one: read `irr_union_offer_target` for that country; ROOT there must be the proposer. |

## Self-checks

| Line in `debug.log` | What it reads | If BROKEN |
|---|---|---|
| `TE_SELF_CHECK OK\|BROKEN irr_overlord_backs_subject` (once a game, a day after an overlord stood by its subject in `irredentism.15`, while the play still runs and is not a war; not for an overlord that was already an undecided party, or allied with, in a bloc with or under truce with the initiator) | Whether `add_target_backers` put the overlord among the target's allies in that play (`any_scope_target_ally`). Vanilla uses the effect on a player in the Roman Republic events; nobody has seen it take a country with no interest in the play's region. | Make option A tell the player to join from the play's panel, and drop the effect. |

## A World Court ruling against our subject (#2357)

The same rule for the World Court (`un_court.2` to the subject, `un_court.4` to its overlord; `test_un_court_overlord_say.py`). The popup, the names and the cession are built from pieces already seen in play, so only the part a player and the log would both miss is listed.

| Check | How to reach it | Expected | If not |
|---|---|---|---|
| A forbidden cession opens the mandate against the subject | As the overlord of a subject that lost a binding World Court case and chose to abide, take "Our subject's land is not the court's to give away." Then look at the claimant's row for a military mandate over the region. | The row targets the subject and no longer asks for the case of 60. The overlord, not the subject, carries International Court Defied. | The row still asks for the case: the two `un_court_defied_*` variables did not land on the subject from the overlord's option; read them on the subject. |
