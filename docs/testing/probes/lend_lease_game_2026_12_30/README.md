# Lend-Lease and Send Arms in play

One game on the laptop, about 35 minutes: Great Britain, February 1836. A country at war is made a belligerent of the world war, so that the real
code runs: `te_ll_sign`, `te_px_arm`, the shipments, the monthly pass, the end. Not deployed: `build_variant.py` writes a variant folder that turns
the installed mod into this branch, with the World War rule read as on.

Before it: what `../lend_lease_2026_12_30/README.md` says under **Before**.

## Prepare (no game)

    D=docs/testing/probes/lend_lease_game_2026_12_30
    python3 $D/build_variant.py "<the installed mod folder>" /mnt/c/vic3te-data/variants/ll_game
    python3 -m game_qa doctor

## Run

    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --capture \
      --save te_qa_copy_laptoptrial_20261223 --add-mod 'C:\vic3te-data\variants\ll_game' \
      --setup ll2_start=$D/ll2_start.txt --setup ll2_look=$D/ll2_look.txt --setup ll2_peace=$D/ll2_peace.txt
    python3 -m game_qa enter-game

1. Load errors: every `error.log` line naming `te_ll`, `te_sh`, `te_px`, `135_lend_lease`, `te_lend_lease`, `te_arms_shipment`, `ww_lend_lease` or
   `ww_stop_lend_lease`. If the game doesn't finish loading, stop and report.
2. `run-setup ll2_look`, `run-setup ll2_start`, `advance 4`, `run-setup ll2_look`. Wanted: a Lend-Lease agreement, `TE_SH signed` lines to both
   clients, each amount about a third of what the client uses (`used`) or less, each treaty holding the mark.
3. `view panel:diplomatic_overview` or the country's treaties, a picture of the Lend-Lease agreement and one of a shipment, each hovered if it can be:
   does the text read right, with no raw key or blank number? Skip what can't be opened in two tries.
4. `advance 35`, `run-setup ll2_look`. Wanted: `TE_SH handed back` for A alone, amounts still sensible, the same agreements.
5. `advance 32`, `run-setup ll2_look`. Wanted: `TE_SELF_CHECK OK arms_shipment`, and few new `TE_SH signed` lines (it doesn't flicker).
6. `run-setup ll2_peace`, `advance 35`, `run-setup ll2_look`. Wanted: no agreement, no shipments to A, those to B still there.
7. Send every `TE_QA_LL`, `TE_SH`, `TE_LL` and `TE_SELF_CHECK` line, and the `error.log` lines of step 1 again for the whole run.
8. `stop`. Remove the variant folder.

## Results

**First run (laptop, 2026-12-30, at dadcb30a).** No load errors. Nothing was signed: `can_create_treaty` is never true without a `binding_period`, and
both checks lacked one (tested live on four articles). The arms pact with Brazil itself was made. Brazil's market used 20 to 25 small arms, so a
third came to under the 10 a treaty moves; a share of 5 or more is now sent as 10. Memory peaked at 50.6 GB.

**Second run (laptop, 2026-12-30, at 41cbacf8, steps 1 to 4 and 6).** No load errors. Two days after the agreement Spain got 47 small arms and 10
artillery (a third of its use of each) and Brazil, by Send Arms, 10 small arms; each treaty held the mark, and prices fell in both markets. On
1 March Britain handed back 13,452, nothing was signed again, and the self-check said OK. Influence was 944, against 946 in the first run with the
arms pact alone. When the world war ended, the agreement and Spain's shipments ended. **So did Brazil's, which was wrong**: it was at war, used 23
small arms, and the pact stood. Two causes fit, and the log can't tell them apart: the enemy's hunt for the convoys took a 7.6 share under 5, or
the client list, empty until Brazil was added, was read before it existed. Both are changed since, and every end now logs its reason
(`TE_SH ended`). Not run in game since. The diplomacy panel listed the treaties; their text was not read. Memory peaked at 50.9 GB: make the
variant smaller before another run on the laptop.

## The fix alone

**Third run (laptop, 2026-12-30, at 2588675c on 1.9.0; steps 1 to 3 and 6, then 35 more days).** No load errors. The same three shipments were signed.
After the peace the agreement and Spain's two shipments ended; Brazil's 10 small arms went on, a month later too. The treaty text reads without raw
keys; it said the source gets back what `goods_transfer` costs, which is 15 for Britain against 10 given back, and now says 10. With OneDrive, Discord
and Spotify closed, memory went from 12.5 GB to a peak of 48.2 GB; a first try with them open passed 51 GB while loading and was stopped.
