# Resistance by state, in a game: three staged wars, then a peace

Run on a build with `te_reb_on` and `te_proxy_war_on` on and `te_occ_on` off. Great Britain, 1836. Give the four setups at `start`:

    P=docs/testing/probes/resistance_game_2026_12_29
    --setup rg_wars=$P/rg_wars.txt --setup rg_list=$P/rg_list.txt --setup rg_choose=$P/rg_choose.txt --setup rg_peace=$P/rg_peace.txt

1. **Load.** `error.log`: no line names `05_zz_te_garrison.txt`, `te_resistance`, `te_ins_` or `decree_te_arm_guerrillas`.
2. `run-setup rg_wars`. Prussia attacks Denmark, Russia the Ottoman Empire, France Spain. `advance 30`, `run-setup rg_list`; repeat until two of the
   three have states with `te_ins_s` (up to 240 days).
3. **The page.** `tag` to an occupied country, open its journal entry: picture of the list of states, a hover on one row, the bar's hover, the Help page.
   Then the same as an occupier: the five buttons and one button's hover. No raw keys, no empty boxes.
4. `run-setup rg_choose`, `rg_list`, `advance 65`, `rg_list`. Expect: France's states move down and hold `te_ins_relief_modifier`, `welfare` 0.3 higher,
   and `sol` up; Spain's `fixed_expenses` up by about what France pays (France's page says how much); Russia's infamy up by at most 1 a month;
   `decree` over 0 for the Ottoman Empire and Spain, `te_ins_rifles` appearing; military police above 0 for whoever has garrisons.
5. `run-setup rg_peace`, `advance 35`, `rg_list`. Expect: the wars over, the entries and the strain gone, `te_ins_taken` on each state that changed hands
   (`TE_INS taken` in `debug.log`), Bitter Peace where it was 40 or more, garrisons rising.
6. **Speed.** Days a minute before step 2 and in step 4.
7. `selfchecks`, then the log triage.
