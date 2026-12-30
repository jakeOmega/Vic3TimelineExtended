# Can script send goods to a country at war?

One game on the laptop, about 25 minutes: Great Britain, February 1836, and two countries at war that the first setup
finds. It settles what
Lend-Lease with real goods rests on, before that is built:

1. Does `create_treaty` sign a `goods_transfer` in mid-game with a country at war, and do the goods arrive?
2. Can one effect end such a treaty and sign a larger one (a pulse changing the size)?
3. Is an order over the market's cap refused, or signed and cut?
4. Does `quantity` take a variable or a script value, or only a literal?
5. Whose budget gets the money for the goods sold, the sender's or the receiver's?

Only the base game's article is used, so any installed build of the mod will do and nothing is deployed.

**Before:** the coordinator's word that the laptop is ours, no game open, nobody using it, the wall charger in, Steam signed in, 6 GB
of RAM free and nothing else running in WSL. Read `.claude/skills/game-qa/SKILL.md` first. A `held`, or a refusal that the reply's
`next` does not settle: stop and report. Other projects' saves are neither loaded, copied, renamed nor deleted, and `prune` isn't run.

## Prepare (no game)

    P=docs/testing/probes/lend_lease_2026_12_30
    cp -r $P/variant /mnt/c/vic3te-data/variants/ll_probe
    python3 -m game_qa doctor

## Run

    python3 -m game_qa start --permission "<his words>" --owner-confirmed-busy --slow-load 3 --unresponsive-s 120 --capture \
      --save te_qa_copy_laptoptrial_20261223 --add-mod 'C:\vic3te-data\variants\ll_probe' \
      --setup ll_prep=$P/ll_prep.txt --setup ll_look=$P/ll_look.txt --setup ll_sign=$P/ll_sign.txt --setup ll_resign=$P/ll_resign.txt
    python3 -m game_qa enter-game

1. `run-setup ll_prep`. The log names clients A and B, the two largest countries at war that Britain could trade with. No `client A` line:
   stop here and report. `advance 2`, `run-setup ll_look`: A must read `war=1`. One client is enough; without B, skip what needs it.
2. `run-setup ll_sign`, `run-setup ll_look`, `advance 14`, `run-setup ll_look`.
   Wanted: `treaty to <A> quantity=20`, and `by_treaty=20` after the 14 days. No treaty for 5000 of ammunition, or a smaller one, answers 3.
   `it holds the mark` and the donor's influence say whether a second article signs beside the goods and gives back their cost.
3. `view panel:budget`, then `crop --settle --label donor_budget`. Hover the line for treaties or goods and crop its tooltip:
   does Britain show an expense for the rifles, an income, or both?
4. `tag <A's tag>`, the same view and crop (`client_budget`), then `tag GBR`.
5. `run-setup ll_resign`, `advance 14`, `run-setup ll_look`. Wanted: one small arms treaty with A, for 40, and `by_treaty=40`.
6. `console "event te_qa_ll_1.1"`, `console "event te_qa_ll_2.1"`, `advance 7`, `run-setup ll_look`. Wanted: 15 of ammunition and 15 of
   artillery to B. Anything else means only a literal works.
7. Send every `TE_QA_LL` line of `debug.log`, and every `error.log` line that names `te_qa_ll`, `create_treaty` or `goods_transfer`.
8. `stop`. Remove the variant folder.

## Results

**First run, 2026-12-30** (main of the laptop's install): stopped at step 1. Mexico and Texas, the clients then named, were at peace in this save.
It did show that **`can_create_treaty` rejects a `goods` input at load** (`Unexpected token: goods`, then `PostValidate of trigger
'can_create_treaty' returned false`), where `create_treaty` takes the same lines without an error. The setups no longer ask it.

**Second run, 2026-12-30** (8e1446c6; Spain and Brazil, both at war throughout). Every question answered:

1. Yes. All four treaties signed and the goods arrived.
2. Yes. A treaty for 20 was ended and one for 40 signed in one effect.
3. Neither. 5,000 ammunition signed and arrived over a cap of 0: script has to keep to the caps itself.
4. Both work: `quantity = var:x` and a script value. (`can_create_treaty` rejects both.)
5. The sender's, both ways. It buys at home and is paid the client's price: 40 small arms cost Britain 2.34K a week and brought 1.64K. The client's
   budget shows nothing.

A second article signs beside the goods. Each treaty took 15 influence from Britain, where the article costs 10. With the donor's cash at 0,
the largest treaty once delivered nothing, and `treaty_imports` showed it.
