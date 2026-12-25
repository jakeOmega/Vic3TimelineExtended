# One-Party Leadership

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## One-Party Leadership (`te_ops_on`)

Who really rules a Single-Party State: the leader's backing in the party, the army and the police, a rival with a following, plots, purges, and rule by one or by several. Built 2026-12-25, never seen in game; the checks are in `docs/testing/one-party-playtest.md`. It is the counterpart of the [Legislature](legislature.md), which exists only where there are elections to a chamber (`te_holds_elections` leaves Single-Party State out).

- **The switch.** `te_ops_on` (`common/scripted_triggers/te_one_party_triggers.txt`) is `always = no`. Off, the entry never opens and each on-action stops at its trigger, so no country gets a variable, a modifier or an event. An entry that a session with it on left behind closes itself. The text audits skip what an `always = no` hides, so run them with it on after a change.
- **Who has it.** `te_ops_applies`: Single-Party State or a variant, no monarchy law, not a revolution, not decentralized. No date, technology or game rule.
- **Names.** "Shared Leadership" and not "Collective Leadership", which is already the government name of a Single-Party State under Collective Governance.
- **The pillars** `te_ops_party`, `te_ops_army` and `te_ops_police` (0 to 100, on the country) step up to 2 a month toward a target. The targets' terms are the `te_ops_t_*` values; the bars' hovers list them with their figures, so change both together. Hold on Power (`te_ops_hold`) is 40% party, 30% army, 30% police.
- **What it gives.** A point of legitimacy for every 5 points from 50, up to 10 either way, through the entry's scaling modifiers.
- **Whose pillars they are.** The leader carries `te_ops_leads`. A month in which the ruler has no mark means that someone came to power by a road that isn't ours (a coup, a resignation, a revolution, another event), and the pillars start again at 50. `te_ops_awaiting` holds that off while an election or a death is being settled.
- **The rival** (`te_ops_rival`) leads a group in government or holds a command and belongs to one. Commanders and the Armed Forces' leader stand on the army; anyone else on the party, or 40% of the time on the police where there is a Home Affairs institution. The rival's pillar loses 25, or 10 while they hold a high office (`te_ops_placated`, five years).
- **Plots** (`te_one_party.1`): 0.5% a month for each point of Hold on Power below 45, up to 10%, halved for a placated rival and again under Shared Leadership. Each answer rolls that pillar's own backing, from 5 to 95. After one, nothing happens for two years (`te_ops_quiet`).
- **Styles** (`te_ops_style`): 0 party rule, 1 Shared Leadership, 2 Personal Rule, which needs a Hold on Power of 60 and ends with the leader. A change locks the style for five years.
- **Elections.** Every uncrowned Single-Party State has a `presidential_elective` transfer of power, under which the game seats the leader of the group with the most clout when a campaign ends. Two days later the hidden `.8` puts the leader back at a Hold on Power of 40 or more (`te_ops_congress_keeps`), and otherwise asks whether the vote stands (`.6`). Without this a one-party ruler can lose the office to a change in clout.
- **Deaths.** The hidden `.9` runs three days after the leader dies and sends `.7`: the ruler the game seated, the rival, or Shared Leadership. The next leader starts at 30 after Personal Rule, 45 after party rule and 55 under Shared Leadership.
- **The AI** presses the same buttons (`ai_chance`) and weighs a plot's three calls by their odds. Leaders with harsh traits purge more readily.

### A scenario with its own succession

A start date that scripts who follows a leader sets `te_ops_own_succession` on the country before the leader dies and removes it once its heir is seated. `.9` then asks nothing, and the pillars start again at 50 for whoever rules when `te_ops_awaiting` runs out, 30 days after the death.

For the 1946 companion's Soviet scripts, which stay as they are, turning `te_ops_on` on would need:

- `te_ecw.79` picks Stalin's heir four days after the death, so the Soviet Union sets `te_ops_own_succession` at the start and removes it in that event's `after`.
- The monthly script that keeps Stalin in office must not undo a plot that the player lost. It should stop once the ruler carries `te_ops_leads` and is not Stalin. After that, the congress rule does the same work and the script can go.
- Later, the choice of heirs could become a variant of `.7` with the companion's named candidates, and Beria's fall a plot with him as the rival.

### The player guide

The guide says nothing about it while the switch is off. When it goes on, this goes into `docs/player_guide/06-politics.md`, beside the elected chamber, and the two concepts into `17-reference.md` if their peers are there:

> **The Party Leadership.** In a Single-Party State without a monarch, the leader needs backing in the party, the army and the police. The journal entry shows each from 0 to 100. Together they make up Hold on Power, which gives or takes up to 10 legitimacy. Legitimacy, popularity and years in office win over the party, the Armed Forces' approval wins over the army, and Home Affairs wins over the police. Sooner or later a rival appears and takes 25 from one of the three. You can buy the rival off with a high office, purge them, or wait. Below 45 a plot may come, and you choose which of the three to call on: its backing is your chance of winning. Below 40 at an election, the party may drop the leader. Shared Leadership makes plots rarer and successions calm but costs authority. Personal Rule gives authority and leaves a mess behind when the leader dies.
