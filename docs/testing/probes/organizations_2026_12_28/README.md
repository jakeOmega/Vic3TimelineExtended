# International Organizations: does an answered call bring the member in, and does a start's organization hold?

One launch, about 20 minutes, Great Britain in January 1836. Not run yet. It answers two questions:

1. **Does a member that answered a call fight in the war the play becomes?** That it joins the victim's side of the play is
   known (`te_io_backers`, OK in three games of 2026-12-25).
2. **Do the four additions for a start date's own organizations work** (`organizations.md`, "Organizations a Start Date Has")?

**Before:** the owner's word for this launch, no other game open, and this branch (or a `main` that holds it) deployed. Read
`.claude/skills/game-qa/SKILL.md` first. The game rule has to be on, which `--switch-rule` does in a copy of the fresh save.

## Run

    P=docs/testing/probes/organizations_2026_12_28
    python3 -m game_qa start --permission "<his words>" --as GBR \
      --switch-rule te_organizations_rule=te_organizations_enabled \
      --setup org_make=$P/org_make.txt --setup org_list=$P/org_list.txt --setup org_months=$P/org_months.txt \
      --setup org_attack=$P/org_attack.txt --setup org_side=$P/org_side.txt
    python3 -m game_qa enter-game
    python3 -m game_qa run-setup org_make
    python3 -m game_qa events                        # an invitation (te_io_events.1) here is a fault
    python3 -m game_qa advance 2
    python3 -m game_qa run-setup org_list
    python3 -m game_qa run-setup org_months
    python3 -m game_qa run-setup org_attack
    python3 -m game_qa events ; python3 -m game_qa pick 0 te_io_events.2     # Britain stands with Belgium
    python3 -m game_qa advance 2
    python3 -m game_qa run-setup org_side
    python3 -m game_qa selfchecks
    python3 -m game_qa advance 120                   # until the play is a war, or Russia has backed down
    python3 -m game_qa run-setup org_side
    python3 -m game_qa stop

While the game is paused after `org_list`, open the window from the Nation tab and take a picture of the NATO page.

## Read

Search **every** `debug.log` generation of the run for `TE_QA_IO` and `te_io_backers`.

| Line | Right | Otherwise |
|---|---|---|
| `TE_SELF_CHECK ... te_io_backers` | OK | BROKEN: `add_target_backers` refuses it; the fallback is in `organizations-playtest.md` |
| `side with_victim=` | Every member that answered, Britain with them | The answer costs and gives nothing |
| `war against_attacker=` after the war starts | The same countries | They leave the play before the war |
| `before` and `after`, `organization=901` (NATO) | Seven members both times, `price=50` for each, France and Britain too | The fixed price or the hold fails |
| `after`, 903 to 905 | Sweden and Belgium in all three councils; Denmark, seated later, gone from at least one | Denmark in all three too: the review didn't run, and the hold is unproven |
| The page | "NATO", for the countries its charter names, founded in 1820 by France; the tooltips say 50 influence and 1850 | |

If nobody but Britain answers, the first question is answered for Britain alone. Russia's own standing with a member (an
alliance, a truce) takes that member out of the call, so read `te_io_callable` before calling a silence a fault.
