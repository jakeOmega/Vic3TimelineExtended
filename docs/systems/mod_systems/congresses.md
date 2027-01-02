# Congresses: the Berlin Conference

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Berlin Conference (`te_bc_on`)

Behind its switch, off: `te_bc_on = { always = no }` in `common/scripted_triggers/te_congress_triggers.txt`. Seen in one AI-only game
(January 2, 2027), which the rules on era 4, colonial laws, the three years and the 400% come from.
The design, with the figures measured from saves, is in the owner's design document
([Berlin Conference design](https://claude.ai/artifact/BZdjecN41pv4ijnFGP61BR), which only the owner can open), with a
[mock-up of the window](https://claude.ai/artifact/EvAUCHEAWfPdJFjAZhfv2A). The header of `te_congress_effects.txt` lists every variable.

### The idea

Recognized powers meet once about Africa south of the Sahara, without Mauritius and Réunion. They trade away the scraps of land they hold inside each other's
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
of those, with a colonial law, has any era 4 technology (`te_bc_era_4`; Britain got there between 1881 and 1886 in three AI games). It was
Civilizing Mission until a game met in 1860. Malaria Prevention alone came in 1896 in one AI game and not by 1886 in the two others. Never once the United Nations is founded, which also keeps the 1946 and 2026 starts out. It can't
wait for most of Africa to be colonized: in two AI games recognized powers held 38% of the land in 1881 and 39% in 1926.

### The rule

- **Standing**, 0.5 to 6: 3 for a great power, 2 major, 1 minor, 0.5 below, plus up to 3 for the navy (`naval_power_projection`)
  against the strongest at the table.
- **Who colonizes** (`te_bc_colonizes`): only a power with Colonial Resettlement or Colonial Exploitation has claims or may object. Any
  other with land in Africa sits only to settle what it holds. Colonial Slavery is a slavery law: counting it let a France with Internal
  Colonization stake two regions it never settled. A neutral needs no law, since its Free State brings its own.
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

### The meeting, month by month

| When | What happens |
|---|---|
| Ripe | The host is asked (`berlin_conference.1`; an AI accepts). A great power that declines passes it to the next |
| Day one | AIs stake, keep and press. Players are told (`.2`) and have the window |
| Each month | Delegations at war with another one, in revolution or no longer independent leave; AIs stake again. No host, or fewer than two holders, and it fails |
| Two months left | AIs object |
| One month left | AIs spend what is left. Players say whether they will sign (`.3`), and can change it in the window until the day |
| The day | Walkouts, in up to three rounds since each one changes the act; signed if the signatories hold 50% of the powers' land (`.4`), else it fails (`.6`) |

**What signing is worth** to a government: +4 a state gained, -3 a state ceded, +2 a corner, +6 a region reserved, -2 a ruling lost, +2 for
staying, and relations with the host over 25. Below 0 an AI walks out. The host always signs. Whoever walks out keeps its land and loses 20
relations with each signatory.

Everything is worked out again after every change (`te_bc_settle`), so the window always shows the act as it stands.

### The act (`te_bc_enact`)

- **Split regions**: each losing power's states pass by `set_state_owner` (`te_bc_pass`), to the winner's own colony there if it has one
  (`te_bc_find_receiver`). Kept outposts and land of anyone who left stay. The receiver pays what the buildings cost to build, over 12 months.
- **Last corners** pass the same way, free; half their people become radicals.
- **Open regions** are reserved for 120 months: the other delegations' claims go, the holder gets one and, where it isn't Engaged, 1,500 involvement. What keeps
  others out is vanilla's own rule: where a country with a claim is Engaged, only claimants may colonize. A holder without land there after 36 months
  (`te_bc_unsettled`), or at the end, loses its claim and is told: the real act's "effective occupation".
- **Faster colonies**: for the same ten years (`te_bc_left`) a holder's colonies grow 400% faster (`te_bc_reserved_modifier`) in every region
  the act left in its hands: reserved, won, or its own already (`te_bc_holder`).
  The engine multiplies that by the malaria trait's -95% (measured from saves), so `te_bc_malaria_modifier` lifts severe malaria to -50% for an owner
  without Malaria Prevention. A colony's daily maximum (`MAX_COLONIAL_GROWTH`, about 11 provinces a year) may still hold the fastest back.
- **A neutral** accepts (an AI always, a player by `.5`) or the next one is asked. It gets a colonial country of its own made from the land that
  would have moved (`te_bc_free_state`), and the region is reserved for it.
- **Relations**: the host +20 and -20 with the sides of a ruling, +10 with a neutral and -5 with each side; an objection -15.

A revolution's winner inherits `te_cong_id`, by which `te_bc_find_heir` hands it the reservation. Region by region `te_bc_holder_id` does the same for the
faster colonies. When the ten years are over, the last reservation has run out and the last
bill is paid, `te_bc_clear` removes everything but `te_bc_held`. Switching the system off does the same at once.

### The window

`gui/te_berlin_conference.gui` (`te_popup` = `berlin_conference`), from the Nation tab, the diplomacy panel and the alert Claims Unspent.
Matters are script containers; the lists on the player are rewritten by `te_bc_rows`, and by `te_bc_rows_after` once the act is in force.
Each button's scripted GUI reads the trigger the AI's own move goes by.

### Reading the log

`grep TE_BC debug.log`. The lines under a heading are indented. `event berlin_conference.90` in the console calls the conference in any game
with the switch on, ripe or not. The self-checks are in the [play-test list](../../testing/berlin-conference-playtest.md).

### To build next

The African countries' answers, news for countries not at the table, the player guide and translations.
