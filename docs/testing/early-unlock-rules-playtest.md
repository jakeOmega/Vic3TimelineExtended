# Play-test: early and late unlock settings (2026-11-13)

Four game rules gained a third setting, prompted by Steam Workshop feedback: *Early Unlock* opens the system at an
earlier technology, with the parts that only make sense later kept behind their own technology; *Late Unlock* is the
system as it was and keeps the old setting name, so a save made before keeps it. Design and wiring:
`docs/systems/mod_systems/game_rules.md` § "Early and late unlock". Nothing here gates a merge; the release play-test
works through it before any early setting becomes a default.

**What the offline checks hold.** `test_rule_unlock_settings.py`: each rule's three settings and one flag each, the
defaults unchanged, no bare `has_game_rule` read of the four systems outside `te_rule_setting_triggers.txt`, the late
gates equal to what they were, the early gates, and what each early setting keeps behind the late gate. For the United Nations it also holds the
League's name (`UnitedNationsLeagueNameTest`): only `un_league_stage` picks it (through `un_ov_league_sgui`), and
outside it each name that splices it reads exactly as before; and German and Spanish keep their translation of it
(`UnitedNationsLeagueTranslationTest`).

**How to run a check.** A setting is chosen on the Game Rules screen of a new game, or changed mid-game from the screen
that changes country. "Within a week" is a journal entry's next update; "within a month" is the first monthly pulse.

## Covert Warfare

Setup: a new 1836 game with Covert Warfare on *Early Unlock*, as a great power (Prussia or Russia) that researches
Central Archives early.

5. **The AI copes.** By 1850, in the observer view, some AI great powers hold the entry, their funding is never above 2
   (the overview tooltip of a few), and some run espionage against a rival. Nothing in `error.log` names `iw_`,
   `covert_agency` or `te_covert_warfare`.
9. **Late unlock is unchanged.** A game on *Late Unlock* (or a save from before this change, which reads as it): no
   entry before Mainframe Computers or the Ministry, and funding goes to 5. *Settled offline for what the save holds
   (2026-11-15): a save names each rule's setting, not its position. The owner's Singapore campaign, begun under the
   two-setting rule, still names `covert_warfare_enabled` and `world_war_disabled` in saves written under the
   three-setting file (1947, 1958), with 241 to 249 active entries and no `iw_opened_early` anywhere. So a save from
   before keeps Late Unlock, and World War stays off where it was off.*

## World War

Setup: a new 1836 game with World War on *Early Unlock*, observed or played as Great Britain, run with the console
researching Trench Works for two or three great powers of each camp (democratic: Great Britain, France; authoritarian:
Russia, Austria, Prussia).

4a. **The war is classed at the outbreak, not when the entry closes** (review fix, 2026-11-13). Start an early war
   between two powers without Combined Arms; the console shows global `ww_last_war_early` = 1 from the launch.
   (i) Console-research Combined Arms for one belligerent during the war or its three post-war years: when its entry
   completes it holds `ww_early_war_resolved`, not `ww_entry_resolved`, and the entry is back within a month or two.
   (ii) A great power that held Combined Arms and only watched: the same. In both cases the new entry does not
   complete again three years later (it waits until no country still has `ww_peace_concluded`). Failing: a power
   with `ww_entry_resolved` after an early war, or an entry that completes twice on one war.
