# The Frontier AI Race

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Purpose and the Switch

**What it is:** artificial intelligence as a risk, and the choice between racing for the most capable system and
keeping it under control. It fills the place the era 13 design reserved for superintelligence. Design, with the choices
made for the owner: [`2026-12-24-frontier-ai-risk-design.md`](../../superpowers/specs/2026-12-24-frontier-ai-risk-design.md).
Not yet tried in the game.

**Off for now.** `te_fai_on` (`common/scripted_triggers/te_fai_triggers.txt`) is `always = no`. The journal entry, the
monthly count and the laws' lines all read it, and `te_fai_monthly` clears a country's variables when it goes off. To
switch it on for players: set it to `yes`, add a game rule and have `te_fai_on` read that, add
`disable_evaluation` on the rule to `je_frontier_ai` (it has none now, because a pruned inactive record never comes
back), merge the player guide text, and work through the in-game checks.

**Files:** `te_fai_*` in `common/` (`scripted_triggers`, `script_values`, `scripted_effects`, `on_actions`,
`static_modifiers`, `scripted_buttons`, `scripted_progress_bars`, `customizable_localization`, `game_concepts`),
`common/journal_entries/je_frontier_ai.txt` and `test_te_fai.py`. Every variable is listed at the head of
`te_fai_effects.txt`.

## The Monthly Count

- **Who:** any country with AI Agents that isn't decentralized or a running revolution (`te_fai_runs`). Rebels are left
  out so that their fresh zeros don't beat the nation's figures if they win.
- **The world's figures** (`te_fai_world_update`, global pulse): the most Software Industry levels, the best capability,
  the best control, the best capability among major powers and greater, and the leader. Country pulses fall on different
  days, so a maximum raised inside them would never fall.
- **Capability** (`te_fai_cap`) rises by 0.6 × compute × the posture's effort × the law × catch-up. The ceiling is 40
  until Artificial General Intelligence and 100 after.
- **Control** (`te_fai_ctl`) rises by the same with its own effort, law and catch-up, times 0.5 + capability ÷ 100. It
  stops at capability + 5. A ceiling only stops a rise; it never takes away what a country has.
- **Compute** is 0.3 + 0.7 × our Software Industry levels ÷ the most any country has.
- **Alarm** rises by (gap − 10) ÷ 10 a month and fades by 2, or 4 under Safety First and Pause.

The figures are in `te_fai_values.txt`. `test_te_fai.py` runs a Python twin of the count on them and holds the design's
order: Race reaches a usable system first, Balanced about a year later, Safety First last and with no gap.

## Postures and Pressures

Race, Balanced, Safety First and Pause are the entry's four buttons. A player changes posture at will. A computer
country's count picks one (`te_fai_ai_posture`), at most once a year except that a gap of 25 or an alarm of 50 sends it
to Safety First at once.

The entry declares four scaling modifiers, so nothing adds or removes one: Frontier Systems (at capability ÷ 100),
Falling Behind (from 10 to 50 points behind the best major or great power), Alarm over AI (at alarm ÷ 100) and AI
Research Paused. Falling Behind is the pressure to race, and alarm is the pressure to slow down.
