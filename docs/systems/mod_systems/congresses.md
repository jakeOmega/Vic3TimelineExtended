# Congresses: the Berlin Conference

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Berlin Conference (`te_bc_on`)

Behind its switch, off: `te_bc_on = { always = no }` in `common/scripted_triggers/te_congress_triggers.txt`. **So far it only
writes to the log.** With the switch on, the conference is worked out once as AI powers would play it and printed to `debug.log`
as `TE_BC` lines. No land, money, claim or relation changes, and there is no window, event or text. The design, with the
figures measured from saves and what is still to build, is in the owner's design document
([Berlin Conference design](https://claude.ai/artifact/BZdjecN41pv4ijnFGP61BR), which only the owner can open), with a
[mock-up of the window](https://claude.ai/artifact/EvAUCHEAWfPdJFjAZhfv2A). Not yet seen in game.

### The idea

Recognized powers meet once about Africa south of the Sahara. They trade away the scraps of land they hold inside each other's
colonies and divide up who may colonize the rest. Kingdoms there are not on the table.

### Two halves

| Prefix | What it is | Knows about Africa |
|---|---|---|
| `te_cong_` | The meeting: delegations, standing, the host, a ruling between sides, the neutral | No, so that a later congress can use it with an agenda of its own |
| `te_bc_` | The agenda: when it opens, who holds what, open regions, stakes, objections | Yes |

An agenda lists its delegations in the global list `te_cong_seats`, sets `te_cong_stake` on every country with something at
stake, and calls `te_cong_open`. For a ruling it puts the sides in `te_cong_sides`, sets `te_cong_case` on each and calls
`te_cong_rule`.

### When it opens (`te_bc_ripe`)

Recognized powers or their subjects hold land in half of the state regions, two of them in three regions or more each, and one
of those knows Civilizing Mission. Never once the United Nations is founded, which also keeps the 1946 and 2026 starts out. It can't
wait for most of Africa to be colonized: in two AI games recognized powers held 38% of the land in 1881 and 39% in 1926.

### The rule

- **Standing**, 0.5 to 6: 3 for a great power, 2 major, 1 minor, 0.5 below, plus up to 3 for the navy (`naval_power_projection`)
  against the strongest at the table.
- **Claims**: the level of Colonial Affairs (in full for a great power, three quarters, half, a quarter below) plus the navy's 0 to 3, rounded.
- **Host**: the strongest great power with no land there, else the strongest that isn't the largest holder.
- **Split region**: each colonizer's hold is the average of its shares of land, people, buildings and standing. 66.66 wins. Below that
  a protected kingdom with more land than all the colonies breaks the tie, and else it is a dispute. Only land of a power itself or of
  a colonial country can move; capitals stay.
- **Held**: the winner's sphere has a quarter of the region. With half of it, a corner held by peoples without a state passes to it.
- **Open region**: peoples without a state hold half and nobody a quarter. Delegations with claims bid in rounds, one region each, for
  the nearest (3 for a foothold, 1 for each neighbor held or staked; one with no land in Africa may try a coast nobody has touched). A
  contested one goes by half nearness, half standing, with the same 66.66.
- **Objection**: once each, strongest first, to the largest stake of a rival or of the largest holder (relations under 50), where there is a
  foothold to hand over. It costs no claim. An AI host upholds it if it likes the objector better.
- **Ruling**: the stronger side from a lead of 10, else a **neutral**: recognized, independent, coastal, minor or major, at peace, nothing at
  stake, no rivalry with a side; the one the sides like best.

### Reading the log

`grep TE_BC debug.log`. The lines under a heading are indented. From the console, `effect te_bc_draft = yes` prints a draft of any
game at any date, switch or no switch. `TE_SELF_CHECK OK|BROKEN berlin_draft` says whether regions, neighbors and navies could be read at all.

### To build next

The act (transfers, payments, claims, the ten-year limit, refusals, the neutral's colony), the window, then the African countries' answers,
news, the player guide and translations. Test first whether `set_state_owner` moves a state that is still being colonized: treaties refuse one,
and 5 of the 8 states that would have moved in 1881 were.
